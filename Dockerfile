FROM python:3.13.5-slim-bookworm@sha256:4c2cf9917bd1cbacc5e9b07320025bdb7cdf2df7b0ceaccb55e9dd7e30987419

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml run.py README.md SUBMISSION.md ./
COPY requirements-phase2.lock ./
RUN python -m pip install --no-cache-dir -r requirements-phase2.lock
COPY src/ ./src/
COPY tests/ ./tests/
COPY data/sample/ ./data/sample/
USER 10001:10001
CMD ["python", "run.py", "--demo"]
