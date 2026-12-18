# Scan triage

## 2.1 — Use of assert (B101)

Assertions are unsafe for security checks in application code because they can be disabled when Python runs in optimized mode, whereas they are normal in pytest tests because they are used to verify expected application behavior.

## 2.2 — Triage

| ID | Tool | Rule | Location | Severity / confidence | Decision | Reason | Fixed in |
|---|---|---|---|---|---|---|---|
| F1 | Bandit | B602 | app/routers/debug.py:15 | High / High | Fix | An attacker can inject shell commands through the host parameter, potentially exposing sensitive server files. Using a list of arguments without a shell would mitigate this risk, but TaskBoard does not need this endpoint. We eliminate the risk by removing it. | Pending |
| F2 | Bandit | B307 | app/routers/debug.py:22 | Medium / High | Fix | An attacker can provide a malicious Python expression to execute arbitrary code on the server. A calculator is not a TaskBoard feature, so we eliminate the risk by removing this endpoint. | Pending |
| F3 | Bandit | B324 | app/routers/debug.py:28 | High / High | False positive | MD5 is only used as a cache key and does not protect passwords, signatures or authentication. We explicitly declare its non-security purpose using usedforsecurity=False. | Pending |
| F4 | Bandit | B105 | app/routers/debug.py:9 | Low / Medium | Fix | The token should be stored in an environment variable, like TASKBOARD_API_KEY. However, a public endpoint should not expose admin token validation. We remove both the endpoint and the hardcoded token. | Pending |
| F5 | Bandit | B404 | app/routers/debug.py:3 | Low / High | Fix | Importing subprocess is not inherently dangerous. However, removing the vulnerable ping endpoint makes this import unnecessary. Removing it also resolves this finding. | Pending |
| F6 | pip-audit | PYSEC-2026-1471 to 1475 (CVE-2024-22195, CVE-2024-34064, CVE-2024-56201, CVE-2024-56326, CVE-2025-27516) | requirements.txt: jinja2==3.1.2 | Up to arbitrary code execution | Fix (remove) | jinja2 3.1.2 has 5 known vulnerabilities, fixed in 3.1.3 to 3.1.6. The package is not used anywhere in the code (no import in app/ or tests/): an unused dependency is pure risk, so we remove it instead of upgrading it. If the HTML export is built later, it will add the latest jinja2 version. | Step 3 commit |

## 2.3 — Security gate thresholds

The B105 finding has a low severity, so the Bandit CI gate configured with the -ll threshold would not have blocked the hardcoded token. Gitleaks is better suited to detecting hardcoded secrets because it specifically scans source files and Git history for potential credentials.

## 3.1 — One vulnerability in detail

**CVE-2025-27516 (GHSA-cpwx-vrp4-4pq7, fixed in jinja2 3.1.6).** Jinja's sandbox did not handle the `|attr` filter correctly, so an attacker who controls the content of a template can escape the sandbox and run arbitrary Python code on the server. TaskBoard would only be exposed if it rendered templates written by users (for example, letting users customise the planned HTML export). Today TaskBoard does not use jinja2 at all, so it is not exploitable, but an unused vulnerable package is still installed on every server and runner: we removed it.

No other package reported by pip-audit (FastAPI, Starlette, Pydantic, Uvicorn and their dependencies had no known vulnerability on the day of the scan).