import json
import os
from typing import Optional

from llama_cpp import Llama

from .config import settings

_llm: Optional[Llama] = None


def get_llm() -> Optional[Llama]:
    global _llm
    if _llm is not None:
        return _llm
    model_path = settings.MODEL_PATH
    if not model_path or not os.path.exists(model_path):
        return None
    _llm = Llama(
        model_path=model_path,
        n_ctx=settings.N_CTX,
        n_threads=settings.N_THREADS,
        n_gpu_layers=settings.N_GPU_LAYERS,
        verbose=False,
    )
    return _llm


def generate_triage(domain: str, findings: dict) -> str:
    llm = get_llm()
    if llm is None:
        return (
            "Modelo GGUF no disponible en este contenedor. "
            "Verifica MODEL_PATH y MODEL_URL, o desactiva el motor de IA si solo se requiere OSINT pasivo."
        )
    from .prompt import SYSTEM_PROMPT

    user_block = (
        f"Dominio: {domain}\n\n"
        f"Hallazgos OSINT (JSON):\n{json.dumps(findings or {}, indent=2, ensure_ascii=False)}\n\n"
        f"Informe de triage de seguridad defensiva:"
    )
    prompt = f"{SYSTEM_PROMPT}\n\n{user_block}"
    output = llm(
        prompt,
        max_tokens=settings.MAX_TOKENS,
        temperature=settings.TEMPERATURE,
        top_p=0.9,
        stop=["\n\nDominio:", "\n\nHallazgos:", "\n\nUsuario:"],
    )
    return output["choices"][0]["text"].strip()