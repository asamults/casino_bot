# Current program status

Last updated for baseline: **`main` = `origin/main`**, HEAD **`91b92c5`** — Phase 8.1.1 legal docs (PR #35). Phase 8 code: PR #34 @ **`71c4fb2`**, tag **`phase8-token-package-checkout-green-2026-05-22`**.

## Phase closure table

| Phase | Scope | Status |
|-------|--------|--------|
| 4 | Metrics / observability | Closed (tag `phase4-game-observability-green-2026-05-12`) |
| 5 | Game catalog + `bonus_wheel` | Closed (`phase5-game-catalog-green-2026-05-12`) |
| 6 | Balance gate `access_tokens_required` | Closed (`phase6-balance-access-green-2026-05-14`) |
| 6D | Polling systemd + runbook + smoke | Closed in repo (`phase6d-prod-telegram-polling-green-2026-05-14`) |
| 6D ops | Host rehearsal (dev env) | **Done** |
| 6D ops | Prod VPS + `ENVIRONMENT=production` | **Pending** (part of 8.1 `ONE_PROD_POLLER_CONFIRMED`) |
| 7 | Integer `token_units` | Closed (`phase7-token-units-accounting-green-2026-05-15`) |
| 7.5 | Product/runtime contract | Closed (`phase7.5-product-runtime-contract-green-2026-05-20`) |
| 8 design | Checkout design review | Closed (`phase8-checkout-design-review-green-2026-05-20`) |
| 8 impl | Token package checkout **code** | **Closed** (PR #34, tag above) |
| 8.1 | Go-live hardening | **Current program gate** — `phase8.1-go-live-hardening.md` |
| 8.1.1 | Legal / `LEGAL_GO` counsel package | **Docs in repo** (PR #35); **gate not GREEN** until written counsel outcome |

### Git note (prep docs)

- PR **#31** added `phase8-implementation-prep.md`; PR **#33** reverted it on `main`.
- Prep decisions live in #31 history only; design spec remains `phase8-token-package-checkout.md`.

### Phase 8 code (summary)

- **`pack_100` / `pack_1000` / `pack_10000`** → fixed **`delta_units`** via `economy_service`.
- Stripe checkout + `checkout.session.completed` webhook path (`tests/test_phase8_token_package_checkout.py`).
- Telegram buy hint on `/balance` only when **`BILLING_ENABLE_CHECKOUT=true`** and return URLs set.
- Defaults: **`BILLING_ENABLE_CHECKOUT=false`**, **`BILLING_ENABLE_WEBHOOKS=false`**.

## North star

```text
[done] Phases 4–7.5
[done] Phase 8 design + implementation (#34, tag)
[done] Phase 8.1.1 counsel documentation (#35) — not the same as LEGAL_GO GREEN
[now]  Phase 8.1.1 → obtain counsel outcome; then 8.1.2–8.1.6 staging/prod gates
```

**No production GBP checkout** until all gates in `phase8.1-go-live-hardening.md` are GREEN (including **`LEGAL_GO`**).

## Current gate — Phase 8.1.1 (`LEGAL_GO`)

| Step | Action | Doc |
|------|--------|-----|
| 1 | Send counsel package | `../legal/phase8.1.1-counsel-package-uk.md` |
| 2 | Record outcome (outside git if confidential) | `../legal/LEGAL_GO-gate-record-template.md` |
| 3 | Mark **`LEGAL_GO` GREEN** only on written GO or accepted CONDITIONAL | Ops log |

Full gate list (staging, Stripe prod, HTTPS, idempotency, poller): **`phase8.1-go-live-hardening.md`**. Stage breakdown: **`phase8.1-stages-and-prompts.md`**.

## Maturity (subjective)

| Area | Score |
|------|-------|
| Game + ledger | **8/10** |
| Telegram runtime | **~8/10** (prod VPS env open) |
| Payment **code** | **~7.5/10** |
| Payment **live** | **~5–6/10** (legal + staging/prod proof) |

## CI baseline (docs-only changes do not require re-run; last known on `91b92c5`)

- **170** pytest, ruff, env contract, pip-audit — green on Phase 8 impl baseline

## Tags (reference)

- `phase8-token-package-checkout-green-2026-05-22` → `71c4fb2`
- `phase8.1-go-live-hardening-green-YYYY-MM-DD` — optional after all 8.1 gates

## References

- Go-live: `phase8.1-go-live-hardening.md`, `phase8.1-stages-and-prompts.md`
- Legal 8.1.1: `../legal/phase8.1.1-counsel-package-uk.md`
- Design: `phase8-token-package-checkout.md`, `phase8-design-review-notes.md`
- Contract: `phase7.5-product-runtime-contract.md`
- 6D prod: `phase6d-vps-rehearsal-checklist.md`
