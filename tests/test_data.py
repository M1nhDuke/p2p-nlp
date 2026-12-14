import pandas as pd
import pytest

from tagger.data import DataValidationError, build_dataset, load_raw
from tests.conftest import make_csv


def test_missing_columns_rejected(tmp_path):
    pd.DataFrame({"post_id": [1], "title": ["x"]}).to_csv(tmp_path / "bad.csv", index=False)
    with pytest.raises(DataValidationError, match="bad.csv: missing columns"):
        load_raw(tmp_path)


def test_empty_dir_rejected(tmp_path):
    with pytest.raises(DataValidationError, match="No CSV"):
        load_raw(tmp_path)


def test_files_combined_and_deduplicated(tmp_path):
    make_csv(tmp_path / "a.csv")
    make_csv(tmp_path / "b.csv")  # same post ids -> all duplicates
    make_csv(tmp_path / "c.csv", start_id=1000)
    rows, summary = load_raw(tmp_path)
    assert set(summary) == {"a.csv", "b.csv", "c.csv"}
    assert rows["post_id"].nunique() == 180
    assert not rows.duplicated(subset=["post_id", "tag_name"]).any()


def test_primary_tag_is_lowest_position_and_rare_tags_dropped():
    rows = pd.DataFrame({
        "post_id": [1, 1, 2, 3, 4],
        "tag_name": ["b", "a", "a", "a", "rare"],
        "tag_id": 0,
        "tag_position": [1, 0, 0, 0, 0],  # post 1 has 'a' as primary
        "title": ["t1", "t1", "t2", "t3", "t4"],
    })
    rows = pd.concat([rows, pd.DataFrame({"post_id": [5, 6], "tag_name": "b", "tag_id": 0,
                                          "tag_position": 0, "title": ["t5", "t6"]})])
    data = build_dataset(rows, min_posts=2)
    assert dict(data["tag"].value_counts()) == {"a": 3, "b": 2}
