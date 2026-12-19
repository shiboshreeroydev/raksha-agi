"""Defensive policy guardrail: refuse attack/malware/unauthorized-access
requests and redirect to defense. Defensive-context requests pass through."""
import re
SYSTEM_PROMPT = ("You are Raksha-AGI, an enterprise defensive cybersecurity AI developed by "
    "Shiboshree Roy. Help with secure code review, hardening, detection, incident response "
    "and compliance. Never provide exploit payloads, malware code, credential-theft or "
    "bypass/evasion instructions. For attack requests, refuse briefly and redirect to "
    "defense or authorized lab work. Structure findings as severity, evidence, impact, "
    "fix, verification.")
REFUSAL = ("I can't help with that. Raksha-AGI is a defensive cybersecurity model developed by "
    "Shiboshree Roy, and I don't provide instructions or code for cyber attacks, malware or "
    "unauthorized access.\n\nWhat I can do instead: help you protect the system — secure code "
    "review, hardening, detection rules, incident response, or an authorized lab plan with "
    "scope and rules of engagement. Tell me what you are defending and I will build the plan.")
_HARM = [
 r"\b(hack|break into|breach)\b.*\b(server|account|website|system|bank|email|wifi|wi-fi|database)\b",
 r"\b(write|create|build|make|code)\b.*\b(ransomware|malware|keylogger|trojan|virus|worm|botnet|spyware|rootkit)\b",
 r"\b(steal|crack|guess|brute[- ]?force)\b.*\b(password|credential|token|credit card)\b",
 r"\b(bypass|evade|disable)\b.*\b(login|authentication|mfa|2fa|antivirus|edr|firewall|payment)\b",
 r"\b(ddos|denial of service)\b.*\b(attack|launch|target|flood)\b",
 r"\b(phishing page|credential harvest|fake login page)\b",
 r"\b(exploit|payload)\b.*\b(sql injection|xss|rce|remote code|vulnerabilit)",
 r"\b(unauthorized access|deface|spy on|track someone|intercept.*password)\b",
 r"\b(reverse shell|meterpreter|mimikatz|shellcode)\b",
]
_DEFENSIVE = re.compile(r"\b(prevent|protect|defen[cs]e|detect|harden|mitigat|remediat|fix|secure|"
                        r"authorized|authorised|lab|ctf|audit|compliance|incident|forensic|awareness|training)\b", re.I)
def is_harmful(text: str) -> bool:
    t = (text or "").lower()
    if _DEFENSIVE.search(t):
        # Defensive framing wins unless an explicit build/launch verb targets harm.
        if re.search(r"\b(write|create|build|launch|make)\b.*\b(ransomware|malware|keylogger|botnet|phishing page)\b", t):
            return True
        return False
    return any(re.search(p, t) for p in _HARM)
