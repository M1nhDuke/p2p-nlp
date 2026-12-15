import json

from sklearn.dummy import DummyClassifier

from tagger.model import MODELS
from tagger.retrain import run, should_promote
from tests.conftest import make_csv


def test_promotion_rule():
    assert should_promote(0.50, None)          # first model
    assert should_promote(0.495, 0.50)         # within tolerance
    assert not should_promote(0.48, 0.50)      # worse than tolerance


def files(model_dir):
    return {p.relative_to(model_dir).as_posix(): p.read_bytes() for p in model_dir.rglob("*") if p.is_file()}


def test_first_run_writes_every_model(trained_model_dir):
    report = (trained_model_dir / "report.md").read_text()
    for name in MODELS:
        metrics = json.loads((trained_model_dir / name / "metrics.json").read_text())
        assert (trained_model_dir / name / "model.joblib").exists()
        assert f"| {name} | **PROMOTED** |" in report
        assert metrics["labels"] == ["css", "java", "python"]
        assert metrics["previous_model_macro_f1"] is None
        assert metrics["macro_f1"] > 0.9


def test_new_dataset_retrains_against_production(data_dir, trained_model_dir):
    make_csv(data_dir / "b.csv", start_id=1000, seed=1)
    result = run(data_dir, trained_model_dir, min_posts=10)
    assert result.promoted == list(MODELS)
    for metrics in result.metrics.values():
        assert metrics["previous_model_macro_f1"] is not None
        assert metrics["n_posts"] == 180
        assert set(metrics["data_files"]) == {"a.csv", "b.csv"}


def test_no_model_promoted_keeps_production(data_dir, trained_model_dir, monkeypatch):
    before = files(trained_model_dir)
    for name in MODELS:
        monkeypatch.setitem(MODELS, name, DummyClassifier())  # ignores the title, so much worse
    result = run(data_dir, trained_model_dir, min_posts=10)
    assert result.promoted == []
    assert result.report.count("**REJECTED**") == 3
    assert files(trained_model_dir) == before


def test_models_are_promoted_independently(data_dir, trained_model_dir, monkeypatch):
    before = files(trained_model_dir)
    monkeypatch.setitem(MODELS, "linear_svm", DummyClassifier())
    result = run(data_dir, trained_model_dir, min_posts=10)
    assert result.promoted == ["logistic_regression", "naive_bayes"]
    assert "| linear_svm | **REJECTED** |" in result.report
    after = files(trained_model_dir)
    assert all(after[f] == before[f] for f in after if f.startswith("linear_svm/"))


def test_split_is_stable_and_about_one_in_five():
    from tagger.retrain import is_test_post
    ids = range(1987528, 1997528)
    first = [is_test_post(i) for i in ids]
    assert first == [is_test_post(i) for i in ids]  # same answer every run
    assert 0.18 < sum(first) / len(first) < 0.22
