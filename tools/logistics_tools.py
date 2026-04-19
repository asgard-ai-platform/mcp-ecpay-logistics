"""MCP tools for ECPay logistics (legacy Form + MD5 APIs)."""

from __future__ import annotations

import os
from typing import Any

from pydantic import Field
from pydantic.fields import FieldInfo

from app import mcp
from connectors.ecpay_logistics_client import (
    ECPayAPIError,
    ECPayCredentials,
    build_signed_payload,
    parse_kv_response,
    post_form,
    validate_merchant_trade_no,
)


def _credentials_from_env() -> ECPayCredentials:
    merchant_id = os.getenv("ECPAY_MERCHANT_ID", "").strip()
    hash_key = os.getenv("ECPAY_HASH_KEY", "").strip()
    hash_iv = os.getenv("ECPAY_HASH_IV", "").strip()

    missing = []
    if not merchant_id:
        missing.append("ECPAY_MERCHANT_ID")
    if not hash_key:
        missing.append("ECPAY_HASH_KEY")
    if not hash_iv:
        missing.append("ECPAY_HASH_IV")
    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

    return ECPayCredentials(merchant_id=merchant_id, hash_key=hash_key, hash_iv=hash_iv)


def _resolve_arg(value: Any, default: Any = "") -> Any:
    if isinstance(value, FieldInfo):
        if value.default is not None and value.default is not ...:
            return value.default
        return default
    return value


def _validate_create_payload(payload: dict[str, Any]) -> None:
    logistics_type = str(payload.get("LogisticsType", "")).strip().upper()
    logistics_subtype = str(payload.get("LogisticsSubType", "")).strip().upper()

    required_fields = [
        "MerchantTradeDate",
        "LogisticsType",
        "LogisticsSubType",
        "GoodsAmount",
        "SenderName",
        "ReceiverName",
        "ServerReplyURL",
    ]

    if logistics_type == "CVS":
        required_fields.append("ReceiverStoreID")

    c2c_sender_cell_phone_required = {"UNIMARTC2C", "HILIFEC2C", "OKMARTC2C"}
    if logistics_subtype in c2c_sender_cell_phone_required:
        required_fields.append("SenderCellPhone")

    if logistics_subtype.endswith("C2C"):
        required_fields.append("ReceiverCellPhone")

    missing = [field for field in required_fields if not str(payload.get(field, "")).strip()]
    if missing:
        raise ValueError(f"Missing required create_logistics_order fields: {', '.join(missing)}")


@mcp.tool()
def create_logistics_order(
    payload: dict[str, Any] = Field(
        description=(
            "ECPay create-order parameters excluding MerchantID/CheckMacValue. "
            "Example keys include MerchantTradeNo, MerchantTradeDate, LogisticsType, "
            "LogisticsSubType, GoodsAmount, GoodsName, SenderName, SenderCellPhone, "
            "ReceiverName, ReceiverCellPhone, ReceiverStoreID, ServerReplyURL."
        )
    ),
) -> dict[str, Any]:
    """Create an ECPay logistics order with signed legacy payload."""
    try:
        credentials = _credentials_from_env()
        validate_merchant_trade_no(str(payload.get("MerchantTradeNo", "")))
        _validate_create_payload(payload)
        signed_payload = build_signed_payload("create_logistics_order", credentials, payload)
        raw = post_form("create_logistics_order", signed_payload)
        parsed = parse_kv_response(raw)
        return {
            "ok": bool(parsed.get("AllPayLogisticsID")) or str(parsed.get("RtnCode", "")) in {"1", "300"},
            "endpoint": "create_logistics_order",
            "rtn_code": parsed.get("RtnCode"),
            "rtn_msg": parsed.get("RtnMsg"),
            "allpay_logistics_id": parsed.get("AllPayLogisticsID"),
            "merchant_trade_no": parsed.get("MerchantTradeNo"),
            "data": parsed,
        }
    except (ValueError, ECPayAPIError) as exc:
        return {"ok": False, "endpoint": "create_logistics_order", "error": str(exc)}


@mcp.tool()
def query_logistics_order(
    merchant_trade_no: str = Field(
        default="",
        description="MerchantTradeNo (alphanumeric <=20). Provide this or allpay_logistics_id.",
    ),
    allpay_logistics_id: str = Field(
        default="",
        description="ECPay logistics transaction ID. Provide this or merchant_trade_no.",
    ),
    timestamp: int = Field(
        description="Unix timestamp seconds, valid in ECPay verification window."
    ),
) -> dict[str, Any]:
    """Query an ECPay logistics order by MerchantTradeNo or AllPayLogisticsID."""
    try:
        merchant_trade_no = str(_resolve_arg(merchant_trade_no, "")).strip()
        allpay_logistics_id = str(_resolve_arg(allpay_logistics_id, "")).strip()
        timestamp = int(_resolve_arg(timestamp))

        if not merchant_trade_no and not allpay_logistics_id:
            raise ValueError("Either merchant_trade_no or allpay_logistics_id is required.")

        if merchant_trade_no:
            validate_merchant_trade_no(merchant_trade_no)

        credentials = _credentials_from_env()
        payload = {
            "MerchantTradeNo": merchant_trade_no or None,
            "AllPayLogisticsID": allpay_logistics_id or None,
            "TimeStamp": timestamp,
        }
        signed_payload = build_signed_payload("query_logistics_order", credentials, payload)
        raw = post_form("query_logistics_order", signed_payload)
        parsed = parse_kv_response(raw)
        return {
            "ok": "LogisticsStatus" in parsed,
            "endpoint": "query_logistics_order",
            "logistics_status": parsed.get("LogisticsStatus"),
            "allpay_logistics_id": parsed.get("AllPayLogisticsID"),
            "merchant_trade_no": parsed.get("MerchantTradeNo"),
            "shipment_no": parsed.get("ShipmentNo"),
            "cvs_payment_no": parsed.get("CVSPaymentNo"),
            "cvs_validation_no": parsed.get("CVSValidationNo"),
            "data": parsed,
        }
    except (ValueError, ECPayAPIError) as exc:
        return {"ok": False, "endpoint": "query_logistics_order", "error": str(exc)}


@mcp.tool()
def cancel_logistics_order(
    allpay_logistics_id: str = Field(description="ECPay AllPayLogisticsID."),
    cvs_payment_no: str = Field(description="ECPay CVSPaymentNo."),
    cvs_validation_no: str = Field(description="ECPay CVSValidationNo."),
) -> dict[str, Any]:
    """Cancel ECPay C2C logistics order."""
    try:
        credentials = _credentials_from_env()
        payload = {
            "AllPayLogisticsID": allpay_logistics_id,
            "CVSPaymentNo": cvs_payment_no,
            "CVSValidationNo": cvs_validation_no,
        }
        signed_payload = build_signed_payload("cancel_logistics_order", credentials, payload)
        raw = post_form("cancel_logistics_order", signed_payload)
        ok = raw.strip() == "1|OK"
        return {
            "ok": ok,
            "endpoint": "cancel_logistics_order",
            "result": raw.strip(),
            "allpay_logistics_id": allpay_logistics_id,
        }
    except (ValueError, ECPayAPIError) as exc:
        return {"ok": False, "endpoint": "cancel_logistics_order", "error": str(exc)}
