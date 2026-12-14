"""Import products from a supplier's CSV export or product feed.

Most supplier portals (AliExpress, Alibaba, CJ, Spocket, wholesalers) can export
CSV. This adapter reads it; it cannot place orders, so orders from CSV-sourced
products are fulfilled manually and the operator records the supplier order ref.
"""
from __future__ import annotations

import csv
import io
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .base import NotConfigured, SupplierError, SupplierProduct

REQUIRED = {"external_id", "title", "cost"}


def _cents(v: str | None, field: str, line: int) -> int | None:
    if v is None or v.strip() == "":
        return None
    try:
        d = Decimal(v.strip().lstrip("$"))
    except InvalidOperation as e:
        raise SupplierError(f"line {line}: {field} is not a number: {v!r}") from e
    if d < 0:
        raise SupplierError(f"line {line}: {field} is negative")
    return int((d * 100).to_integral_value())


def _num(v: str | None, cast, field: str, line: int):
    if v is None or v.strip() == "":
        return None
    try:
        return cast(v.strip())
    except ValueError as e:
        raise SupplierError(f"line {line}: {field} is not a number: {v!r}") from e


def parse(text: str) -> list[SupplierProduct]:
    """Columns: external_id,title,cost (required); variant_id,category,image_url,
    shipping_cost,shipping_days,stock,demand_signal,competitor_count,competitor_price,
    weight_g,description (optional). Prices in dollars."""
    reader = csv.DictReader(io.StringIO(text))
    cols = {c.strip() for c in (reader.fieldnames or [])}
    if not REQUIRED <= cols:
        raise SupplierError(f"CSV needs columns {sorted(REQUIRED)}; got {sorted(cols)}")
    out = []
    for i, r in enumerate(reader, start=2):
        r = {k.strip(): (v or "") for k, v in r.items() if k}
        if not r["external_id"].strip() or not r["title"].strip():
            raise SupplierError(f"line {i}: external_id and title are required")
        out.append(SupplierProduct(
            external_id=r["external_id"].strip(),
            variant_id=r.get("variant_id", "").strip() or None,
            title=r["title"].strip()[:200],
            cost_cents=_cents(r["cost"], "cost", i) or 0,
            category=(r.get("category") or "general").strip().lower() or "general",
            image_url=r.get("image_url", "").strip() or None,
            shipping_cents=_cents(r.get("shipping_cost"), "shipping_cost", i) or 0,
            shipping_days=_num(r.get("shipping_days"), int, "shipping_days", i) or 12,
            stock=_num(r.get("stock"), int, "stock", i),
            demand_signal=_num(r.get("demand_signal"), float, "demand_signal", i),
            competitor_count=_num(r.get("competitor_count"), int, "competitor_count", i),
            competitor_price_cents=_cents(r.get("competitor_price"), "competitor_price", i),
            weight_g=_num(r.get("weight_g"), int, "weight_g", i),
            description=r.get("description", "").strip() or None,
        ))
    return out


class CsvFeedAdapter:
    platform = "csv"
    can_order = False

    def __init__(self, path: str | Path | None = None, text: str | None = None):
        self._products = parse(text if text is not None else Path(path).read_text(encoding="utf-8-sig"))

    def search(self, keyword: str = "", page: int = 1, size: int = 1000) -> list[SupplierProduct]:
        k = keyword.lower()
        hits = [p for p in self._products if k in p.title.lower() or k in p.category]
        return hits[(page - 1) * size: page * size]

    def refresh(self, external_id, variant_id=None) -> SupplierProduct:
        for p in self._products:
            if p.external_id == external_id and p.variant_id == variant_id:
                return p
        raise SupplierError(f"{external_id} not in feed")

    def stock(self, variant_id: str):
        return next((p.stock for p in self._products if p.variant_id == variant_id), None)

    def create_order(self, req):
        raise NotConfigured("CSV feeds cannot place orders; fulfil manually and record the supplier order ref")

    def tracking(self, ref):
        raise NotConfigured("CSV feeds have no tracking API; enter tracking manually")
