from pydantic import BaseModel, Field


class Settings(BaseModel):
    REQUEST_TIMEOUT: int = Field(default=15, env="REQUEST_TIMEOUT")
    USER_AGENT: str = Field(default="ZeroTrace-OSINT/1.0", env="USER_AGENT")
    CRT_SH_URL: str = Field(
        default="https://crt.sh/?q=%.{domain}&output=json",
        env="CRT_SH_URL",
    )
    WAYBACK_CDX_URL: str = Field(
        default="https://web.archive.org/cdx/search/cdx?url=*.{domain}/*&output=json&filter=statuscode:200&collapse=urlkey&limit=500",
        env="WAYBACK_CDX_URL",
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()