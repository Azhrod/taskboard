# TaskBoard threat model

## 1. Data flow diagram

```mermaid
flowchart LR
  subgraph internet [Internet, untrusted]
    client[API client]
  end

  subgraph runtime [TaskBoard runtime]
    api([TaskBoard API])
    db[(Tasks DB)]
    logs[(Logs)]
  end

  subgraph delivery [Delivery chain]
    dev[Developer]
    repo[(GitHub repository)]
    secrets[(GitHub secrets)]
    runner([CI runner])
  end

  client -->|F1 HTTPS JSON requests| api
  api -->|F2 HTTPS JSON responses| client
  api -->|F3 read and write tasks| db
  api -->|F4 log lines| logs
  dev -->|F5 git push code over SSH| repo
  repo -->|F6 code and workflow| runner
  secrets -->|F7 secrets at run time| runner
  runner -->|F8 check status and test report| repo
  runner -->|F9 deployment| api
```

| Flow | From → To | What moves | Crosses a boundary? |
| --- | --- | --- | --- |
| F1 | API client → TaskBoard API | HTTP requests with task data (title, description, status) and IDs | Yes: Internet → runtime |
| F2 | TaskBoard API → API client | Task data and error messages | Yes: runtime → Internet |
| F3 | TaskBoard API → Tasks DB | Tasks created, read, updated and deleted (in memory today, a database later) | No |
| F4 | TaskBoard API → Logs | Log lines (requests, errors) | No |
| F5 | Developer → GitHub repository | Code, tests and workflow files, pushed over SSH and merged through pull requests | No |
| F6 | GitHub repository → CI runner | Code and `.github/workflows/ci.yml`, checked out on every push and pull request | No |
| F7 | GitHub secrets → CI runner | Secrets injected into jobs (none today, deployment credentials later) | No |
| F8 | CI runner → GitHub repository | Check results (pass/fail) and test report artifacts | No |
| F9 | CI runner → TaskBoard API | Deployment of a new version (planned for a later session) | Yes: delivery chain → runtime |

## 2. Threats

- **Likelihood (L):** 1 = rare situation or insider access,
  2 = requires some access or skill,
  3 = easily performed by anyone on the Internet.
- **Impact (I):** 1 = minor annoyance,
  2 = one user or degraded service,
  3 = all users' data, secrets or the whole service.
- **Risk:** L × I.
- **Response:** Mitigate, Eliminate, Transfer or Accept.

Risk scores take existing security controls into account.
Threats related to deployment credentials and deployment workflows
are anticipated risks associated with the planned architecture.

| ID | Element | STRIDE | Threat | L | I | Risk | Response |
|----|---------|--------|--------|---|---|------|----------|
| T1 | TaskBoard API (F1) | S | An unauthenticated client can access every task endpoint, compromising the confidentiality and integrity of task data. | 3 | 3 | 9 | Mitigate: API key authentication with fail-closed behavior (Step 4). See SR-1. |
| T2 | Tasks DB (F3) | T | An unauthorized client can modify or delete existing tasks through the API, causing data corruption or loss. | 3 | 3 | 9 | Mitigate: authentication and authorization checks. See SR-2. |
| T3 | F1 - Client to API | D | An attacker can overwhelm the API with excessive requests, making the service unavailable to legitimate users. | 3 | 3 | 9 | Mitigate: rate limiting. See SR-3. |
| T4 | TaskBoard API | D | An attacker can submit oversized task data if input limits are missing, exhausting server resources and degrading the service. | 3 | 2 | 6 | Mitigate: payload and field size limits. See SR-4. |
| T6 | GitHub secrets (F7) | I | A malicious workflow could expose future deployment credentials, compromising the deployment environment. | 2 | 3 | 6 | Mitigate: restrict secret access and use protected environments. |
| T7 | CI runner | E | A malicious CI job could abuse excessive repository permissions to perform unauthorized modifications. | 2 | 3 | 6 | Mitigate: existing least-privilege workflow permissions and disable unnecessary persisted credentials. Maintain and review these controls when updating workflows. See SR-5. |
| T8 | F5 - Developer to GitHub repository | T | An attacker controlling a developer's GitHub credentials could introduce unauthorized code into a working branch, compromising repository integrity. | 2 | 3 | 6 | Mitigate: existing branch protection and mandatory PR reviews; enforce MFA and SSH key protection. |
| T9 | F9 - CI runner to TaskBoard API | T | A compromised delivery chain could deploy an unauthorized application version, compromising the runtime environment. | 2 | 3 | 6 | Mitigate: protected deployments and approval gates. |
| T10 | Logs (F4) | R | A user could deny deleting a task if no audit record identifies the action, preventing accountability. | 3 | 2 | 6 | Mitigate: audit logging of security-sensitive operations and individual caller identification when supported. |
| T12 | F4 - API to Logs | I | A person with access to application logs could read credentials if sensitive request headers are recorded. | 2 | 3 | 6 | Mitigate: redact sensitive headers and restrict log access. |
| T15 | F6 - Repository to CI runner | T | A vulnerable or compromised third-party package listed in `requirements.txt` is installed by the CI runner and the server, letting an attacker run code (software supply chain). Found by pip-audit in session 4 (jinja2 3.1.2). | 2 | 3 | 6 | Mitigate: pip-audit gate in CI, Dependabot alerts and updates, remove unused dependencies; pin versions (planned). |
| T11 | F2 - API to Client | I | A client could obtain sensitive internal information if API error responses expose implementation details. | 2 | 2 | 4 | Mitigate: sanitized error responses. |
| T13 | F8 - CI runner to GitHub repository | T | A compromised CI job could produce misleading test reports, reducing confidence in the pipeline's security checks. | 2 | 2 | 4 | Mitigate: protect test and workflow definitions through mandatory reviews and require trusted CI status checks. |
| T5 | F6 - Repository to CI runner | T | A malicious contributor could introduce harmful workflow changes that go unnoticed during pull request review, compromising the integrity of the CI pipeline. | 1 | 3 | 3 | Mitigate: existing branch protection and mandatory PR reviews; require dedicated approval for workflow changes. |
| T14 | Tasks DB | D | An unexpected application restart could erase all tasks stored in memory, making previously created tasks unavailable. | 1 | 3 | 3 | Accept: temporary in-memory storage for the lab. |

## 3. Accepted risks

- **T14 - In-memory data loss (Risk: 3):** This risk is accepted
  for the current educational prototype because no critical
  production data is stored and persistent storage is not yet
  required. It will be reassessed when a persistent database
  is introduced or before production deployment.