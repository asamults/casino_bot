# Phase 8 — Token package checkout (design)

Status: **design review** (current gate).

**Implementation is blocked until this design is signed off in a merged PR** (all checklist items below marked `[x]` and no open “blocker” questions in `phase8-design-review-notes.md` without an explicit accept/defer).

**Baseline:** `main` @ `79139e2`, tag `phase7.5-product-runtime-contract-green-2026-05-20`. Phases 6, 6D, 7, 7.5 closed.

**Prerequisites (met):**

- Integer ledger: `token_accounts.balance_units`, `ledger_entries.delta_units`, `TOKEN_UNIT_SCALE=1000` (Phase 7).
- Product/runtime contract: `phase7.5-product-runtime-contract.md` (game access = units threshold; packages credit fixed units only).

**Non-goals:** new billing provider; new games; cash-out; changing game access rules; enabling real payments in this doc-only task.

---

## Canonical packages (`package_id`)

Fixed catalog — **credit amount is never computed from GBP float at runtime**.

| `package_id` | GBP (product) | Visible tokens | `delta_units` (`TOKEN_UNIT_SCALE=1000`) |
|--------------|---------------|----------------|----------------------------------------|
| `pack_100` | 1 | 100 | `100_000` |
| `pack_1000` | 5 | 1_000 | `1_000_000` |
| `pack_10000` | 20 | 10_000 | `10_000_000` |

**Settings today (copy / validation only):** `TOKEN_PACKAGE_100_PRICE_GBP`, `TOKEN_PACKAGE_1000_PRICE_GBP`, `TOKEN_PACKAGE_10000_PRICE_GBP` in `settings.py` and `.env.example` / `.env.prod.example`. Phase 8 implementation should add a **code-side map** `package_id → delta_units` (and optional GBP for display); env prices must not drive `delta_units` math.

**Helper:** `token_amounts.tokens_whole_to_units(visible_tokens, scale=settings.TOKEN_UNIT_SCALE)` matches the table above.

---

## End-to-end flow (target)

```text
1. User chooses package_id (pack_100 | pack_1000 | pack_10000)
2. App creates provider checkout session (GBP line item for that package)
   → POST /api/v1/billing/checkout/session { plan_code, success_url, cancel_url }
     (Phase 8: plan_code or dedicated package_id must map 1:1 to package_id table)
   → billing_service.create_checkout_session → primary adapter (Stripe or Paddle)
   → Returns checkout_url (+ session_id); audit checkout_session_created
3. User pays at provider (GBP)
4. Provider POST /api/v1/billing/webhooks/{stripe|paddle}
   → Adapter verify_signature + parse_event → NormalizedBillingEvent
   → billing_service.create_webhook_event (insert billing_webhook_events)
        UNIQUE (provider, external_event_id) → duplicate insert → status idempotent, no credit
   → billing_service.safe_process_webhook → process_normalized_event (Phase 8: branch for paid one-time)
   → Resolve user (metadata.user_id, then billing_customer_id) — same as today
   → Map event → package_id → delta_units from table (reject unknown / non-paid)
   → economy_service.adjust_user_tokens(
        delta_units=<fixed>,
        reason="token_package:<package_id>",
        actor="billing-webhook",
      )
        → compliance validators
        → token_accounts.balance_units += delta_units
        → ledger_entries.delta_units row
        → audit_log token_balance_adjust (+ package_id, external_event_id in details)
   → Mark billing_webhook_events.status = processed (only after successful credit)
5. User sees balance via Telegram /balance (visible tokens from balance_units // SCALE)
6. Game access unchanged: balance_units >= GAME_ACCESS_MIN_TOKENS * TOKEN_UNIT_SCALE
```

**Hard rule:** webhook handlers and adapters **must not** write `balance_units` directly; **only** `economy_service.adjust_user_tokens`.

---

## Alignment with existing code (read-only audit)

