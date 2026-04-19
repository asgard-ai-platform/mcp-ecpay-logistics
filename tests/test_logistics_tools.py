"""Unit tests for logistics MCP tools."""
"""Unit tests for logistics MCP tools."""
import os
import unittest
from unittest.mock import patch

from tools.logistics_tools import create_logistics_order, query_logistics_order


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

    def test_create_unimartc2c_requires_sender_cell_phone_before_api_call(self) -> None:
        os.environ["ECPAY_MERCHANT_ID"] = "2000132"
        os.environ["ECPAY_HASH_KEY"] = "5294y06JbISpM5x9"
        os.environ["ECPAY_HASH_IV"] = "v77hoKGq4kWxNNIS"

        payload = {
            "MerchantTradeNo": "MCPTEST000000000001",
            "MerchantTradeDate": "2026/04/07 00:00:00",
            "LogisticsType": "CVS",
            "LogisticsSubType": "UNIMARTC2C",
            "GoodsAmount": 100,
            "GoodsName": "TestGoods",
            "SenderName": "Sender",
            "ReceiverName": "Receiver",
            "ReceiverCellPhone": "0912345678",
            "ReceiverStoreID": "131386",
            "ServerReplyURL": "https://example.com/reply",
        }

        with patch("tools.logistics_tools.post_form", side_effect=AssertionError("post_form should not be called")):
            result = create_logistics_order(payload)

        self.assertFalse(result["ok"])
        self.assertIn("SenderCellPhone", result["error"])

    def test_query_by_merchant_trade_no_omits_default_allpay_logistics_id(self) -> None:
        os.environ["ECPAY_MERCHANT_ID"] = "2000933"
        os.environ["ECPAY_HASH_KEY"] = "XBERn1YOvpM9nfZc"
        os.environ["ECPAY_HASH_IV"] = "h1ONHk4P4yqbl5LK"

        def fake_post_form(endpoint_key, payload):
            self.assertEqual(endpoint_key, "query_logistics_order")
            self.assertEqual(payload["MerchantTradeNo"], "MCPTESTA2504200005")
            self.assertNotIn("AllPayLogisticsID", payload)
            return "1|MerchantTradeNo=MCPTESTA2504200005&AllPayLogisticsID=3483142&LogisticsStatus=300"

        with patch("tools.logistics_tools.post_form", side_effect=fake_post_form):
            result = query_logistics_order(
                merchant_trade_no="MCPTESTA2504200005",
                timestamp=1712467200,
            )

        self.assertTrue(result["ok"])
        self.assertEqual(result["merchant_trade_no"], "MCPTESTA2504200005")
        self.assertEqual(result["allpay_logistics_id"], "3483142")
        self.assertEqual(result["logistics_status"], "300")


if __name__ == "__main__":
    unittest.main()
