# p2p-nlp: Stack Overflow tag predictor

Predicts a Stack Overflow post's main tag from its title, e.g.
"UITableView cell not reloading after data change" → `iphone`.

- **Models:** TF-IDF (word + character n-grams) with Logistic Regression (default), Linear SVM or Naive Bayes, trained on the 36 tags that have ≥ 20 posts. You pick the model, the number of tags and the minimum confidence in the UI.
- **Serving:** a FastAPI service, plus a Streamlit UI that calls it. Both run on Render from one Docker image.
- **Retraining:** uploading a CSV in the UI (password-protected), or adding one to `data/raw/`, retrains and evaluates all three models in GitHub Actions. If at least one passes, the workflow opens a PR with it.

The notebooks in `poc/` are the original exploration: EDA, the comparison of classic models, and a fine-tuned BERT. BERT was slightly more accurate (56.9% vs 55.3%) but worse on rare tags. It also needs a paid Render plan and a GPU to retrain, so production uses the classic models.

## Layout

```
data/raw/            training data: every *.csv here is used
src/tagger/          data validation, model, retraining pipeline
models/              report.md, and model.joblib + metrics.json in one folder per model
api/                 FastAPI app
ui/                  Streamlit app
Dockerfile, start.sh one image for both apps (SERVICE=api | ui)
tests/               pytest suite
poc/                 exploration notebooks
.github/workflows/   ci.yml (tests + Docker build), retrain.yml
render.yaml          Render blueprint (two free web services)
```

## Run locally

```bash
pip install -r requirements/dev.txt
pytest

# API on :8000 (Windows PowerShell: $env:PYTHONPATH="src;.")
PYTHONPATH=src:. uvicorn api.main:app --reload
# UI on :8501, pointed at the API
API_URL=http://localhost:8000 streamlit run ui/app.py
```

With Docker: one image, and `SERVICE` picks which app starts (`api` is the default).

```bash
docker build -t tagger .
docker run -p 8000:8000 tagger
docker run -p 8501:8501 -e SERVICE=ui -e API_URL=http://host.docker.internal:8000 tagger
```

## API

| Method | Path | Returns |
|---|---|---|
| `POST` | `/predict` | The tags with their probabilities, plus the model name and version. |
| `GET` | `/models` | The default model's name, and each model's metrics, per-tag scores and tag list. |
| `POST` | `/datasets` | Upload a CSV of raw training data (see below). Returns rows, new posts, the committed file and a link to the retrain run. |
| `GET` | `/health` | `{"status": "ok", "models": {"<name>": "<version>", ...}}` |

`/predict` body (invalid values return 422):

| Field | Allowed | Default |
|---|---|---|
| `title` | 1–300 characters | required |
| `top_k` | 1–15 | 3 |
| `min_confidence` | 0–1; tags below it are dropped, so the list can be empty | 0 |
| `model` | `logistic_regression`, `linear_svm`, `naive_bayes` | `logistic_regression` |

Interactive docs are at `/docs`.

## Adding a dataset (retraining pipeline)

**From the web app:** open the **Upload data** tab, enter the upload password and pick a CSV (10 MB maximum). The API checks the file and needs at least one post that isn't already in `data/raw/`. It then commits the file to `data/raw/` on `main` as `upload-<UTC time>.csv`, which starts the steps below. The file becomes public in this repo.

The same works without the UI: `POST /datasets` with the CSV as the body, `Content-Type: text/csv` and an `X-Upload-Password` header. Errors: 401 wrong password (after a 2-second delay), 413 over 10 MB, 422 invalid file or no new posts, 502 GitHub failed, 503 uploads not configured.

**By hand:**

1. Put the new CSV in `data/raw/`. It needs these columns: `post_id, tag_name, tag_id, tag_position, title` (one row per post-tag pair, like the original file).
2. Merge it into `main`, or run the **Retrain** workflow by hand from the Actions tab.
3. The workflow then:
   1. Runs the tests.
   2. Validates every CSV. A file with missing columns or unreadable data fails the run and is named in the error.
   3. Combines all CSVs, removes duplicate post-tag pairs, and takes each post's main tag (lowest `tag_position`).
   4. Splits train and test by a hash of `post_id`. A post stays on the same side across retrains, so the production model is never scored on posts it was trained on.
   5. Trains all three models, then scores each new model and its production version on the same test set.
   6. **Promotes** each new model whose macro-F1 is at least its own production version's minus 0.01. The others keep their production version. If at least one is promoted, it opens a PR updating `models/`, with the evaluation report as the PR description. If none are, the run **fails**, and the report is shown in the run summary.
4. Merge the PR. Render rebuilds the API with the new models.

To run the same pipeline locally: `PYTHONPATH=src python -m tagger.retrain`. It exits with 0 if at least one model was promoted, and 1 if none were or the data is invalid.

Settings such as the minimum number of posts per tag, the test fraction and the promotion tolerance are constants at the top of `src/tagger/retrain.py`.

## Deploy on Render

One-time setup:

1. In GitHub, go to **Settings → Actions → General → Workflow permissions**, select **Read and write permissions**, and tick **Allow GitHub Actions to create and approve pull requests**.
2. In Render, choose **New → Blueprint** and select this repo. It creates `tagger-api` and `tagger-ui` from `render.yaml`.
3. When asked for `API_URL`, enter the `tagger-api` public URL, e.g. `https://tagger-api-xxxx.onrender.com`. You can also set it after the first deploy, under **tagger-ui → Environment**.
4. To turn on uploads, set two secrets on the API service:
   - `GITHUB_TOKEN`: on GitHub, go to **Settings → Developer settings → Fine-grained tokens**, and create a token for **only this repository** with **Contents: Read and write** and an expiry date.
   - `UPLOAD_PASSWORD`: a long random string, which you share only with people allowed to upload.

   Uploads stay off until both are set. `GITHUB_REPO` defaults to `M1nhDuke/p2p-nlp`; set it if you fork the repo.

After that, every merge to `main` that touches the image's files redeploys both services. The build filters in `render.yaml` skip rebuilds for changes that only touch `data/`, `poc/`, tests or docs.

Free Render services sleep after 15 minutes without traffic, so the first request after that takes about a minute.

## Notes

- PRs opened by the retrain workflow don't trigger CI. This is a GitHub rule for PRs created with `GITHUB_TOKEN`, so the retrain workflow runs the tests itself.
- Each `metrics.json` records which data files and row counts each model was trained on. Every model version is in git history, so rolling back means reverting the PR that brought it in.
