from typing import List, Optional
from pydantic import BaseModel


class ScanRequest(BaseModel):
    domain: str


class FindingOut(BaseModel):
    domain: str
    subdomains: List[str] = []
    config_files: List[str] = []
    api_endpoints: List[str] = []
    get_urls: List[str] = []
    error: Optional[str] = None


class TriageRequest(BaseModel):
    domain: str
    findings: dict


class TriageResponse(BaseModel):
    report: str