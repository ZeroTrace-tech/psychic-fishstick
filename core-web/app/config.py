from pydantic import BaseModel, Field


class Settings(BaseModel):
    OSINT_WORKER_URL: str = Field(default="http://osint-worker:8001", env="OSINT_WORKER_URL")
    AI_ENGINE_URL: str = Field(default="http://ai-engine:8002", env="AI_ENGINE_URL")
    CORE_PORT: int = Field(default=8000, env="CORE_PORT")
    FORCE_HTTPS: bool = Field(default=False, env="FORCE_HTTPS")
    REQUEST_TIMEOUT: int = Field(default=15, env="REQUEST_TIMEOUT")
    AI_TIMEOUT: int = Field(default=60, env="AI_TIMEOUT")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()