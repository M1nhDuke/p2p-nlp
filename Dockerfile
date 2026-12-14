# One image for both services. SERVICE=api (default) runs FastAPI, SERVICE=ui runs Streamlit.
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src:/app SERVICE=api
WORKDIR /app
COPY requirements/api.txt requirements/ui.txt requirements/
RUN pip install --no-cache-dir -r requirements/api.txt -r requirements/ui.txt
COPY start.sh .
COPY src src
COPY api api
COPY ui ui
COPY models models
RUN useradd --create-home app
USER app
CMD ["sh", "start.sh"]
