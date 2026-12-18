#!/bin/sh
# Render sets PORT; the defaults are for local runs.
set -e
case "$SERVICE" in
  api) exec uvicorn api.main:app --host 0.0.0.0 --port "${PORT:-8000}" ;;
  ui)  exec streamlit run ui/app.py --server.address=0.0.0.0 --server.port="${PORT:-8501}" --server.headless=true --server.maxUploadSize=10 ;;
  *)   echo "Unknown SERVICE '$SERVICE' (use api or ui)" >&2; exit 1 ;;
esac
