import unittest

from scripts.provider_audit import aligned_candidate, rankings, transitions


class ProviderTests(unittest.TestCase):
    def test_detached_requires_unique_nearby_known_label(self):
        line = {"top": 50.4, "text": "Bank"}
        self.assertEqual(aligned_candidate(50, [line], {"Bank"}), "Bank")
        self.assertIsNone(aligned_candidate(50, [line, line], {"Bank"}))
        self.assertIsNone(aligned_candidate(49, [line], {"Bank"}))
        self.assertIsNone(aligned_candidate(50, [line], {"Other"}))

    def test_keep_inferred_separate_and_count_one_umbrella(self):
        child = dict(umbrella="Example", parent_page=1, depositary="Bank", etf_in_name=True)
        reports = {1: [child, dict(child, etf_in_name=False)],
                   2: [dict(child, depositary=None)]}
        result = rankings(reports, {(2, 1, "Example"): "Bank"})
        self.assertEqual(result["direct"], 1)
        self.assertEqual(result["banks"]["Bank"]["count"], 2)
        self.assertEqual(result["banks"]["Bank"]["umbrellas"], 1)
        self.assertEqual(rankings(reports, {})["unresolved"], 1)

    def test_same_total_different_cohort_and_missing_manager(self):
        def row(mid, etf=True):
            return {"Management company ID": mid, "Management company name": mid,
                    "Management company LEI": None,
                    "Type of investment fund": "Exchange traded fund (ETF)" if etf else None}
        feb = {1: row("A"), 2: row(None), 3: row("A", False)}
        march = {i: row("B") for i in (1, 2, 3)}
        oct_rows = {i: row("B") for i in (1, 3, 4)}
        result = transitions({2: feb, 3: march, 10: oct_rows}, "B")
        self.assertEqual(result["march"], [(("A", "A", None), ("B", "B", None), 1)])
        self.assertEqual(result["march_october_overlap"], 2)
        self.assertEqual(result["first_observed"], {2: 2, 10: 1})
        self.assertIn(("ETF", None, 1), result["march_target_by_february_status"])
        self.assertIn(("not ETF-coded", "A", 1), result["march_target_by_february_status"])
