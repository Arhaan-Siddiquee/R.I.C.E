FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 RICE_DB=/data/rice.sqlite TESSDATA_PREFIX=/usr/share/tesseract-ocr/5/tessdata
WORKDIR /srv
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates libgomp1 tesseract-ocr-eng tzdata \
    && rm -rf /var/lib/apt/lists/* && useradd -u 10001 -m rice && install -d -o rice -g rice /data
COPY backend/requirements.txt backend/requirements.lock backend/
RUN pip install --no-cache-dir -r backend/requirements.lock
COPY scripts/models.py scripts/
RUN python scripts/models.py
COPY backend/app backend/app
COPY --from=ui /ui/dist frontend/dist
COPY docker/start.py /srv/start.py
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import os,urllib.request;urllib.request.urlopen('http://127.0.0.1:'+os.getenv('PORT','8000')+'/health',timeout=4)"
CMD ["python", "/srv/start.py"]
