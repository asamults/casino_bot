# Gate record — `LEGAL_GO`

**Phase 8.1.1** — store completed copy in your ops log / ticket system. Do not commit confidential counsel PDFs to git.

| Field | Value |
|-------|--------|
| Gate ID | `LEGAL_GO` |
| Owner | |
| Date (YYYY-MM-DD) | |
| Reference (email / ticket / opinion version) | |
| Outcome | `GO` / `NO-GO` / `CONDITIONAL` |
| Conditions (if CONDITIONAL) | |
| Scope | Paid token packages GBP (£1 / £5 / £20); Telegram; Stripe; no cash-out |
| Approved by (optional) | |
| Linked doc | `docs/legal/phase8.1.1-counsel-package-uk.md` |

**GREEN criteria:** written outcome is `GO`, or `CONDITIONAL` with every condition logged and accepted for launch plan.

**Does not authorize:** `BILLING_ENABLE_CHECKOUT=true` in production (requires all gates in `phase8.1-go-live-hardening.md`).
