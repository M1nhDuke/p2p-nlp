import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(trained_model_dir, monkeypatch):
    monkeypatch.setenv("MODEL_DIR", str(trained_model_dir))
    from api.main import app
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_predict_returns_top3(client):
    r = client.post("/predict", json={"title": "how to use django pandas"})
    assert r.status_code == 200
    body = r.json()
    assert [p["tag"] for p in body["predictions"]][0] == "python"
    assert len(body["predictions"]) == 3
    assert body["model_version"]


@pytest.mark.parametrize("title", ["", "   ", "x" * 301])
def test_predict_rejects_bad_titles(client, title):
    assert client.post("/predict", json={"title": title}).status_code == 422


def test_model_info(client):
    info = client.get("/model").json()
    assert info["labels"] == ["css", "java", "python"]
    assert "per_class" in info
