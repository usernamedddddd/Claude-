"""Price calculation. All amounts in integer cents."""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import config


@dataclass(frozen=True)
class PriceQuote:
    price_cents: int
    compare_at_cents: int | None
    unit_cost_cents: int          # product + shipping
    fee_cents: int                # payment processor fee at this price
    ad_cost_cents: int            # expected acquisition cost per order
    profit_cents: int             # price - cost - fee - ad cost
    margin: float                 # profit / price
    warnings: tuple[str, ...]


def payment_fee(price_cents: int) -> int:
    s = config.settings
    return round(price_cents * s.payment_fee_pct) + s.payment_fee_fixed


def charm(cents: int) -> int:
    """Round up to the next x.99 price point."""
    dollars = math.ceil((cents + 1) / 100)
    return dollars * 100 - 1


def quote(cost_cents: int, shipping_cents: int, competitor_price_cents: int | None = None,
          target_margin: float | None = None, ad_cost_cents: int | None = None) -> PriceQuote:
    """Lowest charm price that meets the target net margin after fees and ad cost.

    price * (1 - fee_pct - margin) = cost + shipping + ad + fixed_fee
    """
    if cost_cents < 0 or shipping_cents < 0:
        raise ValueError("costs must be non-negative")
    s = config.settings
    margin = s.target_margin if target_margin is None else target_margin
    ad = s.ad_cost_per_order if ad_cost_cents is None else ad_cost_cents
    denom = 1 - s.payment_fee_pct - margin
    if denom <= 0:
        raise ValueError("target margin plus fees must be below 100%")
    unit_cost = cost_cents + shipping_cents
    price = charm(math.ceil((unit_cost + ad + s.payment_fee_fixed) / denom))
    warnings: list[str] = []
    compare_at = None
    if competitor_price_cents:
        if price > competitor_price_cents * 1.15:
            warnings.append("price is >15% above the competitor reference; demand may suffer")
        elif price < competitor_price_cents:
            compare_at = competitor_price_cents
    fee = payment_fee(price)
    profit = price - unit_cost - fee - ad
    return PriceQuote(price, compare_at, unit_cost, fee, ad, profit, profit / price, tuple(warnings))


def breakeven_cpa(price_cents: int, unit_cost_cents: int) -> int:
    """Highest ad cost per order that still breaks even."""
    return price_cents - unit_cost_cents - payment_fee(price_cents)
