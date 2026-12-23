"""Local CBI monthly PDF pilot. Install pdfplumber==0.11.9 separately.

Reads the UCITS sub-fund section only. No network, database or app writes.
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path


def _date(text):
    try:
        return datetime.strptime(text, "%d %B %Y").date()
    except ValueError:
        return None


def approval_rows(lines, *, separate_depositaries=False):
    """Parse the five-column monthly report, rejecting unsupported layouts."""
    period = parent = None
    rows = []
    for page, name, date_text, aifm, manager, depositary, bold in lines:
        if name.startswith("UCITS Sub Funds Approved in "):
            period = datetime.strptime(name.split(" in ", 1)[1], "%B %Y")
            parent = None
            continue
        if not period:
            continue
        if name.startswith("AIF ") and " in " in name:
            break
        if not name and not date_text:
            continue  # Provider addresses
        if name == "Fund" and date_text == "Date of Authorisation":
            continue
        if not name or (not date_text and not (bold and separate_depositaries)):
            raise ValueError(f"Unpaired name/date on page {page}")
        if separate_depositaries:
            depositary = None  # Detached pages cannot be joined by row order.
        if not bold:
            if aifm not in ("", "N/A") or not (manager or depositary or separate_depositaries):
                raise ValueError(f"Unexpected UCITS provider layout on page {page}")
            parent = name, date_text, manager or None, depositary or None, page
            continue
        if aifm not in ("", "N/A") or parent is None:
            raise ValueError(f"Unresolved sub-fund on page {page}")
        day = _date(date_text)
        umbrella, original, company, bank, parent_page = parent
        authorised = _date(original)
        rows.append(dict(
            umbrella=umbrella, authorised=authorised.isoformat() if authorised else None,
            authorisation_text=original, fund=name,
            approved=day.isoformat() if day else None, approval_text=date_text,
            manager=company, depositary=bank,
            parent_page=parent_page, page=page,
            etf_in_name=bool(re.search(r"\bETF\b", name, re.I)),
            date_conflict=(day is None or authorised is None or authorised > day or
                           (day.year, day.month) != (period.year, period.month)),
        ))
    else:
        raise ValueError("Missing UCITS section boundary")
    if not rows:
        raise ValueError("No UCITS sub-fund approvals identified")
    return rows


def _lines(pdf):
    from pdfplumber.utils import cluster_objects

    for number, page in enumerate(pdf.pages, 1):
        words = page.extract_words(x_tolerance=1, y_tolerance=2, extra_attrs=["fontname"])
        for line in cluster_objects(words, "top", 2):
            # Relative column edges in the borderless 2026 report layout.
            cells = [[] for _ in range(5)]
            for word in sorted(line, key=lambda w: w["x0"]):
                x = (word["x0"] + word["x1"]) / (2 * page.width)
                index = sum(x >= edge for edge in (.30, .38, .55, .725))
                cells[index].append(word["text"])
            bold = "bold" in min(line, key=lambda w: w["x0"])["fontname"].lower()
            yield number, *(" ".join(cell) for cell in cells), bold


def read_report(stream):
    import pdfplumber

    with pdfplumber.open(stream) as pdf:
        lines = _lines(pdf)
        header = next(lines, None)
        if not header or header[1:5] != (
            "Fund", "Date of Authorisation", "Alternative Investment Fund Manager",
            "Management Company",
        ) or header[5] not in ("Depositary", ""):
            raise ValueError("Unsupported CBI report header")
        if not header[5]:
            remaining = list(lines)
            if not any(row[1] == "Depositary" and row[0] > 1 for row in remaining):
                raise ValueError("Missing detached depositary section")
            return approval_rows(remaining, separate_depositaries=True)
        return approval_rows(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--details", action="store_true", help="Print local review rows")
    args = parser.parse_args()
    records = read_report(args.pdf)
    print(json.dumps({
        "source": "Central Bank of Ireland, monthly authorised funds, " + args.pdf.name,
        "attribution": "Contains Irish Public Sector Information licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence",
        "licence": "https://creativecommons.org/licenses/by/4.0/",
        "scope": "Extracted UCITS sub-fund approvals only. ETF name matches are not listings.",
        "approvals": len(records),
        "etf_name_matches": sum(r["etf_in_name"] for r in records),
        "date_conflicts": sum(r["date_conflict"] for r in records),
        **({"records": records} if args.details else {}),
    }, indent=2))
