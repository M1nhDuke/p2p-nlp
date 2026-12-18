import pytest
import requests
from streamlit.testing.v1 import AppTest

from tagger.model import MODELS

METRICS = {"accuracy": 0.5, "macro_f1": 0.4, "version": "v1", "trained_at": "2026-01-01", "n_train": 8, "n_test": 2,
           "per_class": {"css": {"precision": 1, "recall": 1, "f1-score": 1, "support": 2}}}


class FakeResponse:
    ok, status_code = True, 200

    def __init__(self, body):
        self.body = body

    def json(self):
        return self.body


@pytest.fixture
def ui(monkeypatch):
    """The rendered page plus the list of /predict bodies it sent. The fake model is 40% sure of 'css'."""
    sent = []

    def fake_request(method, url, json=None, **_):
        if url.endswith("/models"):
            return FakeResponse({"default": "logistic_regression", "models": {n: METRICS for n in MODELS}})
        sent.append(json)
        tags = [{"tag": "css", "probability": 0.4}] if json["min_confidence"] <= 0.4 else []
        return FakeResponse({"model": json["model"], "model_version": "v1", "predictions": tags})

    monkeypatch.setattr(requests, "request", fake_request)
    return AppTest.from_file("../ui/app.py", default_timeout=30).run(), sent


def test_controls_and_empty_page(ui):
    at, sent = ui
    assert not at.exception and sent == []  # nothing predicted without a title
    count, threshold = at.slider
    assert (count.min, count.max, count.value) == (1, 15, 3)
    assert (threshold.min, threshold.max, threshold.step, threshold.value) == (0, 100, 5, 10)
    # a model added to the pipeline must get a name in the UI too
    assert at.selectbox[0].value == "logistic_regression" and len(at.selectbox[0].options) == len(MODELS)


def test_changing_a_control_updates_the_prediction(ui):
    at, sent = ui
    at.text_input[0].input("center a div").run()
    assert sent[-1] == {"title": "center a div", "model": "logistic_regression", "top_k": 3, "min_confidence": 0.1}
    assert "css" in at.subheader[0].value
    at.selectbox[0].select("linear_svm").run()
    at.slider[0].set_value(5).run()
    assert sent[-1] == {"title": "center a div", "model": "linear_svm", "top_k": 5, "min_confidence": 0.1}
    at.slider[1].set_value(50).run()
    assert at.info[0].value == "No tag reaches 50% confidence. Try lowering the threshold."


def test_model_tab_compares_every_model(ui):
    at, _ = ui
    assert list(at.dataframe[0].value["Model"]) == ["Logistic Regression", "Linear SVM", "Naive Bayes"]
    assert not at.exception


def test_upload_tab_warns_and_waits_for_a_file(ui):
    at, _ = ui
    assert any("public GitHub repository" in w.value for w in at.warning)
    assert at.button[0].label == "Upload and retrain" and at.button[0].disabled
    assert not at.exception
