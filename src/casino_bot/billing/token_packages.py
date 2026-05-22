"""Canonical token package catalog (Phase 8). No DB — fixed integer credits only."""

from __future__ import annotations

from dataclasses import dataclass

from casino_bot.services import token_amounts
from casino_bot.settings import settings

PACKAGE_IDS = ("pack_100", "pack_1000", "pack_10000")


@dataclass(frozen=True, slots=True)
class TokenPackage:
    package_id: str
    price_gbp: float
    visible_tokens: int
    delta_units: int


def _build_packages() -> dict[str, TokenPackage]:
    scale = settings.TOKEN_UNIT_SCALE
    catalog = (
        ("pack_100", settings.TOKEN_PACKAGE_100_PRICE_GBP, 100),
        ("pack_1000", settings.TOKEN_PACKAGE_1000_PRICE_GBP, 1_000),
        ("pack_10000", settings.TOKEN_PACKAGE_10000_PRICE_GBP, 10_000),
    )
    out: dict[str, TokenPackage] = {}
    for package_id, gbp, visible in catalog:
        out[package_id] = TokenPackage(
            package_id=package_id,
            price_gbp=gbp,
            visible_tokens=visible,
            delta_units=token_amounts.tokens_whole_to_units(visible, scale=scale),
        )
    return out


def get_package(package_id: str) -> TokenPackage:
    """Return package spec or raise ValueError for unknown id."""
    pkg = _build_packages().get(package_id)
    if pkg is None:
        raise ValueError(f"unknown package_id: {package_id}")
    return pkg


def is_valid_package_id(package_id: str) -> bool:
    return package_id in _build_packages()
