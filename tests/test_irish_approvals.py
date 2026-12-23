import unittest

from scripts.irish_approvals import approval_rows


START = (1, "UCITS Sub Funds Approved in May 2026", "", "", "", "", True)
PARENT = (1, "Sample ICAV", "1 May 2020", "N/A", "Manager", "Bank", False)
CHILD = (1, "Sample UCITS ETF", "4 May 2026", "", "Address", "Address", True)
END = (2, "AIF Unit Trust Sub Funds Approved in May 2026", "", "", "", "", True)


class IrishReportTests(unittest.TestCase):
    def test_section_and_page_continuation(self):
        rows = approval_rows([CHILD, START, PARENT, CHILD,
                              (2, "Second Fund", *CHILD[2:]), END, CHILD])
        self.assertEqual([r["etf_in_name"] for r in rows], [True, False])
        self.assertEqual(rows[1]["parent_page"], 1)
        self.assertEqual(rows[1]["page"], 2)
        self.assertEqual(rows[1]["manager"], "Manager")
        self.assertEqual(rows[0]["approved"], "2026-05-04")
        self.assertFalse(rows[0]["date_conflict"])

    def test_blank_aifm_does_not_leak_previous_provider(self):
        parent = (1, "Second ICAV", "1 May 2020", "", "New Manager", "", False)
        rows = approval_rows([START, PARENT, CHILD, parent, CHILD, END])
        self.assertEqual(rows[1]["umbrella"], "Second ICAV")
        self.assertEqual(rows[1]["manager"], "New Manager")
        self.assertIsNone(rows[1]["depositary"])

    def test_bad_dates_are_not_silently_corrected(self):
        for raw in ("4 Mya 2026", "4 April 2026", "4 May 2019"):
            child = (*CHILD[:2], raw, *CHILD[3:])
            row, = approval_rows([START, PARENT, child, END])
            self.assertTrue(row["date_conflict"])
            self.assertEqual(row["approval_text"], raw)
            if "Mya" in raw:
                self.assertIsNone(row["approved"])

    def test_reject_incomplete_and_orphaned_sections(self):
        for lines in ([START, PARENT, CHILD], [START, CHILD, END],
                      [START, PARENT, END], [PARENT, CHILD, END]):
            with self.assertRaises(ValueError):
                approval_rows(lines)
