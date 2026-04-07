import os

from auth.none import get_auth_headers

# ECPay logistics integration API (legacy Form + MD5).
ECPAY_ENV = os.getenv("ECPAY_ENV", "stage").strip().lower()
if ECPAY_ENV not in {"stage", "prod"}:
    ECPAY_ENV = "stage"

BASE_URL = (
    "https://logistics.ecpay.com.tw"
    if ECPAY_ENV == "prod"
    else "https://logistics-stage.ecpay.com.tw"
)

# Legacy logistics endpoints used by this MVP.
ENDPOINTS = {
    "create_logistics_order": "/Express/Create",
    "query_logistics_order": "/Helper/QueryLogisticsTradeInfo/V5",
    "cancel_logistics_order": "/Express/CancelC2COrder",
}


def get_headers() -> dict:
    """Get request headers including auth."""
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "text/html",
    }
    headers.update(get_auth_headers())
    return headers


def get_url(endpoint_key: str, **kwargs) -> str:
    """Build full URL for an endpoint with path parameter substitution.

    Args:
        endpoint_key: Key from ENDPOINTS dict.
        **kwargs: Path parameters to substitute (e.g., item_id="123").

    Returns:
        Full URL string.

    Raises:
        KeyError: If endpoint_key not found in ENDPOINTS.
    """
    path = ENDPOINTS[endpoint_key]
    if kwargs:
        path = path.format(**kwargs)
    return f"{BASE_URL}{path}"
