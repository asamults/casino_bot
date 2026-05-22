from __future__ import annotations

import hashlib
import hmac
import json
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from casino_bot.billing import token_packages
from casino_bot.core.database import get_db
from casino_bot.db.models import BillingWebhookEvent, LedgerEntry, TokenAccount, User
from casino_bot.main import app
from casino_bot.settings import settings


def _headers(user_id: int = 101) -> dict[str, str]:
    return {
        "x-user-id": str(user_id),
        "x-internal-token": settings.USER_API_INTERNAL_TOKEN,
    }


def _stripe_checkout_payload(
    event_id: str,
    *,
    user_id: int = 101,
    package_id: str = "pack_100",
    payment_status: str = "paid",
):
    return {
        "id": event_id,
        "type": "checkout.session.completed",
        "created": int(datetime.now(tz=UTC).timestamp()),
        "data": {
            "object": {
                "id": "cs_test_1",
                "customer": "cus_123",
                "payment_status": payment_status,
                "metadata": {
                    "user_id": str(user_id),
                    "package_id": package_id,
                },
            }
        },
    }


def _stripe_sig(secret: str, body: bytes) -> str:
    ts = str(int(datetime.now(tz=UTC).timestamp()))
    signed = f"{ts}.{body.decode('utf-8')}".encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return f"t={ts},v1={digest}"


@pytest.fixture
def phase8_client(sqlite_session, monkeypatch):
    monkeypatch.setattr(settings, "STRIPE_WEBHOOK_SECRET", "whsec_phase8_test")
    monkeypatch.setattr(settings, "BILLING_ENABLE_CHECKOUT", True)
    monkeypatch.setattr(settings, "BILLING_PROVIDER_PRIMARY", "stripe")
    monkeypatch.setattr(settings, "BILLING_ALLOWED_RETURN_HOSTS", ["example.com"])
    user = User(id=101, is_active=True, billing_customer_id="cus_123")
    sqlite_session.add(user)
    sqlite_session.add(TokenAccount(user_id=101, balance=0.0, balance_units=0))
    sqlite_session.commit()

    def override_get_db():
        yield sqlite_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, sqlite_session
    app.dependency_overrides.clear()


def test_package_registry_fixed_units():
    p = token_packages.get_package("pack_1000")
    assert p.delta_units == 1_000_000
    assert p.visible_tokens == 1_000
    with pytest.raises(ValueError):
        token_packages.get_package("pack_evil")


def test_checkout_disabled_rejected(phase8_client, monkeypatch):
    client, _ = phase8_client
    monkeypatch.setattr(settings, "BILLING_ENABLE_CHECKOUT", False)
    res = client.post(
        "/api/v1/billing/checkout/token-package",
        json={
            "package_id": "pack_100",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        },
        headers=_headers(),
    )
    assert res.status_code == 503
    assert res.json()["detail"]["code"] == "CHECKOUT_DISABLED"


def test_unknown_package_rejected(phase8_client):
    client, _ = phase8_client
    res = client.post(
        "/api/v1/billing/checkout/token-package",
        json={
            "package_id": "pack_999",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        },
        headers=_headers(),
    )
    assert res.status_code == 400
    assert res.json()["detail"]["code"] == "INVALID_PACKAGE_ID"


def test_valid_package_maps_to_fixed_units(phase8_client):
    client, _ = phase8_client
    res = client.post(
        "/api/v1/billing/checkout/token-package",
        json={
            "package_id": "pack_100",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        },
        headers=_headers(),
    )
    assert res.status_code == 200
    body = res.json()
    assert body["delta_units"] == 100_000
    assert body["package_id"] == "pack_100"
    assert "checkout_url" in body


def test_invalid_signature_rejected(phase8_client):
    client, _ = phase8_client
    raw = json.dumps(_stripe_checkout_payload("evt_sig")).encode("utf-8")
    res = client.post(
        "/api/v1/billing/webhooks/stripe",
        content=raw,
        headers={"stripe-signature": "t=1,v1=deadbeef"},
    )
    assert res.status_code == 401


def test_unpaid_checkout_does_not_credit(phase8_client):
    client, db = phase8_client
    payload = _stripe_checkout_payload("evt_unpaid", payment_status="unpaid")
    raw = json.dumps(payload).encode("utf-8")
    headers = {"stripe-signature": _stripe_sig(settings.STRIPE_WEBHOOK_SECRET, raw)}
    res = client.post("/api/v1/billing/webhooks/stripe", content=raw, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "ignored"
    acc = db.query(TokenAccount).filter_by(user_id=101).one()
    assert int(acc.balance_units) == 0


def test_paid_webhook_credits_once_and_idempotent(phase8_client):
    client, db = phase8_client
    payload = _stripe_checkout_payload("evt_paid_once")
    raw = json.dumps(payload).encode("utf-8")
    headers = {"stripe-signature": _stripe_sig(settings.STRIPE_WEBHOOK_SECRET, raw)}

    first = client.post("/api/v1/billing/webhooks/stripe", content=raw, headers=headers)
    assert first.status_code == 200
    assert first.json()["status"] == "processed"

    acc = db.query(TokenAccount).filter_by(user_id=101).one()
    assert int(acc.balance_units) == 100_000
    ledger = db.query(LedgerEntry).filter_by(user_id=101).all()
    assert len(ledger) == 1
    assert int(ledger[0].delta_units) == 100_000

    second = client.post(
        "/api/v1/billing/webhooks/stripe", content=raw, headers=headers
    )
    assert second.status_code == 200
    assert second.json()["status"] == "idempotent"

    acc2 = db.query(TokenAccount).filter_by(user_id=101).one()
    assert int(acc2.balance_units) == 100_000
    assert db.query(LedgerEntry).filter_by(user_id=101).count() == 1
    assert (
        db.query(BillingWebhookEvent)
        .filter_by(provider="stripe", external_event_id="evt_paid_once")
        .count()
        == 1
    )


def test_unknown_package_webhook_no_credit(phase8_client):
    client, db = phase8_client
    payload = _stripe_checkout_payload("evt_bad_pkg", package_id="pack_evil")
    raw = json.dumps(payload).encode("utf-8")
    headers = {"stripe-signature": _stripe_sig(settings.STRIPE_WEBHOOK_SECRET, raw)}
    res = client.post("/api/v1/billing/webhooks/stripe", content=raw, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "failed"
    assert int(db.query(TokenAccount).filter_by(user_id=101).one().balance_units) == 0
