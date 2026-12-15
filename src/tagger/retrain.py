"""End-to-end retrain: validate data -> split -> train every model -> compare each with its
production version -> promote or reject it.

Usage: python -m tagger.retrain [--data-dir data/raw] [--model-dir models]
Exit code 0 = at least one model promoted (its files in model-dir updated), 1 = none promoted or invalid data.
"""
import argparse
import json
import logging
import os
import sys
import zlib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import joblib
from tagger.data import DataValidationError, build_dataset, load_raw
from tagger.model import MODELS, build_pipeline, evaluate

MIN_POSTS = 20        # a tag needs this many posts to become a class
TEST_BUCKETS = 5     # 1 in 5 posts is test data
TOLERANCE = 0.01      # new macro-F1 may be at most this much below production's

log = logging.getLogger("tagger.retrain")


@dataclass
class Result:
    promoted: list[str]  # names of the promoted models
    report: str
    metrics: dict  # per model name


def should_promote(new_f1: float, current_f1: float | None, tolerance: float = TOLERANCE) -> bool:
    return current_f1 is None or new_f1 >= current_f1 - tolerance


def is_test_post(post_id) -> bool:
    """Stable split: a post's side depends only on its id, so it never moves between retrains
    and the production model is never scored on posts it was trained on."""
    return zlib.crc32(str(post_id).encode()) % TEST_BUCKETS == 0


def run(data_dir: Path, model_dir: Path, min_posts: int = MIN_POSTS) -> Result:
    rows, files = load_raw(data_dir)
    data = build_dataset(rows, min_posts)
    test = data["post_id"].map(is_test_post)
    X_train, y_train = data.loc[~test, "title"], data.loc[~test, "tag"]
    X_test, y_test = data.loc[test, "title"], data.loc[test, "tag"]
    log.info("data files=%d posts=%d classes=%d train=%d test=%d",
             len(files), len(data), data["tag"].nunique(), len(X_train), len(X_test))

    now = datetime.now(timezone.utc)
    common = {
        "version": now.strftime("%Y%m%d-%H%M%S"),
        "trained_at": now.isoformat(timespec="seconds"),
        "data_files": files,
        "n_posts": len(data), "n_train": len(X_train), "n_test": len(X_test),
        "min_posts": min_posts,
        "labels": sorted(data["tag"].unique()),
    }
    metrics, production, promoted = {}, {}, []
    for name in MODELS:
        model = build_pipeline(name).fit(list(X_train), list(y_train))
        new = evaluate(model, X_test, list(y_test))
        path = model_dir / name / "model.joblib"
        current = evaluate(joblib.load(path), X_test, list(y_test)) if path.exists() else None
        current_f1 = current["macro_f1"] if current else None
        production[name] = current
        metrics[name] = {**common, **new, "previous_model_macro_f1": current_f1}
        if should_promote(new["macro_f1"], current_f1):
            promoted.append(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(model, path, compress=3)
            (path.parent / "metrics.json").write_text(json.dumps(metrics[name], indent=2))
        log.info("model=%s macro_f1=%s production=%s promoted=%s", name, new["macro_f1"], current_f1, name in promoted)

    report = make_report(common, metrics, production, promoted)
    if promoted:
        (model_dir / "report.md").write_text(report)
    return Result(promoted, report, metrics)


def make_report(common: dict, metrics: dict, production: dict, promoted: list[str]) -> str:
    lines = [
        f"# Retrain report {common['version']}",
        "",
        f"Data: {common['n_posts']} posts from {len(common['data_files'])} file(s), "
        f"{len(common['labels'])} tags with >= {common['min_posts']} posts; "
        f"test set {common['n_test']} posts.",
        "",
        f"A model is promoted if its new macro-F1 >= its production macro-F1 - {TOLERANCE}.",
        "",
        "| Model | Decision | New accuracy | New macro-F1 | Production accuracy | Production macro-F1 |",
        "|---|---|---|---|---|---|",
    ]
    for name, m in metrics.items():
        cur = production[name]
        prod = f"{cur['accuracy']:.4f} | {cur['macro_f1']:.4f}" if cur else "n/a | n/a"
        decision = "PROMOTED" if name in promoted else "REJECTED"
        lines.append(f"| {name} | **{decision}** | {m['accuracy']:.4f} | {m['macro_f1']:.4f} | {prod} |")
    lines += ["", "## Files", "", *[f"- `{f}`: {n} rows" for f, n in common["data_files"].items()]]
    for name, m in metrics.items():
        lines += ["", f"## Per-tag scores: {name} (new model)", "",
                  "| Tag | Precision | Recall | F1 | Support |", "|---|---|---|---|---|",
                  *[f"| {t} | {s['precision']:.2f} | {s['recall']:.2f} | {s['f1-score']:.2f} | {int(s['support'])} |"
                    for t, s in sorted(m["per_class"].items())]]
    return "\n".join(lines) + "\n"


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, default=Path("data/raw"))
    p.add_argument("--model-dir", type=Path, default=Path("models"))
    args = p.parse_args()
    try:
        result = run(args.data_dir, args.model_dir)
    except DataValidationError as e:
        log.error("invalid data: %s", e)
        return 1
    print(result.report)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(result.report)
    return 0 if result.promoted else 1


if __name__ == "__main__":
    sys.exit(main())
