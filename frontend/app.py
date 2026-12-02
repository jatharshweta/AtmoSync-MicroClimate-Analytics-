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
        cls, icon, label = "status-invalid", "Ãƒâ€”", "Invalid sensor data"
    else:
        cls, icon, label = "status-success", "Ã¢Å“â€œ", "Within configured limits"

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
    """Load Snowflake analytics through the existing dbt profile."""
    query = """
        SELECT
            CONTAINER_ID,
            RISK_LEVEL,
            AVG_TEMPERATURE,
            AVG_HUMIDITY,
            CHECK_REQUIRED_COUNT,
            RECOMMENDED_MARKET,
            COMMODITY,
            PRICE_PER_KG,
            DISTANCE_KM,
            RECOMMENDATION
        FROM ATMOSYNC_DB.ANALYTICS.SPOILAGE_ARBITRAGE
        ORDER BY CONTAINER_ID
    """
    try:
        result = subprocess.run(
            [
                "dbt", "show",
                "--inline", query,
                "--target", "dev",
                "--output", "json",
                "--limit", "10",
            ],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode != 0:
            details = result.stderr.strip() or result.stdout.strip()
            return pd.DataFrame(), f"dbt Snowflake query failed: {details[-1500:]}"

        json_start = result.stdout.find("{")
        if json_start == -1:
            return pd.DataFrame(), "dbt returned no JSON data."

        payload = json.loads(result.stdout[json_start:])
        rows = payload.get("show", [])
        if not rows:
            return pd.DataFrame(), "No market analytics records found in Snowflake."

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
            <div class="brand-mark">A<span>Ã‚Â°</span></div>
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
            "Overview & Analytics": "Ã¢â€”Â«  Overview & Analytics",
            "Container Monitoring": "Ã¢â€”â€°  Container Monitoring",
            "Market Intelligence": "Ã¢â€ â€”  Market Intelligence",
        }[value],
        label_visibility="collapsed",
        key="dashboard_page",
    )

    st.markdown('<div class="sidebar-divider"></div><div class="sidebar-kicker">SENSOR THRESHOLDS</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="threshold-row"><span>Ã°Å¸Å’Â¡ Temperature</span><strong>2Ã¢â‚¬â€œ8 Ã‚Â°C</strong></div>
        <div class="threshold-row"><span>Ã°Å¸â€™Â§ Humidity</span><strong>80Ã¢â‚¬â€œ95%</strong></div>
        <div class="threshold-row"><span>Ã£â‚¬Â° Vibration</span><strong>0.1Ã¢â‚¬â€œ0.8 mm/s</strong></div>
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
    if st.button("Ã¢â€ Â»  Refresh data", use_container_width=True):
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

if filtered.empty:
    st.warning("No sensor readings match the selected container and date range.")
    st.stop()

market_df, market_error = (pd.DataFrame(), None)
if page == "Market Intelligence":
    market_df, market_error = load_market_data()

# =====================================================
# PAGE 1 Ã¢â‚¬â€ OVERVIEW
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
                kpi_card("?", "VALID RECORDS", f'{quality["valid"]:,}', "Passed basic quality checks", "cyan")
            with q3:
                kpi_card("!", "INVALID RECORDS", f'{quality["invalid"]:,}', "Missing, invalid or duplicate rows", "rose")
            with q4:
                kpi_card("?", "DUPLICATES", f'{quality["duplicates"]:,}', "Repeated timestamp/container pairs", "violet")

    section_heading("Ã¢Å“Â¦", "Operations overview", "A live-style summary of the selected sensor records")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Ã¢â€“Â¦", "CONTAINERS", total_containers, "Unique containers in view", "blue")
    with c2:
        kpi_card("DATA", "SENSOR READINGS", f"{total_readings:,}", "Available sensor records", "cyan")
    with c3:
        kpi_card("Ã°Å¸Å’Â¡", "AVERAGE TEMPERATURE", f"{avg_temp:.2f} Ã‚Â°C", "Across selected readings", "violet")
    with c4:
        kpi_card("!", "ALERT READINGS", f"{alerts:,}", f"{alert_rate:.1f}% of selected readings", "rose")

    section_heading("Ã¢â€”â€°", "Container health", "Status based on the configured prototype thresholds")
    container_groups = list(filtered.groupby("container_id"))
    cards = st.columns(min(max(len(container_groups), 1), 3))
    for index, (container_id, group) in enumerate(container_groups):
        status = "CHECK REQUIRED" if (group["Risk Details"] != "Normal").any() else "VALID"
        with cards[index % len(cards)]:
            status_card(container_id, status, len(group))

    section_heading("DATA", "Sensor performance", "Temperature pattern across monitored containers")
    chart_col, summary_col = st.columns([1.8, 1])
    with chart_col:
        trend = filtered.sort_values("timestamp")
        fig = px.line(
            trend, x="timestamp", y="temperature_c", color="container_id",
            markers=True, color_discrete_sequence=["#39C6C8", "#5D8FF0", "#A78BFA"],
        )
        fig.add_hrect(y0=TEMP_MIN, y1=TEMP_MAX, fillcolor="#39C6C8", opacity=0.08, line_width=0)
        fig.update_layout(yaxis_title="Temperature (Ã‚Â°C)", xaxis_title="")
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

    section_heading("Ã¢Å¡â€˜", "Risk analysis & alerts", "Sensor records outside one or more configured limits")

    # Sensor-wise alert counts for the currently selected filters
    temperature_alerts = int((~filtered["temperature_c"].between(TEMP_MIN, TEMP_MAX)).sum())
    humidity_alerts = int((~filtered["humidity_percent"].between(HUM_MIN, HUM_MAX)).sum())
    vibration_alerts = int((~filtered["vibration_mm_s"].between(VIB_MIN, VIB_MAX)).sum())

    alert_col1, alert_col2, alert_col3 = st.columns(3)
    with alert_col1:
        kpi_card("T", "TEMPERATURE ALERTS", temperature_alerts, "Outside 2â€“8 Â°C prototype range", "rose")
    with alert_col2:
        kpi_card("H", "HUMIDITY ALERTS", humidity_alerts, "Outside 80â€“95% prototype range", "violet")
    with alert_col3:
        kpi_card("V", "VIBRATION ALERTS", vibration_alerts, "Outside 0.1â€“0.8 mm/s prototype range", "cyan")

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

    section_heading("Ã¢â€ â€”", "Market intelligence snapshot", "Summary returned by the Snowflake dbt analytics model")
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
                kpi_card("Ã¢â€“Â£", "DBT RESULT ROWS", len(selected_market), "Rows returned by analytics model", "blue")
            with m2:
                kpi_card("Ã¢â€šÂ¹", "AVERAGE MOCK PRICE", f"Ã¢â€šÂ¹{price:.2f}/kg" if pd.notna(price) else "Ã¢â‚¬â€", "Illustrative market-price data", "violet")
            with m3:
                high_count = int((selected_market["RISK_LEVEL"].astype(str).str.upper() == "HIGH").sum())
                kpi_card("!", "HIGH-RISK ROWS", high_count, "Model risk labels", "rose")


# =====================================================
# PAGE 2 Ã¢â‚¬â€ CONTAINER MONITORING
# =====================================================
elif page == "Container Monitoring":
    section_heading("Ã¢â€”â€°", "Container monitoring", "Inspect sensor readings, trends and threshold breaches")

    metric_labels = {
        "Temperature (Ã‚Â°C)": "temperature_c",
        "Humidity (%)": "humidity_percent",
        "Vibration (mm/s)": "vibration_mm_s",
    }
    chosen_metric = st.selectbox("Sensor metric", list(metric_labels.keys()), key="metric_select")
    metric_col = metric_labels[chosen_metric]
    chart_df = filtered.sort_values("timestamp")

    section_heading("DATA", f"{chosen_metric} trend", "Interactive time-series view Ãƒâ€šÃ‚Â· hover to inspect readings")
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

    section_heading("Ã¢â€“Â¤", "Sensor data explorer", "Search, sort and export the filtered records")
    search_text = st.text_input("Search records", placeholder="Search container, status or risk detailÃ¢â‚¬Â¦")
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
        "Ã¢Â¬â€¡  Download sensor data (CSV)",
        data=table_df.to_csv(index=False).encode("utf-8"),
        file_name="atmosync_sensor_data.csv",
        mime="text/csv",
    )

    section_heading("Ã¢Å¡â€˜", "Threshold alerts", "Only readings that breach configured prototype limits")
    alert_df = filtered[filtered["Risk Details"] != "Normal"]
    if alert_df.empty:
        st.success("No alert readings in the current filter.")
    else:
        st.dataframe(alert_df, use_container_width=True, hide_index=True)

    section_heading("Ã¢â€”Â«", "Sensor trends", "Compare temperature, humidity and vibration")
    trend = filtered.sort_values("timestamp")
    col_a, col_b = st.columns(2)
    with col_a:
        fig_temp = px.line(
            trend, x="timestamp", y="temperature_c", color="container_id",
            color_discrete_sequence=["#39C6C8", "#5D8FF0"],
        )
        fig_temp.update_layout(xaxis_title="", yaxis_title="Temperature (Ã‚Â°C)")
        st.plotly_chart(chart_layout(fig_temp, 270), use_container_width=True)
    with col_b:
        fig_hum = px.line(
            trend, x="timestamp", y="humidity_percent", color="container_id",
            color_discrete_sequence=["#A78BFA", "#39C6C8"],
        )
        fig_hum.update_layout(xaxis_title="", yaxis_title="Humidity (%)")
        st.plotly_chart(chart_layout(fig_hum, 270), use_container_width=True)

    fig_vib = px.line(
        trend, x="timestamp", y="vibration_mm_s", color="container_id",
        color_discrete_sequence=["#E7AE58", "#5D8FF0"],
    )
    fig_vib.update_layout(xaxis_title="", yaxis_title="Vibration (mm/s)")
    st.plotly_chart(chart_layout(fig_vib, 270), use_container_width=True)


