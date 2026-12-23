"""Local research: Irish approval volume and ECB management-company transitions."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook

from .ecb_changes import etfs, report_month, snapshot
from .irish_approvals import read_report


def aligned_candidate(top, lines, known):
    # Less than one sixth of the observed 3.6-point line spacing.
    hits = [line["text"] for line in lines if abs(line["top"] - top) <= 0.5]
    return hits[0] if len(hits) == 1 and hits[0] in known else None


def february_candidates(path, rows, known):
    """Separate sensitivity case only. Never write back to the approval records."""
    import pdfplumber

    with pdfplumber.open(path) as pdf:
        if len(pdf.pages) != 4 or len({(p.width, p.height) for p in pdf.pages}) != 1:
            return {}
        pages = [p.extract_text_lines(x_tolerance=1, y_tolerance=2) for p in pdf.pages]
    if not pages[2] or pages[2][0]["text"] != "Depositary":
        return {}
    if not any(x["text"] == "UCITS Sub Funds Approved in February 2026" for x in pages[0]):
        return {}
    candidates = {}
    for row in rows:
        page = row["parent_page"]
        if page not in (1, 2) or row["depositary"]:
            continue
        prefix = row["umbrella"] + " " + row["authorisation_text"] + " "
        matches = [x for x in pages[page-1] if x["text"].startswith(prefix)]
        if len(matches) == 1:
            candidates[page, row["umbrella"]] = aligned_candidate(
                matches[0]["top"], pages[page+1], known)
    return candidates


def rankings(reports, candidates):
    groups = defaultdict(Counter)
    unresolved = direct = 0
    for month, rows in reports.items():
        for row in rows:
            if not row["etf_in_name"]:
                continue
            bank = row["depositary"]
            if bank:
                direct += 1
            else:
                bank = candidates.get((month, row["parent_page"], row["umbrella"]))
            if not bank:
                unresolved += 1
                continue
            if bank == "JP Morgan SE Dublin Branch":
                bank = "J.P. Morgan SE, Dublin Branch"
            groups[bank][row["umbrella"]] += 1
    return {"direct": direct, "unresolved": unresolved,
            "banks": {bank: {"count": counts.total(), "umbrellas": len(counts),
                              "largest": counts.most_common(1)}
                      for bank, counts in groups.items()}}


def manager(row):
    return row["Management company ID"], row["Management company name"], row["Management company LEI"]


def transitions(history, target):
    """History is keyed by month number for one year and one domicile."""
    feb, mar = history[2], history[3]
    changes = Counter()
    feb_etfs, mar_etfs = etfs(feb), etfs(mar)
    bridge = Counter()
    for key in mar_etfs:
        if manager(mar[key])[0] == target:
            status = "absent" if key not in feb else "ETF" if key in feb_etfs else "not ETF-coded"
            bridge[status, manager(feb[key])[0] if key in feb else None] += 1
    for key in feb_etfs & mar_etfs:
        a, b = manager(feb[key]), manager(mar[key])
        if a[0] and b[0] and a[0] != b[0]:
            changes[a, b] += 1
    latest = history[10]
    cohort = {k for k in etfs(latest) if manager(latest[k])[0] == target}
    first = Counter()
    origin = Counter()
    for key in cohort:
        month = min(m for m, rows in history.items() if key in rows)
        first[month] += 1
        origin[manager(history[month][key])[0]] += 1
    march_target = {k for k in mar_etfs if manager(mar[k])[0] == target}
    return {"march": [(a, b, n) for (a, b), n in changes.most_common()],
            "march_target_by_february_status": [(*key, n) for key, n in bridge.most_common()],
            "march_october_overlap": len(march_target & cohort),
            "october_count": len(cohort), "first_observed": first, "initial_manager": origin}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", nargs="+", type=Path)
    parser.add_argument("--workbooks", nargs="+", type=Path)
    args = parser.parse_args()
    if args.reports:
        reports = {path.resolve(): read_report(path) for path in args.reports}
        known = {r["depositary"] for rows in reports.values() for r in rows if r["depositary"]}
        candidates = {}
        for path, rows in reports.items():
            if all(not r["depositary"] for r in rows):
                for (page, name), bank in february_candidates(path, rows, known).items():
                    candidates[path, page, name] = bank
        print(json.dumps({"source": "Central Bank of Ireland. Contains Irish Public Sector Information licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence. https://creativecommons.org/licenses/by/4.0/",
                          "direct": rankings(reports, {}),
                          "sensitivity": rankings(reports, candidates)}, indent=2))
    if args.workbooks:
        history = {}
        for path in args.workbooks:
            book = load_workbook(path, read_only=True, data_only=True)
            try:
                sheet = book.worksheets[0]
                date = report_month(path, sheet.title)
                if date.year != 2026 or date.month in history:
                    raise ValueError("Expected distinct 2026 reports")
                history[date.month] = snapshot(sheet.values)["IE"]
            finally:
                book.close()
        if set(history) != set(range(1, 11)):
            raise ValueError("Expected January through October 2026")
        print(json.dumps({"source": "ECB statistics, derived IE counts",
                          **transitions(history, "IEC166290")}, indent=2))
