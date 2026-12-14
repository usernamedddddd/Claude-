import datetime as dt

import pytest

from dropship import pricing, scoring, security
from dropship.suppliers.base import SupplierError
from dropship.suppliers.csv_feed import parse


def test_quote_meets_target_margin_after_fees_and_ads():
    q = pricing.quote(cost_cents=500, shipping_cents=300)
    assert q.price_cents % 100 == 99
    assert q.margin >= 0.20
    assert q.profit_cents == q.price_cents - 800 - q.fee_cents - q.ad_cost_cents


def test_quote_flags_price_above_competitor_and_sets_compare_at_below():
    assert any("competitor" in w for w in pricing.quote(500, 300, competitor_price_cents=1000).warnings)
    q = pricing.quote(100, 100, competitor_price_cents=99999, ad_cost_cents=0)
    assert q.compare_at_cents == 99999


def test_quote_rejects_impossible_margin():
    with pytest.raises(ValueError):
        pricing.quote(100, 0, target_margin=0.99)


def test_better_product_scores_higher_and_missing_inputs_reported():
    good = {"title": "Lick mat", "category": "pet", "cost_cents": 140, "shipping_cents": 150, "shipping_days": 6,
            "stock": 500, "demand_signal": 800, "competitor_count": 50}
    bad = {**good, "cost_cents": 2500, "shipping_days": 25, "competitor_count": 5000, "category": "apparel"}
    g, b = scoring.score_product(good, 0.9), scoring.score_product(bad, 0.4)
    assert g.score > b.score
    assert "saturated" in b.flags and "slow-shipping" in b.flags
    unknown = scoring.score_product({"title": "x", "cost_cents": 100})
    assert set(unknown.missing) == {"demand_signal", "competitor_count"}


def test_pricing_far_above_market_lowers_score():
    base = {"title": "x", "category": "pet", "cost_cents": 200, "shipping_cents": 150, "demand_signal": 800,
            "competitor_count": 100}
    cheap_market = scoring.score_product({**base, "competitor_price_cents": 1299})
    fair_market = scoring.score_product({**base, "competitor_price_cents": 3499})
    assert "priced-far-above-market" in cheap_market.flags
    assert fair_market.score > cheap_market.score


def test_unprofitable_product_is_capped():
    r = scoring.score_product({"title": "x", "cost_cents": 100, "shipping_cents": 0, "demand_signal": 10_000,
                               "competitor_count": 0}, 1.0)
    assert r.quote.profit_cents > 0  # pricing always targets a profit
    assert r.score <= 100


def test_seasonal_and_trend():
    assert scoring.seasonal_flags("Christmas Dog Bandana", 11) == ["seasonal:christmas:in-season"]
    assert scoring.seasonal_flags("Christmas Dog Bandana", 6) == ["seasonal:christmas:off-season"]
    assert scoring.seasonal_flags("Winter heated pad", 12)[0].endswith("in-season")  # wraps year end
    assert scoring.trend_slope([10, 20, 30]) > 0 > scoring.trend_slope([30, 20, 10])
    assert scoring.trend_slope([1, 2]) is None
    rising = scoring.score_product({"title": "x", "cost_cents": 100}, demand_history=[10, 20, 40, 80],
                                   today=dt.date(2026, 6, 1))
    assert "rising" in rising.flags


def test_csv_parse_validates():
    rows = parse("external_id,title,cost,shipping_days\nA1,Thing,$3.50,7\n")
    assert rows[0].cost_cents == 350 and rows[0].shipping_days == 7
    with pytest.raises(SupplierError, match="columns"):
        parse("id,title\n1,x\n")
    with pytest.raises(SupplierError, match="line 2"):
        parse("external_id,title,cost\nA1,Thing,abc\n")
    with pytest.raises(SupplierError, match="negative"):
        parse("external_id,title,cost\nA1,Thing,-1\n")


def test_password_hashing():
    h = security.hash_password("long enough pw")
    assert security.verify_password("long enough pw", h)
    assert not security.verify_password("wrong password", h)
    assert not security.verify_password("x", "garbage")
    with pytest.raises(ValueError):
        security.hash_password("short")


def test_vault_roundtrip_and_never_plaintext(conn, monkeypatch):
    security.set_credential(conn, "CJ_API_KEY", "secret-value", "test")
    raw = conn.execute("SELECT ciphertext FROM credentials").fetchone()[0]
    assert b"secret-value" not in raw
    assert security.get_credential(conn, "CJ_API_KEY") == "secret-value"
    audit = conn.execute("SELECT detail FROM audit_log WHERE action='credential.set'").fetchone()[0]
    assert audit is None or "secret-value" not in audit
    monkeypatch.setattr(security.config.settings, "secret_key", "")
    with pytest.raises(security.VaultError):
        security.get_credential(conn, "CJ_API_KEY")


def test_rate_limiter():
    rl = security.RateLimiter(2, 60)
    assert rl.allow("a") and rl.allow("a") and not rl.allow("a")
    assert rl.allow("b")
