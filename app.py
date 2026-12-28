import importlib
from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st
from datetime import datetime, timedelta, timezone
from html import escape
from zoneinfo import ZoneInfo

from config import (
    classify_flow_group,
    CIK_GROUP_LOOKUP,
    CIK_GROUP_OPTIONS,
    DATA_VERSION,
    FLOW_VIEW_OPTIONS,
    SERIES_NEW_MONTHS,
)


EXPECTED_MODULE_CONTRACT_VERSION = 12


def _require_current_module_contract(module):
    if getattr(module, "MODULE_CONTRACT_VERSION", None) != EXPECTED_MODULE_CONTRACT_VERSION:
        module = importlib.reload(module)
    if getattr(module, "MODULE_CONTRACT_VERSION", None) != EXPECTED_MODULE_CONTRACT_VERSION:
        st.error("Deployed modules are out of sync; reboot the app.")
        st.stop()
    return module

import sec_parsers as sec_parsers_module

sec_parsers_module = _require_current_module_contract(sec_parsers_module)

import sec_filings as sec_filings_module

sec_filings_module = _require_current_module_contract(sec_filings_module)

derive_latest_fund_rows = sec_filings_module.derive_latest_fund_rows
fetch_filing_events = sec_filings_module.fetch_filing_events
normalize_event_ticker = sec_filings_module.normalize_event_ticker
fetch_series_registration_date = sec_filings_module.fetch_series_registration_date
import app_data

# Streamlit can rerun the entry point with the previous deployment's module.
if not hasattr(app_data, "store_freshness_warning"):
    importlib.reload(app_data)

from app_data import (
    load_launch_brief,
    load_store_first_filing_events,
    load_store_series_registry,
    resolve_series_registration_status,
)
from data_export import export_events_csv, export_snapshot_csv, read_store_bytes
import provider_panel
from theme_classifier import THEME_ORDER, classify_primary_theme, summarize_themes
from readiness import (
    DEFAULT_VISIBLE_STATUSES,
    EFFECTIVE_AMENDMENT,
    EXISTING_FUND_AMENDMENT,
    HIDDEN_BY_DEFAULT_STATUSES,
    LAUNCHED_STALE,
    RECENTLY_LAUNCHED,
    ROUTINE_485B_UPDATE,
    TIMING_UNDETECTED,
    UPCOMING_LAUNCH,
    add_launch_readiness_columns,
    series_ids_requiring_age_lookup,
)


PROJECT_ROOT = Path(__file__).resolve().parent
STORE_PATH = PROJECT_ROOT / "data" / "etf_dash.sqlite"
BRIEF_PATH = PROJECT_ROOT / "data" / "launch_brief.json"
DATA_SPEC_PATH = PROJECT_ROOT / "PROJECT_CONTEXT.md"


