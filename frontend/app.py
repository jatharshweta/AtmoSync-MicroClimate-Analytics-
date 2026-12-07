import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import subprocess
from pathlib import Path
from html import escape

# =====================================================
# ATMOSYNC | COLD-CHAIN INTELLIGENCE DASHBOARD
# Existing CSV + Snowflake/dbt data flow is preserved.
# =====================================================

st.set_page_config(
    page_title="AtmoSync | Cold Chain Intelligence",
    page_icon="\U0001F321\uFE0F",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- CONFIGURATION --------------------
TEMP_MIN, TEMP_MAX = 2.0, 8.0
HUM_MIN, HUM_MAX = 80.0, 95.0
VIB_MIN, VIB_MAX = 0.1, 0.8

ROOT_DIR = Path(__file__).resolve().parent.parent
CSS_PATH = Path(__file__).resolve().parent / "assets" / "style.css"
SENSOR_PATH = ROOT_DIR / "sensor_readings.csv"

if CSS_PATH.exists():
    st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8-sig')}</style>", unsafe_allow_html=True)


# -------------------- REUSABLE UI --------------------
def section_heading(icon, title, subtitle=None):
    subtitle_html = (
        f'<div class="section-subtitle">{escape(str(subtitle))}</div>'
        if subtitle else ""
    )
    st.markdown(
        f"""
        <div class="section-heading">
            <div class="section-icon">{icon}</div>
            <div class="section-heading-copy">
                <div class="section-title">{escape(str(title))}</div>
                {subtitle_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(icon, label, value, note="", accent="blue"):
    st.markdown(
        f"""
        <div class="kpi-card accent-{escape(str(accent))}">
            <div class="kpi-head">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-label">{escape(str(label))}</div>
            </div>
            <div class="kpi-value">{escape(str(value))}</div>
            <div class="kpi-note">{escape(str(note))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero(title, subtitle, description, eyebrow="COLD CHAIN INTELLIGENCE"):
    st.markdown(
        f"""
        <section class="hero">
            <div class="hero-glow hero-glow-one"></div>
            <div class="hero-glow hero-glow-two"></div>
            <div class="hero-content">
                <div class="hero-topline">
                    <span class="hero-eyebrow">{escape(eyebrow)}</span>
                    <span class="hero-chip"><span class="live-dot"></span> ANALYTICS WORKSPACE</span>
                </div>
                <h1>{escape(title)}</h1>
                <h3>{escape(subtitle)}</h3>
                <p>{escape(description)}</p>
            </div>
            <div class="hero-side-mark">A+</div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def status_card(container_id, status, readings):
    if status == "CHECK REQUIRED":
        cls, icon, label = "status-warning", "!", "Attention required"
    elif status == "INVALID":
        cls, icon, label = "status-invalid", "×", "Invalid sensor data"
    else:
        cls, icon, label = "status-success", "✓", "Within configured limits"

    st.markdown(
        f"""
        <div class="container-card">
            <div class="container-card-top">
                <span class="container-label">CONTAINER</span>
                <span class="{cls}"><span class="status-symbol">{icon}</span>{escape(status)}</span>
            </div>
            <div class="container-id">{escape(str(container_id))}</div>
            <div class="container-card-bottom">
                <span>{label}</span><strong>{int(readings):,} readings</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_layout(fig, height=340):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=12, t=22, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color="#A9B9CC", size=11),
        legend=dict(
            orientation="h", y=1.12, x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#A9B9CC", size=10),
        ),
        hoverlabel=dict(bgcolor="#132238", font_color="#F4F8FC"),
    )
    fig.update_xaxes(
        showgrid=False, linecolor="rgba(145,170,195,.18)",
        zeroline=False, tickfont=dict(color="#8297AE"),
    )
    fig.update_yaxes(
        showgrid=True, gridcolor="rgba(145,170,195,.12)",
        zeroline=False, tickfont=dict(color="#8297AE"),
    )
    return fig


# -------------------- DATA --------------------
def check_risk(row):
    issues = []
    if not TEMP_MIN <= row["temperature_c"] <= TEMP_MAX:
        issues.append("Temperature out of range")
    if not HUM_MIN <= row["humidity_percent"] <= HUM_MAX:
        issues.append("Humidity out of range")
    if not VIB_MIN <= row["vibration_mm_s"] <= VIB_MAX:
        issues.append("Vibration out of range")
    return ", ".join(issues) if issues else "Normal"


@st.cache_data(show_spinner=False)
def get_sensor_quality(file_mtime):
    if not SENSOR_PATH.exists():
        return None

    try:
        raw = pd.read_csv(SENSOR_PATH)
        required = [
            "timestamp", "container_id", "temperature_c",
            "humidity_percent", "vibration_mm_s", "sensor_status",
        ]

        missing_columns = [col for col in required if col not in raw.columns]
        if missing_columns:
            return {"error": "Missing columns: " + ", ".join(missing_columns)}

        total = len(raw)
        if total == 0:
            return {"total": 0, "valid": 0, "invalid": 0, "duplicates": 0}

        raw = raw.replace(r"^\s*$", pd.NA, regex=True)
        invalid_mask = raw[required].isna().any(axis=1)

        for col in ["temperature_c", "humidity_percent", "vibration_mm_s"]:
            invalid_mask |= pd.to_numeric(raw[col], errors="coerce").isna()

        invalid_mask |= pd.to_datetime(raw["timestamp"], errors="coerce").isna()

        duplicate_mask = raw.duplicated(
            subset=["timestamp", "container_id"], keep="first"
        )

        problem_mask = invalid_mask | duplicate_mask

        return {
            "total": total,
            "valid": total - int(problem_mask.sum()),
            "invalid": int(problem_mask.sum()),
            "duplicates": int(duplicate_mask.sum()),
        }

    except Exception as exc:
        return {"error": str(exc)}



@st.cache_data(show_spinner=False)
def load_sensor_data(file_mtime):
    if not SENSOR_PATH.exists():
        return pd.DataFrame(), f"Sensor data file not found: {SENSOR_PATH}. Run the simulator first."

    try:
        data = pd.read_csv(SENSOR_PATH)
        required = [
            "timestamp", "container_id", "temperature_c",
            "humidity_percent", "vibration_mm_s", "sensor_status",
        ]
        missing = [column for column in required if column not in data.columns]
        if missing:
            return pd.DataFrame(), "Sensor CSV is missing columns: " + ", ".join(missing)
        if data.empty:
            return pd.DataFrame(), "Sensor data file is empty."

        for column in ["temperature_c", "humidity_percent", "vibration_mm_s"]:
            data[column] = pd.to_numeric(data[column], errors="coerce")

        data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce")
        data = data.dropna(
            subset=[
                "timestamp", "container_id", "temperature_c",
                "humidity_percent", "vibration_mm_s",
            ]
        ).copy()

        if data.empty:
            return pd.DataFrame(), "No valid sensor readings are available."

        data["container_id"] = data["container_id"].astype(str)
        data["Risk Details"] = data.apply(check_risk, axis=1)
        data["Calculated Status"] = data["Risk Details"].map(
            lambda value: "CHECK REQUIRED" if value != "Normal" else "VALID"
        )
        return data, None
    except Exception as exc:
        return pd.DataFrame(), f"Unable to read sensor CSV: {type(exc).__name__}: {exc}"


@st.cache_data(ttl=120, show_spinner=False)
def load_market_data():
    """Load complete market arbitrage analytics from Snowflake."""
    query = """
        SELECT
            CONTAINER_ID,
            RISK_LEVEL,
            AVG_TEMPERATURE,
            AVG_HUMIDITY,
            MARKET_NAME,
            MARKET_NAME AS RECOMMENDED_MARKET,
            COMMODITY,
            PRICE_PER_KG,
            DISTANCE_KM,
            CARGO_WEIGHT_KG,
            EXPECTED_REVENUE,
            ESTIMATED_PURCHASE_COST,
            ESTIMATED_TRANSPORT_COST,
            ESTIMATED_SPOILAGE_LOSS,
            TOTAL_OPERATIONAL_COST,
            NET_ARBITRAGE_MARGIN,
            ESTIMATED_NET_MARGIN,
            NET_MARGIN_PERCENTAGE,
            MARKET_RANK,
            PROFITABILITY_STATUS,
            MARKET_RECOMMENDATION AS RECOMMENDATION,
            MARKET_RECOMMENDATION,
            CASE
                WHEN RISK_LEVEL = 'CRITICAL'
                    THEN 'CRITICAL - HOLD DISPATCH AND INSPECT IMMEDIATELY'
                WHEN RISK_LEVEL = 'INSUFFICIENT DATA'
                    THEN 'DATA INSUFFICIENT - VERIFY SENSOR DATA BEFORE DISPATCH'
                WHEN RISK_LEVEL = 'HIGH'
                    THEN 'URGENT INSPECTION - Review before dispatch'
                WHEN RISK_LEVEL = 'MEDIUM'
                    THEN 'CAUTION - Verify container conditions before dispatch'
                ELSE 'ROUTE REVIEW - Consider the highest-margin market'
            END AS REROUTING_ACTION
        FROM ATMOSYNC_DB.ANALYTICS.MARKET_ARBITRAGE_ANALYSIS
        ORDER BY CONTAINER_ID, MARKET_RANK
    """

    try:
        result = subprocess.run(
            [
                "dbt", "show",
                "--inline", query,
                "--target", "dev",
                "--output", "json",
                "--limit", "1000",
            ],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode != 0:
            details = result.stderr.strip() or result.stdout.strip()
            return pd.DataFrame(), (
                f"dbt Snowflake query failed: {details[-1500:]}"
            )

        json_start = result.stdout.find("{")
        if json_start == -1:
            return pd.DataFrame(), "dbt returned no JSON data."

        payload = json.loads(result.stdout[json_start:])
        rows = payload.get("show", [])

        if not rows:
            return pd.DataFrame(), (
                "No market arbitrage records found in Snowflake."
            )

        return pd.DataFrame(rows), None

    except subprocess.TimeoutExpired:
        return pd.DataFrame(), "Snowflake query timed out after 120 seconds."

    except Exception as exc:
        return pd.DataFrame(), f"{type(exc).__name__}: {exc}"


def safe_number(series):
    return pd.to_numeric(series, errors="coerce")


# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-mark">A<span>°</span></div>
            <div>
                <div class="brand-name">AtmoSync</div>
                <div class="brand-caption">COLD CHAIN INTELLIGENCE</div>
            </div>
        </div>
        <div class="sidebar-kicker">WORKSPACE</div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        ["Overview & Analytics", "Container Monitoring", "Market Intelligence"],
        format_func=lambda value: {
            "Overview & Analytics": "📊  Overview & Analytics",
            "Container Monitoring": "📦  Container Monitoring",
            "Market Intelligence": "📈  Market Intelligence",
        }[value],
        label_visibility="collapsed",
        key="dashboard_page",
    )

    st.markdown('<div class="sidebar-divider"></div><div class="sidebar-kicker">SENSOR THRESHOLDS</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="threshold-row"><span>🌡️ Temperature</span><strong>2–8 °C</strong></div>
        <div class="threshold-row"><span>💧 Humidity</span><strong>80–95%</strong></div>
        <div class="threshold-row"><span>📳 Vibration</span><strong>0.1–0.8 mm/s</strong></div>
        <div class="sidebar-divider"></div>
        <div class="sidebar-note">
            <span class="note-dot"></span>
            <div><strong>Prototype environment</strong><small>Illustrative monitoring thresholds and market values</small></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -------------------- HEADER + SENSOR DATA --------------------
hero(
    "AtmoSync",
    "Smart Micro-Climate & Arbitrage Analytics",
    "A unified view of container conditions, cold-chain risk signals and potential market opportunities.",
)

header_left, header_right = st.columns([5, 1])
with header_left:
    st.markdown(
        '<div class="data-caption">DATA SOURCES <span>/</span> LOCAL SENSOR CSV + SNOWFLAKE DBT ANALYTICS</div>',
        unsafe_allow_html=True,
    )
with header_right:
    if st.button("↻  Refresh data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

sensor_mtime = SENSOR_PATH.stat().st_mtime if SENSOR_PATH.exists() else 0
df, sensor_error = load_sensor_data(sensor_mtime)
if sensor_error:
    st.error(sensor_error)
    st.stop()

# -------------------- FILTERS --------------------
container_options = ["All Containers"] + sorted(df["container_id"].unique().tolist())
with st.sidebar:
    st.markdown('<div class="sidebar-kicker filter-kicker">FILTER DATA</div>', unsafe_allow_html=True)
    selected_container = st.selectbox("Container", container_options, key="container_filter")
    min_date = df["timestamp"].min().date()
    max_date = df["timestamp"].max().date()
    date_range = st.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="date_filter",
    )

filtered = df.copy()
if selected_container != "All Containers":
    filtered = filtered[filtered["container_id"] == selected_container]

if isinstance(date_range, (tuple, list)):
    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered = filtered[filtered["timestamp"].dt.date.between(start_date, end_date)]
    elif len(date_range) == 1:
        filtered = filtered[filtered["timestamp"].dt.date == date_range[0]]
else:
    filtered = filtered[filtered["timestamp"].dt.date == date_range]

if filtered.empty and page != "Market Intelligence":
    st.warning("No sensor readings match the selected container and date range.")
    st.stop()

market_df, market_error = (pd.DataFrame(), None)
if page == "Market Intelligence":
    market_df, market_error = load_market_data()

# =====================================================
# PAGE 1 — OVERVIEW
# =====================================================
if page == "Overview & Analytics":
    total_containers = filtered["container_id"].nunique()
    total_readings = len(filtered)
    avg_temp = filtered["temperature_c"].mean()
    alerts = int((filtered["Risk Details"] != "Normal").sum())
    normal = total_readings - alerts
    alert_rate = (alerts / total_readings * 100) if total_readings else 0

    quality = get_sensor_quality(sensor_mtime)

    section_heading("DATA", "Data quality summary", "Quality checks on the original sensor CSV")

    if quality is not None:
        if "error" in quality:
            st.warning(quality["error"])
        else:
            q1, q2, q3, q4 = st.columns(4)
            with q1:
                kpi_card("DATA", "TOTAL RECORDS", f'{quality["total"]:,}', "Original CSV records", "blue")
            with q2:
                kpi_card("✓", "VALID RECORDS", f'{quality["valid"]:,}', "Passed basic quality checks", "cyan")
            with q3:
                kpi_card("!", "INVALID RECORDS", f'{quality["invalid"]:,}', "Missing, invalid or duplicate rows", "rose")
            with q4:
                kpi_card("▦", "DUPLICATES", f'{quality["duplicates"]:,}', "Repeated timestamp/container pairs", "violet")

    section_heading("◈", "Operations overview", "A live-style summary of the selected sensor records")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("▣", "CONTAINERS", total_containers, "Unique containers in view", "blue")
    with c2:
        kpi_card("DATA", "SENSOR READINGS", f"{total_readings:,}", "Available sensor records", "cyan")
    with c3:
        kpi_card("🌡️", "AVERAGE TEMPERATURE", f"{avg_temp:.2f} °C", "Across selected readings", "violet")
    with c4:
        kpi_card("!", "ALERT READINGS", f"{alerts:,}", f"{alert_rate:.1f}% of selected readings", "rose")

    section_heading("◉", "Container health", "Status based on each container's latest sensor reading")

    latest_readings = (
        filtered.sort_values("timestamp")
        .groupby("container_id", as_index=False)
        .tail(1)
    )

    cards = st.columns(min(max(len(latest_readings), 1), 3))

    for index, (_, reading) in enumerate(latest_readings.iterrows()):
        container_id = reading["container_id"]
        status = (
            "CHECK REQUIRED"
            if reading["Risk Details"] != "Normal"
            else "VALID"
        )

        with cards[index % len(cards)]:
            status_card(container_id, status, 1)

    section_heading("DATA", "Sensor performance", "Temperature pattern across monitored containers")
    chart_col, summary_col = st.columns([1.8, 1])
    with chart_col:
        trend = filtered.sort_values("timestamp")
        fig = px.line(
            trend, x="timestamp", y="temperature_c", color="container_id",
            markers=True, color_discrete_sequence=["#39C6C8", "#5D8FF0", "#A78BFA"],
        )
        fig.add_hrect(y0=TEMP_MIN, y1=TEMP_MAX, fillcolor="#39C6C8", opacity=0.08, line_width=0)
        fig.update_layout(yaxis_title="Temperature (°C)", xaxis_title="")
        st.plotly_chart(chart_layout(fig, 350), use_container_width=True)

    with summary_col:
        st.markdown(
            f"""
            <div class="insight-panel">
                <div class="insight-kicker">CURRENT FILTER SUMMARY</div>
                <div class="insight-number">{normal:,}<span> / {total_readings:,}</span></div>
                <div class="insight-label">readings within configured limits</div>
                <div class="progress-track"><div class="progress-fill" style="width:{100-alert_rate:.1f}%"></div></div>
                <div class="insight-foot"><span>Within limits</span><strong>{100-alert_rate:.1f}%</strong></div>
                <div class="insight-foot"><span>Need attention</span><strong>{alerts:,}</strong></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    section_heading("⚠", "Risk analysis & alerts", "Sensor records outside one or more configured limits")

    # Sensor-wise alert counts for the currently selected filters
    temperature_alerts = int((~filtered["temperature_c"].between(TEMP_MIN, TEMP_MAX)).sum())
    humidity_alerts = int((~filtered["humidity_percent"].between(HUM_MIN, HUM_MAX)).sum())
    vibration_alerts = int((~filtered["vibration_mm_s"].between(VIB_MIN, VIB_MAX)).sum())

    alert_col1, alert_col2, alert_col3 = st.columns(3)
    with alert_col1:
        kpi_card("T", "TEMPERATURE ALERTS", temperature_alerts, "Outside 2–8 °C prototype range", "rose")
    with alert_col2:
        kpi_card("H", "HUMIDITY ALERTS", humidity_alerts, "Outside 80–95% prototype range", "violet")
    with alert_col3:
        kpi_card("V", "VIBRATION ALERTS", vibration_alerts, "Outside 0.1–0.8 mm/s prototype range", "cyan")

    alert_df = filtered[filtered["Risk Details"] != "Normal"].copy()
    if alert_df.empty:
        st.success("All displayed sensor readings are within configured limits.")
    else:
        st.warning(f"{len(alert_df):,} reading(s) are outside one or more configured limits.")
        st.dataframe(
            alert_df[[
                "timestamp", "container_id", "temperature_c", "humidity_percent",
                "vibration_mm_s", "Risk Details", "Calculated Status",
            ]],
            use_container_width=True, hide_index=True,
        )

    section_heading("◈", "Market intelligence snapshot", "Summary returned by the Snowflake dbt analytics model")
    if market_error:
        st.info("Market snapshot is unavailable. " + market_error)
    elif market_df.empty:
        st.info("Open the Market Intelligence workspace to load Snowflake market analytics.")
    else:
        selected_market = market_df.copy()
        if selected_container != "All Containers":
            selected_market = selected_market[selected_market["CONTAINER_ID"].astype(str) == selected_container]
        if selected_market.empty:
            st.info("No market analytics rows for the selected container.")
        else:
            price = safe_number(selected_market["PRICE_PER_KG"]).mean()
            m1, m2, m3 = st.columns(3)
            with m1:
                kpi_card("▦", "DBT RESULT ROWS", len(selected_market), "Rows returned by analytics model", "blue")
            with m2:
                kpi_card("₹", "AVERAGE MOCK PRICE", f"₹{price:.2f}/kg" if pd.notna(price) else "—", "Illustrative market-price data", "violet")
            with m3:
                high_count = int((selected_market["RISK_LEVEL"].astype(str).str.upper() == "HIGH").sum())
                kpi_card("!", "HIGH-RISK ROWS", high_count, "Model risk labels", "rose")


# =====================================================
# PAGE 2 — CONTAINER MONITORING
# =====================================================
elif page == "Container Monitoring":
    section_heading("▣", "Container monitoring", "Inspect sensor readings, trends and threshold breaches")

    metric_labels = {
        "Temperature (°C)": "temperature_c",
        "Humidity (%)": "humidity_percent",
        "Vibration (mm/s)": "vibration_mm_s",
    }
    chosen_metric = st.selectbox("Sensor metric", list(metric_labels.keys()), key="metric_select")
    metric_col = metric_labels[chosen_metric]
    chart_df = filtered.sort_values("timestamp")

    section_heading("DATA", f"{chosen_metric} trend", "Interactive time-series view · hover to inspect readings")
    fig = px.line(
        chart_df, x="timestamp", y=metric_col, color="container_id",
        markers=True, color_discrete_sequence=["#39C6C8", "#5D8FF0", "#A78BFA"],
    )
    fig.update_layout(xaxis_title="", yaxis_title=chosen_metric)
    if metric_col == "temperature_c":
        lower, upper = TEMP_MIN, TEMP_MAX
    elif metric_col == "humidity_percent":
        lower, upper = HUM_MIN, HUM_MAX
    else:
        lower, upper = VIB_MIN, VIB_MAX
    fig.add_hrect(y0=lower, y1=upper, fillcolor="#39C6C8", opacity=0.08, line_width=0)
    st.plotly_chart(chart_layout(fig, 390), use_container_width=True)

    section_heading("⌕", "Sensor data explorer", "Search, sort and export the filtered records")
    search_text = st.text_input("Search records", placeholder="Search container, status or risk detail…")
    table_df = filtered.copy()
    if search_text:
        mask = table_df.astype(str).apply(
            lambda column: column.str.contains(search_text, case=False, na=False)
        ).any(axis=1)
        table_df = table_df[mask]

    sort_column = st.selectbox(
        "Sort by",
        ["timestamp", "container_id", "temperature_c", "humidity_percent", "vibration_mm_s"],
        key="table_sort",
    )
    sort_ascending = st.toggle("Ascending order", value=False)
    table_df = table_df.sort_values(sort_column, ascending=sort_ascending)
    st.dataframe(table_df, use_container_width=True, hide_index=True)
    st.download_button(
        "↓  Download sensor data (CSV)",
        data=table_df.to_csv(index=False).encode("utf-8"),
        file_name="atmosync_sensor_data.csv",
        mime="text/csv",
    )

    section_heading("⚠", "Threshold alerts", "Only readings that breach configured prototype limits")
    alert_df = filtered[filtered["Risk Details"] != "Normal"]
    if alert_df.empty:
        st.success("No alert readings in the current filter.")
    else:
        st.dataframe(alert_df, use_container_width=True, hide_index=True)

    section_heading(
        "⌁",
        "Sensor Trends & Pattern Analysis",
        "Compare actual sensor readings with 3-reading moving averages"
    )

    trend = filtered.sort_values("timestamp").copy()

    trend_metrics = [
        ("temperature_c", "Temperature (°C)"),
        ("humidity_percent", "Humidity (%)"),
        ("vibration_mm_s", "Vibration (mm/s)"),
    ]

    for metric, metric_label in trend_metrics:
        trend[f"{metric}_average"] = (
            trend.groupby("container_id")[metric]
            .transform(
                lambda values: values.rolling(
                    window=3, min_periods=1
                ).mean()
            )
        )

        plot_data = trend.melt(
            id_vars=["timestamp", "container_id"],
            value_vars=[metric, f"{metric}_average"],
            var_name="series_type",
            value_name="reading",
        )

        plot_data["series_type"] = plot_data["series_type"].map({
            metric: "Actual readings",
            f"{metric}_average": "3-reading average",
        })

        fig = px.line(
            plot_data,
            x="timestamp",
            y="reading",
            color="container_id",
            line_dash="series_type",
            markers=True,
            labels={
                "timestamp": "Time",
                "reading": metric_label,
                "container_id": "Container",
                "series_type": "Trend type",
            },
        )

        st.plotly_chart(
            chart_layout(fig, 320),
            use_container_width=True,
        )

# =====================================================
    section_heading(
        "!",
        "Container-wise Risk Alert Trend",
        "Percentage of readings requiring attention across the latest 3 readings"
    )

    risk_trend = filtered.sort_values(
        ["container_id", "timestamp"]
    ).copy()

    risk_trend["alert_flag"] = (
        risk_trend["Calculated Status"] == "CHECK REQUIRED"
    ).astype(int)

    risk_trend["risk_alert_rate"] = (
        risk_trend.groupby("container_id")["alert_flag"]
        .transform(
            lambda values: values.rolling(
                window=3, min_periods=1
            ).mean() * 100
        )
    )

    fig_risk = px.line(
        risk_trend,
        x="timestamp",
        y="risk_alert_rate",
        color="container_id",
        markers=True,
        labels={
            "timestamp": "Time",
            "risk_alert_rate": "Alert rate (%)",
            "container_id": "Container",
        },
    )

    fig_risk.update_layout(
        yaxis_title="Risk alert rate (%)",
        yaxis_range=[0, 100],
        xaxis_title="",
    )

    st.plotly_chart(
        chart_layout(fig_risk, 320),
        use_container_width=True,
    )

# PAGE 3 - MARKET INTELLIGENCE
# =====================================================
else:
    section_heading(
        "MI",
        "Market Intelligence & Arbitrage Analysis",
        "Compare market opportunities, profitability and container risk"
    )

    if market_error:
        st.error("Unable to retrieve Snowflake market analytics.")
        st.caption(market_error)

    elif market_df.empty:
        st.info("Snowflake returned no market analytics records.")

    else:
        view_market = market_df.copy()

        # Apply global container filter
        if selected_container != "All Containers":
            view_market = view_market[
                view_market["CONTAINER_ID"].astype(str) == selected_container
            ]

        if view_market.empty:
            st.info("No market records available for the selected container.")

        else:
            # Normalize numeric fields
            numeric_columns = [
                "PRICE_PER_KG",
                "DISTANCE_KM",
                "NET_ARBITRAGE_MARGIN",
                "ESTIMATED_NET_MARGIN",
                "NET_MARGIN_PERCENTAGE",
                "MARKET_RANK",
                "EXPECTED_REVENUE",
                "TOTAL_OPERATIONAL_COST",
                "ESTIMATED_SPOILAGE_LOSS",
            ]

            for column in numeric_columns:
                if column in view_market.columns:
                    view_market[column] = pd.to_numeric(
                        view_market[column], errors="coerce"
                    )

            st.markdown(
                '<div class="connection-strip"><span class="connection-dot"></span> '
                'SNOWFLAKE MARKET ARBITRAGE DATA</div>',
                unsafe_allow_html=True,
            )

            # ---------------- FILTERS ----------------
            section_heading(
                "F",
                "Interactive filters",
                "Narrow the analysis by market, commodity, risk and profitability"
            )

            filter_a, filter_b, filter_c, filter_d = st.columns(4)

            with filter_a:
                market_options = ["All Markets"] + sorted(
                    view_market["MARKET_NAME"].dropna().astype(str).unique().tolist()
                )
                selected_market = st.selectbox(
                    "Market",
                    market_options,
                    key="mi_market_filter",
                )

            with filter_b:
                commodity_options = ["All Commodities"] + sorted(
                    view_market["COMMODITY"].dropna().astype(str).unique().tolist()
                )
                selected_commodity = st.selectbox(
                    "Commodity",
                    commodity_options,
                    key="mi_commodity_filter",
                )

            with filter_c:
                risk_options = ["All Risk Levels"] + sorted(
                    view_market["RISK_LEVEL"].dropna().astype(str).unique().tolist()
                )
                selected_risk = st.selectbox(
                    "Risk Level",
                    risk_options,
                    key="mi_risk_filter",
                )

            with filter_d:
                status_options = ["All Statuses"] + sorted(
                    view_market["PROFITABILITY_STATUS"]
                    .dropna().astype(str).unique().tolist()
                )
                selected_status = st.selectbox(
                    "Profitability",
                    status_options,
                    key="mi_profitability_filter",
                )

            filtered_market = view_market.copy()

            if selected_market != "All Markets":
                filtered_market = filtered_market[
                    filtered_market["MARKET_NAME"].astype(str) == selected_market
                ]

            if selected_commodity != "All Commodities":
                filtered_market = filtered_market[
                    filtered_market["COMMODITY"].astype(str) == selected_commodity
                ]

            if selected_risk != "All Risk Levels":
                filtered_market = filtered_market[
                    filtered_market["RISK_LEVEL"].astype(str) == selected_risk
                ]

            if selected_status != "All Statuses":
                filtered_market = filtered_market[
                    filtered_market["PROFITABILITY_STATUS"].astype(str)
                    == selected_status
                ]

            if filtered_market.empty:
                st.warning("No records match the selected filters.")

            else:
                # ---------------- KPI CARDS ----------------
                margin_column = (
                    "NET_ARBITRAGE_MARGIN"
                    if "NET_ARBITRAGE_MARGIN" in filtered_market.columns
                    else "ESTIMATED_NET_MARGIN"
                )

                margins = pd.to_numeric(
                    filtered_market[margin_column], errors="coerce"
                )

                prices = pd.to_numeric(
                    filtered_market["PRICE_PER_KG"], errors="coerce"
                )

                profitable_count = int(
                    (
                        filtered_market["PROFITABILITY_STATUS"]
                        .astype(str).str.upper() == "PROFITABLE"
                    ).sum()
                )

                top_margin = margins.max()
                average_price = prices.mean()

                col_a, col_b, col_c, col_d = st.columns(4)

                with col_a:
                    kpi_card(
                        "M",
                        "MARKET OPTIONS",
                        len(filtered_market),
                        "Available comparison records",
                        "blue",
                    )

                with col_b:
                    kpi_card(
                        "P",
                        "PROFITABLE OPTIONS",
                        profitable_count,
                        "Positive estimated net margin",
                        "green",
                    )

                with col_c:
                    kpi_card(
                        "INR",
                        "BEST NET MARGIN",
                        f"INR {top_margin:,.2f}" if pd.notna(top_margin) else "N/A",
                        "Highest estimated margin",
                        "violet",
                    )

                with col_d:
                    kpi_card(
                        "INR",
                        "AVERAGE PRICE",
                        f"INR {average_price:,.2f}/kg"
                        if pd.notna(average_price) else "N/A",
                        "Illustrative mock price",
                        "blue",
                    )

                # ---------------- MARKET TABLE ----------------
                section_heading(
                    "T",
                    "Market analysis",
                    "Detailed financial and risk metrics for the selected records"
                )

                preferred_columns = [
                    "CONTAINER_ID",
                    "MARKET_NAME",
                    "COMMODITY",
                    "RISK_LEVEL",
                    "PRICE_PER_KG",
                    "DISTANCE_KM",
                    "EXPECTED_REVENUE",
                    "TOTAL_OPERATIONAL_COST",
                    "ESTIMATED_SPOILAGE_LOSS",
                    "NET_ARBITRAGE_MARGIN",
                    "NET_MARGIN_PERCENTAGE",
                    "MARKET_RANK",
                    "PROFITABILITY_STATUS",
                    "MARKET_RECOMMENDATION",
                ]

                display_columns = [
                    column for column in preferred_columns
                    if column in filtered_market.columns
                ]

                st.dataframe(
                    filtered_market[display_columns],
                    use_container_width=True,
                    hide_index=True,
                )

                # ---------------- MARKET PRICE CHART ----------------
                section_heading(
                    "P",
                    "Market price comparison",
                    "Compare illustrative commodity prices across markets"
                )

                price_chart_data = filtered_market.dropna(
                    subset=["PRICE_PER_KG"]
                ).copy()

                if not price_chart_data.empty:
                    fig_price = px.bar(
                        price_chart_data,
                        x="MARKET_NAME",
                        y="PRICE_PER_KG",
                        color="COMMODITY",
                        barmode="group",
                        hover_data=[
                            "CONTAINER_ID",
                            "RISK_LEVEL",
                            "DISTANCE_KM",
                        ],
                        labels={
                            "MARKET_NAME": "Market",
                            "PRICE_PER_KG": "Price per kg (INR)",
                            "COMMODITY": "Commodity",
                        },
                    )

                    fig_price.update_layout(
                        xaxis_title="Market",
                        yaxis_title="Price per kg (INR)",
                        legend_title="Commodity",
                    )

                    st.plotly_chart(
                        chart_layout(fig_price, 380),
                        use_container_width=True,
                    )
                else:
                    st.info("No valid market price values are available.")

                # ---------------- NET MARGIN CHART ----------------
                section_heading(
                    "N",
                    "Net arbitrage margin comparison",
                    "Identify markets with the strongest estimated financial returns"
                )

                margin_chart_data = filtered_market.dropna(
                    subset=[margin_column]
                ).copy()

                if not margin_chart_data.empty:
                    fig_margin = px.bar(
                        margin_chart_data,
                        x="MARKET_NAME",
                        y=margin_column,
                        color="PROFITABILITY_STATUS",
                        barmode="group",
                        hover_data=[
                            "CONTAINER_ID",
                            "COMMODITY",
                            "RISK_LEVEL",
                            "MARKET_RANK",
                        ],
                        labels={
                            "MARKET_NAME": "Market",
                            margin_column: "Net arbitrage margin (INR)",
                            "PROFITABILITY_STATUS": "Profitability",
                        },
                    )

                    fig_margin.add_hline(
                        y=0,
                        line_dash="dash",
                        line_color="#F07883",
                    )

                    fig_margin.update_layout(
                        xaxis_title="Market",
                        yaxis_title="Net arbitrage margin (INR)",
                        legend_title="Profitability",
                    )

                    st.plotly_chart(
                        chart_layout(fig_margin, 380),
                        use_container_width=True,
                    )
                else:
                    st.info("No valid net margin values are available.")

                # ---------------- TOP RECOMMENDATIONS ----------------
                section_heading(
                    "R",
                    "Top market recommendations",
                    "Best-ranked market option for each container and commodity"
                )

                recommendation_data = filtered_market.copy()

                recommendation_data[margin_column] = pd.to_numeric(
                    recommendation_data[margin_column],
                    errors="coerce",
                )

                recommendation_data = recommendation_data.sort_values(
                    margin_column,
                    ascending=False,
                    na_position="last",
                )

                top_recommendations = recommendation_data.drop_duplicates(
                    subset=["CONTAINER_ID", "COMMODITY"],
                    keep="first",
                )

                for _, row in top_recommendations.iterrows():
                    risk = str(row.get("RISK_LEVEL", "UNKNOWN")).upper()
                    risk_class, risk_icon = (
                        ("risk-high", "!") if risk in ["HIGH", "CRITICAL"] else
                        ("risk-medium", "o") if risk == "MEDIUM" else
                        ("risk-low", "+") if risk == "LOW" else
                        ("risk-neutral", "-")
                    )

                    price = pd.to_numeric(
                        pd.Series([row.get("PRICE_PER_KG")]),
                        errors="coerce",
                    ).iloc[0]

                    margin = pd.to_numeric(
                        pd.Series([row.get(margin_column)]),
                        errors="coerce",
                    ).iloc[0]

                    distance = pd.to_numeric(
                        pd.Series([row.get("DISTANCE_KM")]),
                        errors="coerce",
                    ).iloc[0]

                    price_text = (
                        f"INR {price:,.2f}/kg"
                        if pd.notna(price) else "N/A"
                    )

                    margin_text = (
                        f"INR {margin:,.2f}"
                        if pd.notna(margin) else "N/A"
                    )

                    distance_text = (
                        f"{distance:,.0f} km"
                        if pd.notna(distance) else "N/A"
                    )

                    st.markdown(
                        f"""
                        <div class="recommendation-card {risk_class}">
                            <div class="recommendation-top">
                                <strong>{escape(str(row.get('CONTAINER_ID', 'N/A')))}
                                - {escape(str(row.get('MARKET_NAME', 'N/A')))}</strong>
                                <span>{risk_icon} {escape(risk)} RISK</span>
                            </div>
                            <div class="recommendation-details">
                                <div><small>COMMODITY</small>
                                <strong>{escape(str(row.get('COMMODITY', 'N/A')))}</strong></div>
                                <div><small>PRICE</small>
                                <strong>{price_text}</strong></div>
                                <div><small>NET MARGIN</small>
                                <strong>{margin_text}</strong></div>
                                <div><small>DISTANCE</small>
                                <strong>{distance_text}</strong></div>
                            </div>
                            <p>{escape(str(row.get('MARKET_RECOMMENDATION', row.get('RECOMMENDATION', 'No recommendation available.'))))}</p>
                            <p><strong>PROFITABILITY:</strong> {escape(str(row.get('PROFITABILITY_STATUS', 'N/A')))}</p>
                            <p><strong>REROUTING ACTION:</strong> {escape(str(row.get('REROUTING_ACTION', 'No rerouting action available.')))}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # ---------------- COMMODITY BUSINESS INSIGHTS ----------------
                section_heading(
                    "BI",
                    "Commodity-wise Business Performance",
                    "Compare pricing, profitability and market opportunities by commodity"
                )

                business_data = filtered_market.copy()

                business_data["BUSINESS_PRICE"] = pd.to_numeric(
                    business_data["PRICE_PER_KG"],
                    errors="coerce",
                )

                business_data["BUSINESS_MARGIN"] = pd.to_numeric(
                    business_data[margin_column],
                    errors="coerce",
                )

                commodity_insights = (
                    business_data.groupby("COMMODITY", dropna=False)
                    .agg(
                        average_price=("BUSINESS_PRICE", "mean"),
                        best_net_margin=("BUSINESS_MARGIN", "max"),
                        profitable_options=(
                            "PROFITABILITY_STATUS",
                            lambda values: (
                                values.astype(str).str.upper() == "PROFITABLE"
                            ).sum(),
                        ),
                        market_options=("MARKET_NAME", "nunique"),
                    )
                    .reset_index()
                )

                commodity_insights["COMMODITY"] = (
                    commodity_insights["COMMODITY"]
                    .fillna("Unknown")
                    .astype(str)
                )

                st.dataframe(
                    commodity_insights,
                    use_container_width=True,
                    hide_index=True,
                )

                valid_commodity_insights = commodity_insights.dropna(
                    subset=["best_net_margin"]
                )

                if not valid_commodity_insights.empty:
                    fig_commodity = px.bar(
                        valid_commodity_insights,
                        x="COMMODITY",
                        y="best_net_margin",
                        color="COMMODITY",
                        hover_data=[
                            "average_price",
                            "profitable_options",
                            "market_options",
                        ],
                        labels={
                            "COMMODITY": "Commodity",
                            "best_net_margin": "Best net margin (INR)",
                            "average_price": "Average price (INR/kg)",
                            "profitable_options": "Profitable options",
                            "market_options": "Market options",
                        },
                    )

                    fig_commodity.add_hline(
                        y=0,
                        line_dash="dash",
                        line_color="#F07883",
                    )

                    st.plotly_chart(
                        chart_layout(fig_commodity, 350),
                        use_container_width=True,
                    )
                else:
                    st.info("No valid commodity margin values are available.")

                # ---------------- DOWNLOAD ----------------
                st.caption(
                    "Market prices and financial estimates are illustrative prototype "
                    "values, not live market quotes or guaranteed profits. "
                    "Risk labels use configured prototype thresholds."
                )

                st.download_button(
                    "Download filtered market analysis (CSV)",
                    data=filtered_market.to_csv(index=False).encode("utf-8"),
                    file_name="atmosync_filtered_market_analysis.csv",
                    mime="text/csv",
                    key="download_filtered_market",
                )
# -------------------- FOOTER --------------------
st.markdown(
    """
    <div class="footer">
        <div class="footer-brand"><span class="footer-mark">A+</span> AtmoSync</div>
        <div class="footer-subtitle">SMART COLD CHAIN ANALYTICS</div>
        <div class="footer-line">Micro-climate monitoring | Data analytics | Market intelligence</div>
        <div class="footer-disclaimer">Prototype dashboard | Market values are illustrative where indicated</div>
    </div>
    """,
    unsafe_allow_html=True,
)




















