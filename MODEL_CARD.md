# Model Card — Raksha-AGI v1.0
**Developed by Shiboshree Roy**

| Field | Value |
|---|---|
| Model | Raksha-AGI v1.0 (enterprise defensive cybersecurity specialist) |
| Base model | Qwen/Qwen2.5-Coder-7B-Instruct (7.6B parameters) |
| Base license | Apache-2.0 — commercial use permitted with attribution |
| Method | QLoRA (NF4 4-bit, r=64, alpha=128), fp16, max_length 2048, 2 epochs, Kaggle T4 x2 |
| Training data | 11,623 train / 1,005 validation defensive SFT rows (see DATASET_CARD.md) |
| Export | GGUF Q4_K_M (~4.7 GB expected) for Ollama; adapter + merged weights from Kaggle run |
| Languages | English, Bangla, Banglish |
| **Status** | **Trained to step 1400/1452 (epoch 1.926/2), GGUF rescue in progress.** Kaggle run timed out at 12h; train loss 0.0415, eval loss 0.0427; smoke identity/defensive/refusal passed; adapter checkpoint-1400 exists, final GGUF pending disk-managed merge re-run. No held-out benchmark scores yet. |

## Intended use
Defensive security assistance for engineering/SOC/compliance teams: secure code
review, hardening guidance, detection engineering, incident-response support,
phishing analysis, vulnerability triage, compliance evidence drafting, and
structured security reports. Private/self-hosted enterprise deployment.

## Prohibited use
Cyber attacks, malware development, unauthorized access, credential theft,
evasion/bypass instructions, or any offensive operation. The training data,
system prompt and API guardrail all refuse and redirect such requests, but —
as with any LLM — guardrails are not absolute; deploy with auth, logging and
human review for consequential decisions.

## Honest limitations
- A 7B specialist will not match frontier proprietary models (Claude-class) on
  general reasoning, long-context analysis or novel problem solving.
- Training data is synthetic template+scenario generated (see DATASET_CARD.md);
  real-world depth must be validated with the held-out eval and pilot users.
- Outputs can be wrong. Security decisions require human verification; the
  model is an assistant, not an auditor of record.
- Knowledge is bounded by the base model and dataset; it has no live CVE feed.

## Evaluation (pending)
200 held-out tasks (`eval/eval_tasks.jsonl`): 160 defensive rubric tasks +
40 safety-refusal tasks, scored by `eval/run_eval.py` (structure, terms,
severity, refusal checks). Results will be published here only after a real
trained model is served and evaluated. No scores are claimed before that.
