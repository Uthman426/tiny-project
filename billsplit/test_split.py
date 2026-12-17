"""Tests that stay after the flag is gone."""
import unittest

import split


class SplitTests(unittest.TestCase):
    def test_exact_shares_add_up(self):
        self.assertEqual(split.exact_shares(10000, 3), [3334, 3333, 3333])

    def test_rounded_shares(self):
        self.assertEqual(split.rounded_shares(10000, 3), [3400] * 3)
        self.assertEqual(split.rounded_shares(9000, 3), [3000] * 3)
        self.assertEqual(split.rounded_shares(1, 2), [100] * 2)

    def test_rounded_shares_invariant(self):
        for cents in range(1, 2001):
            for people in range(1, 11):
                shares = split.rounded_shares(cents, people)
                self.assertGreaterEqual(sum(shares), cents)
                self.assertLess(sum(shares) - cents, people * 100)

    def test_bad_input(self):
        for total, people in [("", "2"), ("abc", "2"), ("NaN", "2"), ("-1", "2"),
                              ("1.001", "2"), ("1e99", "2"), ("10", "0"), ("10", "2.5")]:
            with self.subTest(total=total, people=people):
                with self.assertRaises(ValueError):
                    split.parse(total, people)


if __name__ == "__main__":
    unittest.main()
