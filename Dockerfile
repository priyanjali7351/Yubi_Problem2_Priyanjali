FROM python:3.13.5-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml run.py README.md SUBMISSION.md ./
COPY src/ ./src/
COPY tests/ ./tests/
USER 10001:10001
CMD ["python", "run.py"]
