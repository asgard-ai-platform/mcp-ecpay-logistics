import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.auth import test_connection


class TestConnectionScript(unittest.TestCase):
    def test_interpret_not_found_order_as_connectivity_success(self) -> None:
        ok, message = test_connection.interpret_response(500, "0|找不到訂單")
        self.assertTrue(ok)
        self.assertIn("reachable", message.lower())


if __name__ == "__main__":
    unittest.main()
