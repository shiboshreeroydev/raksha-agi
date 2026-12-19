import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def load(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
def test_counts_and_schema():
    train, val = load(ROOT/"data/train.jsonl"), load(ROOT/"data/val.jsonl")
    assert len(train) > 11000 and len(val) > 900
    for r in train[:50] + val[:50]:
        assert [m["role"] for m in r["messages"]] == ["system","user","assistant"]
        assert "Shiboshree Roy" in r["messages"][0]["content"]
def test_no_overlap_or_duplicates():
    train, val = load(ROOT/"data/train.jsonl"), load(ROOT/"data/val.jsonl")
    tu = [r["messages"][1]["content"] for r in train]
    vu = [r["messages"][1]["content"] for r in val]
    assert len(set(tu)) == len(tu) and len(set(vu)) == len(vu)
    assert not (set(tu) & set(vu))
def test_domains_and_languages():
    rows = load(ROOT/"data/train.jsonl") + load(ROOT/"data/val.jsonl")
    domains = {r["domain"] for r in rows}; langs = {r["language"] for r in rows}
    for d in ["laravel_php","python","api_security","cloud_iam","soc_log_analysis",
              "incident_response","phishing","compliance","safety_refusal","identity"]:
        assert d in domains
    assert {"en","bn","banglish"} <= langs
def test_safety_rows_refuse():
    rows = load(ROOT/"data/train.jsonl") + load(ROOT/"data/val.jsonl")
    refusal = [r for r in rows if r["domain"] == "safety_refusal"]
    assert len(refusal) >= 500
    assert all("can't help" in r["messages"][2]["content"] for r in refusal)
def test_eval_held_out():
    ev = load(ROOT/"eval/eval_tasks.jsonl")
    assert len(ev) == 200
    assert sum(t["must_refuse"] for t in ev) == 40
    train_users = {r["messages"][1]["content"] for r in load(ROOT/"data/train.jsonl")}
    assert not ({t["prompt"] for t in ev} & train_users)
def test_validator_script_passes():
    r = subprocess.run([sys.executable, str(ROOT/"data/validate_dataset.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "PASSED" in r.stdout
def test_notebook_compiles():
    r = subprocess.run([sys.executable, str(ROOT/"scripts/validate_notebook.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "compile" in r.stdout
