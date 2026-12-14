"""FastAPI service: predicts a Stack Overflow post's tag from its title."""
import json
import logging
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints

from tagger.model import top_k

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("tagger.api")
state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_dir = Path(os.getenv("MODEL_DIR", Path(__file__).resolve().parents[1] / "models"))
    state["model"] = joblib.load(model_dir / "model.joblib")  # fail fast at startup if missing
    state["metrics"] = json.loads((model_dir / "metrics.json").read_text())
    log.info("model loaded version=%s", state["metrics"]["version"])
    yield
    state.clear()


app = FastAPI(title="Stack Overflow tag predictor", lifespan=lifespan)

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]


class PredictRequest(BaseModel):
    title: Title


class TagScore(BaseModel):
    tag: str
    probability: float


class PredictResponse(BaseModel):
    model_version: str
    predictions: list[TagScore]


@app.get("/health")
def health():
    return {"status": "ok", "model_version": state["metrics"]["version"]}


@app.get("/model")
def model_info():
    return state["metrics"]


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    start = time.perf_counter()
    preds = top_k(state["model"], [req.title], k=3)[0]
    log.info("predict title_len=%d top=%s latency_ms=%.1f",
             len(req.title), preds[0][0], (time.perf_counter() - start) * 1000)
    return PredictResponse(model_version=state["metrics"]["version"],
                           predictions=[TagScore(tag=t, probability=round(p, 4)) for t, p in preds])
