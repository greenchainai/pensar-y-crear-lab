FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg ca-certificates && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 lab && useradd --uid 10001 --gid lab --no-create-home lab \
    && mkdir -p /data/media /data/exports /data/tmp && chown -R lab:lab /data
COPY backend/requirements.txt backend/requirements.lock.txt /app/
RUN pip install --no-cache-dir -r requirements.txt -c requirements.lock.txt
COPY backend/app /app/app
COPY database /app/database
COPY worker /app/worker
COPY mcp-servers /app/mcp-servers
COPY tests /app/tests
COPY examples /app/examples
USER lab
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
