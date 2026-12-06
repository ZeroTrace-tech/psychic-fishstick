from fastapi import FastAPI

from .config import settings
from .schemas import TriageRequest, TriageResponse
from .inference import get_llm, generate_triage

app = FastAPI(title="ZeroTrace AI Engine", version="1.0.0")

_llm_loaded = False


@app.on_event("startup")
async def startup() -> None:
    global _llm_loaded
    try:
        _llm_loaded = get_llm() is not None
    except Exception:
        _llm_loaded = False


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "ai-engine", "model_loaded": _llm_loaded, "model_path": settings.MODEL_PATH}


@app.post("/triage", response_model=TriageResponse)
async def triage(req: TriageRequest):
    report = generate_triage(req.domain, req.findings or {})
    return TriageResponse(report=report)