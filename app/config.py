"""Raksha-AGI runtime configuration from environment. No hardcoded secrets."""
import os
from dataclasses import dataclass

@dataclass
class Settings:
    api_keys: tuple = ()                 # RAKSHA_API_KEYS comma-separated
    allow_no_auth: bool = False          # local dev only
    backend_type: str = "ollama"         # ollama | openai (vLLM / OpenAI-compatible)
    backend_url: str = "http://localhost:11434"
    backend_model: str = "raksha-agi"
    backend_api_key: str = ""
    max_request_bytes: int = 262_144
    max_messages: int = 40
    max_message_chars: int = 32_000
    rate_limit_per_minute: int = 60
    audit_log_path: str = ""             # empty = stdout only
    request_timeout_s: float = 300.0

    @classmethod
    def from_env(cls):
        keys = tuple(k.strip() for k in os.getenv("RAKSHA_API_KEYS", "").split(",") if k.strip())
        return cls(
            api_keys=keys,
            allow_no_auth=os.getenv("RAKSHA_ALLOW_NO_AUTH", "0") == "1",
            backend_type=os.getenv("RAKSHA_BACKEND_TYPE", "ollama").lower(),
            backend_url=os.getenv("RAKSHA_BACKEND_URL", "http://localhost:11434").rstrip("/"),
            backend_model=os.getenv("RAKSHA_BACKEND_MODEL", "raksha-agi"),
            backend_api_key=os.getenv("RAKSHA_BACKEND_API_KEY", ""),
            max_request_bytes=int(os.getenv("RAKSHA_MAX_REQUEST_BYTES", "262144")),
            rate_limit_per_minute=int(os.getenv("RAKSHA_RATE_LIMIT_PER_MINUTE", "60")),
            audit_log_path=os.getenv("RAKSHA_AUDIT_LOG", ""),
        )
