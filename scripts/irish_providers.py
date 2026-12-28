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
    parser.add_argument("reports", type=Path, nargs="+")
    args = parser.parse_args()
    print(build((path.name, read_report(path)) for path in args.reports), end="")
