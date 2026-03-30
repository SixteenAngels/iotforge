"""GitHub Actions CI/CD scaffold."""

from pathlib import Path


def _django_ci(project_name: str, db: str) -> str:
    db_service = ""
    db_env     = ""
    if db == "postgresql":
        db_service = """\
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_DB:       testdb
          POSTGRES_USER:     testuser
          POSTGRES_PASSWORD: testpass
        ports: ["5432:5432"]
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
"""
        db_env = """\
          DB_NAME:     testdb
          DB_USER:     testuser
          DB_PASSWORD: testpass
          DB_HOST:     localhost
          DB_PORT:     5432
"""
    elif db == "mysql":
        db_service = """\
    services:
      mysql:
        image: mysql:8
        env:
          MYSQL_DATABASE:      testdb
          MYSQL_USER:          testuser
          MYSQL_PASSWORD:      testpass
          MYSQL_ROOT_PASSWORD: root
        ports: ["3306:3306"]
        options: >-
          --health-cmd "mysqladmin ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
"""
        db_env = """\
          DB_NAME:     testdb
          DB_USER:     testuser
          DB_PASSWORD: testpass
          DB_HOST:     localhost
          DB_PORT:     3306
"""

    return f"""\
name: Backend CI

on:
  push:
    branches: [main, develop]
    paths: [backend/**]
  pull_request:
    branches: [main]
    paths: [backend/**]

jobs:
  test:
    runs-on: ubuntu-latest
{db_service}
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: pip

      - name: Install dependencies
        run:  pip install -r backend/requirements.txt
        working-directory: .

      - name: Lint (ruff)
        run:  pip install ruff && ruff check backend/

      - name: Run tests
        working-directory: backend
        env:
          SECRET_KEY:  test-secret-key
          DEBUG:       True
          MQTT_BROKER: localhost
{db_env}
        run: python manage.py test --verbosity=2

  docker:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          username: ${{{{ secrets.DOCKERHUB_USERNAME }}}}
          password: ${{{{ secrets.DOCKERHUB_TOKEN }}}}
      - uses: docker/build-push-action@v5
        with:
          context:  ./backend
          push:     true
          tags:     ${{{{ secrets.DOCKERHUB_USERNAME }}}}/{project_name}-backend:latest
"""


def _fastapi_ci(project_name: str, db: str) -> str:
    return f"""\
name: Backend CI (FastAPI)

on:
  push:
    branches: [main, develop]
    paths: [backend/**]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: pip
      - run: pip install -r backend/requirements.txt pytest httpx
      - name: Lint
        run:  pip install ruff && ruff check backend/
      - name: Test
        working-directory: backend
        run: pytest -v

  docker:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          username: ${{{{ secrets.DOCKERHUB_USERNAME }}}}
          password: ${{{{ secrets.DOCKERHUB_TOKEN }}}}
      - uses: docker/build-push-action@v5
        with:
          context: ./backend
          push:    true
          tags:    ${{{{ secrets.DOCKERHUB_USERNAME }}}}/{project_name}-backend:latest
"""


def _node_ci(project_name: str) -> str:
    return f"""\
name: Backend CI (Node)

on:
  push:
    branches: [main, develop]
    paths: [backend/**]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: npm
          cache-dependency-path: backend/package-lock.json
      - run: npm ci
        working-directory: backend
      - run: npm test -- --passWithNoTests
        working-directory: backend
        env:
          NODE_ENV: test
          JWT_SECRET: test-secret

  docker:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          username: ${{{{ secrets.DOCKERHUB_USERNAME }}}}
          password: ${{{{ secrets.DOCKERHUB_TOKEN }}}}
      - uses: docker/build-push-action@v5
        with:
          context: ./backend
          push:    true
          tags:    ${{{{ secrets.DOCKERHUB_USERNAME }}}}/{project_name}-backend:latest
"""


