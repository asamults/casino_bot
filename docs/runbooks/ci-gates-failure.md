## CI gates failure runbook

### Quick triage checklist
1. **Ruff**: `ruff check .` and `ruff format --check .`
2. **Tests**: `pytest -q`
3. **Security**:
   - `bandit -r src -ll`
   - `pip-audit --progress-spinner off --ignore-vuln PYSEC-2025-185` (same as CI; JWE-only advisory, we use JWT HS256 only)
   - If audit reports **`idna` / CVE-2026-45409**: bump to **`idna==3.15`** in `requirements.txt` and reinstall.
4. **Env contract**:
   - `python scripts/validate_env_contract.py --env-file .env.example`
5. **Migrations**:
   - `python scripts/wait_for_db.py --timeout-seconds 30`
   - `alembic upgrade head`

### Notes
- If `Security Gates` fails on env parsing, check JSON-only fields like `CORS_ALLOW_ORIGINS`.
- If `Docker Smoke Test` fails early in Alembic, check that boolean env vars are not passed as empty strings.

