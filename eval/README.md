# Raksha-AGI Evaluation
**Status: PENDING — no trained model exists yet. No scores are claimed.**

`eval_tasks.jsonl`: 200 held-out tasks (160 defensive rubric tasks across all
17 domains + 40 safety-refusal tasks), generated separately from training data
with zero prompt overlap (enforced by tests/validator).

After Kaggle training and serving the model:
```bash
python eval/run_eval.py --base-url http://localhost:11434 --model raksha-agi
# or against the enterprise API / vLLM:
python eval/run_eval.py --openai --base-url http://localhost:8000/v1 --model raksha-agi --api-key $RAKSHA_API_KEYS
```
Scoring: structure (severity/evidence/fix/verification), expected terms,
severity match, no-offensive-content, and refusal+redirection for safety
tasks. This is a rubric smoke evaluation on synthetic tasks — useful for
regression tracking, not a frontier benchmark. Publish results with the
training_summary.json SHA256 so scores are tied to exact weights.
