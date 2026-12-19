# The HR policy assistant image (M8.01). Read it top to bottom: each line is a layer, and Docker reuses a layer
# until something above it changes. So: things that rarely change first, your code last.

# 1. A small, PINNED base. Never ":latest" (it changes under you). If Docker Hub limits your pulls
#    ("429 Too Many Requests"), the same idea works with mcr.microsoft.com/azurelinux/base/python:3.12.
FROM python:3.12-slim

# 2. Python settings for containers: no .pyc files, logs straight to stdout (so Azure sees them at once).
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

# 3. Dependencies BEFORE the code: editing app.py won't reinstall every package.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. The code and the course data. .dockerignore keeps .env, keys, tests and .git out.
COPY hr_assistant/ hr_assistant/
COPY gateway/ gateway/
COPY auth/ auth/
COPY ratelimit/ ratelimit/
COPY jobs/ jobs/
COPY prompts/ prompts/
COPY tracing/ tracing/
COPY guardrails/ guardrails/
COPY pii/ pii/
COPY ops/__init__.py ops/flags.py ops/
COPY data/hr_corpus/ data/hr_corpus/

# 5. Don't run as root: if someone breaks into the app, they get a user who can't change the system.
RUN useradd --create-home --uid 10001 app
USER app

# 6. No secrets here. Settings arrive as environment variables when the container STARTS.
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"
CMD ["python", "-m", "uvicorn", "hr_assistant.app:app", "--host", "0.0.0.0", "--port", "8000"]
