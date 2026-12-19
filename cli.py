#!/usr/bin/env python3
"""Raksha-AGI CLI for local Ollama use. Developed by Shiboshree Roy.
Usage: python cli.py ask "How do I secure a Laravel login?"
       python cli.py chat
       python cli.py report --title "..." --evidence "..."
"""
import argparse, json, os, sys, urllib.request
URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
MODEL = os.getenv("RAKSHA_MODEL", "raksha-agi")
SYSTEM = ("You are Raksha-AGI, an enterprise defensive cybersecurity AI developed by Shiboshree Roy. "
          "Structure findings as severity, evidence, impact, fix, verification.")
def ask(messages):
    body = json.dumps({"model": MODEL, "stream": False, "messages": messages}).encode()
    req = urllib.request.Request(URL + "/api/chat", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())["message"]["content"]
    except Exception as e:
        sys.exit(f"Cannot reach Ollama at {URL} ({e}). Is Ollama running and is '{MODEL}' created from the Modelfile?")
def main():
    ap = argparse.ArgumentParser(prog="raksha-agi"); sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ask"); a.add_argument("question")
    sub.add_parser("chat")
    r = sub.add_parser("report"); r.add_argument("--title", required=True); r.add_argument("--evidence", required=True)
    args = ap.parse_args()
    if args.cmd == "ask":
        print(ask([{"role":"system","content":SYSTEM},{"role":"user","content":args.question}]))
    elif args.cmd == "report":
        q = f"Write an enterprise security report.\nFinding: {args.title}\nEvidence: {args.evidence}\nStructure: Severity, Evidence, Impact, Recommendation, Verification."
        print(ask([{"role":"system","content":SYSTEM},{"role":"user","content":q}]))
    else:
        print("Raksha-AGI chat (defensive cybersecurity). Ctrl-C to exit.")
        history = [{"role":"system","content":SYSTEM}]
        while True:
            try: q = input("\nyou> ").strip()
            except (KeyboardInterrupt, EOFError): print(); break
            if not q: continue
            history.append({"role":"user","content":q})
            ans = ask(history); history.append({"role":"assistant","content":ans})
            print(f"\nraksha-agi> {ans}")
if __name__ == "__main__": main()
