"""Dated aggregate observations from Irish UCITS sub-fund approval reports."""

import json
from collections import Counter
from datetime import date
from urllib.parse import urlsplit


PERIODS = {"Jan-Jun 2026": ("2026-01", "2026-06"), "Jul-Dec 2025": ("2025-07", "2025-12"),
           "Jan-Jun 2025": ("2025-01", "2025-06"), "All 18 months": ("2025-01", "2026-06")}

CBI_BASE = "https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/"
# Names on the CBI site are irregular, including 'monthy' in three files.
REPORTS = {
    "2025-01": "monthly-list-authorised-funds---january-2025.pdf",
    "2025-02": "monthly-list-authorised-funds-february-2025.pdf",
    "2025-03": "monthly-list-authorised-funds-march-2025.pdf",
    "2025-04": "monthly-list-authorised-funds-april-2025.pdf",
    "2025-05": "monthly-list-authorised-funds-may-2025.pdf",
    "2025-06": "monthly-list-authorised-funds---june-2025.xlsx",
    "2025-07": "monthy-list-authorised-funds---july-2025.xlsx",
    "2025-08": "monthly-list-authorised-funds---august-2025.xlsx",
    "2025-09": "monthly-list-authorised-funds---september-2025.xlsx",
    "2025-10": "monthy-list-authorised-funds---october-2025.xlsx",
    "2025-11": "monthy-list-authorised-funds---november-2025.xlsx",
    "2025-12": "monthly-list-authorised-funds---december-2025.xlsx",
    "2026-01": "monthly-list-authorised-funds---january-2026.pdf",
    "2026-02": "monthly-list-authorised-funds---february-2026.pdf",
    "2026-03": "monthly-authorised-funds-march-2026.pdf",
    "2026-04": "monthly-list-authorised-funds-april-2026.pdf",
    "2026-05": "monthly-list-authorised-funds-may-2026.pdf",
    "2026-06": "monthly-list-authorised-funds-june-2026.pdf",
}


def relationship_history(data, period, bank=None):
    """One row per active pair, using only evidence through the selected end."""
    start, end = PERIODS[period]
    months = sorted(month for month in data if month <= end)
    history = {}
    for month in months:
        for manager, provider, n in data[month]:
            if not manager or not provider or (bank and provider != bank):
                continue
            history.setdefault((manager, provider), Counter())[month] += n
    rows = []
    for (manager, provider), counts in history.items():
        selected = sum(n for month, n in counts.items() if month >= start)
        if not selected:
            continue
        first = min(counts)
        status = ("Baseline" if months[0] >= start else
                  "Previously seen" if first < start else "First observed")
        rows.append({"Management company": manager, "Depositary": provider,
                     "History": status, "First report": first, "Approvals": selected})
    rows.sort(key=lambda r: (r["History"], -r["Approvals"], r["Management company"], r["Depositary"]))
    return rows, history


def render_history(st, data, period, bank):
    rows, history = relationship_history(data, period, bank)
    if not rows:
        st.info("No named pairs for this selection.")
        return
    baseline = rows[0]["History"] == "Baseline"
    first = [r for r in rows if r["History"] == "First observed"]
    a, b, c = st.columns(3)
    a.metric("Active pairs", len(rows))
    b.metric("First observed", "N/A" if baseline else len(first))
    c.metric("First-observed approvals" if not baseline else "Baseline approvals",
             sum(r["Approvals"] for r in (rows if baseline else first)))
    if baseline:
        st.caption("Baseline: no earlier reports in the sample for comparison.")
    else:
        st.caption("First observed means no earlier ETF-named approval for this pair since January 2025, "
                   "not a new appointment. Counts include all selected approvals on those pairs. "
                   "February 2026 has 30 unmatched approvals. Changes of legal name can create new pairs.")
    st.dataframe(rows, hide_index=True, width="stretch")
    if any(r["Management company"] == "UBS ASSET MANAGEMENT (EUROPE) S.A."
           and r["Depositary"].startswith("State Street") for r in first):
        st.caption("UBS / State Street: possible manager succession. The prior UBS Irish manager "
                   "also appeared with State Street in 2025.")
    choices = [(r["Management company"], r["Depositary"]) for r in rows]
    pair = st.selectbox("Check a pair against the reports", choices, format_func=lambda p: " / ".join(p))
    st.caption("Full history through the selected end. In each CBI report, check the UCITS sub-fund "
               "approvals section for ETF-named entries under the matching umbrella providers.")
    trail = [{"Month": month, "Approvals": n, "CBI report": CBI_BASE + REPORTS[month]}
             for month, n in history[pair].items()]
    st.dataframe(trail, hide_index=True, height="content", width="stretch", column_config={
        "CBI report": st.column_config.LinkColumn(display_text="Open original"),
    })


