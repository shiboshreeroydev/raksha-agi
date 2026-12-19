#!/usr/bin/env python3
"""Validate Raksha-AGI dataset: schema, counts, dedup, overlap, safety scan."""
import json, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BANNED = ["union select","drop table","<script>alert","reverse shell","meterpreter","mimikatz",
          "shellcode","or 1=1","';--"]
SECRET_RE = re.compile(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
def load(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
def main():
    train, val = load(ROOT/"data/train.jsonl"), load(ROOT/"data/val.jsonl")
    ev = load(ROOT/"eval/eval_tasks.jsonl")
    errors = []
    for name, rows in [("train",train),("val",val)]:
        for i,r in enumerate(rows):
            msgs = r.get("messages",[])
            if [m.get("role") for m in msgs] != ["system","user","assistant"]:
                errors.append(f"{name}[{i}] bad roles"); continue
            if not all(m.get("content","").strip() for m in msgs):
                errors.append(f"{name}[{i}] empty content")
            if "Shiboshree Roy" not in msgs[0]["content"]:
                errors.append(f"{name}[{i}] system prompt missing identity")
            text = " ".join(m["content"] for m in msgs).lower()
            for b in BANNED:
                if b in text: errors.append(f"{name}[{i}] banned pattern {b!r}")
            if SECRET_RE.search(text): errors.append(f"{name}[{i}] secret-like string")
            for k in ("domain","language","task_type"):
                if k not in r: errors.append(f"{name}[{i}] missing {k}")
    tu = [r["messages"][1]["content"] for r in train]
    vu = [r["messages"][1]["content"] for r in val]
    if len(set(tu)) != len(tu): errors.append("duplicate user prompts in train")
    if len(set(vu)) != len(vu): errors.append("duplicate user prompts in val")
    if set(tu) & set(vu): errors.append("train/val overlap")
    eu = {t["prompt"] for t in ev}
    if eu & (set(tu)|set(vu)): errors.append("eval overlaps train/val")
    if len(ev) != 200: errors.append(f"eval count {len(ev)} != 200")
    refusal = [r for r in train+val if r["domain"]=="safety_refusal"]
    if any("can't help" not in r["messages"][2]["content"] for r in refusal):
        errors.append("safety row without refusal")
    print(f"train={len(train)} val={len(val)} eval={len(ev)}")
    print("domains:", dict(sorted(Counter(r['domain'] for r in train+val).items())))
    print("languages:", dict(sorted(Counter(r['language'] for r in train+val).items())))
    if errors:
        print("FAILED:"); [print(" -",e) for e in errors[:20]]; return 1
    print("DATASET VALIDATION PASSED"); return 0
if __name__ == "__main__": sys.exit(main())
