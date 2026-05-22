# Current program status

Last updated for baseline: **`main` = `origin/main`**, HEAD **`79139e2`**, tag **`phase7.5-product-runtime-contract-green-2026-05-20`** (Phase 7.5 PR #29). Prior: Phase 7 @ `8ee9503`, Phase 6D/6 tagged.

## Phase closure table

| Phase | Scope | Code/docs in repo | Operational proof |
|-------|--------|-------------------|-------------------|
| 4 | Metrics, guardrails, Grafana | Closed | Use prod traffic to tune |
| 5 | Game catalog, `bonus_wheel` | Closed | — |
| 6 | Balance gate, `access_tokens_required` | Closed (`phase6-balance-access-green-2026-05-14`) | — |
| 6D | systemd unit, runbook, smoke, prod env examples | **Closed** (`phase6d-prod-telegram-polling-green-2026-05-14`, PR #23) | **Host rehearsal closed** (dev env); **prod VPS** needs `ENVIRONMENT=production` — see below |
| 7 | Integer `token_units`, `TOKEN_UNIT_SCALE=1000` | **Closed** (PR #24, tag above) | Run migrations on each environment |
| 7.5 | Product / legal / runtime contract | **Closed** (PR #29, tag `phase7.5-product-runtime-contract-green-2026-05-20`) | `phase7.5-product-runtime-contract.md` |

### Phase 6D: two layers (important)

| Layer | Meaning | Status |
|-------|---------|--------|
| **6D implementation** | Unit file, runbook, smoke script, tests, env examples | **Done** |
| **6D host rehearsal** | `systemctl` active, smoke OK, one `casino-bot` poller, Telegram `/start` `/me` `/balance` `/status`, DB OK | **Closed** on rehearsal host (ran with `ENVIRONMENT=development`) |
| **6D production VPS** | Same checklist on target VPS with **`ENVIRONMENT=production`** and polling allowlist including production | **Pending** until that host is the runtime |

**Production env (final VPS):** set `ENVIRONMENT=production` and ensure `TELEGRAM_POLLING_ALLOWED_ENVIRONMENTS` allows production (or is explicitly `production` only). Do not run a second poller (e.g. local systemd + VPS) with the **same** bot token.

**Local dev machine:** if runtime moves to VPS, keep local unit **disabled**: `sudo systemctl disable --now casino-bot-telegram-polling.service`.

## Engineering boundary crossed (Phase 7)

Money-adjacent token accounting should use **integer `token_units`** only in active paths. Checkout and real customer payments must **not** be built on float balances.

Legacy float columns (if any remain) are **compatibility mirrors only** until removed in a follow-up migration — not source of truth.

## Maturity snapshot (subjective)

| Area | Score | Notes |
|------|-------|--------|
| Game + ledger architecture | **8/10** | Idempotent rounds, units, compliance, adapter separation |
| Telegram runtime readiness | **~8/10** on rehearsed host; **prod VPS** still needs production env | One poller discipline; prod allowlist |
| Payment readiness | **6/10** | Design doc exists; **design review** then implementation |
| Prod / business readiness | **6/10** | Phase 7.5 contract closed; prod API + prod VPS env still open |

**Strengths:** round idempotency, integer units, ledger as source of truth, metrics, systemd/runbook, no entitlement in game path, no daily debit model.

**Gaps:** Production VPS rehearsal with `ENVIRONMENT=production`, Phase 8 implementation (design doc exists; **design review is next gate**), prod API (HTTPS, backups, billing webhooks).

## North star (strict order)

```text
Phase 7 closed
→ Step 1: 6D host rehearsal (done on dev host; repeat on prod VPS with production env)
→ Step 2: Phase 7.5 product / legal / runtime contract — **closed**
→ Step 3: Phase 8 checkout design review (no implementation) ← **current gate**
→ Step 4: Phase 8 checkout implementation (integer units via economy_service only; after design sign-off)
→ Step 5: Prod API / webhook / HTTPS / backups hardening
```

**Hard rules until Phase 8 implementation is reviewed:**

- No checkout code before **Phase 8 design** is written and agreed.
- No real customer payments before **Phase 7** is deployed on the target DB and **Phase 7.5** contract is visible to operators.
- Do not reintroduce float as source of truth for balances or ledger.

## What to do next (pick one track)

| Priority | Work | Doc |
|----------|------|-----|
| 1 | Prod VPS 6D (production env) | `phase6d-vps-rehearsal-checklist.md` |
| 2 | Phase 7.5 contract | `phase7.5-product-runtime-contract.md` (**closed**) |
| 3 | **Phase 8 design review** (no code) | `phase8-token-package-checkout.md` |
| 4 | Checkout implementation | After explicit follow-up task + design sign-off |
| 5 | Prod API for webhooks | `../ops/deployment-contract.md`, cutover checklists |

## Tags (reference)

- `phase4-game-observability-green-2026-05-12`
- `phase5-game-catalog-green-2026-05-12`
- `phase6-balance-access-green-2026-05-14`
- `phase6d-prod-telegram-polling-green-2026-05-14`
- `phase7-token-units-accounting-green-2026-05-15`
- `phase7.5-product-runtime-contract-green-2026-05-20`

**Suggested branch for Phase 8 design review:** `phase8-token-package-checkout-design-review` (docs only until design is signed off).
