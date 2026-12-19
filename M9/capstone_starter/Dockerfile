# Capstone image (same rules as M8.01): pinned base, deps before code, no secrets, non-root, healthcheck.
# Build from the M9 folder:  docker build -f capstone_starter/Dockerfile -t capstone:0.1.0 .
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY capstone_starter/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ shared/
COPY cases/ cases/
COPY capstone_starter/app/ capstone_starter/app/
RUN useradd --create-home --uid 10001 app
USER app
WORKDIR /srv/capstone_starter
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/ready', timeout=2)"
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
