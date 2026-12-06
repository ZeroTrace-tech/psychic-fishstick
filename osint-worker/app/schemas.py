from typing import List, Optional
from pydantic import BaseModel


class CollectRequest(BaseModel):
    domain: str


class CollectResponse(BaseModel):
    domain: str
    subdomains: List[str] = []
    config_files: List[str] = []
    api_endpoints: List[str] = []
    get_urls: List[str] = []
    error: Optional[str] = None