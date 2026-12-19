"""Backend clients: Ollama or OpenAI-compatible (vLLM etc.)."""
import httpx
from .config import Settings
class BackendError(Exception): pass
async def call_backend(settings: Settings, messages: list, temperature: float = 0.3) -> str:
    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout_s) as client:
            if settings.backend_type == "openai":
                headers = {"Content-Type": "application/json"}
                if settings.backend_api_key:
                    headers["Authorization"] = f"Bearer {settings.backend_api_key}"
                r = await client.post(f"{settings.backend_url}/v1/chat/completions", headers=headers,
                    json={"model": settings.backend_model, "messages": messages, "temperature": temperature})
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"]
            r = await client.post(f"{settings.backend_url}/api/chat",
                json={"model": settings.backend_model, "stream": False, "messages": messages,
                      "options": {"temperature": temperature}})
            r.raise_for_status()
            return r.json()["message"]["content"]
    except Exception as e:
        raise BackendError(f"model backend unavailable: {e}") from e
