# Phase 8.1 — этапы (слои) и golden prompts

Status: **operational breakdown** of `phase8.1-go-live-hardening.md`. Код Phase 8 уже в `main`; 8.1 = доказательства + gates, не новый продукт.

**Порядок строгий:** этапы 1→6; prod `BILLING_ENABLE_CHECKOUT=true` только после **всех** gate ID GREEN.

---

## Карта этапов и gate ID

| Этап | Слой | Gate ID (цель) | Тип работ | Ориентир |
|------|------|----------------|-----------|----------|
| **8.1.1** | Legal / product | `LEGAL_GO` | Документы, counsel, решение go/no-go | **1–3 нед** |
| **8.1.2** | Staging platform | (подготовка к staging gates) | Env, Stripe **test**, HTTPS staging API | **3–7 дн** |
| **8.1.3** | Staging money — happy path | `STAGING_CHECKOUT_SMOKE_GREEN` | Smoke: session → оплата → credit | **2–4 дн** |
| **8.1.4** | Staging money — idempotency | `STAGING_WEBHOOK_IDEMPOTENCY_GREEN` | Replay webhook, CI + ручной лог | **1–2 дн** |
| **8.1.5** | Production infra | `STRIPE_PROD_CONFIG_VALIDATED`, `WEBHOOK_PROD_HTTPS_REACHABLE`, `ONE_PROD_POLLER_CONFIRMED` | VPS prod, TLS, live Stripe config, один poller | **1–2 нед** |
| **8.1.6** | Production flags | все gates AND → checkout ON | `WEBHOOKS` → proof → `CHECKOUT`; tag / status | **1–3 дн** |

```text
8.1.1 LEGAL_GO
    ↓ (можно параллелить 8.1.2 только staging/test, без prod GBP)
8.1.2 Staging platform
    ↓
8.1.3 STAGING_CHECKOUT_SMOKE_GREEN
    ↓
8.1.4 STAGING_WEBHOOK_IDEMPOTENCY_GREEN
    ↓
8.1.5 Prod: Stripe + HTTPS webhook + ONE_PROD_POLLER
    ↓
8.1.6 Prod flags (webhooks → checkout)
```

**Параллель:** 8.1.2–8.1.4 можно вести на staging **до** финального `LEGAL_GO`, если counsel разрешает **test-mode** деньги без публичных prod продаж. **Prod GBP** — только после полного AND всех gates.

---

## 8.1.1 — Legal / product layer

**Gate:** `LEGAL_GO`

**Слой:** юридическая классификация + явное go/no-go на **paid token packages (GBP)**, согласованное с runtime Phase 7.5.

**Входные документы (repo):**

- `docs/legal/legal-product-brief-uk-phase0.md`
- `docs/roadmap/phase7.5-product-runtime-contract.md`
- `docs/roadmap/phase8-token-package-checkout.md`
- `docs/roadmap/phase8-design-review-notes.md`

**Deliverables этапа:**

| # | Артефакт | Где фиксировать |
|---|----------|-----------------|
| 1 | Пакет вопросов для UK counsel (classification GA2005, remote gambling software, monetization) | **`docs/legal/phase8.1.1-counsel-package-uk.md`** (+ Phase 0 brief) |
| 2 | Явный ответ: **go / no-go / go with conditions** на £1 / £5 / £20 packs | Email / ticket / PDF (не в git с PII) |
| 3 | Условия запуска (geo UK-only, 18+, copy, no cash-out, no monetary winnings copy) | Checklist для ops |
| 4 | Запись gate `LEGAL_GO` = GREEN (owner + date) | Ops log / PR comment / `phase8.1` tracker |

**Не делать на 8.1.1:**

- `BILLING_ENABLE_CHECKOUT=true` в **production**
- Публичный маркетинг paid packs
- Phase 9 Player API / web frontend
- Третья игра, cash-out, Paddle packages

**Критерий выхода:** письменный go/no-go (или conditioned go) + gate `LEGAL_GO` отмечен GREEN.

---

