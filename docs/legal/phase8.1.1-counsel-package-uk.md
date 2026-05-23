# Phase 8.1.1 — UK counsel package (token packages / GBP)

**Status:** draft for counsel review — **not legal advice**.  
**Stage:** 8.1.1 Legal / product layer → gate **`LEGAL_GO`**.  
**Operator context:** UK sole trader / self-employed; product channel today = **Telegram bot**; payments via **Stripe Checkout** (skeleton in repo, **off** by default).

**Related repo docs:** `legal-product-brief-uk-phase0.md`, `../roadmap/phase7.5-product-runtime-contract.md`, `../roadmap/phase8-token-package-checkout.md`, `../roadmap/phase8.1-go-live-hardening.md`.

---

## 1) Gap analysis — Phase 0 brief vs Phase 8 monetization

| Topic | Already in Phase 0 brief / 7.5 runtime | **New or intensified** with Phase 8 paid packages |
|-------|----------------------------------------|---------------------------------------------------|
| **Jurisdiction** | UK-only for real-money context; block list (US, CA, AU, BE, NL, etc.) | Same, but **must be enforced before first GBP sale** (geo gate was “before monetization”) |
| **Consideration** | Phase 1–2: no paid subs, no token purchases | **GBP purchase** of fixed token packages (£1 / £5 / £20) → remote payment + credit |
| **Classification** | Counsel must classify under Gambling Act 2005 (open) | Same question, but now with **paid entry** via token purchase (not just free/test tokens) |
| **Remote gambling** | Implied if classified as gambling | **Stripe-hosted checkout** + API on HTTPS VPS = remote software supply — confirm licence need |
| **Prizes / “money’s worth”** | Tokens non-transferable, no cash-out; digital entertainment prizes | **Token winnings** from RNG games after **purchased** tokens — confirm tokens remain not “money’s worth” |
| **RNG / games** | Allowed for prototype; backend RNG | Unchanged technically; **monetization** links pay → play → outcome |
| **Subscription** | Brief discusses subs as consideration; **7.5: not a game gate** | Legacy/admin subscription webhooks may exist; **package checkout is separate** (one-time packs) |
| **Daily debit** | Explicitly **not** in runtime | No change — still forbidden in product |
| **18+** | Self-attestation + audit flag for prototype | Counsel: sufficient for **paid** packs or stronger KYC/AV needed? |
| **Consumer law** | Refunds/cancellation guidance requested; none in free prototype | **Digital content** / CCR / Stripe terms for token packs; cooling-off |
| **Marketing copy** | Avoid “casino”, “bet”, “win money”, etc. | Same for Telegram + any future checkout return pages |
| **Engineering** | Ledger sources (`test_grant` / future `purchased`); flags OFF | **`purchased` credits** via webhook; `BILLING_ENABLE_CHECKOUT=false` default |
| **Channel** | Telegram only in brief | Still Telegram for launch; **Player API / browser** explicitly **post–8.1** (not this opinion scope unless counsel wants heads-up) |
| **Record-keeping** | Audit: 18+, ToS/Privacy | Add: payment events, webhook idempotency, package_id, **no card data** in app DB |

**Conclusion (for internal use only):** Phase 0 already frames the right questions; Phase 8 adds **real GBP consideration** and **remote payment software**. Counsel opinion must explicitly cover **paid token packages + RNG play**, not only the old free prototype.

---

## 2) Questions for UK counsel (structured)

*Please answer in writing. Reference Gambling Act 2005, relevant UKGC guidance, consumer law, and advertising standards where applicable.*

### A. Regulatory classification

1. How should the **combined product** be classified when users (18+, UK) may:
   - buy **fixed token packages** for GBP via Stripe; then
   - spend tokens on **RNG-based games** (e.g. coin flip, bonus wheel) with possible **token credit** or non-monetary digital outcomes (e.g. audio)?
2. Is this **gaming**, **betting**, **lottery**, **prize competition**, **skill competition**, or **non-gambling digital entertainment**?
3. If **gambling**: is the operator providing **remote gambling** (facilities / software / both)? Which **licence** category would be required?
4. Does it matter that outcomes are **software RNG on the backend** (not a physical device)?

### B. Consideration and access

5. Is **purchase of a token package** “consideration” to participate in the games?
6. Is **per-round token stake** (debit on play) separate consideration or part of the same gambling stake?
7. **No subscription** is required to play (access = balance threshold only). Does that change classification vs a subscription model?
8. Confirm **no daily access fee** / no automatic recurring token debit for “play rights” is favourable (or insufficient).

### C. Prizes and virtual credits

9. Under the proposed restrictions (no transfer, withdraw, redeem, P2P, marketplace), are **tokens** still “money’s worth” for GA2005 or consumer law?
10. Are **token credits from winning** a “prize” in a regulated sense?
11. Is **music / sound playback** (non-cash) an acceptable prize without extra licensing?

### D. Geography and audience

12. Confirm **UK-only** sales and service (with geo controls) is the right MVP approach; what **geo/age** measures are minimum before launch?
13. Any issue with **Telegram** as the sole consumer channel for UK users?

### E. Payments and remote software

14. **Stripe Checkout** (hosted payment page) + operator API receiving **webhooks** — any licensing or contractual points (agent vs principal)?
15. Operator does **not** store card numbers; only provider event ids and ledger. Confirm this is standard and whether it affects obligations.

### F. Consumer law and refunds

16. Applicable **refund / cancellation** rights for one-off digital token packages (CCR, digital content).
17. Required **pre-contract information** (price, description, trader identity, complaint route).
18. Interaction with **Stripe** and chargeback handling; recommended Terms of Sale wording (high level).

### G. Advertising and fair marketing

