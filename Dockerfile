FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY app ./app
COPY etl ./etl
COPY scripts ./scripts
COPY streamlit_app.py ./
COPY .streamlit ./.streamlit
COPY data/kerja_mismatch.db.gz ./data/kerja_mismatch.db.gz

RUN gunzip -c data/kerja_mismatch.db.gz > data/kerja_mismatch.db \
    && rm data/kerja_mismatch.db.gz \
    && useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

USER appuser
EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=4)" || exit 1

CMD ["streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
