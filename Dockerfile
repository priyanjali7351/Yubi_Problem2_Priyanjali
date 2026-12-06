FROM python:3.13.5-slim-bookworm@sha256:4c2cf9917bd1cbacc5e9b07320025bdb7cdf2df7b0ceaccb55e9dd7e30987419

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY src/pyproject.toml ./src/pyproject.toml
COPY src/yubi_challenge/ ./src/yubi_challenge/
RUN python -m pip install --no-cache-dir ./src
COPY tests/ ./tests/
USER 10001:10001
CMD ["python", "-m", "yubi_challenge", "--demo"]
