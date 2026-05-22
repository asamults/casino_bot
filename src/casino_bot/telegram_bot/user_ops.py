"""DB helpers for the Telegram adapter (sync; used from async handlers via threads)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from casino_bot.db.models import TokenAccount, User
from casino_bot.services import economy_service, token_amounts
from casino_bot.services.billing_service import create_token_package_checkout_session
from casino_bot.settings import settings
from casino_bot.telegram_bot.texts import BALANCE_UNAVAILABLE

_TELEGRAM_ACTOR = "telegram_bot"


def get_user_by_telegram_id(db: Session, telegram_user_id: int) -> User | None:
    return db.query(User).filter(User.telegram_user_id == telegram_user_id).first()


def ensure_telegram_user(db: Session, *, telegram_user_id: int) -> User:
    """Return existing row or create ``User`` (and empty token wallet) atomically."""
    user = get_user_by_telegram_id(db, telegram_user_id)
    if user is not None:
        return user
    return economy_service.create_user(
        db,
        actor=_TELEGRAM_ACTOR,
        telegram_user_id=telegram_user_id,
    )


def resolve_balance_reply(db: Session, *, user_id: int) -> str:
    """Return a balance line or a safe unavailable message (never raises)."""
    acc = db.query(TokenAccount).filter(TokenAccount.user_id == user_id).first()
    if acc is None:
        return BALANCE_UNAVAILABLE
    line = token_amounts.format_balance_message_units(
        int(acc.balance_units), scale=settings.TOKEN_UNIT_SCALE
    )
    cta = _token_package_checkout_cta(db, user_id=user_id)
    if cta:
        return f"{line}\n\n{cta}"
    return line


def _token_package_checkout_cta(db: Session, *, user_id: int) -> str | None:
    if not settings.BILLING_ENABLE_CHECKOUT:
        return None
    success = (settings.BILLING_TOKEN_PACKAGE_SUCCESS_URL or "").strip()
    cancel = (settings.BILLING_TOKEN_PACKAGE_CANCEL_URL or "").strip()
    if not success or not cancel:
        return None
    try:
        result = create_token_package_checkout_session(
            db,
            user_id=user_id,
            package_id="pack_100",
            success_url=success,
            cancel_url=cancel,
        )
        url = result.get("checkout_url") or ""
        if not url:
            return None
        return f"Buy tokens (100 pack): {url}"
    except Exception:
        db.rollback()
        return None
