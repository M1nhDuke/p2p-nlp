import pytest
from fastapi.testclient import TestClient

import api.uploads as uploads
from tests.conftest import make_csv

PASSWORD = "correct horse battery staple"


@pytest.fixture
def client(trained_model_dir, monkeypatch):
    monkeypatch.setenv("MODEL_DIR", str(trained_model_dir))
    monkeypatch.setenv("UPLOAD_PASSWORD", PASSWORD)
    monkeypatch.setenv("GITHUB_TOKEN", "fake")
    monkeypatch.setattr("api.main.time.sleep", lambda s: None)
    from api.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture
def github(monkeypatch):
    """Fake GitHub: data/raw already holds posts 1-90; records commits instead of making them."""
    commits = []
    monkeypatch.setattr(uploads, "existing_post_ids", lambda: set(range(1, 91)))
    monkeypatch.setattr(uploads, "commit_csv", lambda name, content: commits.append((name, content)))
    return commits


def csv_bytes(tmp_path, start_id):
    return make_csv(tmp_path / "up.csv", start_id=start_id).read_bytes()


def upload(client, content, password=PASSWORD):
    return client.post("/datasets", content=content,
                       headers={"Content-Type": "text/csv", "X-Upload-Password": password})


def test_valid_upload_is_committed(client, github, tmp_path):
    content = csv_bytes(tmp_path, start_id=50)  # posts 50-139: 49 new
    r = upload(client, content)
    assert r.status_code == 200, r.text
    body = r.json()
    assert (body["rows"], body["new_posts"]) == (180, 49)
    assert body["actions_url"].endswith("/actions/workflows/retrain.yml")
    [(name, committed)] = github
    assert body["file"] == f"data/raw/{name}"
    assert name.startswith("upload-") and name.endswith(".csv") and "/" not in name
    assert committed == content


def test_wrong_password_rejected(client, github, tmp_path):
    assert upload(client, csv_bytes(tmp_path, 1000), password="guess").status_code == 401
    assert upload(client, csv_bytes(tmp_path, 1000), password="").status_code == 401
    assert github == []


def test_no_new_posts_rejected(client, github, tmp_path):
    r = upload(client, csv_bytes(tmp_path, start_id=1))
    assert r.status_code == 422 and "No new posts" in r.json()["detail"]
    assert github == []


@pytest.mark.parametrize("content, status", [
    (b"post_id,title\n1,x\n", 422),           # missing columns
    (b"", 422),                               # empty
    (b"x" * (10 * 1024 * 1024 + 1), 413),     # too large
])
def test_bad_files_rejected(client, github, content, status):
    assert upload(client, content).status_code == status
    assert github == []


def test_uploads_off_without_configuration(client, github, tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN")
    r = upload(client, csv_bytes(tmp_path, 1000))
    assert r.status_code == 503 and "not configured" in r.json()["detail"]


def test_github_failure_reported(client, monkeypatch, tmp_path):
    def down():
        raise uploads.UploadError(502, "GitHub request failed: timeout")
    monkeypatch.setattr(uploads, "existing_post_ids", down)
    assert upload(client, csv_bytes(tmp_path, 1000)).status_code == 502
