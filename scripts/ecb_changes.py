"""Offline ECB IF workbook comparisons. Output aggregate statistics only."""

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

from .ecb_fund_audit import ETF, domestic_rows


def snapshot(rows):
    result = {"IE": {}, "LU": {}}
    for row in domestic_rows(rows):
        result[row["Country of Residence"]][row["ID"]] = row
    return result


def etfs(rows):
    return {key for key, row in rows.items() if row["Type of investment fund"] == ETF}


def changes(old, new):
    """Compare all domestic IDs before interpreting changes to ETF membership."""
    before, after = etfs(old), etfs(new)
    added, removed = after - before, before - after
    result = Counter(
        entered=len(added - old.keys()), disappeared=len(removed - new.keys()),
        retyped_in=len(added & old.keys()), retyped_out=len(removed & new.keys()),
        net=len(after) - len(before),
    )
    for key in before & after:
        a, b = old[key], new[key]
        left, right = a["Management company ID"], b["Management company ID"]
        if left and right and left != right:
            result["manager_changed"] += 1
        elif bool(left) != bool(right):
            result["manager_filled" if right else "manager_lost"] += 1
        result["name_changed"] += a["Name"] != b["Name"]
        result["ucits_changed"] += a["UCITS compliance"] != b["UCITS compliance"]
        result["lei_conflict"] += bool(a["LEI"] and b["LEI"] and a["LEI"] != b["LEI"])
    return result


def market(rows):
    ids = etfs(rows)
    managers = Counter()
    names = {}
    for key in sorted(ids):
        row = rows[key]
        manager = row["Management company ID"]
        if manager:
            managers[manager] += 1
            if row["Management company name"]:
                names[manager] = row["Management company name"]
    known = managers.total()
    return dict(total=len(ids), unknown=len(ids) - known, providers=len(managers),
                ranked=[dict(manager_id=m, name=names.get(m), count=n,
                             pct_all=round(100*n/len(ids), 2), pct_known=round(100*n/known, 2))
                        for m, n in sorted(managers.items(), key=lambda x: (-x[1], x[0]))])


def report_month(path, title):
    filename = Path(getattr(path, "name", path if isinstance(path, str) else "")).stem
    dates = {datetime.strptime(value, "IF_%Y_%m") for value in (filename, title)
             if re.fullmatch(r"IF_\d{4}_\d{2}", value)}
    if len(dates) != 1:
        raise ValueError("Missing or conflicting ECB report month")
    return dates.pop()


def compare(workbooks):
    previous = last = None
    for path in workbooks:
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            sheet = book.worksheets[0]
            month = report_month(path, sheet.title)
            index = month.year * 12 + month.month
            if last is not None and index != last + 1:
                raise ValueError("Expected consecutive monthly workbooks in date order")
            current = snapshot(sheet.values)
        finally:
            book.close()
        for country, rows in current.items():
            yield dict(month=month.strftime("%Y-%m"), country=country,
                       market=market(rows),
                       changes=None if previous is None else changes(previous[country], rows))
        previous, last = current, index


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbooks", nargs="+")
    args = parser.parse_args()
    print(json.dumps({"source": "ECB statistics, IF overview; derived fund counts",
                      "results": list(compare(args.workbooks))}, indent=2))
