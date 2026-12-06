FROM python:3.11-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apk add --no-cache curl && \
    pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir fastapi==0.115.0 uvicorn[standard]==0.32.1 httpx==0.27.2 pydantic==2.9.2 && \
    apk del curl && \
    rm -rf /var/cache/apk/* /root/.cache /tmp/*

COPY app ./app

EXPOSE 8001

USER 1000:1000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]