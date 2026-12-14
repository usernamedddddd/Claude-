"""CJdropshipping Open API v2 adapter.

Docs: https://developers.cjdropshipping.com/en/api/api2/
Auth: POST authentication/getAccessToken {"apiKey": ...} -> data.accessToken
(valid ~180 days per CJ docs); later calls send header CJ-Access-Token.
Envelope: {"code": 200, "result": true, "message": ..., "data": ...}.

VERIFY BEFORE GOING LIVE: the docs host was unreachable from the build
environment, so the paths below come from CJ's public docs as remembered and
search-result excerpts (auth, createOrderV2, order list/detail confirmed by
search). They live in PATHS so a correction is a one-line change, and
`dropship cj-check` exercises auth + search against your account read-only.
Orders use payType=3 ("create only"): the order is created in CJ but NOT paid;
paying it from your CJ balance stays a human step in the CJ dashboard.
"""
from __future__ import annotations

import time
from decimal import Decimal

import httpx

from .base import (NotConfigured, SupplierError, SupplierOrderRequest, SupplierOrderResult,
                   SupplierProduct, TrackingInfo)

BASE_URL = "https://developers.cjdropshipping.com/api2.0/v1/"
PATHS = {
    "token": "authentication/getAccessToken",
    "search": "product/listV2",          # params: keyWord, page, size
    "product": "product/query",          # params: pid
    "stock": "product/stock/queryByVid", # params: vid
    "freight": "logistic/freightCalculate",
    "create_order": "shopping/order/createOrderV2",
    "order_detail": "shopping/order/getOrderDetail",  # params: orderId
    "tracking": "logistic/trackInfo",    # params: trackNumber
}


def _cents(v) -> int:
    if v in (None, ""):
        return 0
    # CJ sometimes returns ranges like "3.10 -- 4.20"; take the low end.
    s = str(v).split("--")[0].strip()
    return int((Decimal(s) * 100).to_integral_value())


