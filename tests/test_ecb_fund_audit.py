import unittest

from scripts.ecb_fund_audit import ETF, FIELDS, summarize


HEADER = sorted(FIELDS)


def record(country, kind, name, identifier="001"):
    fields = {"ID": identifier, "Country of Residence": country,
              "Type of investment fund": kind, "Name": name}
    return [fields.get(k) for k in HEADER]


class EcbTests(unittest.TestCase):
    def test_overlap_rejects_ambiguous_and_foreign_names(self):
        rows = [HEADER, record("LU", ETF, "Foreign ETF"), record("IE", ETF, "A ETF"),
                record("IE", ETF, "B ETF", "002"), record("IE", ETF, "B ETF", "003")]
        rows[2][HEADER.index("Management company name")] = "Manager"
        approvals = [dict(fund=n, manager="manager", etf_in_name=True)
                     for n in ("Foreign ETF", "a  ETF", "B ETF")]
        self.assertEqual(summarize(rows, approvals)["irish_name_overlap"],
                         dict(unmatched=1, etf=1, ambiguous=1, same_manager=1))

    def test_negative_label_and_missing_type_are_not_etfs(self):
        other = "Investment fund other than an Exchange traded fund (ETF) and a Private equity fund (PEF)"
        counts = summarize([HEADER, record("IE", other, "Example ETF"),
                            record("IE", None, "Other", "002"),
                            record("LU", ETF, "Example")])
        self.assertEqual(counts["IE"]["etfs"], 0)
        self.assertEqual(counts["IE"]["type_missing"], 1)
        self.assertEqual(counts["IE"]["name_only"], 1)
        self.assertEqual(counts["LU"]["etfs"], 1)
        self.assertEqual(counts["LU"]["without_etf_word"], 1)
        self.assertEqual(counts["LU"]["Management company name"], 0)

    def test_reject_ambiguous_or_incomplete_inputs(self):
        ie = record("IE", ETF, "Example")
        lu = record("LU", ETF, "Example")
        for rows in ([HEADER, ie], [HEADER, ie, ie, lu], [HEADER[:-1]],
                     [HEADER, ie, record("LU", "unexpected", "Example")]):
            with self.assertRaises(ValueError):
                summarize(rows)
