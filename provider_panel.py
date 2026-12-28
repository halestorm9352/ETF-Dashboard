"""Dated aggregate observations from Irish UCITS sub-fund approval reports."""

import json
from collections import Counter


PERIODS = {"Jan-Jun 2026": ("2026-01", "2026-06"), "Jul-Dec 2025": ("2025-07", "2025-12"),
           "Jan-Jun 2025": ("2025-01", "2025-06"), "All 18 months": ("2025-01", "2026-06")}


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
    show_mix = st.radio("Depositary view", ["Rankings", "Manager concentration"],
                        horizontal=True, label_visibility="collapsed") == "Manager concentration"
    left, right = st.columns([1, 2])
    period = left.selectbox("Report period", list(PERIODS))
    pairs = period_rows(data, period)
    manager = None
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
    st.caption("Derived from [Central Bank of Ireland monthly reports]"
               "(https://www.centralbank.ie/regulation/industry-market-sectors/funds). "
               "Each approval is assigned to the depositary reported for its umbrella. "
               "Contains Irish Public Sector Information licensed under a Creative Commons "
               "Attribution 4.0 International (CC BY 4.0) [licence](https://creativecommons.org/licenses/by/4.0/).")
