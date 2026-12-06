import re
from typing import List, Set

import httpx

from .config import settings
from .classifiers import clean_subdomain, classify_findings

_HOST_RE = re.compile(r"^https?://([^/]+)/?")


def _extract_host(url: str) -> str:
    m = _HOST_RE.match(url)
    return m.group(1).lower() if m else ""


async def fetch_crt_sh(client: httpx.AsyncClient, domain: str) -> List[str]:
    url = settings.CRT_SH_URL.format(domain=domain)
    resp = await client.get(url, headers={"User-Agent": settings.USER_AGENT, "Accept": "application/json"})
    resp.raise_for_status()
    data = resp.json()
    names: Set[str] = set()
    for entry in data or []:
        raw = entry.get("name_value", "") or ""
        for part in raw.split("\n"):
            part = part.strip().lower()
            if part and part.endswith("." + domain) or part == domain:
                cleaned = clean_subdomain(part, domain)
                if cleaned:
                    names.add(cleaned)
    return sorted(names)


async def fetch_wayback(client: httpx.AsyncClient, domain: str) -> List[str]:
    url = settings.WAYBACK_CDX_URL.format(domain=domain)
    resp = await client.get(url, headers={"User-Agent": settings.USER_AGENT, "Accept": "application/json"})
    resp.raise_for_status()
    data = resp.json()
    urls: List[str] = []
    if isinstance(data, list) and len(data) > 1:
        for row in data[1:]:
            if isinstance(row, list) and len(row) > 2:
                original = row[2]
                if isinstance(original, str):
                    urls.append(original)
    return urls