st.set_page_config(page_title="ETF Dash", layout="wide")
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=PT+Sans+Narrow:wght@400;700&display=swap');

    :root {
        --etf-accent: #138a36;
        --etf-card: #121722;
        --etf-border: rgba(255, 255, 255, 0.08);
        --etf-muted: #aeb7c7;
        --etf-text: #f3f6fb;
        --etf-soft: #0f131b;
    }

    html, body, [class*="css"], [data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"],
    [data-testid="stDataFrame"], [data-testid="stForm"], [data-testid="stDateInputField"] input,
    button, table, thead, tbody, tr, th, td, input {
        font-family: 'PT Sans Narrow', sans-serif !important;
        color: var(--etf-text);
    }

    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stAppViewContainer"] > .main {
        background: #0f131b !important;
    }

    .block-container {
        padding-top: 3.1rem;
        max-width: 1400px;
    }

    .etf-brand {
        font-size: 2.05rem;
        font-weight: 700;
        letter-spacing: 0.01em;
        margin-bottom: 0.15rem;
        color: var(--etf-accent);
    }

    .etf-tagline {
        color: var(--etf-muted);
        font-size: 0.95rem;
        margin-bottom: 1rem;
    }

    .etf-brief-text {
        color: #fafafa;
        font-size: 0.88rem;
        line-height: 1.3;
        margin: 0 0 0.18rem;
    }

    .etf-brief-summary {
        margin-bottom: 0.55rem;
    }

    .etf-brief-label {
        font-weight: 700;
        margin-bottom: 0.35rem;
    }

    .etf-card {
        border: 1px solid var(--etf-border);
        background: var(--etf-card);
        border-radius: 18px;
        padding: 1rem 1.1rem;
        margin-bottom: 1rem;
    }

    .etf-card-label {
        color: var(--etf-muted);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-size: 0.66rem;
        margin-bottom: 0.35rem;
    }

    .etf-card-value {
        font-size: 1.65rem;
        font-weight: 700;
    }

    .etf-theme-strip {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
        gap: 0.75rem;
        margin: 0.2rem 0 1rem;
    }

    .etf-theme-card {
        border: 1px solid var(--etf-border);
        background: rgba(18, 23, 34, 0.74);
        border-radius: 16px;
        padding: 0.8rem 0.9rem;
    }

    .etf-theme-label {
        color: var(--etf-muted);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-size: 0.62rem;
        margin-bottom: 0.25rem;
    }

    .etf-theme-value {
        font-size: 1.35rem;
        font-weight: 700;
    }

    .etf-section-title {
        font-size: 1.35rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
        color: var(--etf-text);
    }

    .etf-section-copy {
        color: var(--etf-muted);
        margin-bottom: 0.8rem;
    }

    a, a:visited {
        color: #1357c5;
    }

    [data-testid="stDateInputField"] input, div[data-baseweb="input"] input {
        background: #1d2330 !important;
        color: var(--etf-text) !important;
    }

    div[data-baseweb="base-input"] {
        background: #1d2330 !important;
        border: 1px solid var(--etf-border) !important;
    }

    div[data-testid="stForm"] {
        border: 1px solid var(--etf-border);
        border-radius: 16px;
        padding: 0.8rem 0.9rem 0.2rem;
        background: var(--etf-card);
    }

    div[data-testid="stFormSubmitButton"] > button {
        width: 100%;
        min-height: 3.15rem;
        white-space: nowrap;
        background: #000000 !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 14px !important;
    }

    div[data-testid="stFormSubmitButton"] > button:hover,
    div[data-testid="stFormSubmitButton"] > button:focus {
        background: #111111 !important;
        color: #ffffff !important;
        border-color: rgba(255, 255, 255, 0.28) !important;
    }

    div[data-testid="stDownloadButton"] > button {
        min-height: 2.85rem;
        white-space: nowrap;
        background: #000000 !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 14px !important;
        padding: 0.2rem 1rem !important;
        font-weight: 700 !important;
    }

    div[data-testid="stDownloadButton"] > button:hover,
    div[data-testid="stDownloadButton"] > button:focus {
        background: #111111 !important;
        color: #ffffff !important;
        border-color: rgba(255, 255, 255, 0.28) !important;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid var(--etf-border);
        border-radius: 16px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=1800)
def load_filing_events(data_version, refresh_token, start_date, end_date, selected_ciks):
    event_results, notices = load_store_first_filing_events(
        STORE_PATH,
        start_date,
        end_date,
        selected_ciks,
        live_fetch=fetch_filing_events,
    )
    for notice in notices:
        renderer = st.warning if notice.get("level") == "warning" else st.info
        renderer(notice.get("message", "Temporary data source issue."))
    return (
        list(event_results),
        list(event_results.statuses),
        dict(event_results.mapping_status),
        datetime.now(timezone.utc),
    )


@st.cache_data
def load_series_registry(data_version, refresh_token):
    return load_store_series_registry(STORE_PATH)


@st.cache_data
def load_live_series_registration_status(data_version, refresh_token, series_id):
    return dict(fetch_series_registration_date(series_id))


@st.cache_data
def load_events_csv_export(data_version, store_mtime_ns):
    return export_events_csv(STORE_PATH)


@st.cache_data
def load_snapshot_csv_export(data_version, store_mtime_ns, as_of_date):
    return export_snapshot_csv(STORE_PATH, today=as_of_date)


def load_series_registration_status(
    data_version,
    refresh_token,
    series_id,
    series_registry,
):
    return resolve_series_registration_status(
        series_id,
        series_registry,
        live_fetch=lambda missing_series_id: load_live_series_registration_status(
            data_version,
            refresh_token,
            missing_series_id,
        ),
    )


