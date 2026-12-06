FROM python:3.11-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LLAMA_CUDA=0 \
    LLAMA_KOMPUTE=0 \
    LLAMA_CLBLAST=0 \
    LLAMA_METAL=0 \
    LLAMA_RPC=0 \
    MODEL_PATH=/app/models/qwen2.5-0.5b-instruct-q2_k.gguf \
    MODEL_URL=https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q2_k.gguf \
    N_CTX=2048 \
    N_THREADS=2 \
    N_GPU_LAYERS=0

WORKDIR /app

RUN apk add --no-cache curl ca-certificates cmake build-base python3-dev linux-headers && \
    pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir fastapi==0.115.0 uvicorn[standard]==0.32.1 httpx==0.27.2 pydantic==2.9.2 llama-cpp-python==0.2.77 && \
    mkdir -p /app/models && \
    curl -fsSL -o /app/models/qwen2.5-0.5b-instruct-q2_k.gguf "${MODEL_URL}" && \
    apk del cmake build-base python3-dev linux-headers curl && \
    rm -rf /var/cache/apk/* /root/.cache /tmp/* /root/.cache/pip

COPY app ./app

RUN mkdir -p /app/models && chown -R 1000:1000 /app

EXPOSE 8002

USER 1000:1000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]