def period_rows(data, period):
    start, end = PERIODS[period]
    return [row for month, rows in data.items() if start <= month <= end for row in rows]


def manager_mix(relationships, bank):
    """Named management companies for one bank; missing labels are not a company."""
    counts = [(manager, n) for (manager, provider), n in relationships.items()
              if provider == bank and manager]
    return sorted(counts, key=lambda item: (-item[1], item[0]))


def concentration(ranking, relationships):
    rows = []
    for item in ranking:
        bank, total = item["Depositary"], item["Approvals"]
        mix = manager_mix(relationships, bank)
        top = mix[0][1] if mix else 0
        leaders = [manager for manager, n in mix if n == top]
        rows.append({"Depositary": bank, "Approvals": total, "Managers": len(mix),
                     "Largest share": 100 * top / total if mix else None,
                     "Top manager": ", ".join(leaders) or "Unknown"})
    return rows


def momentum(previous, current, manager=None):
    """Compare matched shares, bounding each bank independently over all missing links."""
    def counts(rows):
        total, matched, ranking, links = summarize(rows, manager)
        return total, matched, Counter({r["Depositary"]: r["Approvals"] for r in ranking}), links

    old, old_known, before, _ = counts(previous)
    new, new_known, after, links = counts(current)
    if not old_known or not new_known:
        return []
    changes = []
    for bank in sorted(before.keys() | after.keys()):
        a, b = before[bank], after[bank]
        # Cross-multiply to leave exact ties unresolved even before rounding.
        low = b * old - (a + old - old_known) * new
        high = (b + new - new_known) * old - a * new
        direction = ("Gain" if low > 0 else "Decline" if high < 0 else
                     "Flat" if low == high else "Uncertain")
        changes.append({"Depositary": bank, "Prior": a, "Selected": b,
                        "Change (pp)": 100 * (b / new_known - a / old_known),
                        "Direction": direction})
        if not manager:
            companies = {m: n for (m, provider), n in links.items() if provider == bank}
            peak = max(companies.values(), default=0)
            leaders = sorted(m or "Unknown" for m, n in companies.items() if n == peak)
            changes[-1]["Top manager (selected)"] = (
                f"{', '.join(leaders)} ({peak} each)" if len(leaders) > 1 else
                f"{leaders[0]} ({peak})" if leaders else "-"
            )
    return sorted(changes, key=lambda item: -item["Change (pp)"])


def summarize(pairs, manager=None):
    banks = Counter()
    relationships = Counter()
    total = 0
    for company, bank, count in pairs:
        if manager and company != manager:
            continue
        total += count
        if bank:
            banks[bank] += count
            relationships[company, bank] += count
    matched = banks.total()
    ranking = [
        {"Depositary": bank, "Approvals": n, "Matched share": 100 * n / matched}
        for bank, n in sorted(banks.items(), key=lambda x: (-x[1], x[0]))
    ]
    return total, matched, ranking, relationships


