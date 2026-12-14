# p2p-nlp: Stack Overflow tag predictor

Predicts a Stack Overflow post's main tag from its title, e.g.
"UITableView cell not reloading after data change" → `iphone`.

- **Model:** TF-IDF (word + character n-grams) + Logistic Regression, trained on the 36 tags that have ≥ 20 posts.
- **Serving:** a FastAPI service, plus a Streamlit UI that calls it. Both run on Render from one Docker image.
- **Retraining:** adding a CSV to `data/raw/` retrains and evaluates the model in GitHub Actions. If the new model passes, the workflow opens a PR with it.

The notebooks in `poc/` are the original exploration: EDA, the comparison of classic models, and a fine-tuned BERT. BERT was slightly more accurate (56.9% vs 55.3%) but worse on rare tags. It also needs a paid Render plan and a GPU to retrain, so production uses the classic model.

## Layout

```
data/raw/            training data: every *.csv here is used
src/tagger/          data validation, model, retraining pipeline
models/              production model: model.joblib, metrics.json, report.md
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
| `POST` | `/predict` | Body `{"title": "..."}` (1–300 chars, otherwise 422). Returns the top 3 tags with probabilities and the model version. |
| `GET` | `/model` | The production model's metrics, per-tag scores and tag list. |
| `GET` | `/health` | `{"status": "ok", "model_version": ...}` |

Interactive docs are at `/docs`.

## Adding a dataset (retraining pipeline)

1. Put the new CSV in `data/raw/`. It needs these columns: `post_id, tag_name, tag_id, tag_position, title` (one row per post-tag pair, like the original file).
2. Merge it into `main`, or run the **Retrain** workflow by hand from the Actions tab.
3. The workflow then:
   1. Runs the tests.
   2. Validates every CSV. A file with missing columns or unreadable data fails the run and is named in the error.
   3. Combines all CSVs, removes duplicate post-tag pairs, and takes each post's main tag (lowest `tag_position`).
   4. Splits train and test by a hash of `post_id`. A post stays on the same side across retrains, so the production model is never scored on posts it was trained on.
   5. Trains a new model, then scores the new model and the production model on the same test set.
   6. **Promotes** the new model if its macro-F1 is at least the production model's minus 0.01. It then opens a PR updating `models/`, with the evaluation report as the PR description. Otherwise the run **fails**, and the report is shown in the run summary.
4. Merge the PR. Render rebuilds the API with the new model.

To run the same pipeline locally: `PYTHONPATH=src python -m tagger.retrain`. It exits with 0 if the model was promoted and 1 if it was rejected or the data is invalid.

Settings such as the minimum number of posts per tag, the test fraction and the promotion tolerance are constants at the top of `src/tagger/retrain.py`.

## Deploy on Render

One-time setup:

1. In GitHub, go to **Settings → Actions → General → Workflow permissions**, select **Read and write permissions**, and tick **Allow GitHub Actions to create and approve pull requests**.
2. In Render, choose **New → Blueprint** and select this repo. It creates `tagger-api` and `tagger-ui` from `render.yaml`.
3. When asked for `API_URL`, enter the `tagger-api` public URL, e.g. `https://tagger-api-xxxx.onrender.com`. You can also set it after the first deploy, under **tagger-ui → Environment**.

After that, every merge to `main` that touches the image's files redeploys both services. The build filters in `render.yaml` skip rebuilds for changes that only touch `data/`, `poc/`, tests or docs.

Free Render services sleep after 15 minutes without traffic, so the first request after that takes about a minute.

## Notes

- PRs opened by the retrain workflow don't trigger CI. This is a GitHub rule for PRs created with `GITHUB_TOKEN`, so the retrain workflow runs the tests itself.
- `metrics.json` records which data files and row counts each model was trained on. Every model version is in git history, so rolling back means reverting the PR that brought it in.
