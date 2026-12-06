from pydantic import BaseModel, Field


class Settings(BaseModel):
    MODEL_PATH: str = Field(
        default="/app/models/qwen2.5-0.5b-instruct-q2_k.gguf",
        env="MODEL_PATH",
    )
    MODEL_URL: str = Field(
        default="https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q2_k.gguf",
        env="MODEL_URL",
    )
    N_CTX: int = Field(default=2048, env="N_CTX")
    N_THREADS: int = Field(default=2, env="N_THREADS")
    N_GPU_LAYERS: int = Field(default=0, env="N_GPU_LAYERS")
    MAX_TOKENS: int = Field(default=512, env="MAX_TOKENS")
    TEMPERATURE: float = Field(default=0.3, env="TEMPERATURE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()