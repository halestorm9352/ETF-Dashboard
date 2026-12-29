"""Aggregate CBI monthly approval reports offline. Run as python -m scripts.irish_providers."""

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from .irish_approvals import read_report


# Reviewed report spelling variants only. Do not merge corporate families.
ALIASES = {
    "Hanetf Management Limited": "HANetf Management Limited",
    "SEI Investments \u2013 Depositary and Custodial Services (Ireland) Limited":
        "SEI Investments - Depositary and Custodial Services (Ireland) Limited",
    "JP Morgan SE Dublin Branch": "J.P. Morgan SE, Dublin Branch",
    "J.P. Morgan SE \u2013 Dublin Branch": "J.P. Morgan SE, Dublin Branch",
    "The Bank of New York Mellon SA/NV, Dublin Branch": "BNY Mellon SA/NV Dublin Branch",
    "State Steet Custodial Services (Ireland) Limited": "State Street Custodial Services (Ireland) Limited",
    "Blackrock Asset Management Ireland Limited": "BlackRock Asset Management Ireland Limited",
    "Carne Global Fund Managers (Ireland) Limitd": "Carne Global Fund Managers (Ireland) Limited",
    "Fineco Asset Management dac": "Fineco Asset Management DAC",
}


def aggregate(rows):
    def label(value):
        name = " ".join((value or "").split())
        return ALIASES.get(name, name)

    counts = Counter((label(r["manager"]), label(r["depositary"]))
                     for r in rows if r["etf_in_name"])
    return [[manager, bank, n] for (manager, bank), n in sorted(counts.items())]


def _product_matches(product, name):
    words = re.findall(r"\w+", product.casefold())
    if not any(len(w) >= 3 and w not in {"etf", "ucits", "fund", "active", "equity"} for w in words):
        return False
    return bool(re.search(r"(?<!\w)" + re.escape(product.strip()) + r"(?!\w)", name, re.I))


def verify_roles(evidence, reports):
    """Check the cited positions against original reports without retaining source rows."""
    from provider_panel import reviewed_approvals

    checked = 0
    for month, manager, bank, source, firm, positions, _ in reviewed_approvals(evidence):
        umbrella = evidence["sources"][source]["umbrella"]
        if umbrella == "Janus Henderson ICAV" and month < "2025-09":
            umbrella = "Tabula ICAV"  # September 2025 rename, financial report p.81.
        rows = reports[month]
        for position, product in positions:
            if position > len(rows):
                raise ValueError(f"Missing approval: {month}/{position}")
            row = rows[position - 1]
            matches = [i for i, child in enumerate(rows, 1)
                       if child["umbrella"] == umbrella and child["etf_in_name"]
                       and _product_matches(product, child["fund"])]
            if matches != [position] or aggregate([row]) != [[manager, bank, 1]]:
                raise ValueError(f"Approval does not match {firm}: {month}/{position}")
            checked += 1
    return checked


def verify_release(evidence, paths, expected, reader=read_report):
    """Validate the entire report inventory before reading any revision."""
    from provider_panel import REPORTS

    months = {name: month for month, name in REPORTS.items()}
    selected = {}
    for path in paths:
        if path.name not in months:
            raise ValueError(f"Unknown CBI report: {path.name}")
        month = months[path.name]
        if month in selected:
            raise ValueError(f"Duplicate month: {month}")
        selected[month] = path
    missing = REPORTS.keys() - selected.keys()
    if missing:
        raise ValueError(f"Missing reports: {sorted(missing)}")
    if expected.keys() != REPORTS.keys():
        raise ValueError("Unexpected committed aggregate months")
    reports = {}
    for month in sorted(selected):
        rows = reader(selected[month])
        if aggregate(rows) != expected[month]:
            raise ValueError(f"Aggregate mismatch: {month}")
        reports[month] = rows
    return verify_roles(evidence, reports)


def build(reports):
    result = {}
    for filename, rows in reports:
        suffix = re.search(r"([a-z]+-\d{4})\.(?:pdf|xlsx)$", filename, re.I)
        if not suffix:
            raise ValueError(f"Unknown report month: {filename}")
        month = datetime.strptime(suffix[1], "%B-%Y").strftime("%Y-%m")
        if month in result:
            raise ValueError(f"Duplicate month: {month}")
        result[month] = aggregate(rows)
    months = []
    for month, pairs in sorted(result.items()):
        lines = [json.dumps(pair, ensure_ascii=False, separators=(",", ":")) for pair in pairs]
        months.append(f'  "{month}": [\n    ' + ",\n    ".join(lines) + "\n  ]")
    return "{\n" + ",\n".join(months) + "\n}\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-roles", type=Path, help="Check manager evidence instead of producing aggregates")
    parser.add_argument("reports", type=Path, nargs="+")
    args = parser.parse_args()
    if args.verify_roles:
        evidence = json.loads(args.verify_roles.read_text("utf-8"))
        baseline = Path(__file__).resolve().parents[1] / "data" / "irish_providers.json"
        expected = json.loads(baseline.read_text("utf-8"))
        checked = verify_release(evidence, args.reports, expected)
        print(f"Reconciled {len(expected)} reports; checked {checked} approval references")
        raise SystemExit
    print(build((path.name, read_report(path)) for path in args.reports), end="")
