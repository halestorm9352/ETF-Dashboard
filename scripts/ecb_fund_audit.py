"""Summarize a local ECB IF overview workbook. Never emit individual records."""

import argparse
import json
import re
from collections import Counter, defaultdict

from openpyxl import load_workbook


ETF = "Exchange traded fund (ETF)"
TYPES = {
    ETF, "Private equity fund (PEF)",
    "Investment fund other than an Exchange traded fund (ETF) and a Private equity fund (PEF)",
    None,
}
FIELDS = {
    "Country of Residence", "ID", "Name", "LEI", "Type of investment fund",
    "UCITS compliance", "Management company name", "Management company ID",
    "Management company LEI", "Net Asset Value size class",
}


def _key(name):
    return " ".join((name or "").casefold().split())


def _compare(approvals, names):
    # Descriptive overlap only. Never turn a name into an identity key.
    result = Counter()
    for record in approvals:
        if not record["etf_in_name"]:
            continue
        matches = names.get(_key(record["fund"]), [])
        if len(matches) != 1:
            result["ambiguous" if matches else "unmatched"] += 1
            continue
        kind, manager = matches[0]
        result["etf" if kind == ETF else "not_confirmed"] += 1
        if _key(manager) and _key(manager) == _key(record["manager"]):
            result["same_manager"] += 1
    return result


def domestic_rows(rows):
    rows = iter(rows)
    header = next(rows, ())
    if not FIELDS.issubset(header) or any(header.count(k) != 1 for k in FIELDS):
        raise ValueError("Missing or duplicate ECB header")
    seen = set()
    for values in rows:
        row = dict(zip(header, values, strict=True))
        country = row["Country of Residence"]
        if country not in ("IE", "LU"):
            continue
        key = country, row["ID"]
        if not key[1] or key in seen:
            raise ValueError("Missing or duplicate domestic ID")
        seen.add(key)
        kind = row["Type of investment fund"]
        if kind not in TYPES:
            raise ValueError("Unexpected ECB fund type")
        yield row
    if len({country for country, _ in seen}) != 2:
        raise ValueError("Expected both Irish and Luxembourg records")


def summarize(rows, approvals=None):
    counts = {country: Counter() for country in ("IE", "LU")}
    names = defaultdict(list)
    for row in domestic_rows(rows):
        country = row["Country of Residence"]
        kind = row["Type of investment fund"]
        if approvals is not None and country == "IE" and row["Name"]:
            names[_key(row["Name"])].append((kind, row["Management company name"]))
        c = counts[country]
        c["funds"] += 1
        c["type_missing"] += kind is None
        named = bool(re.search(r"\bETF\b", row["Name"] or "", re.I))
        if kind != ETF:
            c["name_only"] += named
            continue
        c["etfs"] += 1
        c["without_etf_word"] += not named
        c["ucits"] += row["UCITS compliance"] == "UCITS compliant"
        for field in ("LEI", "Management company name", "Management company ID",
                      "Management company LEI", "Net Asset Value size class"):
            c[field] += bool(row[field])
    if approvals is not None:
        counts["irish_name_overlap"] = _compare(approvals, names)
    return counts


def audit(path, approvals=None):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook.worksheets[0]
        return {"source": "ECB statistics, investment funds", "sheet": sheet.title,
                "derived_counts": summarize(sheet.values, approvals)}
    finally:
        workbook.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbooks", nargs="+")
    parser.add_argument("--irish-pdf", action="append", help="Repeat for each distinct CBI report")
    args = parser.parse_args()
    approvals = None
    if args.irish_pdf:
        if __package__:
            from .irish_approvals import read_report
        else:
            from irish_approvals import read_report
        approvals = [row for pdf in dict.fromkeys(args.irish_pdf) for row in read_report(pdf)]
    for path in args.workbooks:
        result = audit(path, approvals)
        if approvals is not None:
            result["comparison_source"] = (
                "Central Bank of Ireland. Contains Irish Public Sector Information licensed "
                "under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence. "
                "https://creativecommons.org/licenses/by/4.0/"
            )
        print(json.dumps(result, sort_keys=True))
