import pytest
from fastapi.testclient import TestClient

from tagger.model import MODELS

TITLE = "how to use django pandas"


@pytest.fixture
def client(trained_model_dir, monkeypatch):
    monkeypatch.setenv("MODEL_DIR", str(trained_model_dir))
    from api.main import app
    with TestClient(app) as c:
        yield c


def predict(client, **body):
    r = client.post("/predict", json={"title": TITLE, **body})
    assert r.status_code == 200
    return r.json()


def test_health_lists_every_model(client):
    body = client.get("/health").json()
    assert body["status"] == "ok" and set(body["models"]) == set(MODELS)


def test_title_only_uses_defaults(client):
    body = predict(client)
    assert body["model"] == "logistic_regression" and body["model_version"]
    assert len(body["predictions"]) == 3
    assert body["predictions"][0]["tag"] == "python"


def test_limits_apply_separately_and_together(client):
    all_tags = predict(client)["predictions"]
    assert predict(client, top_k=2)["predictions"] == all_tags[:2]
    between = (all_tags[0]["probability"] + all_tags[1]["probability"]) / 2
    assert predict(client, min_confidence=between)["predictions"] == all_tags[:1]
    assert predict(client, top_k=1, min_confidence=0)["predictions"] == all_tags[:1]


def test_nothing_above_threshold_is_an_empty_list(client):
    assert predict(client, min_confidence=1)["predictions"] == []


@pytest.mark.parametrize("model", MODELS)
def test_each_model_can_be_selected(client, model):
    body = predict(client, model=model)
    assert body["model"] == model
    assert body["predictions"][0]["tag"] == "python"


@pytest.mark.parametrize("body", [
    {"title": ""}, {"title": "   "}, {"title": "x" * 301}, {"top_k": 0}, {"top_k": 16},
    {"min_confidence": -0.1}, {"min_confidence": 1.1}, {"model": "bert"}])
def test_bad_input_is_rejected(client, body):
    assert client.post("/predict", json={"title": TITLE, **body}).status_code == 422


def test_models_info(client):
    info = client.get("/models").json()
    assert info["default"] == "logistic_regression"
    assert set(info["models"]) == set(MODELS)
    assert all("per_class" in m for m in info["models"].values())
