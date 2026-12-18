# Scan triage

## 2.1 - Use of assert (B101)

Assertions are unsafe for security checks in application code because they can be disabled when Python runs in optimized mode, whereas they are normal in pytest tests because they are used to verify expected application behavior.

## 2.2 - Triage

| ID | Tool | Rule | Location | Severity / confidence | Decision | Reason | Fixed in |
|---|---|---|---|---|---|---|---|
| F1 | Bandit | B602 | app/routers/debug.py:15 | High / High | Fix | An attacker can inject shell commands through the host parameter, potentially exposing sensitive server files. Using a list of arguments without a shell would mitigate this risk, but TaskBoard does not need this endpoint. We eliminate the risk by removing it. | 98f6755 |
| F2 | Bandit | B307 | app/routers/debug.py:22 | Medium / High | Fix | An attacker can provide a malicious Python expression to execute arbitrary code on the server. A calculator is not a TaskBoard feature, so we eliminate the risk by removing this endpoint. | 98f6755 |
| F3 | Bandit | B324 | app/routers/debug.py:28 | High / High | False positive | MD5 is only used as a cache key and does not protect passwords, signatures or authentication. We explicitly declare its non-security purpose using usedforsecurity=False. | 98f6755 |
| F4 | Bandit | B105 | app/routers/debug.py:9 | Low / Medium | Fix | The token should be stored in an environment variable, like TASKBOARD_API_KEY. However, a public endpoint should not expose admin token validation. We remove both the endpoint and the hardcoded token. | 98f6755 |
| F5 | Bandit | B404 | app/routers/debug.py:3 | Low / High | Fix | Importing subprocess is not inherently dangerous. However, removing the vulnerable ping endpoint makes this import unnecessary. Removing it also resolves this finding. | 98f6755 |
| F6 | pip-audit | PYSEC-2026-1471 to 1475 (CVE-2024-22195, CVE-2024-34064, CVE-2024-56201, CVE-2024-56326, CVE-2025-27516) | requirements.txt: jinja2==3.1.2 | Up to arbitrary code execution | Fix (remove) | jinja2 3.1.2 has 5 known vulnerabilities, fixed in 3.1.3 to 3.1.6. The package is not used anywhere in the code (no import in app/ or tests/): an unused dependency is pure risk, so we remove it instead of upgrading it. If the HTML export is built later, it will add the latest jinja2 version. | cc78e07 |
| F7 | Gitleaks | taskboard-admin-token | app/routers/debug.py:9 (commit 23bc158) | N/A | Accept | Fake token intentionally introduced for the lab, never valid; a real token would have been revoked and replaced. The specific finding is ignored using its fingerprint in .gitleaksignore. | PR #10 |

## 2.3 - Security gate thresholds

The B105 finding has a low severity, so the Bandit CI gate configured with the -ll threshold would not have blocked the hardcoded token. Gitleaks is better suited to detecting hardcoded secrets because it specifically scans source files and Git history for potential credentials.

## 3.1 - One vulnerability in detail

**CVE-2025-27516 (GHSA-cpwx-vrp4-4pq7, fixed in jinja2 3.1.6).** Jinja's sandbox did not handle the `|attr` filter correctly, so an attacker who controls the content of a template can escape the sandbox and run arbitrary Python code on the server. TaskBoard would only be exposed if it rendered templates written by users (for example, letting users customise the planned HTML export). Today TaskBoard does not use jinja2 at all, so it is not exploitable, but an unused vulnerable package is still installed on every server and runner: we removed it.

No other package reported by pip-audit (FastAPI, Starlette, Pydantic, Uvicorn and their dependencies had no known vulnerability on the day of the scan).

## 4.1 - File and history scans

The initial directory scan reported 201 false positives originating from the local Python virtual environment (.venv), while the default Git history scan failed to detect the fake admin token.

To address these limitations, we customized .gitleaks.toml by adding a path-based allowlist to exclude .venv and a custom detection rule to recognize TaskBoard's token format, while preserving all default detection rules.

1. Why does the history scan find the token while the files scan does not?

The token was removed from the current source code but remains in previous Git commits. The directory scan only analyzes the current files, whereas the history scan analyzes past changes, allowing it to detect previously committed secrets.

2. Your branch is pushed. Who can read that commit today?

Since our GitHub repository is public, anyone can access the commit containing the token, even without being a collaborator. The token also remains accessible in clones and forks that contain this commit.

3. If this token were real, why would deleting the line, or even rewriting the Git history, not be enough? What must happen to the token itself?

Deleting the token or rewriting Git history does not guarantee that nobody has already copied it. A leaked token must be considered compromised. It must first be revoked and replaced with a new token stored securely outside the source code.

## 4.3 - Github secret scanning

GitHub secret scanning would not necessarily recognize our custom TaskBoard token because it does not match a known provider's token format. Similarly, Gitleaks initially failed to detect it until we added a custom detection rule. This demonstrates that relying on a single security tool is insufficient. Combining complementary scanners with application-specific detection rules improves detection coverage and reduces the risk of false negatives.

## Limits

- **Which threats from session 3 did the scanners find, and which could they never find?** None of the 14 threats of `docs/threat-model.md` was reported directly. Bandit found dangerous code patterns in new code (command injection, `eval`), which is how T5 and T8 would show up in practice, and gitleaks found a hardcoded secret in the history. They could never find T1 (missing authentication), T2 (a caller modifying another caller's task), T3 (no rate limiting), T10 (no audit log) or T14 (in-memory storage): these are missing controls or business-logic flaws, not patterns in the code. A scanner can flag a dangerous call, not the absence of an authorization check.
- **Did a scanner find something the threat model had missed?** Yes: pip-audit found 5 known vulnerabilities in a dependency (jinja2 3.1.2). Our threat model had no threat on third-party packages, so we added T15 (software supply chain) to `docs/threat-model.md`.
- **How many findings were false positives? What would happen with gates full of false positives?** One Bandit finding was a false positive (B324: MD5 used only as a cache key, made explicit with `usedforsecurity=False`). The many B101 findings in `tests/` were not relevant because `assert` is how pytest works, and the first gitleaks directory scan reported about 200 false positives in `.venv/`, excluded in `.gitleaks.toml`. If the gates were full of false positives, the team would stop reading the results, add `# nosec` everywhere or ask to bypass the gate, and the next real finding would be merged unnoticed.
- **One thing that would make us change the SAST thresholds (`-ll -ii`).** B105 (hardcoded password) is low severity, so `-ll` lets it through: today gitleaks covers that risk. If we removed the secrets gate, or started handling real credentials in the code, we would lower the threshold to `-l` to catch low-severity findings such as B105.