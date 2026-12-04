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

## 3. Accepted risks