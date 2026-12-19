# Enterprise Deployment — Raksha-AGI v1.0
**Developed by Shiboshree Roy**

## Sizing
| Serving mode | Hardware | Notes |
|---|---|---|
| Ollama GGUF Q4_K_M (pilot / small team) | 8 GB RAM min, 16 GB recommended; CPU ok, any 6 GB+ GPU much faster | ~4.7 GB model file; single-user to light concurrency |
| Ollama on GPU server | 1x 12–16 GB GPU (e.g. T4/L4/RTX 4060 Ti 16G) | Comfortable multi-user internal use |
| vLLM (production, many users) | 1x 24 GB GPU (fp16 7B ~15 GB + KV cache) or AWQ/GPTQ quant on 16 GB | OpenAI-compatible API; set RAKSHA_BACKEND_TYPE=openai |
| API service (this repo) | 1 vCPU / 512 MB RAM | Stateless; scale horizontally behind a load balancer |

Context: Modelfile sets num_ctx 8192. Raise only with matching RAM/VRAM.

## Deployment pattern
```
Clients -> Reverse proxy (TLS, e.g. Nginx/Caddy/Traefik)
        -> raksha-api (FastAPI, this repo; API-key auth, rate limit, audit log)
        -> Ollama or vLLM (private network only, never public)
```
- Terminate TLS at the proxy; force HTTPS/HSTS. Keep the model backend on a
  private subnet — only the API service should reach it.
- `RAKSHA_API_KEYS`: one long random key per client/team (comma-separated).
  Rotate quarterly and on staff departure. Keys are compared in constant time
  and only a hash prefix is written to audit logs.
- Never set `RAKSHA_ALLOW_NO_AUTH=1` outside local development.

## Logging & audit
- Every request/refusal/backend error is audit-logged as JSON with secret
  redaction (API keys, bearer tokens, passwords, private keys are scrubbed).
- Set `RAKSHA_AUDIT_LOG=/var/log/raksha-agi/audit.jsonl` or ship stdout to your
  SIEM. Retain per your ISO 27001 / SOC 2 policy; restrict log access (prompts
  may contain sensitive code).
- Monitor: 401 rate (key guessing), guardrail refusal rate, 502 rate (backend
  health), p95 latency, GPU memory.

## Backups & recovery
- Back up: GGUF/adapter artifacts (with SHA256 from training_summary.json),
  `.env`/secret-manager entries, audit logs, and this repo version.
- The API is stateless — recovery is redeploy + point at the model backend.
- Test restore of the GGUF to a clean host quarterly.

## Scaling notes
- API tier: run N replicas; note the built-in rate limiter is per-instance —
  enforce global quotas at the reverse proxy/API gateway for strict limits.
- Model tier: Ollama serializes per model; for >~10 concurrent users move to
  vLLM (continuous batching) or multiple Ollama hosts behind the API.
- Cache: identical report prompts can be cached at the gateway if policy allows.

## Hardening checklist
- [ ] TLS everywhere, backend private, API keys per client, rotation scheduled
- [ ] Container runs non-root, read-only FS, cap_drop ALL (compose defaults)
- [ ] Rate limits + request size limits tuned; WAF rules on the proxy
- [ ] Audit logs shipped to SIEM with alerts (401 spikes, refusals, 502s)
- [ ] Dependency updates monthly; image rebuilt and scanned
- [ ] Human review workflow for model-generated security decisions