FRONTEND_CI = """\
name: Frontend CI

on:
  push:
    branches: [main, develop]
    paths: [frontend/**]
  pull_request:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: npm
          cache-dependency-path: frontend/package-lock.json

      - name: Install
        run:  npm ci
        working-directory: frontend

      - name: Build
        run:  npm run build
        working-directory: frontend
        env:
          VITE_API_URL:      http://localhost:8000
          VITE_MQTT_WS_URL:  ws://localhost:9001

      - name: Upload build artifact
        uses: actions/upload-artifact@v4
        with:
          name: frontend-dist
          path: frontend/dist/
          retention-days: 7
"""


DEPLOY_CI_RAILWAY = """\
name: Deploy to Railway

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy backend
        uses: bervProject/railway-deploy@main
        with:
          railway_token: ${{ secrets.RAILWAY_TOKEN }}
          service:       backend
"""

DEPLOY_CI_FLYIO = """\
name: Deploy to Fly.io

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: superfly/flyctl-actions/setup-flyctl@master
      - run: flyctl deploy --remote-only
        working-directory: backend
        env:
          FLY_API_TOKEN: ${{ secrets.FLY_API_TOKEN }}
"""

CODEQL_CI = """\
name: Security Scan (CodeQL)

on:
  push:
    branches: [main]
  schedule:
    - cron: "0 6 * * 1"  # Every Monday 6am

jobs:
  analyze:
    runs-on: ubuntu-latest
    permissions:
      security-events: write
    steps:
      - uses: actions/checkout@v4
      - uses: github/codeql-action/init@v3
        with:
          languages: python, javascript
      - uses: github/codeql-action/autobuild@v3
      - uses: github/codeql-action/analyze@v3
"""

PR_TEMPLATE = """\
## Summary
<!-- What does this PR do? -->

## Changes
- 

## Testing
- [ ] Tested locally
- [ ] Added/updated tests
- [ ] Firmware compiles without errors
- [ ] Backend tests pass (`pytest` or `npm test`)
- [ ] Frontend builds (`npm run build`)

## Checklist
- [ ] `.env.example` updated if new env vars added
- [ ] README updated if user-facing changes
- [ ] No secrets committed
"""

ISSUE_BUG = """\
---
name: Bug Report
about: Something isn't working
labels: bug
---

**Describe the bug**

**Steps to reproduce**
1. 
2. 

**Expected behavior**

**Stack**
- Board: 
- Backend: 
- DB: 
- iotforge version: 

**Logs / error output**
```
```
"""

ISSUE_FEATURE = """\
---
name: Feature Request
about: Suggest an improvement
labels: enhancement
---

**What problem does this solve?**

**Describe the solution**

**Alternatives considered**

**Additional context**
"""


def generate_ci(project_dir: Path, backend: str, db: str, deploy_target: str = None):
    gh = project_dir / ".github"
    workflows = gh / "workflows"
    workflows.mkdir(parents=True, exist_ok=True)

    issue_dir = gh / "ISSUE_TEMPLATE"
    issue_dir.mkdir(exist_ok=True)

    # Backend CI
    if backend == "django":
        (workflows / "backend-ci.yml").write_text(_django_ci(project_dir.name, db))
    elif backend == "fastapi":
        (workflows / "backend-ci.yml").write_text(_fastapi_ci(project_dir.name, db))
    elif backend == "node":
        (workflows / "backend-ci.yml").write_text(_node_ci(project_dir.name))

    # Frontend CI
    (workflows / "frontend-ci.yml").write_text(FRONTEND_CI)

    # Security scan
    (workflows / "security.yml").write_text(CODEQL_CI)

    # Deploy workflow
    if deploy_target == "railway":
        (workflows / "deploy.yml").write_text(DEPLOY_CI_RAILWAY)
    elif deploy_target == "flyio":
        (workflows / "deploy.yml").write_text(DEPLOY_CI_FLYIO)

    # PR template + issue templates
    (gh / "pull_request_template.md").write_text(PR_TEMPLATE)
    (issue_dir / "bug_report.md").write_text(ISSUE_BUG)
    (issue_dir / "feature_request.md").write_text(ISSUE_FEATURE)
