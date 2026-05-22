# Current program status

Last updated for baseline: **`main` = `origin/main`**, HEAD **`71c4fb2`** — **Phase 8 token package checkout** (PR #34).

## Phase closure table

| Phase | Scope | Status |
|-------|--------|--------|
| 4 | Metrics / observability | Closed (tag `phase4-game-observability-green-2026-05-12`) |
| 5 | Game catalog + `bonus_wheel` | Closed (`phase5-game-catalog-green-2026-05-12`) |
| 6 | Balance gate `access_tokens_required` | Closed (`phase6-balance-access-green-2026-05-14`) |
| 6D | Polling systemd + runbook + smoke | Closed in repo (`phase6d-prod-telegram-polling-green-2026-05-14`) |
| 6D ops | Host rehearsal (dev env) | **Done** |
| 6D ops | Prod VPS + `ENVIRONMENT=production` | **Pending** |
| 7 | Integer `token_units` | Closed (`phase7-token-units-accounting-green-2026-05-15`) |
| 7.5 | Product/runtime contract | Closed (`phase7.5-product-runtime-contract-green-2026-05-20`) |
| 8 design | Checkout design review | Closed (`phase8-checkout-design-review-green-2026-05-20` @ `ef1b2db`) |
| 8 impl | Token package checkout **code** | **Closed in repo** (PR #34 @ `71c4fb2`) — `token_packages.py`, Stripe path, tests |

### Git note (prep docs)

- PR **#31** added `phase8-implementation-prep.md`; PR **#33** **reverted** it on `main`.
- Launch decisions from prep live in **PR #31 commit history** / branch `phase8-implementation-prep`, not on current `main`. Re-merge or copy decisions into `phase8-token-package-checkout.md` if you want them on `main`.

### What Phase 8 code does (summary)

- Package IDs: **`pack_100`**, **`pack_1000`**, **`pack_10000`** → fixed **`delta_units`** via `economy_service`.
- Stripe checkout + webhook crediting path (see `billing_service.py`, `tests/test_phase8_token_package_checkout.py`).
- Telegram: checkout hints when **`BILLING_ENABLE_CHECKOUT=true`** (`user_ops` / balance flow).
- Defaults: **`BILLING_ENABLE_CHECKOUT=false`**, **`BILLING_ENABLE_WEBHOOKS=false`** in examples — **no accidental live money**.

## Where you are on the roadmap

You are **past** design and **past** implementation in git. The program is now in **go-live hardening**, not feature architecture.

```text
[done] Phases 4–7.5
[done] Phase 8 design (tag)
[done] Phase 8 implementation (#34)
[now]  Staging / prod enablement + legal + HTTPS webhooks
```

## Current gate (operations, not new features)

| # | Gate | Done when |
|---|------|-----------|
| 1 | **Legal** — UK go/no-go for selling token packages | Written OK recorded |
| 2 | **HTTPS** — production API + `POST /api/v1/billing/webhooks/stripe` reachable | URL + TLS verified |
| 3 | **Staging smoke** — checkout session + test webhook → one credit, duplicate → no double credit | Script or manual runbook |
| 4 | **Prod VPS 6D** — `ENVIRONMENT=production`, single poller | Checklist in `phase6d-vps-rehearsal-checklist.md` |
| 5 | **Flags** — enable `BILLING_ENABLE_WEBHOOKS` then `BILLING_ENABLE_CHECKOUT` only after 1–3 | Host env only, not in git secrets |

## Maturity (today)

| Area | Score |
|------|-------|
| Game + ledger | **8/10** |
| Telegram runtime | **~8/10** (prod VPS env still open) |
| Payment **code** | **~7.5/10** (merged; needs live proof) |
| Payment **live** | **~5–6/10** (blocked on legal + HTTPS + flags) |

## CI baseline (your last run on `71c4fb2`)

- **170** pytest passed  
- ruff OK  
- env contract OK  
- pip-audit clean  

## Suggested tag (optional)

`phase8-token-package-checkout-green-2026-05-21` on `71c4fb2` after you accept #34 as the implementation milestone.

## References

- Design: `phase8-token-package-checkout.md`
- Open questions: `phase8-design-review-notes.md`
- 6D prod: `phase6d-vps-rehearsal-checklist.md`
- Contract: `phase7.5-product-runtime-contract.md`
