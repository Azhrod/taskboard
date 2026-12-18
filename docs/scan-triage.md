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

## 2.3 — Security gate thresholds

The B105 finding has a low severity, so the Bandit CI gate configured with the -ll threshold would not have blocked the hardcoded token. Gitleaks is better suited to detecting hardcoded secrets because it specifically scans source files and Git history for potential credentials.