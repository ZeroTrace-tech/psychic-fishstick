import re
from typing import List


_SUBDOMAIN_CLEAN = re.compile(r"^\*\.?")
_CONFIG_FILE_RE = re.compile(
    r"\.(env|git|config|yml|yaml|json|ini|cfg|bak|old|backup|orig|save|swp|tmp|log|sql|db|sqlite|pem|key|crt|pfx|p12|secret|credentials|passwd|shadow|htaccess|htpasswd|dockerignore|gitignore)\b",
    re.IGNORECASE,
)
_API_RE = re.compile(
    r"(?:/api(?:/|$)|/graphql|/rest(?:/|$)|/v\d+(?:/|$)|/webhook|/rpc|/service|/auth(?:/|$))",
    re.IGNORECASE,
)
_GET_PARAM_RE = re.compile(r"\?[^#\s]*=[^#\s]*")


def clean_subdomain(raw: str, domain: str) -> str:
    name = _SUBDOMAIN_CLEAN.sub("", raw.strip().lower())
    return name if name.endswith(domain) and name != domain else ""


def is_config_file(url: str) -> bool:
    return bool(_CONFIG_FILE_RE.search(url))


def is_api_endpoint(url: str) -> bool:
    return bool(_API_RE.search(url))


def has_get_params(url: str) -> bool:
    return bool(_GET_PARAM_RE.search(url))


def classify_findings(subdomains: List[str], wayback_urls: List[str], domain: str) -> dict:
    config_files: List[str] = []
    api_endpoints: List[str] = []
    get_urls: List[str] = []

    for url in wayback_urls:
        if is_config_file(url):
            config_files.append(url)
        elif is_api_endpoint(url):
            api_endpoints.append(url)
        elif has_get_params(url):
            get_urls.append(url)

    return {
        "subdomains": sorted(set(s for s in subdomains if s)),
        "config_files": config_files[:200],
        "api_endpoints": api_endpoints[:200],
        "get_urls": get_urls[:200],
    }