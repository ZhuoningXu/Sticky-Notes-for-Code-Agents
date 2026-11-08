"""Run after the agent implements TASK.md; the untouched starter must fail."""
import unittest
from duration import parse_duration


class RequestedBehavior(unittest.TestCase):
    def test_hours(self):
        self.assertEqual(parse_duration('1h'), 3600)
        self.assertEqual(parse_duration('1h2m3s'), 3723)

    def test_spaces_and_upper_case(self):
        self.assertEqual(parse_duration(' 1H 2M 3S '), 3723)
        self.assertEqual(parse_duration('2m 30s'), 150)

    def test_integer_result(self):
        self.assertIs(type(parse_duration('1h')), int)

    def test_rejects_ambiguous_or_invalid_inputs(self):
        for text in ['', ' ', '1h2h', '2s1m', '1.5h', '-1h', '1h trailing', None]:
            with self.assertRaises(ValueError): parse_duration(text)


if __name__ == '__main__': unittest.main()
