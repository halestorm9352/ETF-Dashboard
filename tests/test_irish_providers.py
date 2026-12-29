import io
import json
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock

from openpyxl import Workbook
from openpyxl.styles import Font

from provider_panel import REPORTS, concentration, manager_mix, momentum, relationship_history, summarize
from provider_panel import DEPOSITARIES, MANCOS, PERIODS, render_firms, underlying_firms
from scripts.irish_approvals import approval_rows, read_workbook
from scripts.irish_providers import aggregate, build, verify_release, verify_roles


class IrishProvidersTests(unittest.TestCase):
    def setUp(self):
        self.claim = ["2025-03", "HANetf", "JPM", "Example ICAV", "Firm", [[2, "Alpha"]], ""]
        self.source = {"as_of": "2025-04-30", "url": "https://example.org/report.pdf",
                       "umbrella": "Example ICAV", "roles": {"2025-03/2": "Firm"}}
        self.evidence = {"sources": {"Example ICAV": self.source}, "reviewed": [self.claim]}
        self.child = dict(umbrella="Example ICAV", fund="Alpha ETF", etf_in_name=True,
                          manager=MANCOS["HANetf"], depositary=DEPOSITARIES["JPM"])

    def test_approval_labels_and_emerging_markets_warning_follow_selection(self):
        path = Path(__file__).resolve().parents[1] / "data" / "irish_providers.json"
        data = json.loads(path.read_text("utf-8"))
        for period in PERIODS:
            for platform in (None, *MANCOS):
                with self.subTest(period=period, platform=platform):
                    st = MagicMock()
                    render_firms(st, path, data, period, platform)
                    st.info.assert_not_called()
                    expected = (period in ("Jan-Jun 2026", "All 18 months")
                                and platform in (None, "Allfunds"))
                    self.assertEqual(st.warning.call_count, int(expected))
                    if expected:
                        for name in ("Allfunds Investment Solutions", "Waystone Management Company (IE) Limited",
                                     "Quoniam Asset Management GmbH", "not established"):
                            self.assertIn(name, st.warning.call_args.args[0])
                    if period == "All 18 months" and platform == "Allfunds":
                        st.expander.assert_called_once_with("Awaiting role verification (1 approval)")
                        self.assertEqual(st.dataframe.call_count, 2)
                        for call in st.dataframe.call_args_list:
                            labels = call.kwargs["column_config"]
                            self.assertEqual(labels["ManCo"], "ManCo at approval")
                            self.assertEqual(labels["Month"], "CBI report month")
                        self.assertEqual(st.dataframe.call_args_list[0].kwargs["column_config"]["Report date"],
                                         "Evidence as of")
                        captions = " ".join(c.args[0] for c in st.caption.call_args_list)
                        self.assertIn("rolling product-data date", captions)
                        self.assertIn("simultaneous appointments", captions)

    def test_duplicate_revisions_rejected_before_reading_in_either_order(self):
        paths = [Path(name) for name in REPORTS.values()]
        revision = Path("other") / REPORTS["2026-06"]
        for files in ([revision, *paths], [*paths, revision]):
            with self.assertRaisesRegex(ValueError, "Duplicate month: 2026-06"):
                verify_release(self.evidence, files, {}, self.fail)

    def test_release_requires_months_without_claims(self):
        for missing in ("2025-04", "2026-02"):
            paths = [Path(name) for m, name in REPORTS.items() if m != missing]
            with self.assertRaisesRegex(ValueError, f"Missing reports: .*{missing}"):
                verify_release(self.evidence, paths, {}, self.fail)

    def test_release_reconciles_even_unreferenced_aggregates(self):
        paths = [Path(name) for name in REPORTS.values()]
        rows = [dict(self.child, etf_in_name=False), self.child]
        expected = {m: aggregate(rows) for m in REPORTS}
        self.assertEqual(verify_release(self.evidence, paths, expected, lambda _: rows), 1)
        expected["2026-02"] = []
        with self.assertRaisesRegex(ValueError, "Aggregate mismatch: 2026-02"):
            verify_release(self.evidence, paths, expected, lambda _: rows)

    def test_reject_same_umbrella_document_swaps(self):
        path = Path(__file__).resolve().parents[1] / "data" / "irish_manager_evidence.json"
        evidence = json.loads(path.read_text("utf-8"))
        june = {r[5][0][0]: r for r in evidence["reviewed"] if r[0] == "2026-06"}
        for other in (13, 14):
            claim = june[12].copy()
            claim[3] = june[other][3]
            with self.subTest(other=other), self.assertRaisesRegex(ValueError, "Source does not cover"):
                verify_roles(dict(evidence, reviewed=[claim]), {})

    def test_duplicate_rejected_even_with_room_in_bucket(self):
        data = {"2025-03": aggregate([self.child, self.child])}
        self.evidence["reviewed"].append(self.claim[:4] + ["Other firm", [[2, "Beta"]], ""])
        with self.assertRaisesRegex(ValueError, "duplicate approval"):
            underlying_firms(data, self.evidence, "All 18 months")

    def test_reference_counts_non_etf_children_and_checks_provider_and_product(self):
        rows = [dict(self.child, etf_in_name=False), self.child]
        self.assertEqual(verify_roles(self.evidence, {"2025-03": rows}), 1)
        for change in ({"fund": "Beta ETF"}, {"umbrella": "Other ICAV"}, {"manager": "Other"},
                       {"depositary": None}, {"etf_in_name": False}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_roles(self.evidence, {"2025-03": [rows[0], dict(self.child, **change)]})

    def test_generic_partial_and_ambiguous_names_do_not_verify(self):
        for fragment, sibling in [("ETF", "Beta ETF"), ("Alph", "Beta ETF"),
                                  ("Alpha", "Alpha Income ETF")]:
            self.claim[5] = [[2, fragment]]
            with self.subTest(fragment=fragment), self.assertRaises(ValueError):
                verify_roles(self.evidence, {"2025-03": [dict(self.child, fund=sibling), self.child]})

    def test_reject_invalid_references_and_sources(self):
        for refs in ([], 1, [[0, "A"]], [[True, "A"]], [[2, ""]], [[2, "A"], [2, "A"]]):
            self.claim[5] = refs
            with self.subTest(refs=refs), self.assertRaises(ValueError):
                underlying_firms({}, self.evidence, "Jan-Jun 2026")
        self.claim[5] = [[2, "Alpha"]]
        for key, value in (("url", ""), ("as_of", "2025-02-31")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                underlying_firms({}, dict(self.evidence, sources={
                    "Example ICAV": dict(self.source, **{key: value})}), "Jan-Jun 2026")

    def test_documented_roles_do_not_spill_across_approvals(self):
        base = Path(__file__).resolve().parents[1] / "data"
        data = json.loads((base / "irish_providers.json").read_text("utf-8"))
        evidence = json.loads((base / "irish_manager_evidence.json").read_text("utf-8"))
        for label, total, matched in [(None, 67, 57), ("Carne", 3, 1), ("Waystone", 18, 15),
                                      ("IQ-EQ", 1, 1), ("FundRock", 3, 3),
                                      ("Allfunds", 4, 3), ("HANetf", 38, 34)]:
            n, rows, gaps = underlying_firms(data, evidence, "All 18 months", label)
            self.assertEqual(n, total)
            self.assertEqual(sum(r["Approvals"] for r in rows), matched)
            self.assertEqual(sum(r["Approvals"] for r in gaps), total - matched)
            if label == "HANetf":
                self.assertEqual({r["Investment manager"] for r in rows},
                                 {"Vident Advisory, LLC", "ODDO BHF Asset Management SAS",
                                  "KBC Asset Management NV", "Tidal Investments LLC",
                                  "Rex Advisers, LLC", "Jupiter Asset Management Limited",
                                  "Kotak Mahindra Asset Management (Singapore) Pte. Ltd.",
                                  "Middlefield Limited", "Lloyd Capital GmbH", "Amerant Investments Inc.",
                                  "Infrastructure Capital Advisors, LLC", "Saba Capital Management, L.P.",
                                  "Regan Capital, LLC", "King Ridge Capital Advisors LLC"})
                self.assertEqual(sum(r["Approvals"] for r in rows
                                     if r["Investment manager"] == "Vident Advisory, LLC"), 9)
                june = [r for r in rows if r["Month"] == "2026-06" and r["Umbrella"].startswith("HANetf II")]
                self.assertCountEqual([r["Investment manager"] for r in june],
                                      ["Vident Advisory, LLC"] * 4 + ["Tidal Investments LLC"] * 2)
                self.assertEqual(sum(r["Approvals"] for r in gaps if r["Month"] == "2026-06"), 1)
                self.assertEqual(sum(r["Approvals"] for r in gaps if r["Depositary"] == "Unmatched"), 3)
            if label == "FundRock":
                self.assertFalse(gaps)
                self.assertEqual([r["Investment manager"] for r in rows if "Luxury" in r["Umbrella"]],
                                 ["Lunate Capital Limited"])
            if label == "Allfunds":
                self.assertEqual([(r["Month"], r["Approvals"]) for r in gaps], [("2025-07", 1)])
                em = [r for r in rows if r["Month"] == "2026-04"]
                self.assertEqual([(r["ManCo"], r["Investment manager"]) for r in em],
                                 [(MANCOS["Allfunds"], "Quoniam Asset Management GmbH")])
                self.assertIn("Waystone", em[0]["Notes"])
            self.assertTrue(all(r["Evidence"].startswith("https://") for r in rows))
        _, rows, _ = underlying_firms(data, evidence, "Jan-Jun 2026")
        self.assertEqual({r["Investment manager"] for r in rows},
                         {"Eurizon SLJ Capital Limited", "Muzinich & Co. Limited", "Quoniam Asset Management GmbH",
                          "KBC Asset Management NV", "Tidal Investments LLC",
                          "Vident Advisory, LLC", "Saba Capital Management, L.P.", "Lloyd Capital GmbH"})
        evidence["reviewed"].append(evidence["reviewed"][0])
        with self.assertRaises(ValueError):
            underlying_firms(data, evidence, "All 18 months")

    def test_bold_pdf_umbrella_resets_provider(self):
        for suffix in ("ICAV", "plc"):
            rows = approval_rows([
                (1, "UCITS Sub Funds Approved in March 2025", "", "", "", "", True),
                (1, "Prior plc", "01 March 2010", "N/A", "Old", "Old bank", False),
                (1, "Next " + suffix, "01 March 2011", "N/A", "New", "New bank", True),
                (1, "Next ETF", "03 March 2025", "", "Street", "Street", True),
                (1, "AIF Sub Funds Approved in March 2025", "", "", "", "", True),
            ])
            self.assertEqual(aggregate(rows), [["New", "New bank", 1]])
            self.assertEqual(len(rows), 1)

    def test_history_observation_window_and_filter(self):
        data = {"2026-01": [["A", "X", 9]],
                "2025-07": [["A", "X", 2], ["A", "Y", 1], ["B", "X", 3]],
                "2025-01": [["A", "X", 1], ["B", "", 1], ["", "X", 2]],
                "2025-12": [["B", "X", 4]]}
        rows, history = relationship_history(data, "Jul-Dec 2025", "X")
        self.assertEqual([(r["History"], r["First report"], r["Approvals"]) for r in rows],
                         [("First observed", "2025-07", 7), ("Previously seen", "2025-01", 2)])
        self.assertEqual(history["A", "X"], {"2025-01": 1, "2025-07": 2})
        self.assertEqual(relationship_history(data, "Jan-Jun 2025")[0][0]["History"], "Baseline")
        self.assertEqual(relationship_history({}, "Jan-Jun 2026"), ([], {}))

    def test_report_history_reconciles(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "data/irish_providers.json").read_text("utf-8"))
        self.assertEqual(set(data), set(REPORTS))
        self.assertEqual(len(set(REPORTS.values())), 18)
        for period, expected in [("Jan-Jun 2025", (28, 0, 110, 0)),
                                 ("Jul-Dec 2025", (38, 19, 163, 55)),
                                 ("Jan-Jun 2026", (29, 5, 108, 6)),
                                 ("All 18 months", (52, 0, 381, 0))]:
            rows, _ = relationship_history(data, period)
            first = [r for r in rows if r["History"] == "First observed"]
            self.assertEqual((len(rows), len(first), sum(r["Approvals"] for r in rows),
                              sum(r["Approvals"] for r in first)), expected)

    def test_concentration_ties_and_unknowns(self):
        rows = [["B", "X", 3], ["A", "X", 2], ["A", "X", 1], ["", "X", 4],
                ["A", "", 50], ["", "Y", 2]]
        _, _, ranking, links = summarize(rows)
        self.assertEqual(manager_mix(links, "X"), [("A", 3), ("B", 3)])
        first, second = concentration(ranking, links)
        self.assertEqual(first, {"Depositary": "X", "Approvals": 10, "Managers": 2,
                                 "Largest share": 30, "Top manager": "A, B"})
        self.assertIsNone(second["Largest share"])
        self.assertEqual(second["Managers"], 0)
        self.assertEqual(concentration([], {}), [])

    def test_concentration_reconciles_across_periods(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "data/irish_providers.json").read_text("utf-8"))
        for start, expected in [("2025", (114, 14, 41)), ("2026", (28, 7, 14))]:
            _, matched, ranking, links = summarize([r for k, rows in data.items() if k >= start for r in rows])
            result = concentration(ranking, links)
            self.assertEqual(sum(row["Approvals"] for row in result), matched)
            for row in result:
                mix = manager_mix(links, row["Depositary"])
                self.assertEqual(sum(n for _, n in mix), row["Approvals"])
            top = result[0]
            self.assertTrue(top["Depositary"].startswith("State Street"))
            self.assertEqual((top["Approvals"], top["Managers"], manager_mix(links, top["Depositary"])[0][1]), expected)

    def test_delayed_provider_block(self):
        lines = [
            (1, "UCITS Sub Funds Approved in August 2025", "", "", "", "", True),
            (1, "Vanguard Funds plc", "03 May 2012", "", "", "", False),
            (1, "One ETF", "28 August 2025", "N/A", "Manager", "Bank", True),
            (1, "Two ETF", "28 August 2025", "", "Street", "Street", True),
            (1, "Other", "03 May 2012", "", "", "", False),
            (1, "Three ETF", "28 August 2025", "", "Street", "Street", True),
            (1, "AIF Sub Funds Approved in August 2025", "", "", "", "", True),
        ]
        self.assertEqual(aggregate(approval_rows(lines, spreadsheet=True)),
                         [["", "", 1], ["Manager", "Bank", 2]])

    def test_share_bounds_and_exits(self):
        old = [["M", "A", 5], ["M", "B", 5]]
        new = [["M", "B", 4], ["M", "C", 5], ["M", "", 1]]
        changes = momentum(old, new)
        self.assertEqual([r["Direction"] for r in changes], ["Gain", "Uncertain", "Decline"])
        self.assertEqual(changes[-1]["Change (pp)"], -50)
        self.assertEqual(changes[0]["Top manager (selected)"], "M (5)")
        self.assertEqual(changes[-1]["Top manager (selected)"], "-")
        tied = momentum(old, [["M", "A", 1], ["L", "A", 1]])
        self.assertEqual(tied[0]["Top manager (selected)"], "L, M (1 each)")
        self.assertEqual(momentum(old, old)[0]["Direction"], "Flat")
        self.assertEqual(momentum(new, old)[1]["Direction"], "Uncertain")
        self.assertEqual(momentum(old, [["M", "", 1]]), [])
        self.assertEqual(momentum(old, new, "Other"), [])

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
        self.assertEqual(summarize(pairs)[:2], (411, 381))
        self.assertEqual(summarize(pairs, "Vanguard Group (Ireland) Limited")[:2], (14, 14))
        self.assertNotIn("Hanetf Management Limited", {m for m, _, _ in pairs})
        for rows in data.values():
            self.assertEqual(len(rows), len({(m, b) for m, b, n in rows}))
        recent = [row for month in data if month.startswith("2026") for row in data[month]]
        self.assertEqual(summarize(recent)[:2], (138, 108))
        self.assertEqual([r["Approvals"] for r in summarize(recent)[2][:2]], [28, 27])