| Area | Today (`main`) | Phase 8 adds |
|------|----------------|--------------|
| Checkout API | `POST /api/v1/billing/checkout/session` — `plan_code`, `BILLING_ENABLE_CHECKOUT`, `BILLING_ALLOWED_PLANS` (`test_plan`, `pro_monthly`) | Allow package ids (or alias `plan_code` = `package_id`); provider line items for one-time payment |
| Webhook ingress | `POST /api/v1/billing/webhooks/{provider}` → `create_webhook_event` + `safe_process_webhook` | Parse **one-time paid** event types; credit branch |
| Idempotency | `BillingWebhookEvent` unique `(provider, external_event_id)`; duplicate → `{"status":"idempotent"}` | Same key; credit at most once per stored event row |
| Webhook processing | `process_normalized_event` → `_upsert_subscription` only | Paid package events → `adjust_user_tokens`; subscription path unchanged |
| Token credit | `economy_service.adjust_user_tokens` used by admin API, games | Same function, `actor=billing-webhook` |
| Stripe / Paddle | `StripeAdapter` / `PaddleAdapter`: signature verify, stub checkout URL, subscription-shaped `parse_event` | Extend `parse_event` / normalization for checkout.session.completed (or equivalent) + `package_id` in metadata |
| Telegram | `/balance`, `/help` — no purchase link | MVP: message under `/balance` or `/help` with checkout URL (see UX) |
| Game gate | `games/service.py` units threshold | No change |

**Idempotency key (canonical):** `(provider, external_event_id)` from the provider payload (`BillingWebhookEvent.external_event_id`). Do **not** credit on a second row with the same pair. Optional future: store `package_id` + `payment_intent_id` in `raw_payload` for support, but dedupe remains provider event id unless counsel/ops require stricter keys.

**User resolution (existing):** `metadata.user_id` on checkout session, else `User.billing_customer_id` match — same priority as README billing section / `_resolve_user`.

---

## Provider checkout session

- **Primary provider:** `BILLING_PROVIDER_PRIMARY` (`stripe` | `paddle`), `get_primary_provider_adapter()`.
- **Feature flags:** `BILLING_ENABLE_CHECKOUT`, `BILLING_ENABLE_WEBHOOKS`, `BILLING_FAIL_ON_MISSING_SECRETS_IN_PROD`.
- **Return URLs:** `success_url` / `cancel_url` hosts ∈ `BILLING_ALLOWED_RETURN_HOSTS` (`_validate_return_url`).
- **Auth (user API):** `USER_API_INTERNAL_TOKEN` + `get_current_user_id` on billing routes (not Telegram token).

Phase 8 must define how `package_id` is passed to the provider (metadata on session: `user_id`, `package_id`) so webhooks can map back without guessing from amount alone.

---

## Webhook verification and error matrix

| Case | HTTP / row status | Credit? | Notes (aligned with current patterns) |
|------|-------------------|---------|----------------------------------------|
| Invalid / missing signature | 401, no row or failed verify | No | `verify_signature` in adapter |
| Duplicate `(provider, external_event_id)` | 200 `idempotent` | No | `create_webhook_event` IntegrityError → None |
| Missing `external_event_id` | `ignored` | No | `process_normalized_event` early exit |
| Unsupported `event_type` / no mapped status | `ignored` | No | Today: subscription events without status |
| User mapping failed | `failed`, may dead-letter | No | `billing_mapping_failed` audit; replay after fix |
| Paid + known `package_id` | `processed` | **Yes** (once) | Phase 8 branch |
| Paid + unknown `package_id` | `failed` or `ignored` + alert | No | Log `unknown_package_id` |
| Failed / cancelled / unpaid payment | `ignored` or `processed` without credit | No | Explicit mapping table per provider |
| Processing exception | 500, row retry, dead-letter after `BILLING_DEAD_LETTER_ATTEMPTS` | No | `safe_process_webhook` |
| DB unavailable | Provider retries | No double credit if event id stable | Idempotency on recovery |

