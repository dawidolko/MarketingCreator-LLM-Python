# =============================================================================
# Marketing Creator: the Python app (web UI and CLI). Ollama runs in its own
# container from docker-compose.yml, or natively on the host on macOS. The app
# needs no PyTorch or GPU: every model call goes to Ollama over HTTP.
# =============================================================================

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml README.md config.yaml ./
COPY src ./src
COPY data ./data
COPY scripts ./scripts
COPY tests ./tests
COPY examples ./examples
RUN pip install --no-cache-dir --no-deps -e .

RUN useradd --create-home --uid 1000 marketer \
    && mkdir -p /app/out \
    && chown -R marketer:marketer /app
USER marketer

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    GRADIO_ANALYTICS_ENABLED=False \
    MPLCONFIGDIR=/tmp/matplotlib

EXPOSE 7870

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:7870/')" || exit 1

CMD ["marketer", "web", "--host", "0.0.0.0", "--port", "7870"]
