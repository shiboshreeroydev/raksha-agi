# Security Policy — Raksha-AGI
**Developed by Shiboshree Roy**

## Scope & intent
Raksha-AGI is a **defensive** cybersecurity model. It must not be used for
cyber attacks, malware development, unauthorized access, credential theft or
evasion. Training data, system prompt and the API guardrail refuse such
requests and redirect to defense/authorized lab work. Guardrails reduce risk
but are not absolute for any LLM — deploy behind authentication, with audit
logging and human review.

## Reporting a vulnerability
If you find a security issue in this package (API service, dataset, notebook)
or a reliable guardrail bypass, report it privately to the maintainer
(Shiboshree Roy / Qodora Software Solution Service Ltd.) with reproduction
steps. Please do not publish exploit details before a fix is available.
Target acknowledgement: 72 hours.

## Deployment security basics
- Set strong per-client `RAKSHA_API_KEYS`; never commit `.env`.
- Keep Ollama/vLLM backends on private networks; expose only the API via TLS.
- Review audit logs; prompts may contain sensitive code — treat logs as
  confidential and redact secrets before sharing (built-in redaction helps).
- Keep dependencies updated (`requirements.txt`) and rebuild images monthly.
