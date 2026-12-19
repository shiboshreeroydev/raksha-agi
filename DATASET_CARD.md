# Dataset Card — Raksha-AGI Defensive SFT Dataset v1.0
**Developed by Shiboshree Roy**

## Composition (exact, from data/dataset_stats.json)
- **Total:** 12,628 rows — **train 11,623 / validation 1,005** (stratified 92/8 by domain)
- **Held-out eval:** 200 tasks (separate file, zero overlap with train/val)
- **Domains:** 17 security domains x 704 rows = 11,968, plus safety_refusal 600, identity 60
  - laravel_php, python, javascript_typescript, sql_database, auth_session,
    access_control, web_vuln_prevention, api_security, cloud_iam,
    container_kubernetes, soc_log_analysis, detection_engineering,
    incident_response, phishing, vuln_management, compliance,
    architecture_threat_modeling
- **Languages:** English 8,964 / Bangla 2,270 / Banglish 1,394
- **Task types:** review, report, remediation, explain, checklist, ticket,
  detection, verification, executive summary, code fix, refusal, identity

## Generation method (honest label)
**Synthetic, template+scenario generated** by `data/generate_dataset.py`
(deterministic, seed 20261219, fully reproducible). A hand-authored library of
136 real defensive findings (title, severity, CWE/OWASP/ISO references,
evidence, risk, fixes, verification, secure code patterns where relevant) is
combined with 10 task framings, 16 enterprise contexts, audiences and
3 languages. This is not scraped or human-written chat data, and it is not
presented as such. Quality control: schema validation, exact-duplicate
removal, train/val/eval overlap checks, banned-pattern scan and secret scan —
all enforced by `data/validate_dataset.py` and the pytest suite.

## Safety properties
Defensive-only by construction: remediation, hardening, detection, response
and compliance content. No exploit payloads, malware code, credential-theft
or bypass/evasion instructions. 600 rows teach refusal + redirection for
attack requests; 60 rows teach identity ("Raksha-AGI, developed by
Shiboshree Roy").

## Known limitations
Template generation means phrasing diversity is bounded; Bangla answers keep
technical fix steps largely in English (common in BD engineering practice).
Future versions should add human-reviewed real tickets/reports (sanitized)
and broaden scenario depth per finding.
