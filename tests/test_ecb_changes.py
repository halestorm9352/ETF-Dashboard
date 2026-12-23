import unittest
from io import BytesIO

from openpyxl import Workbook

from scripts.ecb_changes import changes, compare, market, report_month
from scripts.ecb_fund_audit import ETF, FIELDS


def fund(manager=None, kind=ETF, name="Example", lei=None):
    return {"Type of investment fund": kind, "Management company ID": manager,
            "Management company name": "Same label", "Name": name,
            "UCITS compliance": "UCITS compliant", "LEI": lei}


def workbook(month):
    book = Workbook()
    book.active.title = "IF_" + month
    headers = sorted(FIELDS)
    book.active.append(headers)
    for country in ("IE", "LU"):
        row = {**fund(country), "Country of Residence": country, "ID": "001"}
        book.active.append([row.get(key) for key in headers])
    stream = BytesIO()
    book.save(stream)
    stream.seek(0)
    return stream


class ChangeTests(unittest.TestCase):
    def test_generic_sheet_title_uses_official_filename(self):
        self.assertEqual(report_month("IF_2026_05.xlsx", "IF List").month, 5)
        for title, filename in (("IF List", "unknown.xlsx"), ("IF_2026_04", "IF_2026_05.xlsx")):
            with self.assertRaisesRegex(ValueError, "report month"):
                report_month(filename, title)

    def test_reclassification_not_appearance(self):
        old = {"a": fund(), "b": fund(kind=None), "c": fund()}
        new = {"a": fund(kind=None), "b": fund(), "d": fund(), "e": fund()}
        delta = changes(old, new)
        self.assertEqual(delta["entered"], 2)
        self.assertEqual(delta["disappeared"], 1)
        self.assertEqual(delta["retyped_in"], 1)
        self.assertEqual(delta["retyped_out"], 1)
        self.assertEqual(delta["net"], 1)

    def test_enrichment_and_rename_not_wins(self):
        old = {1: fund(), 2: fund("A"), 3: fund("B"), 4: fund("C", lei="x")}
        new = {1: fund("A"), 2: fund(), 3: fund("C"), 4: fund("C", name="New", lei="y")}
        delta = changes(old, new)
        for field in ("manager_changed", "manager_filled", "manager_lost",
                      "name_changed", "lei_conflict"):
            self.assertEqual(delta[field], 1)
        self.assertEqual(delta["entered"], 0)

    def test_two_denominators_separate_same_named_manager_ids(self):
        stats = market({1: fund("A"), 2: fund("B"), 3: fund("A"), 4: fund(),
                        5: fund("C", kind=None)})
        self.assertEqual(stats["unknown"], 1)
        self.assertEqual(stats["providers"], 2)
        self.assertEqual(stats["ranked"][0]["pct_all"], 50)
        self.assertEqual(stats["ranked"][0]["pct_known"], 66.67)
        self.assertEqual(market({1: fund()})["ranked"], [])

    def test_baseline_and_identical_year_boundary(self):
        ie, lu, ie_next, lu_next = compare([workbook("2025_12"), workbook("2026_01")])
        for first, second in ((ie, ie_next), (lu, lu_next)):
            self.assertIsNone(first["changes"])
            self.assertEqual(first["country"], first["market"]["ranked"][0]["manager_id"])
            self.assertFalse(any(second["changes"].values()))

    def test_reject_gap_repeat_and_reverse(self):
        for month in ("01", "02", "04"):
            with self.assertRaisesRegex(ValueError, "consecutive"):
                list(compare([workbook("2026_02"), workbook("2026_" + month)]))
