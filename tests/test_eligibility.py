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

    def test_single_threshold_before_change(self):
        for d in (date(2025, 1, 1), date(2026, 12, 31)):
            self.assertEqual(get_income_threshold("single", 0, d), 38500)

    def test_single_threshold_on_and_after_change(self):
        for d in (date(2027, 1, 1), date(2027, 1, 2), date(2030, 6, 1)):
            self.assertEqual(get_income_threshold("single", 0, d), 42000)

    def test_boundaries_before_change(self):
        d = date(2026, 12, 31)
        self.assertTrue(evaluate_eligibility(38500, "single", 0, d)["eligible"])
        self.assertFalse(evaluate_eligibility(38501, "single", 0, d)["eligible"])
        self.assertFalse(evaluate_eligibility(42000, "single", 0, d)["eligible"])
        self.assertFalse(evaluate_eligibility(40000, "single", 0, d)["eligible"])

    def test_boundaries_on_change_date(self):
        d = date(2027, 1, 1)
        self.assertTrue(evaluate_eligibility(42000, "single", 0, d)["eligible"])
        self.assertFalse(evaluate_eligibility(42001, "single", 0, d)["eligible"])
        self.assertTrue(evaluate_eligibility(38501, "single", 0, d)["eligible"])
        self.assertTrue(evaluate_eligibility(40000, "single", 0, d)["eligible"])

    def test_result_values_after_change(self):
        res = evaluate_eligibility(40000, "single", 0, date(2027, 1, 1))
        self.assertEqual(res["threshold"], 42000)
        self.assertEqual(res["margin"], 2000)

    def test_result_values_before_change(self):
        res = evaluate_eligibility(40000, "single", 0, date(2026, 12, 31))
        self.assertEqual(res["threshold"], 38500)
        self.assertEqual(res["margin"], -1500)

    def test_single_with_dependents(self):
        self.assertEqual(get_income_threshold("single", 2, date(2026, 12, 31)), 51500)
        self.assertEqual(get_income_threshold("single", 2, date(2027, 1, 1)), 55000)

    def test_couple_unchanged_across_change_date(self):
        for d in (date(2026, 12, 31), date(2027, 1, 1), date(2028, 1, 1)):
            self.assertEqual(get_income_threshold("couple", 0, d), 62000)
            self.assertEqual(get_income_threshold("couple", 2, d), 75000)

    def test_dependent_allowance_unchanged_across_change_date(self):
        for h in ("single", "couple"):
            before = get_income_threshold(h, 1, date(2026, 12, 31)) - get_income_threshold(h, 0, date(2026, 12, 31))
            after = get_income_threshold(h, 1, date(2027, 1, 1)) - get_income_threshold(h, 0, date(2027, 1, 1))
            self.assertEqual(before, 6500)
            self.assertEqual(after, 6500)

    def test_unknown_household_type_raises(self):
        with self.assertRaises(ValueError):
            get_income_threshold("family", 0, date(2027, 1, 1))


if __name__ == "__main__":
    unittest.main()
