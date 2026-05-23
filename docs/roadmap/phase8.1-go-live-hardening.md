# Phase 8.1 — Go-live hardening (token package checkout)

Status: **current gate** — prove money paths in staging/prod; **no new game logic**, no third game, no scope expansion beyond checkout go-live.

**Baseline (code):** `main` @ `71c4fb2`, tag **`phase8-token-package-checkout-green-2026-05-22`** (PR #34). Skeleton merged: `pack_*` registry, Stripe-first checkout/webhook path, `BILLING_ENABLE_CHECKOUT=false` by default, credits via `economy_service` only.

**Design source of truth:** `phase8-token-package-checkout.md` (do not fork a second design doc).

**North star:** Implementation exists in repo → **prove GBP checkout + webhook credit in staging**, then prod with flags in strict order. Not “build more product.”

**Этапы (слои) + golden prompt для 8.1.1:** `phase8.1-stages-and-prompts.md`.

---

## Strict go/no-go (production GBP sales)

**Do not set `BILLING_ENABLE_CHECKOUT=true` in production** until **all** gates below are explicitly recorded as **GREEN** (owner + date in your ops log or PR comment).

| Gate ID | Requirement | Evidence (examples) |
|---------|-------------|---------------------|
| `LEGAL_GO` | Written UK counsel go/no-go for **paid token packages** (GBP), aligned with Phase 7.5 + Phase 0 brief | Counsel response + `docs/legal/LEGAL_GO-gate-record-template.md`; prep: `docs/legal/phase8.1.1-counsel-package-uk.md` |
| `STRIPE_PROD_CONFIG_VALIDATED` | Live Stripe products/prices (or metadata) match `pack_100` / `pack_1000` / `pack_10000`; webhook signing secret on host only; **no secrets in git** | Stripe Dashboard checklist + redacted env review |
| `WEBHOOK_PROD_HTTPS_REACHABLE` | `POST /api/v1/billing/webhooks/stripe` reachable on **HTTPS** public API; TLS valid; `STRIPE_WEBHOOK_SECRET` matches endpoint | `curl`/Stripe CLI send test event → 200; logs show verify path |
| `STAGING_CHECKOUT_SMOKE_GREEN` | Staging: `BILLING_ENABLE_CHECKOUT=true`, create session for each `package_id`, complete test payment, balance reflects **fixed** `delta_units` | Script notes + DB `balance_units` / `ledger_entries` |
| `STAGING_WEBHOOK_IDEMPOTENCY_GREEN` | Same Stripe `external_event_id` delivered twice → **one** credit (`billing_webhook_events` unique + balance unchanged on replay) | Two POSTs → second `idempotent`; ledger row count = 1 |
| `ONE_PROD_POLLER_CONFIRMED` | Prod VPS: `ENVIRONMENT=production`, **one** Telegram poller, allowlist includes `production` | `phase6d-vps-rehearsal-checklist.md` + `pgrep` / systemd status |

```text
LEGAL_GO
  AND STRIPE_PROD_CONFIG_VALIDATED
  AND WEBHOOK_PROD_HTTPS_REACHABLE
  AND STAGING_CHECKOUT_SMOKE_GREEN
  AND STAGING_WEBHOOK_IDEMPOTENCY_GREEN
  AND ONE_PROD_POLLER_CONFIRMED
  → only then: BILLING_ENABLE_CHECKOUT=true (production)
```

---

## Scope (8.1 only)

| # | Work | Doc / code touch |
|---|------|------------------|
| 1 | Legal go/no-go for paid token packages | Legal brief + 7.5 contract |
| 2 | Stripe production configuration review | Dashboard + `STRIPE_*` on host |
| 3 | HTTPS production API webhook reachability | `production-cutover-checklist.md`, deployment contract |
| 4 | Staging checkout smoke | This doc § Staging smoke |
| 5 | Webhook idempotency proof in staging | `tests/test_phase8_token_package_checkout.py` (CI) + manual replay |
| 6 | Production env flag order | § Env rollout order |
| 7 | One Telegram poller on prod VPS | `telegram-polling-production-runbook.md`, 6D checklist |
| 8 | **No** new game logic | Out of scope |

**Non-goals:** Paddle package checkout; subscription bundles with packages; cash-out; monetary winnings copy; real Stripe SDK swap (unless separate task); enabling checkout without gates; third game.

---

## Production env rollout order (flags)

On the **host** `.env.prod` / `/etc/casino-bot/telegram.env` (never commit secrets):

1. **`BILLING_ENABLE_WEBHOOKS=true`** — after `WEBHOOK_PROD_HTTPS_REACHABLE` + `STRIPE_PROD_CONFIG_VALIDATED`.
2. Process at least one **staging** paid `checkout.session.completed` with webhook proof (`STAGING_*` gates).
3. **`BILLING_ENABLE_CHECKOUT=true`** — **only after** all go/no-go gates GREEN.
4. Optional Telegram CTA: set `BILLING_TOKEN_PACKAGE_SUCCESS_URL` and `BILLING_TOKEN_PACKAGE_CANCEL_URL` (see `.env.example`) after checkout is deliberately enabled.

Keep **`BILLING_PROVIDER_PRIMARY=stripe`** for package path (Stripe-only in Phase 8 skeleton).

Validate contract before cutover:

```bash
PYTHONPATH=src python scripts/validate_env_contract.py --env-file .env.prod.example
```

(Use real `.env.prod` on VPS with production values.)

---

## Staging checkout smoke (operator checklist)

Prerequisites: staging DB on Phase 7 migrations; `USER_API_INTERNAL_TOKEN`; Stripe **test** keys; `BILLING_ENABLE_CHECKOUT=true`; return URLs allowed in `BILLING_ALLOWED_RETURN_HOSTS`.

- [ ] `POST /api/v1/billing/checkout/token-package` with `package_id=pack_100` → 200, `delta_units=100_000`, `checkout_url` present
- [ ] Unknown `package_id` → 400 `INVALID_PACKAGE_ID`
- [ ] With `BILLING_ENABLE_CHECKOUT=false` → 503 `CHECKOUT_DISABLED`
- [ ] Complete test payment in Stripe → webhook `checkout.session.completed` → `balance_units` increased by package table amount
- [ ] Repeat webhook with same event id → `status: idempotent`, balance unchanged
- [ ] Unpaid / failed session event → no credit (balance unchanged)

API auth: `x-user-id` + `x-internal-token` (see `billing/deps.py`).

---

## Stripe production configuration review (checklist)

- [ ] Webhook endpoint URL: `https://<api-host>/api/v1/billing/webhooks/stripe`
- [ ] Events subscribed include **`checkout.session.completed`** (package path); subscription events unchanged if still used
- [ ] Session/metadata includes `user_id` and `package_id` (`pack_100` | `pack_1000` | `pack_10000`)
- [ ] `STRIPE_WEBHOOK_SECRET` rotated only via host secret store
- [ ] `STRIPE_API_KEY` live key on host only when deliberately going live
- [ ] Package amounts in Stripe match product table (GBP); **credits remain fixed units in app**, not computed from paid amount float

---

## HTTPS / webhook reachability

- [ ] Public API terminates TLS at reverse proxy (`docs/ops/deployment-contract.md`)
- [ ] `ALLOWED_HOSTS` / `HEALTHCHECK_HOST` match API hostname
- [ ] Stripe dashboard “Send test webhook” or CLI → 200 and row in `billing_webhook_events`
- [ ] Invalid signature → 401, no credit

---

## Telegram (prod VPS)

- [ ] `ENVIRONMENT=production`
- [ ] `TELEGRAM_POLLING_ALLOWED_ENVIRONMENTS` includes `production`
- [ ] Exactly **one** active `casino-bot-telegram-polling.service` using the bot token
- [ ] Local/dev poller **disabled** if VPS is canonical

---

## After 8.1 GREEN

- Record tag suggestion: `phase8.1-go-live-hardening-green-YYYY-MM-DD` (optional).
- Update `current-program-status.md` when gates are closed in your environment.
- **Still not automatic:** real customer GBP until legal + ops explicitly approve flip of `BILLING_ENABLE_CHECKOUT` on production.
- **Next engineering track:** Phase 9 Player API + auth — `phase9-player-api-auth.md` (multi-client architecture: `multi-client-platform-architecture.md`). Browser/PWA is Phase 10; do not skip Player API.