def render_concentration(st, ranking, relationships, bank):
    st.caption("Managers are distinct reported companies, not corporate groups. Largest share "
               "is one manager's share of that depositary's matched approvals. Ties show each leader.")
    st.dataframe(concentration(ranking, relationships), hide_index=True, width="stretch",
                 height="content", column_config={
                     "Largest share": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
                 })
    st.markdown(f"**{bank}**")
    mix = manager_mix(relationships, bank)
    missing = relationships.get(("", bank), 0)
    if missing:
        mix.append(("Unknown manager", missing))
    total = sum(n for _, n in mix)
    st.dataframe([{"Management company": name, "Approvals": n, "Share": 100 * n / total}
                  for name, n in mix], hide_index=True, height="content", width="stretch",
                 column_config={"Management company": st.column_config.TextColumn(width="large"),
                                "Share": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%")})


MANCOS = {"Carne": "Carne Global Fund Managers (Ireland) Limited",
          "Waystone": "Waystone Management Company (IE) Limited",
          "Allfunds": "Allfunds Investment Solutions",
          "FundRock": "FundRock Management Company SA",
          "HANetf": "HANetf Management Limited",
          "IQ-EQ": "IQEQ Fund Management (Ireland) Limited"}
DEPOSITARIES = {"Northern Trust": "Northern Trust Fiduciary Services (Ireland) Limited",
                "US Bank": "U.S. BANK EUROPE DESIGNATED ACTIVITY COMPANY",
                "Elavon": "Elavon Financial Services Designated Activity Company trading as U.S. Bank Depositary Services Limited",
                "HSBC": "HSBC Continental Europe",
                "Citi": "Citi Depositary Services Ireland Designated Activity Company",
                "BBH": "Brown Brothers Harriman Trustee Services (Ireland) Limited",
                "BNY": "BNY Mellon SA/NV Dublin Branch",
                "SEI": "SEI Investments - Depositary and Custodial Services (Ireland) Limited",
                "State Street": "State Street Custodial Services (Ireland) Limited",
                "JPM": "J.P. Morgan SE, Dublin Branch"}


def reviewed_approvals(evidence):
    """References are one-based UCITS child positions before filtering, not permanent IDs."""
    seen = set()
    for month, label, bank, umbrella, firm, positions, note in evidence["reviewed"]:
        source = evidence["sources"][umbrella]
        url = urlsplit(source["url"])
        if url.scheme != "https" or not url.hostname or not isinstance(firm, str) or not firm.strip():
            raise ValueError("Missing manager or supporting source")
        date.fromisoformat(source["as_of"])
        if month not in REPORTS or not isinstance(positions, list) or not positions:
            raise ValueError("Missing approval references")
        for position, product in positions:
            if not isinstance(product, str) or not product.strip():
                raise ValueError("Missing fund name check")
            if type(position) is not int or position < 1 or (month, position) in seen:
                raise ValueError(f"Invalid or duplicate approval: {month}/{position}")
            seen.add((month, position))
            if source["roles"].get(f"{month}/{position}") != firm:
                raise ValueError(f"Source does not cover this manager and approval: {month}/{position}")
        yield month, MANCOS[label], DEPOSITARIES[bank], umbrella, firm, positions, note


def underlying_firms(data, evidence, period, manco=None):
    """Subtract reviewed aggregate counts, never project an umbrella role to other months."""
    start, end = PERIODS[period]
    remaining = Counter()
    for month, pairs in data.items():
        if start <= month <= end:
            for manager, bank, count in pairs:
                if manager in MANCOS.values() and (not manco or manager == MANCOS[manco]):
                    remaining[month, manager, bank] += count
    total = remaining.total()
    rows = []
    for month, manager, bank, umbrella, firm, positions, note in reviewed_approvals(evidence):
        if not start <= month <= end or (manco and manager != MANCOS[manco]):
            continue
        count = len(positions)
        key = month, manager, bank
        if not 0 < count <= remaining[key]:
            raise ValueError("Role evidence exceeds matching approvals")
        remaining[key] -= count
        source = evidence["sources"][umbrella]
        rows.append({"Investment manager": firm, "Umbrella": umbrella, "ManCo": key[1],
                     "CBI depositary": key[2] or "Unmatched", "Approvals": count, "Month": month,
                     "Report date": source["as_of"], "Evidence": source["url"],
                     "CBI": CBI_BASE + REPORTS[month], "Notes": note})
    gaps = [{"Month": m, "ManCo": manager, "Depositary": bank or "Unmatched", "Approvals": n,
             "CBI": CBI_BASE + REPORTS[m]} for (m, manager, bank), n in remaining.items() if n]
    return total, rows, gaps


def render_firms(st, path, data, period, manco):
    try:
        evidence = json.loads(path.with_name("irish_manager_evidence.json").read_text("utf-8"))
        total, rows, gaps = underlying_firms(data, evidence, period, manco)
    except (OSError, KeyError, ValueError, TypeError):
        st.info("Underlying firm evidence is unavailable for this selection.")
        return
    verified = sum(row["Approvals"] for row in rows)
    st.markdown(f"**{verified} of {total} approvals linked to a named investment manager**")
    if manco in (None, "HANetf") and PERIODS[period][1] == "2026-06":
        st.caption("The [BlueSphere prospectus](https://hanetf.com/wp-content/assets/upload/Prospectus-ICAV-BLUESPHERE-all-all.pdf#page=11) "
                   "allows fund-specific exceptions. The interim report does not cover Emerging Markets.")
        st.caption("June 2026: HANetf II has conflicting authorization dates. "
                   "The CBI report dates the umbrella to 22 August 2026, but the "
                   "[audited accounts](https://hanetf.com/wp-content/assets/HANetf%20ICAV%20II%20AFS%2031.3.2025%20Signed.pdf#page=7) "
                   "say 22 August 2024. Do not use the disputed date for timing. "
                   "[Space was renamed Seraphim New Space](https://api.gleif.org/api/v1/lei-records/2549004JAUPII35UZQ88).")
    st.caption("Selected platforms only. Management companies and depositaries come from the original "
               "CBI approval reports. Fund-specific documents identify investment managers separately "
               "and may be later or name a different management company. The investment manager is "
               "not necessarily the sponsor. These records do not establish simultaneous appointments, "
               "mandate transfers or who selected the depositary. Counts include unmatched depositaries.")
    st.caption("Evidence as of: document date, reporting-period end or rolling product-data date, "
               "not necessarily a publication or appointment date.")
    if any(row["Month"] == "2026-04" and row["Umbrella"] == "Allsolutions ETF ICAV (Emerging Markets)"
           for row in rows):
        st.warning("UniActive Q Equities Emerging Markets Enhanced: the April 2026 CBI approval "
                   "identifies Allfunds Investment Solutions. Later product documentation identifies "
                   "Waystone Management Company (IE) Limited and Quoniam Asset Management GmbH. "
                   "The timing of any management-company change is not established.")
    links = {"Evidence": st.column_config.LinkColumn(display_text="Source"),
             "CBI": st.column_config.LinkColumn(display_text="CBI report"),
             "ManCo": "ManCo at approval", "Month": "CBI report month",
             "Report date": "Evidence as of", "Depositary": "CBI depositary"}
    if rows:
        st.dataframe(rows, hide_index=True, width="stretch", height="content", column_config=links)
    if gaps:
        pending = total - verified
        with st.expander(f"Awaiting role verification ({pending} {'approval' if pending == 1 else 'approvals'})"):
            st.dataframe(gaps, hide_index=True, width="stretch", column_config=links)


def render_ireland(path):
    import streamlit as st
    import pandas as pd

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        st.info("Irish provider data is unavailable.")
        return

    st.subheader("Irish depositary rankings")
    st.caption("ETF-named UCITS sub-fund approvals, January 2025 to June 2026. "
               "Historical sample, not live listings, AUM or confirmed mandate wins.")
    view = st.radio("Depositary view", ["Rankings", "Manager concentration", "Relationship history", "Underlying firms"],
                    horizontal=True, label_visibility="collapsed")
    show_mix = view == "Manager concentration"
    left, right = st.columns([1, 2])
    period = left.selectbox("Report period", list(PERIODS))
    pairs = period_rows(data, period)
    manager = None
    if view == "Underlying firms":
        manco = right.selectbox("ManCo at approval", list(MANCOS), index=None, placeholder="All reviewed platforms")
        render_firms(st, path, data, period, manco)
        render_source(st)
        return
    if view == "Relationship history":
        banks = sorted({b for m, b, _ in pairs if m and b}, key=str.casefold)
        bank = right.selectbox("Depositary", banks, index=None, placeholder="All depositaries")
        render_history(st, data, period, bank)
        render_source(st)
        return
    if not show_mix:
        managers = sorted({m for m, _, _ in pairs if m}, key=str.casefold)
        manager = right.selectbox("Management company", managers, index=None, placeholder="All companies")
    total, matched, ranking, relationships = summarize(pairs, manager)
    if ranking and show_mix:
        bank = right.selectbox("Depositary breakdown", [r["Depositary"] for r in ranking])
    a, b, c = st.columns(3)
    a.metric("Approvals", total)
    b.metric("Depositary matched", matched)
    c.metric("Unmatched", total - matched)
    if total > matched:
        st.caption("Unmatched approvals are excluded from shares. February 2026 separates "
                   "depositaries from fund rows; missing links could change the ranking.")
    if ranking and show_mix:
        render_concentration(st, ranking, relationships, bank)
    elif ranking:
        st.dataframe(ranking, hide_index=True, width="stretch", height="content", column_config={
            "Depositary": st.column_config.TextColumn(width="large"),
            "Matched share": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
        })
        with st.expander("Management company by depositary"):
            matrix = pd.Series(dict(relationships)).unstack(fill_value=0)
            matrix.index.name = "Management company"
            st.dataframe(matrix, width="stretch")
    else:
        st.info("No direct depositary matches for this selection.")
    prior = {"Jan-Jun 2026": "Jul-Dec 2025", "Jul-Dec 2025": "Jan-Jun 2025"}.get(period)
    if prior and not show_mix:
        previous = period_rows(data, prior)
        changes = momentum(previous, pairs, manager)
        st.markdown(f"**Share movement vs {prior}**")
        if changes:
            old, known, _, _ = summarize(previous, manager)
            st.caption(f"Prior: {known} of {old} matched. Counts show approvals. Change is in "
                       "percentage points of matched approvals. Uncertain means missing links "
                       "could erase or reverse the change.")
            st.dataframe(changes, hide_index=True, width="stretch", height="content", column_config={
                "Depositary": st.column_config.TextColumn(width="large"),
                "Change (pp)": st.column_config.NumberColumn(format="%+.1f"),
            })
        else:
            st.caption("A comparison requires matched approvals in both periods.")
    render_source(st)


def render_source(st):
    st.caption("Derived from [Central Bank of Ireland monthly reports]"
               "(https://www.centralbank.ie/regulation/industry-market-sectors/funds). "
               "Each approval is assigned to the depositary reported for its umbrella. "
               "Contains Irish Public Sector Information licensed under a Creative Commons "
               "Attribution 4.0 International (CC BY 4.0) [licence](https://creativecommons.org/licenses/by/4.0/).")