19. Confirm restricted terms list (no “casino”, “win money”, etc.) is appropriate for UK-facing Telegram copy.
20. Any **ASA/CAP** or social messaging rules specific to Telegram bots promoting paid play?

### H. Age verification

21. Is **self-declared 18+** on first use enough for **paid** token purchase, or is document/AV/check required?
22. Can **payment instrument** checks substitute for age verification?

### I. Future scope (informational only — not launching yet)

23. **Web checkout** or **Player API** for the same packs — does classification change?
24. **WhatsApp** or other channels — any material difference?

### J. Outcome requested

25. Provide explicit **GO / NO-GO / GO WITH CONDITIONS** for launching **paid token packages** at £1 / £5 / £20 with the mechanics described in the Product facts sheet (§3).
26. If conditional: list **conditions** as enforceable checklist items (product, ops, legal docs).

---

## 3) Product facts sheet (for counsel)

**One-line:** UK-facing Telegram entertainment bot; users buy **fixed token packs** in GBP; tokens are spent on chance-based mini-games; **no cash-out**; balances are integer **token units** on an internal ledger.

### Mechanics

| Element | Fact |
|---------|------|
| Channel | Telegram bot (polling); admin HTTP API separate |
| Audience | 18+ intended; UK-only for monetization MVP |
| Games | Built-in RNG games (e.g. coin flip, bonus wheel); stakes debit tokens per round |
| Access to play | **Balance threshold** (`token_units`), **not** paid subscription |
| Token model | `TOKEN_UNIT_SCALE = 1000`; ledger `balance_units` / `delta_units` |
| Packages | `pack_100` £1 → 100k units; `pack_1000` £5 → 1M units; `pack_10000` £20 → 10M units — **fixed in code table** |
| Payment | Stripe Checkout (skeleton); user leaves Telegram to pay on Stripe |
| Credit path | Webhook `checkout.session.completed`, payment_status paid → **only** `economy_service.adjust_user_tokens` |
| Idempotency | DB unique `(provider, external_event_id)` — duplicate webhook must not double-credit |
| Cash-out | **None**; no token→GBP redemption in product |
| Winnings copy | No promise of **monetary** winnings; entertainment framing |
| Subscriptions | DB may hold subscription rows for other features; **do not gate games** |
| Flags | `BILLING_ENABLE_CHECKOUT=false` default; prod checkout only after ops gates including `LEGAL_GO` |

### What we will not do at launch (unless counsel approves later)

- Cash-out, P2P tokens, marketplace, gifting  
- Paddle for packages (Stripe first)  
- Bundle subscription + packages in one checkout  
- Production enablement without staging proof  

### Staging before production

- Test Stripe keys on staging; prove checkout + webhook + idempotency before prod flags.  
- **No request to approve skipping staging.**

---

## 4) Conditional go — engineering / ops checklist

*If counsel returns **GO WITH CONDITIONS**, typical implementation/ops items (draft):*

| # | Condition area | Action |
|---|----------------|--------|
| C1 | Geo | Enforce UK-only (self-declare + IP risk flag) before checkout/session |
| C2 | Age | 18+ gate before first play **and** before purchase path |
| C3 | Legal docs | Published ToS, Privacy, **Token purchase terms** (refund/cancel) |
| C4 | Copy | Telegram + checkout success URLs: no banned gambling-adjacent terms; no monetary win promises |
| C5 | Ledger | Tag credits `reason=token_package:<id>`; retain audit + webhook events |
| C6 | Flags | Keep checkout OFF until staging smoke + idempotency GREEN |
| C7 | Stripe | Live products/prices match pack table; webhook HTTPS only |
| C8 | Support | Complaints/refund process documented |
| C9 | Record-keeping | Retain counsel opinion ref + gate record (below) |
| C10 | Branding | Public name vs internal repo name “casino_bot” |

---

## 5) `LEGAL_GO` gate record template

Store **outside git** if the opinion contains confidential advice; keep a **redacted index** in ops log.

| Field | Value |
|-------|--------|
| **Gate ID** | `LEGAL_GO` |
| **Owner** | _name / role_ |
| **Date** | _YYYY-MM-DD_ |
| **Reference** | _counsel ticket / email subject / doc version_ |
| **Outcome** | `GO` / `NO-GO` / `CONDITIONAL` |
| **Conditions** | _numbered list or “none”_ |
| **Scope confirmed** | Paid token packages £1 / £5 / £20; Telegram; Stripe; no cash-out |
| **Review by** | _optional second reviewer_ |
| **Next gate** | Staging platform (8.1.2) — may parallel only if counsel allows test-mode without public prod sales |

Copy-paste blank: `docs/legal/LEGAL_GO-gate-record-template.md`.

---

## Definition of Done — stage 8.1.1

**8.1.1 is done when:**

1. Counsel has received this package (+ Phase 0 brief as appendix if needed).  
2. You hold a **written** response addressing classification, remote gambling/licensing, consideration, prizes/virtual credits, consumer/refund, age/geo, and explicit **GO / NO-GO / CONDITIONAL** for paid packs.  
3. A completed **`LEGAL_GO` gate record** exists (owner, date, reference, outcome, conditions).  
4. **`LEGAL_GO` = GREEN** only if outcome is `GO` or `CONDITIONAL` with all conditions accepted and tracked (not merely “verbal OK”).  
5. **Production** `BILLING_ENABLE_CHECKOUT` remains **false** until all other 8.1 gates are green (legal alone is not enough).

**Not required for 8.1.1 DoD:** Stripe prod config, staging smoke, or code changes (unless conditions explicitly require doc/copy-only updates).

---

*Draft prepared for operator review before sending to counsel. Update version date when sending.*
