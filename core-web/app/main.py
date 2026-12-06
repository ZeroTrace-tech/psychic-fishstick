import html
import json
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from .config import settings
from .security import validate_domain, html_escape
from .schemas import ScanRequest

app = FastAPI(title="ZeroTrace Core Web", version="1.0.0")
templates = Jinja2Templates(directory="templates")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' https://cdn.tailwindcss.com https://unpkg.com; "
        "style-src 'self' https://cdn.tailwindcss.com https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "connect-src 'self';"
    )
    if settings.FORCE_HTTPS:
        proto = request.headers.get("x-forwarded-proto", "")
        if proto and proto != "https":
            return RedirectResponse(request.url.replace(scheme="https"), status_code=308)
    return response


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "core-web"}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


def _chip_list(items: list, empty_msg: str = "Sin hallazgos.") -> str:
    if not items:
        return f"<p class='text-sm text-slate-400 italic'>{html_escape(empty_msg)}</p>"
    lis = "".join(
        f"<li class='text-sm text-slate-200 truncate'>{html_escape(it)}</li>" for it in items[:50]
    )
    return f"<ul class='space-y-1 max-h-60 overflow-y-auto pr-2'>{lis}</ul>"
def _render_results(domain: str, findings: dict, ai_report: str) -> HTMLResponse:
    subs = findings.get("subdomains", [])
    configs = findings.get("config_files", [])
    apis = findings.get("api_endpoints", [])
    gets = findings.get("get_urls", [])
    error = findings.get("error")

    findings_json = json.dumps(findings, ensure_ascii=False)
    findings_json_escaped = html_escape(findings_json)

    warning = (
        f"<div class='p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-300 text-sm mb-4'>"
        f"Advertencia del recolector: {html_escape(str(error))}</div>"
    ) if error else ""

    content = f"""
    <div class="glass rounded-2xl p-6 md:p-8 shadow-xl animate-fade-in">
      <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
        <div>
          <h2 class="text-lg font-bold text-white">Resultados para <span class="text-emerald-400">{html_escape(domain)}</span></h2>
          <p class="text-xs text-slate-400 mt-1">Recolección pasiva completada · Sin escaneo intrusivo</p>
        </div>
        <div class="flex flex-col sm:flex-row gap-2">
          <button class="text-xs bg-slate-700 hover:bg-slate-600 text-white px-3 py-2 rounded-lg transition" onclick="downloadJSON(document.getElementById('json-data').textContent, 'recon-{html_escape(domain)}.json')">
            Exportar hallazgos JSON
          </button>
          <div id="json-data" style="display:none">{findings_json_escaped}</div>
        </div>
      </div>

      {warning}

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <div class="glass p-4 rounded-xl">
          <h3 class="text-xs font-bold text-emerald-400 uppercase tracking-wider mb-3">Subdominios activos</h3>
          <div class="text-2xl font-bold text-white">{len(subs)}</div>
          {_chip_list(subs)}
        </div>
        <div class="glass p-4 rounded-xl">
          <h3 class="text-xs font-bold text-amber-400 uppercase tracking-wider mb-3">Archivos de configuración sensibles</h3>
          <div class="text-2xl font-bold text-white">{len(configs)}</div>
          {_chip_list(configs)}
        </div>
        <div class="glass p-4 rounded-xl">
          <h3 class="text-xs font-bold text-blue-400 uppercase tracking-wider mb-3">Endpoints de API</h3>
          <div class="text-2xl font-bold text-white">{len(apis)}</div>
          {_chip_list(apis)}
        </div>
        <div class="glass p-4 rounded-xl">
          <h3 class="text-xs font-bold text-purple-400 uppercase tracking-wider mb-3">URLs con parámetros GET</h3>
          <div class="text-2xl font-bold text-white">{len(gets)}</div>
          {_chip_list(gets)}
        </div>
      </div>

      <div class="glass p-6 rounded-xl border-l-4 border-emerald-500">
        <h3 class="text-sm font-bold text-emerald-300 uppercase tracking-wider mb-3">Informe de Triage IA (Motor Neuronal Local)</h3>
        <div class="whitespace-pre-wrap text-sm text-slate-200 leading-relaxed font-mono break-words">{html_escape(ai_report)}</div>
      </div>
    </div>
    """
    return HTMLResponse(content=content)


@app.post("/api/scan", response_class=HTMLResponse)
async def scan(domain: str = Form(...)):
    try:
        clean_domain = validate_domain(domain)
    except ValueError as exc:
        return HTMLResponse(
            content=(
                "<div class='p-4 rounded-lg bg-red-500/10 border border-red-500/20 "
                "text-red-300 text-sm'>" + html_escape(str(exc)) + "</div>"
            ),
            status_code=400,
        )

    import httpx

    findings = {
        "domain": clean_domain,
        "subdomains": [],
        "config_files": [],
        "api_endpoints": [],
        "get_urls": [],
        "error": None,
    }

    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        try:
            resp = await client.post(
                f"{settings.OSINT_WORKER_URL}/collect",
                json={"domain": clean_domain},
            )
            resp.raise_for_status()
            data = resp.json()
            findings.update(
                {
                    "subdomains": data.get("subdomains", []),
                    "config_files": data.get("config_files", []),
                    "api_endpoints": data.get("api_endpoints", []),
                    "get_urls": data.get("get_urls", []),
                }
            )
        except Exception as exc:
            findings["error"] = f"OSINT worker no disponible: {html_escape(str(exc))}"

    ai_report = "Motor de IA no disponible temporalmente."
    async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT) as client:
        try:
            resp = await client.post(
                f"{settings.AI_ENGINE_URL}/triage",
                json={"domain": clean_domain, "findings": findings},
            )
            resp.raise_for_status()
            ai_report = resp.json().get("report", ai_report)
        except Exception as exc:
            ai_report = f"El motor de IA no respondió: {html_escape(str(exc))}"

    return _render_results(clean_domain, findings, ai_report)