"""Unit tests for ECPay CheckMacValue helper."""

import unittest

from connectors.ecpay_logistics_client import generate_check_mac_value, parse_kv_response


class TestCheckMacValue(unittest.TestCase):
    def test_generate_check_mac_value_is_uppercase_hex(self) -> None:
        payload = {
            "MerchantID": "2000132",
            "MerchantTradeNo": "MCPTEST000000000001",
            "TimeStamp": 1712467200,
        }
        value = generate_check_mac_value(
            payload,
            hash_key="5294y06JbISpM5x9",
            hash_iv="v77hoKGq4kWxNNIS",
        )
        self.assertEqual(len(value), 32)
        self.assertTrue(value.isupper())
        self.assertRegex(value, r"^[A-F0-9]{32}$")

    def test_parse_kv_response_strips_success_prefix_from_first_key(self) -> None:
        parsed = parse_kv_response(
            "1|AllPayLogisticsID=3483142&RtnCode=300&RtnMsg=訂單處理中"
        )
        self.assertEqual(parsed["AllPayLogisticsID"], "3483142")
        self.assertEqual(parsed["RtnCode"], "300")
        self.assertEqual(parsed["RtnMsg"], "訂單處理中")


if __name__ == "__main__":
    unittest.main()
