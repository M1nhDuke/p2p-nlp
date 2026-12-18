"""Dataset upload: check a CSV, then commit it to data/raw/ on GitHub, which starts the Retrain workflow."""
import base64
import io
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone

import pandas as pd

from tagger.data import read_checked_csv

MAX_BYTES = 10 * 1024 * 1024
DATA_PATH = "data/raw"


class UploadError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


def repo() -> str:
    return os.getenv("GITHUB_REPO", "M1nhDuke/p2p-nlp")


def github(method: str, path: str, body: dict | None = None, raw: bool = False):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo()}/{path}", method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
    except (urllib.error.URLError, TimeoutError) as e:
        raise UploadError(502, f"GitHub request failed: {e}") from e
    return data if raw else json.loads(data)


def existing_post_ids() -> set:
    """Post ids in every CSV under data/raw on GitHub (not the deployed copy, which can be older)."""
    ids = set()
    for item in github("GET", f"contents/{DATA_PATH}?ref=main"):
        if item["type"] == "file" and item["name"].endswith(".csv"):
            content = github("GET", f"contents/{item['path']}?ref=main", raw=True)
            ids.update(pd.read_csv(io.BytesIO(content), usecols=["post_id"])["post_id"])
    return ids


def commit_csv(name: str, content: bytes) -> None:
    github("PUT", f"contents/{DATA_PATH}/{name}", {
        "message": f"Add uploaded dataset {name}", "branch": "main",
        "content": base64.b64encode(content).decode()})


def handle_upload(content: bytes) -> dict:
    if len(content) > MAX_BYTES:
        raise UploadError(413, "File is larger than 10 MB.")
    name = datetime.now(timezone.utc).strftime("upload-%Y%m%d-%H%M%S.csv")  # never the uploader's file name
    try:
        df = read_checked_csv(io.BytesIO(content), "Uploaded file")
    except ValueError as e:
        raise UploadError(422, str(e)) from e
    new_posts = set(df["post_id"]) - existing_post_ids()
    if not new_posts:
        raise UploadError(422, "No new posts: every post in this file is already in the training data.")
    commit_csv(name, content)
    return {"file": f"{DATA_PATH}/{name}", "rows": len(df), "new_posts": len(new_posts),
            "actions_url": f"https://github.com/{repo()}/actions/workflows/retrain.yml"}
