FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the runtime files. Training CSVs, the notebook and the
# Jenkinsfile are excluded via .dockerignore and are not needed to serve.
# Note: joblib.load of the .pkl files executes pickle code, so only ever
# build/run this image with this repository's own model files.
COPY main.py decision_tree_model.pkl model_columns.pkl ./
COPY templates/form.html ./templates/form.html

RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)" || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
