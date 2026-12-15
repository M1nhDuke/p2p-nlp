import random

import pandas as pd
import pytest

from tagger.model import MODELS
from tagger.retrain import run

WORDS = {"python": ["pandas", "django", "list", "dict"],
         "java": ["spring", "jvm", "arraylist", "maven"],
         "css": ["flexbox", "margin", "selector", "div"]}


def make_csv(path, start_id=1, per_tag=30, seed=0):
    rng = random.Random(seed)
    rows, pid = [], start_id
    for tag, words in WORDS.items():
        for _ in range(per_tag):
            title = f"how to use {' '.join(rng.sample(words, 2))} in {tag}"
            rows.append({"post_id": pid, "tag_name": tag, "tag_id": 1, "tag_position": 0, "title": title})
            rows.append({"post_id": pid, "tag_name": "misc", "tag_id": 2, "tag_position": 1, "title": title})
            pid += 1
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


@pytest.fixture
def data_dir(tmp_path):
    d = tmp_path / "raw"
    d.mkdir()
    make_csv(d / "a.csv")
    return d


@pytest.fixture
def trained_model_dir(data_dir, tmp_path):
    model_dir = tmp_path / "models"
    assert run(data_dir, model_dir, min_posts=10).promoted == list(MODELS)
    return model_dir