# =====================================================
# PAGE 3 Ã¢â‚¬â€ MARKET INTELLIGENCE
# =====================================================
else:
    section_heading("Ã¢â€ â€”", "Spoilage arbitrage & market analysis", "Container risk labels and illustrative market recommendations from the dbt model")

    if market_error:
        st.error("Unable to retrieve Snowflake market analytics.")
        st.caption(market_error)
    elif market_df.empty:
        st.info("Snowflake returned no market analytics rows.")
    else:
        view_market = market_df.copy()
        if selected_container != "All Containers":
            view_market = view_market[view_market["CONTAINER_ID"].astype(str) == selected_container]

        if view_market.empty:
            st.info("No market recommendation is available for this container.")
        else:
            st.markdown(
                '<div class="connection-strip"><span class="connection-dot"></span> SNOWFLAKE ANALYTICS RESULT RECEIVED</div>',
                unsafe_allow_html=True,
            )
            high_risk = int((view_market["RISK_LEVEL"].astype(str).str.upper() == "HIGH").sum())
            avg_price = safe_number(view_market["PRICE_PER_KG"]).mean()
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                kpi_card("Ã¢â€“Â£", "ANALYTICS ROWS", len(view_market), "Rows in current result", "blue")
            with col_b:
                kpi_card("!", "HIGH-RISK ROWS", high_risk, "Based on dbt model labels", "rose")
            with col_c:
                kpi_card("Ã¢â€šÂ¹", "AVERAGE MOCK PRICE", f"Ã¢â€šÂ¹{avg_price:.2f}/kg" if pd.notna(avg_price) else "Ã¢â‚¬â€", "Illustrative commodity price", "violet")

            section_heading("Ã¢â€“Â¤", "Market analysis table", "Results returned by the Snowflake dbt model")
            st.dataframe(view_market, use_container_width=True, hide_index=True)

            section_heading("Ã¢â€šÂ¹", "Price comparison", "Illustrative mock market prices Ã‚Â· not live market quotes")
            price_df = view_market.copy()
            price_df["PRICE_PER_KG"] = pd.to_numeric(
                price_df["PRICE_PER_KG"], errors="coerce"
            )
            price_df = price_df.dropna(subset=["PRICE_PER_KG"])

            risk_colors = {
                "HIGH": "#F07883",
                "MEDIUM": "#E7AE58",
                "LOW": "#35B89A",
            }

            fig = go.Figure()
            if not price_df.empty:
                fig.add_trace(go.Bar(
                    x=price_df["CONTAINER_ID"].astype(str).tolist(),
                    y=price_df["PRICE_PER_KG"].astype(float).tolist(),
                    marker_color=[
                        risk_colors.get(str(r).upper(), "#39C6C8")
                        for r in price_df["RISK_LEVEL"]
                    ],
                    text=[
                        f"INR {v:.2f}"
                        for v in price_df["PRICE_PER_KG"].astype(float)
                    ],
                    textposition="outside",
                    width=0.22,
                    cliponaxis=False,
                ))

            max_price = float(price_df["PRICE_PER_KG"].max()) if not price_df.empty else 50
            fig.update_layout(
                xaxis_title="Container",
                yaxis_title="Price per kg (INR)",
                yaxis=dict(range=[0, max(60, max_price * 1.25)]),
                showlegend=False,
                bargap=0.45,
            )
            st.plotly_chart(chart_layout(fig, 400), use_container_width=True)

            section_heading("Ã¢Å’â€“", "Container recommendations", "Recommendation details returned by the analytics model")
            for _, row in view_market.iterrows():
                risk = str(row.get("RISK_LEVEL", "UNKNOWN")).upper()
                risk_class, risk_icon = (
                    ("risk-high", "!") if risk == "HIGH" else
                    ("risk-medium", "Ã¢â€”Ë†") if risk == "MEDIUM" else
                    ("risk-low", "Ã¢Å“â€œ") if risk == "LOW" else
                    ("risk-neutral", "Ã¢â‚¬Â¢")
                )
                price = pd.to_numeric(pd.Series([row.get("PRICE_PER_KG")]), errors="coerce").iloc[0]
                distance = pd.to_numeric(pd.Series([row.get("DISTANCE_KM")]), errors="coerce").iloc[0]
                price_text = f"Ã¢â€šÂ¹{price:.2f}/kg" if pd.notna(price) else "Ã¢â‚¬â€"
                distance_text = f"{distance:.0f} km" if pd.notna(distance) else "Ã¢â‚¬â€"

                st.markdown(
                    f"""
                    <div class="recommendation-card {risk_class}">
                        <div class="recommendation-top">
                            <strong>{escape(str(row.get('CONTAINER_ID', 'Ã¢â‚¬â€')))}</strong>
                            <span>{risk_icon} &nbsp; {escape(risk)} RISK</span>
                        </div>
                        <div class="recommendation-details">
                            <div><small>RECOMMENDED MARKET</small><strong>{escape(str(row.get('RECOMMENDED_MARKET', 'Ã¢â‚¬â€')))}</strong></div>
                            <div><small>COMMODITY</small><strong>{escape(str(row.get('COMMODITY', 'Ã¢â‚¬â€')))}</strong></div>
                            <div><small>ILLUSTRATIVE PRICE</small><strong>{price_text}</strong></div>
                            <div><small>DISTANCE</small><strong>{distance_text}</strong></div>
                        </div>
                        <p>{escape(str(row.get('RECOMMENDATION', 'No recommendation text available.')))}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.caption(
                "Important: Market prices are illustrative mock data. Risk labels use configured "
                "prototype thresholds and are not scientifically validated spoilage predictions."
            )
            st.download_button(
                "Ã¢Â¬â€¡  Download market analysis (CSV)",
                data=view_market.to_csv(index=False).encode("utf-8"),
                file_name="atmosync_market_analysis.csv",
                mime="text/csv",
            )

# -------------------- FOOTER --------------------
st.markdown(
    """
    <div class="footer">
        <div class="footer-brand"><span class="footer-mark">A+</span> AtmoSync</div>
        <div class="footer-subtitle">SMART COLD CHAIN ANALYTICS</div>
        <div class="footer-line">Micro-climate monitoring Ã‚Â· Data analytics Ã‚Â· Market intelligence</div>
        <div class="footer-disclaimer">Prototype dashboard Ã‚Â· Market values are illustrative where indicated</div>
    </div>
    """,
    unsafe_allow_html=True,
)


