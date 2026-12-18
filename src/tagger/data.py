"""Load every raw CSV, validate it, and turn it into one (title, tag) row per post."""
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["post_id", "tag_name", "tag_id", "tag_position", "title"]


class DataValidationError(ValueError):
    pass


def read_checked_csv(source, name: str) -> pd.DataFrame:
    """Read one raw CSV (path or file object) and check it, naming the file in any error."""
    try:
        df = pd.read_csv(source)
    except Exception as e:  # unreadable file must stop the pipeline, not be skipped
        raise DataValidationError(f"{name}: cannot be read as CSV ({e})") from e
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"{name}: missing columns {missing}")
    if df.empty:
        raise DataValidationError(f"{name}: has no rows")
    try:
        df["tag_position"] = pd.to_numeric(df["tag_position"], errors="raise")
    except ValueError as e:
        raise DataValidationError(f"{name}: tag_position must be numeric") from e
    return df[REQUIRED_COLUMNS]


def load_raw(data_dir: Path) -> tuple[pd.DataFrame, dict[str, int]]:
    """Concatenate all CSVs in data_dir. Returns the rows and a {file name: row count} summary."""
    files = sorted(Path(data_dir).glob("*.csv"))
    if not files:
        raise DataValidationError(f"No CSV files found in {data_dir}")
    frames, summary = [], {}
    for f in files:
        df = read_checked_csv(f, f.name)
        frames.append(df)
        summary[f.name] = len(df)
    rows = pd.concat(frames, ignore_index=True)
    # The same post can appear in several files; a (post, tag) pair counts once.
    rows = rows.dropna(subset=["tag_name", "title"]).drop_duplicates(subset=["post_id", "tag_name"])
    return rows, summary


def build_dataset(rows: pd.DataFrame, min_posts: int) -> pd.DataFrame:
    """One row per post (post_id, title, tag) with its primary tag (lowest tag_position), keeping tags with >= min_posts posts."""
    posts = rows.sort_values("tag_position").groupby("post_id", as_index=False).first()
    counts = posts["tag_name"].value_counts()
    keep = counts[counts >= min_posts].index
    data = posts[posts["tag_name"].isin(keep)][["post_id", "title", "tag_name"]].reset_index(drop=True)
    if data["tag_name"].nunique() < 2:
        raise DataValidationError(f"Need at least 2 tags with >= {min_posts} posts, got {data['tag_name'].nunique()}")
    return data.rename(columns={"tag_name": "tag"})
