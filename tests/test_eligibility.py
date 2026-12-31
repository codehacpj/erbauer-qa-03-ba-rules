import unittest
from datetime import date
from policy.eligibility import evaluate_eligibility, get_income_threshold


class EligibilityTests(unittest.TestCase):
    def test_single_below_threshold(self):
        res = evaluate_eligibility(35000, "single", 0, date(2026, 6, 15))
        self.assertTrue(res["eligible"])
        self.assertEqual(res["threshold"], 38500)

    def test_single_at_exact_threshold(self):
        res = evaluate_eligibility(38500, "single", 0, date(2026, 12, 31))
        self.assertTrue(res["eligible"])

    def test_single_above_threshold(self):
        res = evaluate_eligibility(38501, "single", 0, date(2026, 12, 31))
        self.assertFalse(res["eligible"])

    def test_couple_with_dependents(self):
        t = get_income_threshold("couple", 2, date(2026, 5, 1))
        self.assertEqual(t, 75000)

    def test_negative_dependents_raises(self):
        with self.assertRaises(ValueError):
            get_income_threshold("single", -1, date(2026, 1, 1))


if __name__ == "__main__":
    unittest.main()
