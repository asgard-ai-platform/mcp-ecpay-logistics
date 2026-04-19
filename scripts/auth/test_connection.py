#!/usr/bin/env python3
"""Test API connection and validate credentials.

Verifies that environment variables are set and the API is reachable.

Usage:
    python scripts/auth/test_connection.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config.settings import get_headers, get_url, BASE_URL
from connectors.ecpay_logistics_client import generate_check_mac_value


def interpret_response(status_code: int, body: str) -> tuple[bool, str]:
    text = (body or "").strip()
    if status_code == 200 and text:
        return True, "Connection successful."
    if status_code in {500, 400} and ("找不到訂單" in text or "AllPayLogisticsID和MerchantTradeNo只能二擇一" in text):
        return True, f"API reachable; received business-level response: {text}"
    if status_code == 401:
        return False, "Authentication failed. Check your credentials."
    if status_code == 403:
        return False, "Access forbidden. Check your permissions/scopes."
    return False, f"Unexpected status code {status_code}: {text[:300]}"


def check_env_vars():
    """Check that required environment variables are set."""
    print("Checking environment variables...")

    required_vars = [
        "ECPAY_MERCHANT_ID",
        "ECPAY_HASH_KEY",
        "ECPAY_HASH_IV",
    ]

    missing = [var for var in required_vars if not os.environ.get(var)]

    if missing:
        print(f"  FAIL: Missing environment variables:")
        for var in missing:
            print(f"    - {var}")
        return False

    print("  OK: All required environment variables are set.")
    return True


def check_connection():
    """Test API connectivity with a simple request."""
    import requests

    print(f"\nTesting connection to {BASE_URL}...")

    try:
        headers = get_headers()
        url = get_url("query_logistics_order")
        payload = {
            "MerchantID": os.environ["ECPAY_MERCHANT_ID"],
            "MerchantTradeNo": "MCPTEST000000000001",
            "TimeStamp": int(time.time()),
        }
        payload["CheckMacValue"] = generate_check_mac_value(
            payload,
            hash_key=os.environ["ECPAY_HASH_KEY"],
            hash_iv=os.environ["ECPAY_HASH_IV"],
        )
        response = requests.post(url, headers=headers, data=payload, timeout=15)

        print(f"  Status: {response.status_code}")
        ok, message = interpret_response(response.status_code, response.text)
        if ok:
            print(f"  OK: {message}")
            return True

        print(f"  FAIL: {message}")
        return False

    except requests.exceptions.ConnectionError:
        print(f"  FAIL: Cannot connect to {BASE_URL}")
        return False
    except requests.exceptions.Timeout:
        print(f"  FAIL: Connection timed out.")
        return False
    except Exception as e:
        print(f"  FAIL: {e}")
        return False


def main():
    print("=" * 50)
    print("MCP Server — Connection Test")
    print("=" * 50)

    env_ok = check_env_vars()
    if not env_ok:
        print("\nFix the missing environment variables and try again.")
        sys.exit(1)

    conn_ok = check_connection()
    if not conn_ok:
        print("\nConnection test failed.")
        sys.exit(1)

    print("\nAll checks passed. Ready to use.")


if __name__ == "__main__":
    main()
