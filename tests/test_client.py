import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ladybird_wd.client import LadybirdWebDriver


class TestClient(unittest.TestCase):
    def test_instantiation(self):
        d = LadybirdWebDriver(host="127.0.0.1", port=9515)
        self.assertEqual(d.base, "http://127.0.0.1:9515")
        self.assertIsNone(d.session_id)

    def test_status_requires_driver(self):
        d = LadybirdWebDriver(host="127.0.0.1", port=1)  # unlikely port
        with self.assertRaises(Exception):
            d.status()


if __name__ == "__main__":
    unittest.main()