## 8.1.2 — Staging platform layer

**Gate:** нет отдельного ID — prerequisite для `STAGING_*`

**Слой:** staging API + DB + Stripe **test** + env contract.

**Checklist:**

- [ ] Staging DB на миграциях Phase 7+
- [ ] `PYTHONPATH=src python scripts/validate_env_contract.py --env-file <staging.env>`
- [ ] Stripe **test** keys на staging host only
- [ ] Staging HTTPS URL для `POST /api/v1/billing/webhooks/stripe`
- [ ] `BILLING_ENABLE_CHECKOUT=true` **только на staging**
- [ ] `BILLING_ALLOWED_RETURN_HOSTS` включает staging success/cancel URLs
- [ ] `USER_API_INTERNAL_TOKEN` для smoke checkout API

**Критерий выхода:** staging API отвечает; webhook test event → 200; checkout disabled/enabled по флагу предсказуемо.

---

## 8.1.3 — Staging happy path (money proof)

**Gate:** `STAGING_CHECKOUT_SMOKE_GREEN`

**Слой:** end-to-end test payment → `economy_service` credit.

**Checklist:** см. `phase8.1-go-live-hardening.md` § Staging checkout smoke — все пункты для `pack_100`, `pack_1000`, `pack_10000`.

**Evidence:** скрин/лог Stripe test payment; SQL или admin read `balance_units` + `ledger_entries`; `reason` содержит `token_package:pack_*`.

---

## 8.1.4 — Staging idempotency layer

**Gate:** `STAGING_WEBHOOK_IDEMPOTENCY_GREEN`

**Слой:** dedupe `(provider, external_event_id)`.

**Checklist:**

- [ ] Повтор того же webhook → `{"status":"idempotent"}`, balance без второго credit
- [ ] CI: `tests/test_phase8_token_package_checkout.py` green
- [ ] Unpaid/failed event → balance unchanged

---

## 8.1.5 — Production infra layer

**Gates:** `STRIPE_PROD_CONFIG_VALIDATED`, `WEBHOOK_PROD_HTTPS_REACHABLE`, `ONE_PROD_POLLER_CONFIRMED`

**Слои внутри этапа:**

| Подслой | Содержание |
|---------|------------|
| **Ops / VPS** | `ENVIRONMENT=production`, один `casino-bot-telegram-polling.service`, `phase6d-vps-rehearsal-checklist.md` |
| **TLS / proxy** | `docs/ops/deployment-contract.md`, `ALLOWED_HOSTS`, invalid signature → 401 |
| **Stripe live** | Products/prices ↔ `pack_*`; webhook secret на host; **no secrets in git** |

**Checkout на prod:** флаги пока **OFF** (`BILLING_ENABLE_CHECKOUT=false`), webhooks можно готовить после HTTPS proof.

---

## 8.1.6 — Production flag rollout layer

**Gate:** все six AND → затем prod checkout.

**Порядок (host `.env.prod`):**

1. `BILLING_ENABLE_WEBHOOKS=true` (после HTTPS + Stripe prod config)
2. Staging gates уже GREEN (8.1.3–8.1.4)
3. `BILLING_ENABLE_CHECKOUT=true` — **только** после полной таблицы go/no-go
4. Опционально: Telegram CTA URLs (`BILLING_TOKEN_PACKAGE_*_URL`)

**Deliverables:** tag `phase8.1-go-live-hardening-green-YYYY-MM-DD`; `current-program-status.md` updated.

---

## Golden prompt — этап 8.1.1 (Legal / `LEGAL_GO`)

Скопируй блок ниже в новый чат агента или используй как ТЗ для подготовки пакета counsel.

