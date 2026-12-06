import httpx
import re
from fastapi import FastAPI

from .config import settings
from .schemas import CollectRequest, CollectResponse
from .collector import fetch_crt_sh, fetch_wayback, _extract_host
from .classifiers import classify_findings

app = FastAPI(title="ZeroTrace OSINT Worker", version="1.0.0")

_DOMAIN_RE = re.compile(
    r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$"
)


def _validate_domain(domain: str) -> str:
    if not domain or not isinstance(domain, str):
        raise ValueError("Dominio requerido.")
    domain = domain.strip().lower()
    if any(ch in domain for ch in ("://", "/", "?", "#", "@", " ", "\t", "\n", "\\")):
        raise ValueError("El dominio no debe incluir esquema, ruta, puerto ni credenciales.")
    if not _DOMAIN_RE.match(domain):
        raise ValueError("Formato de dominio inválido.")
    return domain


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "osint-worker"}


@app.post("/collect", response_model=CollectResponse)
async def collect(req: CollectRequest):
    try:
        domain = _validate_domain(req.domain)
    except ValueError as exc:
        return CollectResponse(domain=req.domain, error=str(exc))

    subdomains: list = []
    wayback_urls: list = []

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        crt_error = None
        wb_error = None
        try:
            subdomains = await fetch_crt_sh(client, domain)
        except Exception as exc:
            crt_error = f"crt.sh no disponible: {exc}"
        try:
            wayback_urls = await fetch_wayback(client, domain)
        except Exception as exc:
            wb_error = f"Wayback Machine no disponible: {exc}"

    # Extraer subdominios adicionales desde los hosts de Wayback
    wayhosts = set()
    for u in wayback_urls:
        h = _extract_host(u)
        if h and h.endswith("." + domain):
            wayhosts.add(h)

    combined_subs = sorted(set(subdomains) | wayhosts)
    classified = classify_findings(combined_subs, wayback_urls, domain)

    errors = [e for e in (crt_error, wb_error) if e]
    return CollectResponse(
        domain=domain,
        subdomains=classified["subdomains"],
        config_files=classified["config_files"],
        api_endpoints=classified["api_endpoints"],
        get_urls=classified["get_urls"],
        error="; ".join(errors) if errors else None,
    )