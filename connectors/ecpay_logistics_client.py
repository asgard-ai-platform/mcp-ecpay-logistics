"""ECPay logistics client helpers for legacy Form + MD5 APIs."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import md5
import re
from typing import Any
from urllib.parse import quote_plus

import requests

from config.settings import ENDPOINTS, get_headers, get_url


class ECPayAPIError(Exception):
    """Raised when ECPay API returns HTTP or protocol errors."""

    def __init__(self, message: str, status_code: int = 0):
        self.message = message
        self.status_code = status_code
        super().__init__(f"[{status_code}] {message}")


@dataclass(frozen=True)
class ECPayCredentials:
    merchant_id: str
    hash_key: str
    hash_iv: str


def validate_merchant_trade_no(merchant_trade_no: str) -> None:
    """Validate MerchantTradeNo for common ECPay constraints."""
    if not merchant_trade_no:
        return
    if len(merchant_trade_no) > 20:
        raise ValueError("MerchantTradeNo must be 20 characters or less.")
    if not re.fullmatch(r"[A-Za-z0-9]+", merchant_trade_no):
        raise ValueError("MerchantTradeNo must be alphanumeric.")


def generate_check_mac_value(params: dict[str, Any], hash_key: str, hash_iv: str) -> str:
    """Generate CheckMacValue using ECPay legacy logistics rules."""
    filtered = {
        key: _to_str(value)
        for key, value in params.items()
        if key != "CheckMacValue" and value is not None
    }
    sorted_items = sorted(filtered.items(), key=lambda item: item[0].lower())
    joined = "&".join(f"{key}={value}" for key, value in sorted_items)
    wrapped = f"HashKey={hash_key}&{joined}&HashIV={hash_iv}"
    encoded = quote_plus(wrapped, safe="").lower()
    return md5(encoded.encode("utf-8")).hexdigest().upper()


def parse_kv_response(body: str) -> dict[str, str]:
    """Parse ECPay's text/plain response (key=value&key2=value2)."""
    text = (body or "").strip()
    if not text:
        raise ECPayAPIError("Empty response body from ECPay.")

    if "=" not in text:
        return {"raw": text}

    result: dict[str, str] = {}
    for index, pair in enumerate(text.split("&")):
        if not pair:
            continue
        if "=" not in pair:
            raise ECPayAPIError(f"Malformed key-value pair in response: {pair}")
        key, value = pair.split("=", 1)
        if index == 0 and "|" in key:
            _, key = key.split("|", 1)
        result[key] = value

    result["raw"] = text
    return result


def post_form(endpoint_key: str, payload: dict[str, Any], timeout: int = 30) -> str:
    """POST form-urlencoded payload and return raw text body."""
    if endpoint_key not in ENDPOINTS:
        raise KeyError(f"Unknown endpoint key: {endpoint_key}")

    url = get_url(endpoint_key)
    headers = get_headers()
    try:
        response = requests.post(url, data=payload, headers=headers, timeout=timeout)
    except requests.RequestException as exc:
        raise ECPayAPIError(f"Request to ECPay failed: {exc}") from exc

    if response.status_code >= 400:
        raise ECPayAPIError(
            message=f"HTTP error from ECPay: {response.text[:300]}",
            status_code=response.status_code,
        )
    return response.text


def build_signed_payload(
    endpoint_key: str,
    credentials: ECPayCredentials,
    payload: dict[str, Any],
) -> dict[str, str]:
    """Build payload with MerchantID and CheckMacValue."""
    signed = dict(payload)
    signed["MerchantID"] = credentials.merchant_id
    if endpoint_key == "query_logistics_order" and "TimeStamp" not in signed:
        raise ValueError("TimeStamp is required for query_logistics_order.")

    signed["CheckMacValue"] = generate_check_mac_value(
        signed, hash_key=credentials.hash_key, hash_iv=credentials.hash_iv
    )
    return {key: _to_str(value) for key, value in signed.items() if value is not None}


def _to_str(value: Any) -> str:
    if isinstance(value, bool):
        return "Y" if value else "N"
    return str(value)