class CJAdapter:
    platform = "cjdropshipping"
    can_order = True
    min_interval_s = 1.05  # CJ throttles per account (~1 req/s on base tiers)

    def __init__(self, api_key: str | None, *, ship_to: str = "US", from_country: str = "CN",
                 logistic_name: str = "CJPacket Ordinary", transport: httpx.BaseTransport | None = None):
        if not api_key:
            raise NotConfigured("CJ_API_KEY is not set (Settings > Credentials or env)")
        self._key = api_key
        self.ship_to, self.from_country, self.logistic = ship_to, from_country, logistic_name
        self._http = httpx.Client(base_url=BASE_URL, timeout=30, transport=transport)
        self._token: str | None = None
        self._last_call = 0.0

    def _throttle(self) -> None:
        wait = self.min_interval_s - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        self._last_call = time.monotonic()

    def _call(self, method: str, key: str, *, params=None, json=None, auth=True):
        self._throttle()
        headers = {}
        if auth:
            headers["CJ-Access-Token"] = self._access_token()
        try:
            r = self._http.request(method, PATHS[key], params=params, json=json, headers=headers)
        except httpx.HTTPError as e:
            raise SupplierError(f"CJ {key}: network error {e}") from e
        if r.status_code != 200:
            raise SupplierError(f"CJ {key}: HTTP {r.status_code} {r.text[:200]}")
        body = r.json()
        if not body.get("result") or body.get("code") != 200:
            raise SupplierError(f"CJ {key}: {body.get('code')} {body.get('message')}")
        return body.get("data")

    def _access_token(self) -> str:
        if not self._token:
            data = self._call("POST", "token", json={"apiKey": self._key}, auth=False)
            self._token = (data or {}).get("accessToken")
            if not self._token:
                raise SupplierError("CJ auth returned no accessToken")
        return self._token

    def _to_product(self, d: dict) -> SupplierProduct:
        return SupplierProduct(
            external_id=str(d.get("pid") or d.get("id")),
            variant_id=d.get("vid"),
            title=(d.get("productNameEn") or d.get("nameEn") or "").strip()[:200],
            cost_cents=_cents(d.get("sellPrice") or d.get("variantSellPrice")),
            category=(d.get("categoryName") or "general").lower(),
            image_url=d.get("productImage") or d.get("bigImage"),
            competitor_count=d.get("listedNum"),
            weight_g=int(float(d["productWeight"])) if str(d.get("productWeight", "")).replace(".", "", 1).isdigit() else None,
            description=d.get("description"),
        )

    def search(self, keyword: str, page: int = 1, size: int = 20) -> list[SupplierProduct]:
        data = self._call("GET", "search", params={"keyWord": keyword, "page": page, "size": size}) or {}
        items = data.get("content") or data.get("list") or []
        # listV2 nests product lists per content block; flatten either shape.
        flat = []
        for it in items:
            flat.extend(it.get("productList", [it]) if isinstance(it, dict) else [])
        return [self._to_product(d) for d in flat if d.get("pid") or d.get("id")]

    def refresh(self, external_id: str, variant_id: str | None = None) -> SupplierProduct:
        d = self._call("GET", "product", params={"pid": external_id}) or {}
        p = self._to_product(d)
        variants = d.get("variants") or []
        v = next((x for x in variants if x.get("vid") == variant_id), variants[0] if variants else None)
        if v:
            p.variant_id = v.get("vid")
            p.cost_cents = _cents(v.get("variantSellPrice")) or p.cost_cents
        if p.variant_id:
            p.stock = self.stock(p.variant_id)
            p.shipping_cents, p.shipping_days = self.freight(p.variant_id)
        return p

    def stock(self, variant_id: str) -> int | None:
        data = self._call("GET", "stock", params={"vid": variant_id}) or []
        rows = data if isinstance(data, list) else [data]
        total = sum(int(r.get("storageNum") or r.get("totalInventoryNum") or 0) for r in rows)
        return total if rows else None

    def freight(self, variant_id: str, quantity: int = 1) -> tuple[int, int]:
        data = self._call("POST", "freight", json={
            "startCountryCode": self.from_country, "endCountryCode": self.ship_to,
            "products": [{"quantity": quantity, "vid": variant_id}],
        }) or []
        opts = [o for o in data if o.get("logisticName") == self.logistic] or data
        if not opts:
            raise SupplierError("CJ returned no shipping options")
        best = min(opts, key=lambda o: float(o.get("logisticPrice") or 1e9))
        aging = str(best.get("logisticAging") or "12").split("-")[-1].strip()
        return _cents(best.get("logisticPrice")), int(aging) if aging.isdigit() else 12

    def create_order(self, req: SupplierOrderRequest) -> SupplierOrderResult:
        body = {
            "orderNumber": req.order_number,  # our number: CJ rejects duplicates, a second guard
            "shippingCountryCode": req.ship_country,
            "shippingProvince": req.ship_region,
            "shippingCity": req.ship_city,
            "shippingAddress": req.ship_line1,
            "shippingAddress2": req.ship_line2,
            "shippingZip": req.ship_postal,
            "shippingCustomerName": req.ship_name,
            "shippingPhone": req.ship_phone,
            "email": req.email,
            "fromCountryCode": self.from_country,
            "logisticName": self.logistic,
            "payType": 3,  # create only; payment stays manual in CJ
            "products": [{"vid": l.variant_id, "quantity": l.quantity} for l in req.lines],
        }
        data = self._call("POST", "create_order", json=body) or {}
        ref = data.get("orderId") if isinstance(data, dict) else data
        if not ref:
            raise SupplierError("CJ createOrderV2 returned no orderId")
        return SupplierOrderResult(str(ref), "created_unpaid", data if isinstance(data, dict) else {"orderId": data})

    def tracking(self, supplier_order_ref: str) -> TrackingInfo:
        d = self._call("GET", "order_detail", params={"orderId": supplier_order_ref}) or {}
        num = d.get("trackNumber")
        status = None
        if num:
            t = self._call("GET", "tracking", params={"trackNumber": num}) or []
            t = t[0] if isinstance(t, list) and t else (t or {})
            status = "delivered" if str(t.get("deliveryStatus", "")).lower() in {"delivered", "4"} else "in_transit"
        return TrackingInfo(num, d.get("logisticName"), status, d)