**Audit (no card data):** extend details with `package_id`, `delta_units`, `external_event_id`, `provider`, `user_id` — mirror `token_balance_adjust` / `checkout_session_created` style in `audit_service`.

**Metrics:** reuse `webhook_processed_total`, `webhook_failed_total`; optional `token_package_credited_total{package_id}` (3 labels max).

---

## Minimal user UX (MVP)

| Surface | Behavior |
|---------|----------|
| Telegram `/balance` | After balance line, optional one-line CTA: “Buy tokens” → HTTPS checkout URL (per package buttons or single link to picker). |
| Telegram `/help` | Same CTA in help text (no new command required for MVP). |
| Success | User returns via `success_url`; show “payment processing” copy; balance updates after webhook (eventual consistency). |

**Not in MVP:** in-chat payment without leaving Telegram; cash-out messaging; subscription bundling with packages.

Copy: entertainment / tokens only; no monetary winnings (Phase 7.5).

---

## Production prerequisites (no secrets in repo)

| Requirement | Config / doc |
|-------------|----------------|
| HTTPS public URL | Reverse proxy → `POST /api/v1/billing/webhooks/stripe` (or `paddle`) |
| Webhook secret | `STRIPE_WEBHOOK_SECRET` or `PADDLE_WEBHOOK_SECRET` on host; `BILLING_ENABLE_WEBHOOKS=true` |
| Checkout | `BILLING_ENABLE_CHECKOUT=true`; provider API keys on host (`STRIPE_API_KEY` / `PADDLE_API_KEY`) |
| Env contract | `ENVIRONMENT=production`, strong secrets, `CORS_ALLOW_ORIGINS`, `ALLOWED_HOSTS` — `scripts/validate_env_contract.py` |
| Return hosts | `BILLING_ALLOWED_RETURN_HOSTS` includes admin/Telegram redirect host |
| Backups / ops | `docs/ops/deployment-contract.md`, production cutover checklists |
| Real money | Legal sign-off (Phase 0 brief + 7.5); see `phase8-design-review-notes.md` |

Example placeholders only: `.env.prod.example`, `docs/ops/telegram-polling-prod-env.example`.

---

## Testing (implementation phase only)

- Paid webhook fixture → exactly one `delta_units` credit; ledger sum matches `balance_units`.
- Duplicate delivery → single credit; second response `idempotent`.
- Failed payment → balance unchanged.
- Unknown `package_id` → no credit; row `failed` or `ignored` per matrix.

---

## Design review checklist (sign-off)

Mark `[x]` only when verified against repo + Phase 7.5 contract.

- [x] `package_id` → GBP → fixed `token_units` table agreed (`pack_*` + `token_amounts` / SCALE)
- [x] Provider paths: Stripe and Paddle adapters + `POST /api/v1/billing/webhooks/{provider}` documented
- [x] Webhook idempotency: unique `(provider, external_event_id)` on `billing_webhook_events`
- [x] Credit path design: **only** `economy_service.adjust_user_tokens` → `delta_units` / `balance_units` / audit (matches admin/game usage; **not** implemented for packages yet)
- [x] Failed / cancelled / duplicate / unknown package matrix defined
- [x] User-facing entry scoped: Telegram `/balance` and/or `/help` CTA (commands exist today)
- [x] Prod dependencies: HTTPS, webhook secret, env vars, ops docs referenced
- [x] Legal/product: token credit only; no cash-out; Phase 7.5 game access unchanged

---

## After sign-off

Open implementation branch `phase8-token-package-checkout` from `main`. Implement only this spec; run `ruff`, `pytest`, `PYTHONPATH=src python scripts/validate_env_contract.py --env-file .env.prod.example`. Do not change `TOKEN_UNIT_SCALE` or game gate without updating Phase 7.5.

**Implementation is blocked until the design sign-off PR (this document + checklist) is merged.**

Open questions: `phase8-design-review-notes.md`.
