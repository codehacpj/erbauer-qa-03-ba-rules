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

    def test_negative_dependents_raises_after_cutover(self):
        with self.assertRaises(ValueError):
            get_income_threshold("single", -1, date(2027, 1, 1))

    def test_single_day_before_cutover(self):
        d = date(2026, 12, 31)
        self.assertEqual(get_income_threshold("single", 0, d), 38500)
        self.assertTrue(evaluate_eligibility(38500, "single", 0, d)["eligible"])
        self.assertFalse(evaluate_eligibility(38501, "single", 0, d)["eligible"])

    def test_single_on_cutover(self):
        d = date(2027, 1, 1)
        self.assertEqual(get_income_threshold("single", 0, d), 42000)
        self.assertTrue(evaluate_eligibility(42000, "single", 0, d)["eligible"])
        self.assertFalse(evaluate_eligibility(42001, "single", 0, d)["eligible"])
        self.assertTrue(evaluate_eligibility(38501, "single", 0, d)["eligible"])

    def test_single_after_cutover(self):
        self.assertEqual(get_income_threshold("single", 0, date(2027, 6, 15)), 42000)
        self.assertEqual(get_income_threshold("single", 0, date(2030, 1, 1)), 42000)

    def test_single_with_dependents_across_cutover(self):
        self.assertEqual(get_income_threshold("single", 2, date(2026, 12, 31)), 51500)
        self.assertEqual(get_income_threshold("single", 2, date(2027, 1, 1)), 55000)
        self.assertEqual(get_income_threshold("single", 2, date(2028, 3, 1)), 55000)

    def test_couple_unchanged_across_cutover(self):
        self.assertEqual(get_income_threshold("couple", 0, date(2026, 12, 31)), 62000)
        self.assertEqual(get_income_threshold("couple", 0, date(2027, 1, 1)), 62000)
        self.assertEqual(get_income_threshold("couple", 1, date(2026, 12, 31)), 68500)
        self.assertEqual(get_income_threshold("couple", 1, date(2027, 1, 1)), 68500)

    def test_margin_is_threshold_minus_income(self):
        res = evaluate_eligibility(40000, "single", 0, date(2027, 1, 1))
        self.assertEqual(res["margin"], 2000)
        res = evaluate_eligibility(40000, "single", 0, date(2026, 12, 31))
        self.assertEqual(res["margin"], -1500)

    def test_unknown_household_type_raises(self):
        with self.assertRaises(ValueError):
            get_income_threshold("family", 0, date(2027, 1, 1))


if __name__ == "__main__":
    unittest.main()
