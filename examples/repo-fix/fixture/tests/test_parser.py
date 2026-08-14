import unittest

from src.parser import parse_value


class ParseValueTests(unittest.TestCase):
    def test_missing_value_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_value({})

    def test_explicit_null_is_preserved(self):
        self.assertIsNone(parse_value({"value": None}))

    def test_string_value_is_returned(self):
        self.assertEqual(parse_value({"value": "agent"}), "agent")


if __name__ == "__main__":
    unittest.main()
