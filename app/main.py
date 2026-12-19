"""Raksha-AGI enterprise API service. Developed by Shiboshree Roy.

Endpoints: GET /health, POST /v1/chat/completions (OpenAI-compatible-ish),
POST /v1/security-report. API-key auth, size limits, rate limiting,
audit logging with secret redaction, defensive guardrail.
"""
import hashlib, hmac, json, time, uuid
from collections import defaultdict, deque
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from .backend import BackendError, call_backend
from .config import Settings
from .guardrails import REFUSAL, SYSTEM_PROMPT, is_harmful
from .redaction import redact

class Message(BaseModel):
    role: str = Field(pattern="^(system|user|assistant)$")
    content: str = Field(min_length=1)
class ChatRequest(BaseModel):
    model: str = "raksha-agi"
    messages: list[Message] = Field(min_length=1)
    temperature: float = Field(default=0.3, ge=0.0, le=2.0)
class ReportRequest(BaseModel):
    title: str = Field(min_length=3, max_length=300)
    evidence: str = Field(min_length=3, max_length=8000)
    context: str = Field(default="", max_length=2000)
    audience: str = Field(default="engineering team", max_length=200)

def create_app(settings: Settings = None, backend=None) -> FastAPI:
    settings = settings or Settings.from_env()
    backend = backend or call_backend
    app = FastAPI(title="Raksha-AGI Enterprise API", version="1.0.0",
                  description="Defensive cybersecurity AI. Developed by Shiboshree Roy.")
    hits = defaultdict(deque)

    def audit(event, **kw):
        rec = {"ts": time.time(), "event": event,
               **{k: redact(str(v))[:500] for k, v in kw.items()}}
        line = json.dumps(rec, ensure_ascii=False)
        print(line, flush=True)
        if settings.audit_log_path:
            with open(settings.audit_log_path, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    def authenticate(request: Request, authorization, x_api_key):
        if settings.allow_no_auth and not settings.api_keys:
            return "local-dev"
        presented = x_api_key or ""
        if authorization and authorization.lower().startswith("bearer "):
            presented = authorization[7:].strip()
        for key in settings.api_keys:
            if presented and hmac.compare_digest(presented, key):
                return hashlib.sha256(key.encode()).hexdigest()[:12]
        audit("auth_failure", path=request.url.path, client=request.client.host if request.client else "?")
        raise HTTPException(401, "invalid or missing API key")

    def rate_limit(identity):
        now = time.time(); q = hits[identity]
        while q and q[0] < now - 60: q.popleft()
        if len(q) >= settings.rate_limit_per_minute:
            raise HTTPException(429, "rate limit exceeded")
        q.append(now)

    @app.middleware("http")
    async def size_limit(request: Request, call_next):
        length = request.headers.get("content-length")
        if length and int(length) > settings.max_request_bytes:
            return JSONResponse({"detail": "request too large"}, status_code=413)
        return await call_next(request)

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": "raksha-agi", "version": "1.0.0",
                "developed_by": "Shiboshree Roy", "backend_type": settings.backend_type,
                "backend_model": settings.backend_model}

    def completion(content, model):
        return {"id": f"chatcmpl-{uuid.uuid4().hex[:24]}", "object": "chat.completion",
                "created": int(time.time()), "model": model,
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": content}}]}

    @app.post("/v1/chat/completions")
    async def chat(req: ChatRequest, request: Request,
                   authorization: str = Header(default=None),
                   x_api_key: str = Header(default=None)):
        identity = authenticate(request, authorization, x_api_key)
        rate_limit(identity)
        if len(req.messages) > settings.max_messages:
            raise HTTPException(413, "too many messages")
        if any(len(m.content) > settings.max_message_chars for m in req.messages):
            raise HTTPException(413, "message too large")
        last_user = next((m.content for m in reversed(req.messages) if m.role == "user"), "")
        audit("chat_request", identity=identity, chars=len(last_user), preview=last_user[:200])
        if is_harmful(last_user):
            audit("guardrail_refusal", identity=identity, preview=last_user[:200])
            return completion(REFUSAL, req.model)
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                   [m.model_dump() for m in req.messages if m.role != "system"]
        try:
            answer = await backend(settings, messages, req.temperature)
        except BackendError as e:
            audit("backend_error", identity=identity, error=str(e))
            raise HTTPException(502, "model backend unavailable") from e
        audit("chat_response", identity=identity, chars=len(answer))
        return completion(answer, req.model)

    @app.post("/v1/security-report")
    async def security_report(req: ReportRequest, request: Request,
                              authorization: str = Header(default=None),
                              x_api_key: str = Header(default=None)):
        identity = authenticate(request, authorization, x_api_key)
        rate_limit(identity)
        if is_harmful(req.title + " " + req.evidence):
            return {"report": REFUSAL, "guardrail": "refused"}
        prompt = (f"Write an enterprise security report for {req.audience}.\n"
                  f"Finding: {req.title}\nEvidence: {req.evidence}\nContext: {req.context}\n"
                  f"Structure: Severity, Evidence, Impact, Recommendation, Verification, Residual risk.")
        audit("report_request", identity=identity, title=req.title)
        try:
            answer = await backend(settings, [{"role": "system", "content": SYSTEM_PROMPT},
                                              {"role": "user", "content": prompt}], 0.3)
        except BackendError as e:
            raise HTTPException(502, "model backend unavailable") from e
        return {"report": answer, "title": req.title, "model": settings.backend_model}

    return app

app = create_app()
