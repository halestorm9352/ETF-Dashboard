import io
import json
import unittest
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from provider_panel import summarize
from scripts.irish_approvals import read_workbook
from scripts.irish_providers import aggregate, build


class IrishProvidersTests(unittest.TestCase):
    def test_parent_missing_date_and_blank_provider_block(self):
        book = Workbook()
        sheet = book.active
        day = datetime(2025, 10, 1)
        sheet.append(["UCITS Sub Funds Approved in October 2025"])
        sheet.append(["First", None, "n/a", "Manager", "Bank"])
        sheet.append(["First ETF", day])
        sheet["A3"].font = Font(bold=True)
        sheet.append(["Second", day])
        sheet.append(["Second ETF", day])
        sheet["A5"].font = Font(bold=True)
        sheet.append(["AIF Sub Funds Approved in October 2025"])
        buf = io.BytesIO()
        book.save(buf)
        rows = read_workbook(buf)
        self.assertTrue(rows[0]["date_conflict"])
        self.assertEqual(aggregate(rows), [["", "", 1], ["Manager", "Bank", 1]])

    def test_aggregate_and_duplicate_month(self):
        rows = [dict(manager="M", depositary=name, etf_in_name=True)
                for name in ("JP Morgan SE Dublin Branch", "J.P. Morgan SE, Dublin Branch")]
        rows.append(dict(etf_in_name=False))
        report = ("june-2025.xlsx", rows)
        self.assertEqual(json.loads(build([report])), {"2025-06": [["M", "J.P. Morgan SE, Dublin Branch", 2]]})
        with self.assertRaises(ValueError):
            build([report, report])

    def test_manager_scope_and_missing(self):
        rows = [["A", "X", 1], ["A", "Y", 3], ["B", "", 5]]
        total, matched, ranking, matrix = summarize(rows)
        self.assertEqual((total, matched, matrix["A", "Y"]), (9, 4, 3))
        self.assertEqual(ranking[0]["Matched share"], 75)
        self.assertEqual(summarize(rows, "B")[:3], (5, 0, []))

    def test_reviewed_report_windows(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "data/irish_providers.json").read_text("utf-8"))
        self.assertEqual(len(data), 18)
        pairs = [row for month in sorted(data) for row in data[month]]
        self.assertEqual(summarize(pairs)[:2], (411, 378))
        self.assertEqual(summarize(pairs, "Vanguard Group (Ireland) Limited")[:2], (11, 11))
        recent = [row for month in data if month.startswith("2026") for row in data[month]]
        self.assertEqual(summarize(recent)[:2], (138, 108))
        self.assertEqual([r["Approvals"] for r in summarize(recent)[2][:2]], [28, 27])
