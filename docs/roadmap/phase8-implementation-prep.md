# Phase 8 — Implementation Prep Decisions

Status: **prep**.

This document closes the pre-implementation decision gate for token package checkout. It does not authorize checkout implementation by itself.

## Decisions

| Area | Decision | Rationale | Implementation note |
|---|---|---|---|
| Provider for launch | Stripe first | Stripe is the narrowest launch path and avoids implementing two payment providers at once. Paddle remains deferred. | Implement Stripe checkout + webhook first; keep provider abstraction compatible with Paddle later. |
| Package naming | Use `package_id` internally | `package_id` maps directly to the product package table: GBP price and fixed `token_units`. Provider price IDs stay external config. | Server-side allowlist only. Do not trust client-provided amount or token count. |
| Package allowlist | Static server-side package registry | Prevents arbitrary credit amounts and keeps checkout deterministic. | Allowed IDs: `package_100`, `package_1000`, `package_10000`, unless implementation chooses final names in settings. |
| Paid webhook event | Stripe `checkout.session.completed` first | Minimal paid-event path for MVP package purchase. | Verify signature; require paid/completed status before credit. |
| Telegram CTA | `/balance` and `/help` | Low-friction discovery without changing game flow semantics. | Show checkout link only when `BILLING_ENABLE_CHECKOUT=true`. |
| Rollout flag | `BILLING_ENABLE_CHECKOUT=false` by default | Prevents accidental live payment exposure. | Separate webhook verification from user-facing checkout enablement if needed. |
| Legal gate | Paid token packages blocked until UK legal go/no-go | Tokens touch gaming/payment/legal risk. | No production paid launch until legal/product brief is approved. |
| Production webhook URL | Blocked until HTTPS production endpoint is verified | Provider webhooks require stable HTTPS. | Confirm production domain, TLS, route, logs, replay handling before enabling live provider events. |

## Non-goals

- No cash-out.
- No monetary winnings.
- No subscription + package bundles in this phase.
- No WhatsApp checkout in this phase.
- No direct `balance_units` mutation from webhook handlers.

## Required implementation invariant

Payment event crediting must follow this chain:

1. Verified provider event.
2. Server-side `package_id`.
3. Fixed `token_units`.
4. `economy_service.adjust_user_tokens`.
5. `ledger_entries.delta_units`.
6. `token_accounts.balance_units`.
7. Audit event.

Direct updates to `token_accounts.balance_units` from billing or webhook code are forbidden.

## Exit criteria for starting implementation

- This document is merged.
- Phase 8 design review remains closed.
- Legal go/no-go is explicitly recorded before live paid launch.
- Production HTTPS webhook endpoint is identified before live provider integration.
- `BILLING_ENABLE_CHECKOUT` remains disabled by default until rollout approval.