def _issuer_groups_for_segment(segment):
    if segment == "All":
        return list(CIK_GROUP_OPTIONS)
    return [
        group_name
        for group_name in CIK_GROUP_OPTIONS
        if classify_flow_group(group_name) == segment
    ]


def _latest_snapshot_workbook(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Latest Snapshot")
        worksheet = writer.sheets["Latest Snapshot"]
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions
        for column_cells in worksheet.columns:
            max_length = max(len(str(cell.value or "")) for cell in column_cells)
            worksheet.column_dimensions[column_cells[0].column_letter].width = min(
                max(max_length + 2, 12),
                48,
            )
    return output.getvalue()


def _brief_markdown(text, css_class=""):
    classes = "etf-brief-text"
    if css_class:
        classes += f" {css_class}"
    st.markdown(
        f'<div class="{classes}">{escape(str(text))}</div>',
        unsafe_allow_html=True,
    )


def _file_mtime_ns(path):
    try:
        return Path(path).stat().st_mtime_ns
    except OSError:
        return None


def _read_optional_bytes(path):
    try:
        target = Path(path)
        return target.read_bytes() if target.is_file() else None
    except OSError:
        return None


default_end = datetime.today().date()
year_start = datetime(default_end.year, 1, 1).date()
default_start = max(year_start, default_end - timedelta(days=14))
if "search_start_date" not in st.session_state:
    st.session_state.search_start_date = default_start
if "search_end_date" not in st.session_state:
    st.session_state.search_end_date = default_end
if "search_issuer_segment" not in st.session_state:
    st.session_state.search_issuer_segment = "All"
if st.session_state.search_issuer_segment not in FLOW_VIEW_OPTIONS:
    st.session_state.search_issuer_segment = "All"
if "search_issuer_groups" not in st.session_state:
    st.session_state.search_issuer_groups = []
if "search_refresh_token" not in st.session_state:
    st.session_state.search_refresh_token = 0
if "search_requested" not in st.session_state:
    st.session_state.search_requested = False
if "search_force_refresh" not in st.session_state:
    st.session_state.search_force_refresh = False


def _submit_filing_search():
    if st.session_state.search_start_date < year_start:
        st.session_state.search_start_date = year_start
    if st.session_state.search_end_date < year_start:
        st.session_state.search_end_date = year_start
    st.session_state.search_requested = True
    if st.session_state.search_force_refresh:
        st.session_state.search_refresh_token += 1
    st.session_state.search_force_refresh = False


st.markdown(
    """
    <div class="etf-brand">ETF Dash</div>
    <div class="etf-tagline">US registration filings and Irish ETF provider activity.</div>
    """,
    unsafe_allow_html=True,
)

us, ireland = st.tabs(["US Filings", "Ireland | Depositaries"])
with ireland:
    # Cloud can pick up the new aggregate before restarting the Python module.
    if not hasattr(provider_panel, "render_concentration"):
        importlib.reload(provider_panel)
    st.fragment(provider_panel.render_ireland)(PROJECT_ROOT / "data" / "irish_providers.json")

coverage_warning = (
    app_data.store_freshness_warning(STORE_PATH)
    if hasattr(app_data, "store_freshness_warning")
    else "Stored coverage could not be verified during deployment."
)
if coverage_warning:
    us.warning(coverage_warning)

brief_data = load_launch_brief(BRIEF_PATH)
if brief_data is not None:
    with us.expander("Launch Pipeline Brief", expanded=False):
        _brief_markdown(
            f"As of {brief_data.get('as_of', 'unknown')} - "
            f"{brief_data.get('total', 0)} funds in the forward pipeline "
            f"({brief_data.get('upcoming', 0)} upcoming, "
            f"{brief_data.get('initial_review', 0)} initial review).",
            "etf-brief-summary",
        )
        filer_col, theme_col = st.columns(2)
        with filer_col:
            _brief_markdown("Top Filers", "etf-brief-label")
            for item in brief_data.get("top_filers", []):
                _brief_markdown(
                    f"{item.get('name', 'Unknown filer')}: "
                    f"{item.get('count', 0)}"
                )
        with theme_col:
            _brief_markdown("Top Themes", "etf-brief-label")
            for item in brief_data.get("top_themes", []):
                _brief_markdown(
                    f"{item.get('name', 'Other')}: {item.get('count', 0)}"
                )
        st.caption(
            "Based on stored filings as of the date above. Live searches may include newer filings."
        )

store_mtime_ns = _file_mtime_ns(STORE_PATH)
store_bytes = read_store_bytes(STORE_PATH)
events_csv = load_events_csv_export(DATA_VERSION, store_mtime_ns)
snapshot_csv = load_snapshot_csv_export(
    DATA_VERSION,
    store_mtime_ns,
    default_end,
)
brief_bytes = _read_optional_bytes(BRIEF_PATH)
data_spec_bytes = _read_optional_bytes(DATA_SPEC_PATH)
downloads = [
    (
        "Download filing database (SQLite)",
        store_bytes,
        "etf_dash.sqlite",
        "application/octet-stream",
        "download_filing_database",
    ),
    (
        "Download all filing events (CSV)",
        events_csv,
        "etf_dash_filing_events.csv",
        "text/csv",
        "download_filing_events_csv",
    ),
    (
        "Download current snapshot (CSV)",
        snapshot_csv,
        f"etf_dash_snapshot_{default_end.year}.csv",
        "text/csv",
        "download_current_snapshot_csv",
    ),
    (
        "Download launch brief (JSON)",
        brief_bytes,
        "launch_brief.json",
        "application/json",
        "download_launch_brief_json",
    ),
    (
        "Download data spec (PROJECT_CONTEXT.md)",
        data_spec_bytes,
        "PROJECT_CONTEXT.md",
        "text/markdown",
        "download_data_spec",
    ),
]
if any(data is not None for _, data, _, _, _ in downloads):
    with us.expander("Data & Downloads", expanded=False):
        download_columns = st.columns(2)
        for index, (label, data, file_name, mime, key) in enumerate(downloads):
            if data is None:
                continue
            with download_columns[index % 2]:
                st.download_button(
                    label,
                    data=data,
                    file_name=file_name,
                    mime=mime,
                    key=key,
                    use_container_width=True,
                )
        st.caption(
            "Downloads reflect the last scheduled ingest. See PROJECT_CONTEXT.md "
            "for field definitions and the data model."
        )

with us.container():
    center_col = st.container()

    with center_col:
        st.markdown('<div class="etf-section-title">Filings</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="etf-section-copy">Search SEC filings by date range, with the newest filings displayed first.</div>',
            unsafe_allow_html=True,
        )
        issuer_group_options = _issuer_groups_for_segment(st.session_state.search_issuer_segment)
        st.session_state.search_issuer_groups = [
            group_name
            for group_name in st.session_state.search_issuer_groups
            if group_name in issuer_group_options
        ]
        with st.form("date_filter_form"):
            filter_cols = st.columns([0.9, 1.3, 0.75, 0.75, 0.7, 0.55])
            filter_cols[0].selectbox(
                "Segment",
                options=FLOW_VIEW_OPTIONS,
                key="search_issuer_segment",
                help="Filter SEC filing searches by broad issuer buckets.",
            )
            filter_cols[1].multiselect(
                "Issuers",
                options=issuer_group_options,
                key="search_issuer_groups",
                help="Choose one or more issuer groups inside the selected segment.",
            )
            filter_cols[2].date_input(
                "Start date",
                min_value=year_start,
                max_value=default_end,
                key="search_start_date",
                format="MM/DD/YYYY",
            )
            filter_cols[3].date_input(
                "End date",
                min_value=year_start,
                max_value=default_end,
                key="search_end_date",
                format="MM/DD/YYYY",
            )
            filter_cols[4].checkbox(
                "Force refresh",
                key="search_force_refresh",
                help="Bypass the 30-minute cache for this search only.",
            )
            filter_cols[5].form_submit_button(
                "Search",
                use_container_width=True,
                on_click=_submit_filing_search,
            )
        st.caption("Leave issuers blank to search all issuers in the selected segment.")

        if not st.session_state.search_requested:
            st.info("Choose a date range and click Search to run the SEC scrape.")
        elif st.session_state.search_start_date > st.session_state.search_end_date:
            st.warning("Start date must be on or before end date.")
        else:
            selected_group_names = st.session_state.search_issuer_groups or []
            selected_ciks = []
            seen_selected_ciks = set()
            segment_group_names = _issuer_groups_for_segment(st.session_state.search_issuer_segment)
            groups_to_search = selected_group_names or segment_group_names
            for group_name in groups_to_search:
                for cik in CIK_GROUP_LOOKUP.get(group_name, []):
                    if cik not in seen_selected_ciks:
                        seen_selected_ciks.add(cik)
                        selected_ciks.append(cik)
            selected_ciks = tuple(sorted(seen_selected_ciks))

            try:
                with st.spinner("Searching SEC filings for the selected date range..."):
                    (
                        filing_events,
                        filing_statuses,
                        mapping_status,
                        fetched_at,
                    ) = load_filing_events(
                        DATA_VERSION,
                        st.session_state.search_refresh_token,
                        st.session_state.search_start_date,
                        st.session_state.search_end_date,
                        selected_ciks,
                    )
            except Exception as exc:
                st.error(
                    "The app could not load fresh SEC filing data right now. "
                    "Please try again in a minute."
                )
                st.caption(f"Temporary data source issue: {type(exc).__name__}")
            else:
                failed_statuses = [
                    status for status in filing_statuses if not status.get("success", False)
                ]
                succeeded_count = len(filing_statuses) - len(failed_statuses)
                st.caption(
                    f"Searched {len(filing_statuses)} filers; {succeeded_count} succeeded, "
                    f"{len(failed_statuses)} failed."
                )
                if failed_statuses:
                    failed_filers = ", ".join(
                        sorted(
                            {
                                str(status.get("filer") or status.get("cik") or "Unknown")
                                for status in failed_statuses
                            }
                        )
                    )
                    st.warning(f"Partial SEC coverage. Failed filers: {failed_filers}.")
                if not mapping_status.get("available", False):
                    st.caption(
                        "SEC ticker mapping unavailable; tickers may be incomplete."
                    )

                snapshot_df = pd.DataFrame(derive_latest_fund_rows(filing_events))
                df = snapshot_df
                if not df.empty:
                    required_columns = [
                        "ticker",
                        "ticker_at_filing",
                        "ticker_source",
                        "etf_name",
                        "class_name",
                        "series_id",
                        "series_name",
                        "class_id",
                        "vehicle",
                        "filer",
                        "form",
                        "date",
                        "accepted_at",
                        "link",
                        "accession_number",
                        "effectiveness_basis",
                        "effectiveness_days",
                        "designated_effective_date",
                        "effectiveness_label",
                        "event_id",
                        "filing_event_count",
                        "amendment_count",
                        "filing_form_history",
                    ]
                    for column in required_columns:
                        if column not in df.columns:
                            df[column] = ""

                    df["date"] = pd.to_datetime(df["date"], errors="coerce")
                    df = df.dropna(subset=["date"])
                    filtered_df = df[
                        (df["date"].dt.date >= st.session_state.search_start_date)
                        & (df["date"].dt.date <= st.session_state.search_end_date)
                    ].copy()
                    filtered_df = filtered_df.sort_values(
                        by=["date", "link", "ticker", "etf_name"],
                        ascending=[False, True, True, True],
                        kind="stable",
                    )
                    filtered_df["ticker"] = filtered_df.apply(
                        lambda row: normalize_event_ticker(row.to_dict()),
                        axis=1,
                    )
                    filtered_df["themes"] = filtered_df["etf_name"].apply(classify_primary_theme)
                    filtered_df = add_launch_readiness_columns(filtered_df)
                    series_age_statuses = []
                    series_ids = series_ids_requiring_age_lookup(filtered_df)
                    if series_ids:
                        series_registry = load_series_registry(
                            DATA_VERSION,
                            st.session_state.search_refresh_token,
                        )
                        with st.spinner("Checking SEC series registration history..."):
                            series_age_statuses = [
                                load_series_registration_status(
                                    DATA_VERSION,
                                    st.session_state.search_refresh_token,
                                    series_id,
                                    series_registry,
                                )
                                for series_id in series_ids
                            ]
                    successful_series_dates = {
                        status["series_id"]: status["first_filing_date"]
                        for status in series_age_statuses
                        if status.get("success") and status.get("first_filing_date")
                    }
                    failed_series_age_statuses = [
                        status
                        for status in series_age_statuses
                        if not status.get("success", False)
                    ]
                    filtered_df = add_launch_readiness_columns(
                        filtered_df,
                        series_first_filing_dates=successful_series_dates,
                        search_start_date=st.session_state.search_start_date,
                        series_new_months=SERIES_NEW_MONTHS,
                    )
                    if failed_series_age_statuses:
                        failed_series_ids = ", ".join(
                            status.get("series_id", "Unknown")
                            for status in failed_series_age_statuses[:8]
                        )
                        if len(failed_series_age_statuses) > 8:
                            failed_series_ids += ", ..."
                        st.warning(
                            "New-fund scoping is incomplete for "
                            f"{len(failed_series_age_statuses)} series ({failed_series_ids}). "
                            "Those rows retain filing-window readiness; use Force refresh to retry."
                        )
                    if filtered_df.empty:
                        st.info("No filing snapshot rows matched the selected date range.")

                    include_hidden_readiness_rows = st.checkbox(
                        "Include already-effective, routine & undetected rows",
                        value=False,
                        key="include_existing_fund_amendments",
                    )
                    if include_hidden_readiness_rows:
                        visible_df = filtered_df.copy()
                        hidden_df = filtered_df.iloc[0:0].copy()
                    else:
                        visible_df = filtered_df[
                            filtered_df["launch_readiness"].isin(
                                DEFAULT_VISIBLE_STATUSES
                            )
                        ].copy()
                        hidden_df = filtered_df[
                            filtered_df["launch_readiness"].isin(
                                HIDDEN_BY_DEFAULT_STATUSES
                            )
                        ].copy()
                    hidden_count = len(hidden_df)
                    hidden_breakdown = {
                        "recently launched": RECENTLY_LAUNCHED,
                        "stale": LAUNCHED_STALE,
                        "routine": ROUTINE_485B_UPDATE,
                        "undetected": TIMING_UNDETECTED,
                        "existing amendments": EXISTING_FUND_AMENDMENT,
                        "effective amendments": EFFECTIVE_AMENDMENT,
                    }
                    hidden_summary = ", ".join(
                        f"{int((hidden_df['launch_readiness'] == status).sum())} {label}"
                        for label, status in hidden_breakdown.items()
                    )
                    st.caption(
                        f"Forward pipeline: {hidden_count} row(s) hidden "
                        f"({hidden_summary}); {len(failed_series_age_statuses)} series age lookup(s) failed."
                    )
                    if visible_df.empty and not filtered_df.empty:
                        st.info(
                            "No forward-pipeline rows remain. Enable the readiness toggle to view already-effective, routine, and timing-undetected rows."
                        )

                    display_df = visible_df.copy()
                    if display_df.empty:
                        display_df["date"] = pd.Series(dtype="object")
                        display_df["earliest_auto_effective_date"] = pd.Series(
                            dtype="object"
                        )
                    else:
                        display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
                        display_df["earliest_auto_effective_date"] = display_df[
                            "earliest_auto_effective_date"
                        ].dt.strftime("%Y-%m-%d")
                    display_df["earliest_auto_effective_date"] = display_df[
                        "earliest_auto_effective_date"
                    ].fillna("")
                    filings_count = len(display_df)
                    filing_event_count = len(filing_events)
                    listed_tickers = int((visible_df["ticker"] != "Not Listed").sum())
                    distinct_filers = int(visible_df["filer"].nunique())
                    upcoming_launches = int(
                        (visible_df["launch_readiness"] == UPCOMING_LAUNCH).sum()
                    )
                    etf_share_classes = int(visible_df["etf_share_class"].sum())
                    latest_dt = visible_df.iloc[0]["date"] if not visible_df.empty else None
                    latest_date = (
                        f"{latest_dt.month}/{latest_dt.day}/{latest_dt.year % 100:02d}"
                        if latest_dt is not None else "N/A"
                    )
                    stat_cols = st.columns(5)
                    stat_cols[0].markdown(
                        f'<div class="etf-card"><div class="etf-card-label">Funds Loaded</div><div class="etf-card-value">{filings_count}</div></div>',
                        unsafe_allow_html=True,
                    )
                    stat_cols[1].markdown(
                        f'<div class="etf-card"><div class="etf-card-label">Tickers Listed</div><div class="etf-card-value">{listed_tickers}</div></div>',
                        unsafe_allow_html=True,
                    )
                    stat_cols[2].markdown(
                        f'<div class="etf-card"><div class="etf-card-label">Distinct Filers</div><div class="etf-card-value">{distinct_filers}</div></div>',
                        unsafe_allow_html=True,
                    )
                    stat_cols[3].markdown(
                        f'<div class="etf-card"><div class="etf-card-label">Upcoming Launches</div><div class="etf-card-value">{upcoming_launches}</div></div>',
                        unsafe_allow_html=True,
                    )
                    stat_cols[4].markdown(
                        f'<div class="etf-card"><div class="etf-card-label">ETF Share Classes</div><div class="etf-card-value">{etf_share_classes}</div></div>',
                        unsafe_allow_html=True,
                    )
                    st.caption(
                        f"Latest filing: {latest_date}. Snapshot contains {filings_count} fund or series rows derived from "
                        f"{filing_event_count} filing events. Readiness timing follows the checked Rule 485 "
                        "option in each filing when detected."
                    )
                    fetched_at_utc = (
                        fetched_at
                        if fetched_at.tzinfo is not None
                        else fetched_at.replace(tzinfo=timezone.utc)
                    )
                    fetched_at_et = fetched_at_utc.astimezone(
                        ZoneInfo("America/New_York")
                    )
                    st.caption(
                        f"Data as of {fetched_at_et.strftime('%I:%M %p').lstrip('0')} ET "
                        "(cached up to 30 min; use Force refresh for live data)."
                    )

                    theme_counts = summarize_themes(visible_df["etf_name"])
                    theme_cards = "".join(
                        f"""
                        <div class="etf-theme-card">
                            <div class="etf-theme-label">{escape(theme)}</div>
                            <div class="etf-theme-value">{theme_counts.get(theme, 0)}</div>
                        </div>
                        """
                        for theme in THEME_ORDER
                    )
                    st.markdown(
                        f"""
                        <div class="etf-section-copy">Top filing themes from classified fund names.</div>
                        <div class="etf-theme-strip">{theme_cards}</div>
                        """,
                        unsafe_allow_html=True,
                    )

                    export_columns = [
                        "ticker",
                        "needs_ticker",
                        "etf_name",
                        "class_name",
                        "vehicle",
                        "etf_share_class",
                        "series_id",
                        "class_id",
                        "themes",
                        "filer",
                        "form",
                        "filing_stage",
                        "filing_event_count",
                        "amendment_count",
                        "filing_form_history",
                        "date",
                        "effectiveness_label",
                        "earliest_auto_effective_date",
                        "days_to_readiness",
                        "launch_readiness",
                        "link",
                    ]
                    export_df = display_df[export_columns].copy()
                    export_file_prefix = (
                        f"etf_dash_latest_snapshot_"
                        f"{st.session_state.search_start_date.isoformat()}_to_"
                        f"{st.session_state.search_end_date.isoformat()}"
                    )

                    export_cols = st.columns([1.2, 2.8])
                    export_cols[0].download_button(
                        "Download latest snapshot",
                        data=_latest_snapshot_workbook(export_df),
                        file_name=f"{export_file_prefix}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key="download_latest_snapshot_xlsx",
                        use_container_width=True,
                    )
                    export_cols[1].caption(
                        "One latest row per fund or parent series. Vehicle, amendment counts, and filing-form history are included."
                    )

                    result_message = (
                        f"Loaded {filings_count} latest fund snapshot row(s) from "
                        f"{filing_event_count} filing event(s)."
                    )
                    if failed_statuses:
                        st.info(f"{result_message} Results are incomplete because some filers failed.")
                    else:
                        st.success(result_message)
                    st.caption(
                        "Latest snapshot: one row per fund or parent series, using its most recent filing in the selected period."
                    )
                    st.dataframe(
                        export_df,
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.warning("No recent filings were loaded right now. The SEC may be rate-limiting some requests, so please try again shortly.")

