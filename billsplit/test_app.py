"""Smoke test that stays after the flag is gone."""
import unittest

import app


class AppTests(unittest.TestCase):
    def test_page_shows_a_split(self):
        status, page = app.render("90", "3")
        self.assertEqual(status, 200)
        self.assertEqual(page.count("<li>30.00</li>"), 3)

    def test_bad_input_is_a_400(self):
        self.assertEqual(app.render("abc", "3")[0], 400)


if __name__ == "__main__":
    unittest.main()
