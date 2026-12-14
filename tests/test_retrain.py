import json

import pandas as pd

from tagger.retrain import run, should_promote
from tests.conftest import make_csv


def test_promotion_rule():
    assert should_promote(0.50, None)          # first model
    assert should_promote(0.495, 0.50)         # within tolerance
    assert not should_promote(0.48, 0.50)      # worse than tolerance


def test_first_run_writes_artifacts(trained_model_dir):
    metrics = json.loads((trained_model_dir / "metrics.json").read_text())
    assert (trained_model_dir / "model.joblib").exists()
    assert "PROMOTED" in (trained_model_dir / "report.md").read_text()
    assert metrics["labels"] == ["css", "java", "python"]
    assert metrics["previous_model_macro_f1"] is None
    assert metrics["macro_f1"] > 0.9


def test_new_dataset_retrains_against_production(data_dir, trained_model_dir):
    make_csv(data_dir / "b.csv", start_id=1000, seed=1)
    result = run(data_dir, trained_model_dir, min_posts=10)
    assert result.promoted
    assert result.metrics["previous_model_macro_f1"] is not None
    assert result.metrics["n_posts"] == 180
    assert set(result.metrics["data_files"]) == {"a.csv", "b.csv"}


def test_worse_model_is_rejected_and_production_kept(data_dir, trained_model_dir):
    before = (trained_model_dir / "metrics.json").read_text()
    # Noise data: titles carry no signal about the tag, so the new model is much worse.
    rows = [{"post_id": 5000 + i, "tag_name": t, "tag_id": 1, "tag_position": 0, "title": f"generic question {i}"}
            for i in range(600) for t in [["python", "java", "css"][i % 3]]]
    pd.DataFrame(rows).to_csv(data_dir / "noise.csv", index=False)
    result = run(data_dir, trained_model_dir, min_posts=10)
    assert not result.promoted
    assert "REJECTED" in result.report
    assert (trained_model_dir / "metrics.json").read_text() == before


def test_split_is_stable_and_about_one_in_five():
    from tagger.retrain import is_test_post
    ids = range(1987528, 1997528)
    first = [is_test_post(i) for i in ids]
    assert first == [is_test_post(i) for i in ids]  # same answer every run
    assert 0.18 < sum(first) / len(first) < 0.22