```markdown
## Контекст проекта

Репозиторий: casino_bot (FastAPI + PostgreSQL + Telegram polling). Phase 8 **уже реализован в коде** (tag `phase8-token-package-checkout-green-2026-05-22`): token packages `pack_100` / `pack_1000` / `pack_10000`, Stripe checkout skeleton, webhook credit **только** через `economy_service.adjust_user_tokens`, флаг `BILLING_ENABLE_CHECKOUT=false` по умолчанию.

Phase 8.1 — **не разработка фич**, а go-live hardening. Мой текущий этап: **8.1.1 Legal / product layer**, gate **`LEGAL_GO`**.

## Runtime (не менять без counsel)

- Integer `token_units`, `TOKEN_UNIT_SCALE=1000`; ledger append-only.
- Игры: backend RNG; доступ по порогу баланса (Phase 7.5), не subscription.
- Нет cash-out, нет token→fiat redemption в продукте.
- Пакеты: фиксированные `delta_units` из таблицы в коде, **не** из float GBP на webhook.
- Канал сегодня: Telegram; multi-client (Player API / web) — **после** 8.1, не в scope этой задачи.

## Документы для чтения (обязательно)

1. `docs/legal/legal-product-brief-uk-phase0.md`
2. `docs/roadmap/phase7.5-product-runtime-contract.md`
3. `docs/roadmap/phase8-token-package-checkout.md`
4. `docs/roadmap/phase8-design-review-notes.md`
5. `docs/roadmap/phase8.1-go-live-hardening.md` (gate `LEGAL_GO`)

## Задача этапа 8.1.1

Подготовить **пакет для UK counsel** и **internal go/no-go checklist** на продажу token packages за GBP (£1 / £5 / £20), без включения production checkout.

Сделай:

1. **Gap analysis** — что в Phase 0 brief уже покрыто vs что Phase 8 monetization добавляет (remote gambling software, UK-only geo, 18+, prize/token copy).
2. **Список вопросов для counsel** (структурированный): классификация Gambling Act 2005; нужна ли remote licence; prize competitions; virtual credits; Telegram-only vs future web checkout; advertising/consumer law touchpoints.
3. **Product facts sheet** (1–2 страницы): механики, packs table, no cash-out, webhook-only credit, flags, staging-before-prod.
4. **Условный go checklist** — если counsel вернёт "go with conditions", перечисли инженерные/ops пункты (geo gate, terms/privacy, copy bans, age gate, record-keeping).
5. **Шаблон записи gate** `LEGAL_GO`: поля Owner, Date, Reference (ticket/email), Outcome (GO / NO-GO / CONDITIONAL), Conditions.

Не делай:

- Не менять game logic, не добавлять игры, не включать `BILLING_ENABLE_CHECKOUT` в production.
- Не писать production Stripe secrets, не коммитить `.env`.
- Не начинать Phase 9 Player API или frontend.

## Формат ответа

- Markdown-файлы только в `docs/legal/` или `docs/roadmap/` если уместно (например `docs/legal/phase8-counsel-questionnaire-draft.md`), либо один consolidated doc.
- В конце: **Definition of Done для 8.1.1** — что именно я должен получить от человека-counsel, чтобы поставить `LEGAL_GO=GREEN`.

## Ограничение

Ты не юрист. Все выводы — "draft for counsel review", не legal advice.
```

---

## Golden prompts для следующих этапов (кратко)

| Этап | Однострочный фокус prompt |
|------|---------------------------|
| 8.1.2 | «Настрой staging env contract + Stripe test webhook на HTTPS; checklist из phase8.1 § 8.1.2; без prod keys.» |
| 8.1.3 | «Выполни staging smoke из phase8.1-go-live-hardening.md для pack_100/1000/10000; зафиксируй evidence для STAGING_CHECKOUT_SMOKE_GREEN.» |
| 8.1.4 | «Докажи STAGING_WEBHOOK_IDEMPOTENCY_GREEN: replay + CI tests/test_phase8_token_package_checkout.py.» |
| 8.1.5 | «Prod VPS: ONE_PROD_POLLER + STRIPE_PROD_CONFIG + WEBHOOK HTTPS; checkout flags still false.» |
| 8.1.6 | «Rollout flags по § Env rollout order; все gates GREEN; update current-program-status.» |

Полные golden prompts для 8.1.2+ можно добавить по запросу после закрытия 8.1.1.
