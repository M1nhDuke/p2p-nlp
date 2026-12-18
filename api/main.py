"""FastAPI service: predicts a Stack Overflow post's tag from its title."""
import hmac
import json
import logging
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

import joblib
from fastapi import Body, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, StringConstraints

from api.uploads import UploadError, handle_upload
from tagger.model import DEFAULT_MODEL, MODELS, top_k

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("tagger.api")
state: dict = {}


def versions() -> dict[str, str]:
    return {n: m["version"] for n, m in state["metrics"].items()}


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_dir = Path(os.getenv("MODEL_DIR", Path(__file__).resolve().parents[1] / "models"))
    # fail fast at startup if any model is missing
    state["models"] = {n: joblib.load(model_dir / n / "model.joblib") for n in MODELS}
    state["metrics"] = {n: json.loads((model_dir / n / "metrics.json").read_text()) for n in MODELS}
    log.info("models loaded %s", versions())
    yield
    state.clear()


app = FastAPI(title="Stack Overflow tag predictor", lifespan=lifespan)

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
ModelName = Literal[tuple(MODELS)]


class PredictRequest(BaseModel):
    title: Title
    top_k: int = Field(3, ge=1, le=15)
    min_confidence: float = Field(0, ge=0, le=1)
    model: ModelName = DEFAULT_MODEL


class TagScore(BaseModel):
    tag: str
    probability: float


class PredictResponse(BaseModel):
    model: str
    model_version: str
    predictions: list[TagScore]


@app.get("/health")
def health():
    return {"status": "ok", "models": versions()}


@app.get("/models")
def models_info():
    return {"default": DEFAULT_MODEL, "models": state["metrics"]}


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    start = time.perf_counter()
    preds = [(t, p) for t, p in top_k(state["models"][req.model], [req.title], k=req.top_k)[0] if p >= req.min_confidence]
    log.info("predict model=%s title_len=%d top=%s latency_ms=%.1f",
             req.model, len(req.title), preds[0][0] if preds else None, (time.perf_counter() - start) * 1000)
    return PredictResponse(model=req.model, model_version=state["metrics"][req.model]["version"],
                           predictions=[TagScore(tag=t, probability=round(p, 4)) for t, p in preds])


@app.post("/datasets")
def upload_dataset(content: Annotated[bytes, Body(media_type="text/csv")],
                   x_upload_password: Annotated[str | None, Header()] = None):
    """Add a CSV of raw training data. It is committed to the repo, which starts a retrain of every model."""
    password = os.getenv("UPLOAD_PASSWORD")
    if not password or not os.getenv("GITHUB_TOKEN"):
        raise HTTPException(503, "Uploads are not configured on this server.")
    if not hmac.compare_digest((x_upload_password or "").encode(), password.encode()):
        time.sleep(2)  # slows password guessing
        raise HTTPException(401, "Wrong upload password.")
    try:
        result = handle_upload(content)
    except UploadError as e:
        log.warning("upload rejected status=%d detail=%s", e.status, e.detail)
        raise HTTPException(e.status, e.detail) from e
    log.info("upload committed file=%s rows=%d new_posts=%d", result["file"], result["rows"], result["new_posts"])
    return result
