from pydantic import BaseModel


class TriageRequest(BaseModel):
    domain: str
    findings: dict


class TriageResponse(BaseModel):
    report: str