# Build from the repo root: docker build -f ui/Dockerfile .
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements/ui.txt requirements/ui.txt
RUN pip install --no-cache-dir -r requirements/ui.txt
COPY ui ui
RUN useradd --create-home app
USER app
CMD ["sh", "-c", "streamlit run ui/app.py --server.address=0.0.0.0 --server.port=${PORT:-8501} --server.headless=true"]
