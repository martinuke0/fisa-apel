FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir .
RUN useradd --create-home --no-log-init --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser
ENTRYPOINT ["fisa-apel"]
