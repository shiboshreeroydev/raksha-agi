# Raksha-AGI v1.0 — Enterprise Defensive Cybersecurity AI

**Developed by Shiboshree Roy**

Raksha-AGI is a real-world, enterprise defensive cybersecurity model package:
a QLoRA fine-tune of **Qwen/Qwen2.5-Coder-7B-Instruct** (Apache-2.0 — commercial
use permitted) on a purpose-built defensive security dataset, with an
enterprise API service for private deployment.

> **Status: trained to step 1400/1452, GGUF rescue in progress.** Kaggle
> training (2026-12-19, T4 x2) reached epoch 1.926/2 with train loss 0.0415
> and eval loss 0.0427 before the 12h session timeout; the checkpoint-1400
> LoRA adapter survived. Smoke tests (identity / defensive / refusal) all
> passed during the merge rescue; the first merge run then hit a disk-full
> error during GGUF conversion, and a disk-managed v2 notebook
> (`raksha-agi-merge-gguf.ipynb`, see `MERGE_RUN_GUIDE.md`) is being used to
> finish the GGUF export. No held-out benchmark scores are claimed until the
> GGUF exists and `eval/run_eval.py` has run against it.
>
> **Honest capability note:** a 7B open model trained on Kaggle cannot equal a
> frontier proprietary system (Claude-class) in general reasoning. Raksha-AGI is
> instead the strongest feasible *specialist*: structured defensive security
> work — severity, evidence, impact, fix, verification — that you fully own,
> can run privately, and can sell/support commercially under Apache-2.0.

## What it does
- Secure code review & fixes: Laravel/PHP, Python, JavaScript/TypeScript, SQL
- Auth/session, access control, XSS/CSRF/SQLi prevention (remediation level)
- API security, cloud/IAM, container/Kubernetes hardening
- SOC log analysis, detection engineering (Sigma/YARA concepts), incident response
- Phishing analysis, vulnerability management / CVE triage
- Compliance: ISO 27001, SOC 2, PCI DSS basics; threat modeling
- English + Bangla + Banglish explanations; structured enterprise reports
- Refuses cyberattack/malware/unauthorized-access requests, redirects to defense

## Architecture
```
data/generate_dataset.py  -> 12,628 SFT rows (deterministic, defensive-only)
raksha-agi-train.ipynb    -> Kaggle T4 x2 QLoRA -> merge -> GGUF Q4_K_M + summary
Modelfile                 -> ollama create raksha-agi
app/ (FastAPI)            -> /health, /v1/chat/completions, /v1/security-report
                             API-key auth, rate limit, audit log + redaction,
                             guardrail, Ollama or vLLM/OpenAI-compatible backend
eval/                     -> 200 held-out tasks + rubric eval runner (pending training)
```

## Quickstart A — train on Kaggle
Follow `KAGGLE_RUN_GUIDE.md` (Bangla + English). Short version: upload
`data/train.jsonl`, `data/val.jsonl`, `eval/eval_tasks.jsonl` as a Kaggle
dataset, import the notebook, GPU T4 x2 + Internet ON, attach dataset,
**Save & Run All**, download `raksha-agi-v1.0-q4_k_m.gguf`.

## Quickstart B — run locally with Ollama (after training)
```bash
# place raksha-agi-v1.0-q4_k_m.gguf beside Modelfile
ollama create raksha-agi -f Modelfile
ollama run raksha-agi
python cli.py ask "Our Laravel app passes request->all() into User::create(). Assess and fix."
```

## Quickstart C — enterprise API
```bash
cp .env.example .env   # set RAKSHA_API_KEYS to a long random key
docker compose up -d --build
curl http://localhost:8000/health
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer $RAKSHA_API_KEYS" -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"How do I secure a Laravel login?"}]}'
```
See `ENTERPRISE_DEPLOYMENT.md` for sizing, TLS/reverse proxy, logging, scaling.

## Verify the package (no GPU needed)
```bash
python data/validate_dataset.py        # schema/dedup/overlap/safety scan
python scripts/validate_notebook.py    # notebook JSON + compile every cell
pip install -r requirements-dev.txt && pytest tests/ -q
python eval/run_eval.py                # reports PENDING until a model is served
```

## Repository layout
| Path | Contents |
|---|---|
| `data/` | dataset generator, validator, train/val JSONL, stats |
| `eval/` | 200 held-out tasks, eval runner |
| `raksha-agi-train.ipynb` | Kaggle training notebook (self-contained) |
| `app/` | FastAPI enterprise service |
| `cli.py`, `Modelfile` | local Ollama CLI + model definition |
| `config/` | training config + Lite fallback config |
| `tests/` | pytest suite (dataset, API, guardrail, redaction, config) |
| `docs` | MODEL_CARD, DATASET_CARD, SECURITY, ENTERPRISE_DEPLOYMENT, KAGGLE_RUN_GUIDE |

## License
Base model Qwen/Qwen2.5-Coder-7B-Instruct: **Apache-2.0** (commercial use,
modification and redistribution permitted with attribution — keep LICENSE/NOTICE).
Note: the 3B Qwen2.5-Coder is Qwen Research License (non-commercial) and is
deliberately **not** used for this enterprise model.
