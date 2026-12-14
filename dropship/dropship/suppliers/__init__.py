"""Supplier registry.

Implemented: CJdropshipping (API: search, refresh, stock, freight, create order, tracking)
and CSV/feed import (any supplier that exports CSV; manual fulfilment).
Not implemented: AliExpress and Alibaba APIs. Both need an approved app on their
open platforms (AliExpress Dropshipping API, Alibaba.com Open Platform). Until
you have app keys, import their CSV exports through the CSV adapter.
"""
from __future__ import annotations

import sqlite3

from .. import security
from .base import NotConfigured, SupplierError  # noqa: F401
from .cj import CJAdapter

PLATFORMS = {
    "cjdropshipping": {"api": True, "credential": "CJ_API_KEY"},
    "csv": {"api": False, "credential": None},
    "aliexpress": {"api": False, "credential": None,
                   "note": "API needs an approved AliExpress Open Platform app; use CSV import"},
    "alibaba": {"api": False, "credential": None,
                "note": "API needs an approved Alibaba.com Open Platform app; use CSV import"},
    "manual": {"api": False, "credential": None},
}


def adapter_for(conn: sqlite3.Connection, platform: str):
    """Return an API adapter, or None for suppliers fulfilled manually."""
    if platform == "cjdropshipping":
        return CJAdapter(security.get_credential(conn, "CJ_API_KEY"))
    if platform in PLATFORMS:
        return None
    raise SupplierError(f"unknown platform {platform}")
