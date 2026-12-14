"""Supplier adapter interface. Adapters return plain dicts so storage stays decoupled."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


class SupplierError(RuntimeError):
    pass


class NotConfigured(SupplierError):
    """Raised when an adapter lacks credentials. Callers must surface this, not hide it."""


@dataclass
class SupplierProduct:
    external_id: str
    title: str
    cost_cents: int
    variant_id: str | None = None
    category: str = "general"
    image_url: str | None = None
    shipping_cents: int = 0
    shipping_days: int = 12
    stock: int | None = None
    demand_signal: float | None = None
    competitor_count: int | None = None
    competitor_price_cents: int | None = None
    weight_g: int | None = None
    description: str | None = None


@dataclass
class OrderLine:
    variant_id: str
    quantity: int


@dataclass
class SupplierOrderRequest:
    order_number: str
    lines: list[OrderLine]
    ship_name: str
    ship_line1: str
    ship_city: str
    ship_postal: str
    ship_country: str
    ship_line2: str = ""
    ship_region: str = ""
    ship_phone: str = ""
    email: str = ""
    extra: dict = field(default_factory=dict)


@dataclass
class SupplierOrderResult:
    supplier_order_ref: str
    status: str
    raw: dict = field(default_factory=dict)


@dataclass
class TrackingInfo:
    tracking_number: str | None
    carrier: str | None
    status: str | None  # e.g. "in_transit", "delivered"
    raw: dict = field(default_factory=dict)


class SupplierAdapter(Protocol):
    platform: str
    can_order: bool

    def search(self, keyword: str, page: int = 1, size: int = 20) -> list[SupplierProduct]: ...
    def refresh(self, external_id: str, variant_id: str | None) -> SupplierProduct: ...
    def stock(self, variant_id: str) -> int | None: ...
    def create_order(self, req: SupplierOrderRequest) -> SupplierOrderResult: ...
    def tracking(self, supplier_order_ref: str) -> TrackingInfo: ...
