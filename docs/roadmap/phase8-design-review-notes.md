# Phase 8 — Design review notes (open questions)

One-page supplement to `phase8-token-package-checkout.md`. **Not** implementation spec.

---

## Blockers before real GBP payments

1. **UK legal / counsel** — Written go/no-go for selling token packages for money (Phase 0 brief still gates monetization). Phase 7.5 covers runtime; Phase 8 needs explicit payment sign-off.
2. **Production VPS** — `ENVIRONMENT=production`, single Telegram poller, webhook URL on stable HTTPS host (Step 5 ops + 6D prod checklist).

---

## Product / engineering (decide at or before implementation)

| # | Question | Default bias |
|---|----------|----------------|
| 1 | Use `plan_code` = `package_id` in existing checkout API, or new `package_id` field + `BILLING_ALLOWED_PACKAGES`? | Reuse endpoint; extend allowlist to `pack_100`, `pack_1000`, `pack_10000`. |
| 2 | Primary provider for launch: Stripe only, Paddle only, or both? | Match `BILLING_PROVIDER_PRIMARY`; second provider stays stub until needed. |
| 3 | Which webhook types credit tokens? (e.g. Stripe `checkout.session.completed` vs `payment_intent.succeeded`) | One canonical “paid” event per provider; document in adapter. |
| 4 | Telegram MVP: one link per package vs single “Buy tokens” → web picker? | Start with `/balance` footer + deep link; avoid new commands if possible. |
| 5 | Credit idempotency: provider event id only, or also idempotency on `(user_id, package_id, session_id)`? | Event id only (matches current DB constraint). |
| 6 | Rollout: `BILLING_ENABLE_CHECKOUT=false` in prod until smoke test on staging? | Yes — feature flags already exist. |

---

## Ops / security

- Webhook secret rotation runbook (already in README billing section) — confirm package events use same endpoints.
- Alert on `webhook_failed_total` / dead-letter for `unknown_package_id` and `mapping_failed`.
- No PAN/card storage; provider-hosted checkout only.

---

## Deferred (explicit)

- Subscription plans mixed with token packages in one checkout.
- Refund → automatic token clawback (manual admin adjust only unless legal requires automation).
- WhatsApp checkout surface.
