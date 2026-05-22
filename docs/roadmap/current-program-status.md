# Current program status

Last updated for baseline: **`main` = `origin/main`**, HEAD **`ef1b2db`**, tag **`phase8-checkout-design-review-green-2026-05-20`** (Phase 8 design review PR #30).

## Phase closure table

| Phase | Scope | Code/docs in repo | Operational proof |
|-------|--------|-------------------|-------------------|
| 4 | Metrics, guardrails, Grafana | Closed | Use prod traffic to tune |
| 5 | Game catalog, `bonus_wheel` | Closed | — |
| 6 | Balance gate, `access_tokens_required` | Closed (`phase6-balance-access-green-2026-05-14`) | — |
| 6D | systemd, runbook, smoke | Closed (PR #23, `phase6d-prod-telegram-polling-green-2026-05-14`) | **Host rehearsal closed** (dev); **prod VPS** + `ENVIRONMENT=production` pending |
| 7 | Integer `token_units` | Closed (`phase7-token-units-accounting-green-2026-05-15`) | Migrations on each payment env |
| 7.5 | Product / runtime contract | Closed (`phase7.5-product-runtime-contract-green-2026-05-20`) | README + contract doc |
| 8 design | Checkout design + review | **Closed** (`phase8-checkout-design-review-green-2026-05-20`) | `phase8-token-package-checkout.md`, `phase8-design-review-notes.md` |
| 8 impl | Token package checkout code | **Not started** | After `phase8-implementation-prep.md` decisions |

### Phase 6D: two layers

| Layer | Status |
|-------|--------|
| Implementation (unit, runbook, smoke) | Done |
| Host rehearsal (`development` env, Telegram OK) | Closed |
| Production VPS (`ENVIRONMENT=production`, single poller) | Pending before live GBP |

**Local machine:** if runtime is on VPS, keep `sudo systemctl disable --now casino-bot-telegram-polling.service` on dev laptop.

## North star

```text
Phases 6 → 6D → 7 → 7.5 → 8 design review — closed
→ Phase 8 implementation prep (launch decisions) ← current gate
→ Phase 8 implementation (code)
→ Prod API / HTTPS webhooks / live payments (legal + ops)
```

## Phase 8 implementation prep (decisions — no code yet)

Finalize in **`phase8-implementation-prep.md`**:

1. Stripe vs Paddle for launch
2. `package_id` / `plan_code` naming and allowlist
3. Exact paid webhook event types per provider
4. Telegram CTA location (`/balance`, `/help`, …)
5. `BILLING_ENABLE_CHECKOUT` (and webhooks) rollout flags
6. Legal go/no-go for paid token packages
7. Production HTTPS webhook endpoint

Checkout **implementation** starts only after those rows have an explicit decision.

## Maturity snapshot

| Area | Score |
|------|-------|
| Game + ledger | **8/10** |
| Telegram runtime | **~8/10** rehearsed host; prod VPS env open |
| Payment readiness | **7/10** design closed; prep + impl remain |
| Prod / business | **6/10** legal + HTTPS webhook before live money |

## What to do next

| Priority | Work | Doc |
|----------|------|-----|
| 1 | **Phase 8 implementation prep** | `phase8-implementation-prep.md` |
| 2 | Prod VPS 6D (`production` env) | `phase6d-vps-rehearsal-checklist.md` |
| 3 | Phase 8 implementation (after prep) | `phase8-token-package-checkout.md` |
| 4 | Prod API hardening | `../ops/deployment-contract.md` |

## Tags (reference)

- `phase4-game-observability-green-2026-05-12`
- `phase5-game-catalog-green-2026-05-12`
- `phase6-balance-access-green-2026-05-14`
- `phase6d-prod-telegram-polling-green-2026-05-14`
- `phase7-token-units-accounting-green-2026-05-15`
- `phase7.5-product-runtime-contract-green-2026-05-20`
- `phase8-checkout-design-review-green-2026-05-20`

**Suggested branch for prep (docs):** `phase8-implementation-prep`
**Suggested branch for code (after prep):** `phase8-token-package-checkout`
