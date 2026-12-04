# TaskBoard security requirements

Top 5 risks from `docs/threat-model.md`, turned into testable requirements.
References: OWASP ASVS 5.0.

## SR-1 · Every /tasks request is authenticated

- Threat: T1 (spoofing, risk 9)
- Requirement: The API rejects every request to `/tasks` that does not carry a valid API key in the `X-API-Key` header, with status 401. If no key is configured on the server, the API rejects every request to `/tasks` with status 503. `GET /health` stays public.
- ASVS 5.0: V6 Authentication
- Verified by: `tests/test_auth.py` (Step 4)
- Abuse story: As an anonymous attacker, I send `GET /tasks` without any key so that I can read every task. Expected result: 401, no data.

## SR-2 · A caller can only modify or delete their own tasks

- Threat: T2 (tampering, risk 9)
- Requirement: Every task has an owner. `PATCH /tasks/{id}` and `DELETE /tasks/{id}` on a task owned by another caller return 404 and leave the task unchanged. A caller cannot set or change the owner field.
- ASVS 5.0: V8 Authorization
- Verified by: not yet (planned when user accounts are added; today a single shared API key cannot tell callers apart)
- Abuse story: As an authenticated user, I send `DELETE /tasks/1` on a task created by someone else so that I destroy their data. Expected result: 404, the task still exists.

## SR-3 · Requests are rate limited per client

- Threat: T3 (denial of service, risk 9)
- Requirement: The API accepts at most 60 requests per minute per API key on `/tasks`. Beyond that limit, it returns 429 with a `Retry-After` header. Other clients keep normal service.
- ASVS 5.0: V2 Validation and Business Logic (anti-automation)
- Verified by: not yet (planned with the deployment, at the reverse proxy or in the API)
- Abuse story: As a bot, I send 1,000 `POST /tasks` requests in one minute so that the service becomes unavailable for everyone. Expected result: 429 after the 60th request, other clients still get 200.

## SR-4 · Request payloads have a maximum size

- Threat: T4 (denial of service, risk 6)
- Requirement: The API rejects a task whose title is longer than 200 characters or whose description is longer than 2,000 characters, with status 422. It also rejects any request body larger than 16 KB.
- ASVS 5.0: V2 Validation and Business Logic
- Verified by: field limits by `tests/test_tasks.py` (`test_title_longer_than_200_chars_is_rejected`, `test_description_longer_than_2000_chars_is_rejected`); body size limit not yet (planned)
- Abuse story: As an attacker, I send `POST /tasks` with a 100,000-character title so that I fill the server's memory. Expected result: 422, nothing is stored.

## SR-5 · The CI pipeline runs with least privilege

- Threat: T7 (elevation of privilege, risk 6)
- Requirement: `.github/workflows/ci.yml` grants `permissions: contents: read` at the top level and no job asks for write access. Every checkout uses `persist-credentials: false`, every job has a `timeout-minutes`, and every action is pinned to a full commit SHA.
- ASVS 5.0: V13 Configuration
- Verified by: manual review of every pull request that changes `.github/workflows/` (the workflow file is reviewed like code)
- Abuse story: As an attacker who gets malicious code into a CI job, I use the job's `GITHUB_TOKEN` to push to the repository so that I plant a backdoor. Expected result: the push is refused, because the token is read-only.