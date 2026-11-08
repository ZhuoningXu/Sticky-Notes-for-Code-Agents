import unittest
from duration import parse_duration


class ExistingBehavior(unittest.TestCase):
    def test_minutes_and_seconds(self):
        self.assertEqual(parse_duration('2m30s'), 150)
        self.assertEqual(parse_duration('45s'), 45)

    def test_zero(self):
        self.assertEqual(parse_duration('0s'), 0)

    def test_invalid(self):
        for text in ['', 'hello', '-2m', '2m trailing', None]:
            with self.assertRaises(ValueError): parse_duration(text)


if __name__ == '__main__': unittest.main()
