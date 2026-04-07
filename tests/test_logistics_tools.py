"""Unit tests for logistics MCP tools."""

import os
import unittest

from tools.logistics_tools import query_logistics_order


class TestLogisticsTools(unittest.TestCase):
    def test_query_requires_identifier(self) -> None:
        result = query_logistics_order(
            merchant_trade_no="",
            allpay_logistics_id="",
            timestamp=1712467200,
        )
        self.assertFalse(result["ok"])
        self.assertIn("required", result["error"].lower())

    def test_query_validates_trade_no(self) -> None:
        os.environ["ECPAY_MERCHANT_ID"] = "2000132"
        os.environ["ECPAY_HASH_KEY"] = "5294y06JbISpM5x9"
        os.environ["ECPAY_HASH_IV"] = "v77hoKGq4kWxNNIS"
        result = query_logistics_order(
            merchant_trade_no="INVALID-CHARS",
            allpay_logistics_id="",
            timestamp=1712467200,
        )
        self.assertFalse(result["ok"])
        self.assertIn("alphanumeric", result["error"].lower())


if __name__ == "__main__":
    unittest.main()
