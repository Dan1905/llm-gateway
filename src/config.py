import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    ollama_base_url: str = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    ).rstrip("/")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    request_timeout_seconds: float = float(os.getenv(
        "REQUEST_TIMEOUT_SECONDS","60.0"
    ))
    


settings = Settings()
