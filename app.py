import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
LOGO_PATH = Path(__file__).parent / "getaway-marken-logo.svg"

st.set_page_config(
    page_title="Die Große GetAway Hotel-Migration",
    page_icon="🏨",
    layout="wide",
)

# --- Modern Design ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Global */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    .stApp { background: #f8f8f8; }
    .block-container { max-width: 1200px; padding-top: 2rem; }

    /* Headers */
    h1 { font-family: 'Inter', sans-serif !important; font-weight: 700 !important; font-size: 28px !important; color: #333 !important; }
    h2, h3 { font-family: 'Inter', sans-serif !important; font-weight: 600 !important; color: #333 !important; border-bottom: none !important; padding-bottom: 0 !important; }

    /* Section header with gradient accent */
    .section-header { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
    .section-header .accent-bar { width: 4px; height: 24px; background: linear-gradient(135deg, #6366f1, #8b5cf6); border-radius: 2px; }
    .section-header .title { font-size: 18px; font-weight: 600; color: #333; }
    .section-header .subtitle { font-size: 13px; color: #999; margin-left: auto; }

    /* Metric cards */
    [data-testid="stMetric"] { background: #fff; border: 1px solid #e8e8e8; border-radius: 12px; padding: 16px 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }
    [data-testid="stMetricLabel"] { color: #666 !important; font-weight: 500 !important; font-size: 13px !important; }
    [data-testid="stMetricValue"] { color: #333 !important; font-weight: 700 !important; }

    /* Page title */
    .page-header { text-align: center; margin-bottom: 8px; }
    .page-header .logo svg { width: 36px; height: auto; margin-bottom: 8px; }
    .page-title { text-align: center; margin-bottom: 0; }
    .page-title h1 { font-size: 32px !important; color: #333 !important; margin: 0 !important; }

    /* Current count */
    .current-count { text-align: center; margin-bottom: 8px; }
    .current-count .number { font-size: 56px; font-weight: 700; color: #333; line-height: 1; }
    .current-count .label { font-size: 15px; color: #999; font-weight: 500; margin-top: 4px; }
    .current-count .pct { font-size: 22px; font-weight: 600; color: #6366f1; }

    /* Overall progress bar */
    .progress-container { margin: 24px 0 32px 0; }
    .progress-bar-bg { width: 100%; height: 28px; background: #e8e8e8; border-radius: 14px; position: relative; overflow: hidden; }
    .progress-bar-fill { height: 100%; border-radius: 14px; transition: width 0.5s ease; }
    .progress-bar-fill.on-track { background: linear-gradient(90deg, #6366f1, #8b5cf6); }
    .progress-markers { position: relative; width: 100%; height: 34px; margin-top: 4px; }
    .progress-marker { position: absolute; transform: translateX(-50%); font-size: 10px; color: #999; text-align: center; }
    .progress-marker.reached { color: #6366f1; font-weight: 600; }

    /* Shimmer on the fill bar */
    @keyframes shimmer {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }
    .progress-bar-fill.on-track {
        background: linear-gradient(90deg, #6366f1 0%, #a78bfa 50%, #6366f1 100%);
        background-size: 200% 100%;
        animation: shimmer 3s ease-in-out infinite;
    }

    /* Cluster timeline */
    .cluster-timeline { margin: 8px 0; }

    .cluster-item {
        display: grid;
        grid-template-columns: 100px 1fr 80px;
        gap: 16px;
        align-items: center;
        padding: 16px 20px;
        background: #fff;
        border: 1px solid #e8e8e8;
        border-radius: 12px;
        margin-bottom: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        transition: all 0.2s ease;
    }
    .cluster-item:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
    .cluster-item.is-active { border-left: 4px solid #6366f1; box-shadow: 0 2px 8px rgba(99,102,241,0.15); }
    .cluster-item.is-done { border-left: 4px solid #16a34a; opacity: 0.75; }

    .cluster-left { text-align: center; }
    .cluster-left .cl-name { font-size: 13px; font-weight: 700; color: #333; }
    .cluster-left .cl-status { font-size: 11px; font-weight: 600; margin-top: 4px; display: inline-block; padding: 2px 10px; border-radius: 20px; }
    .cl-status.st-active { background: #ede9fe; color: #6366f1; }
    .cl-status.st-planned { background: #f3f4f6; color: #999; }
    .cl-status.st-done { background: #f0fdf4; color: #16a34a; }

    .cluster-center { min-width: 0; }
    .cluster-center .cl-desc { font-size: 13px; color: #555; margin-bottom: 8px; line-height: 1.4; }

    .cl-bar-row { display: flex; align-items: center; gap: 10px; }
    .cl-bar-bg { flex: 1; height: 10px; background: #f0f0f0; border-radius: 5px; overflow: hidden; }
    .cl-bar-fill { height: 100%; border-radius: 5px; }
    .cl-bar-fill.bar-done { background: #16a34a; }
    .cl-bar-fill.bar-active { background: linear-gradient(90deg, #6366f1, #8b5cf6); }
    .cl-bar-fill.bar-planned { background: #d4d4d8; }
    .cl-hotel-count { font-size: 15px; font-weight: 700; color: #333; min-width: 70px; text-align: right; }

    .cl-meta { display: flex; gap: 16px; margin-top: 6px; }
    .cl-meta span { font-size: 11px; color: #888; }
    .cl-meta .cl-date-warn { color: #f59e0b; font-weight: 600; }
    .cl-meta .cl-date-overdue { color: #ef4444; font-weight: 600; }

    .cluster-right { text-align: center; }
    .cluster-right .cl-target { font-size: 13px; font-weight: 600; color: #333; }
    .cluster-right .cl-target-sub { font-size: 11px; color: #999; margin-top: 2px; }

    /* Divider */
    hr { border-color: #e8e8e8 !important; margin: 2rem 0 !important; }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


CACHE_TTL = 3600
AUTO_REFRESH_MS = CACHE_TTL * 1000

st_autorefresh(interval=AUTO_REFRESH_MS, key="data_refresh")


@st.cache_data(ttl=CACHE_TTL)
def load_csv(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


@st.cache_data(ttl=CACHE_TTL)
def load_roadmap():
    path = DATA_DIR / "roadmap.json"
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def section_header(title, subtitle=""):
    sub_html = '<span class="subtitle">' + subtitle + '</span>' if subtitle else ""
    st.markdown(
        '<div class="section-header">'
        '<div class="accent-bar"></div>'
        '<span class="title">' + title + '</span>'
        + sub_html +
        '</div>',
        unsafe_allow_html=True,
    )


def parse_hotel_count(hotels_str):
    """Parse hotel count string to int. '1000+' -> 1000, '23' -> 23, 'tbd' -> 0."""
    s = str(hotels_str).replace("+", "").replace("ca. ", "").replace("~", "").strip()
    try:
        return int(s)
    except ValueError:
        return 0


# --- Header ---
logo_svg = ""
if LOGO_PATH.exists():
    logo_svg = LOGO_PATH.read_text().replace('fill="white"', 'fill="#333"')

st.markdown(
    '<div class="page-header">'
    '<div class="logo">' + logo_svg + '</div>'
    '<div class="page-title"><h1>Die Große GetAway Hotel-Migration</h1></div>'
    '</div>',
    unsafe_allow_html=True,
)

detail_path = DATA_DIR / "detail.csv"
if detail_path.exists():
    csv_time = datetime.fromtimestamp(detail_path.stat().st_mtime)
    st.caption("Datenstand: " + csv_time.strftime('%d.%m.%Y %H:%M') + " Uhr")

st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)

# --- 1. Gesamtfortschritt ---
overview = load_csv("overview.csv")
roadmap = load_roadmap()

if not overview.empty:
    migrated = int(overview["imported"].iloc[0])
    total_goal = int(overview["total_goal"].iloc[0])
    remaining = int(overview["remaining"].iloc[0])
    pct = round(migrated / total_goal * 100, 1)

    st.markdown(
        '<div class="current-count">'
        '<div class="number">' + f"{migrated:,}".replace(",", ".") + '</div>'
        '<div class="label">von ' + f"{total_goal:,}".replace(",", ".") + ' Hotels migriert</div>'
        '<div class="pct">' + str(pct) + ' %</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Progress bar with cluster markers
    fill_pct = min(migrated / total_goal * 100, 100)

    # Build cluster markers from roadmap (stagger overlapping labels)
    markers_html = ""
    if roadmap:
        cumulative = 0
        prev_pct = -999
        stagger = False
        for c in roadmap["clusters"]:
            count = parse_hotel_count(c["hotels"])
            cumulative += count
            marker_pct = min(cumulative / total_goal * 100, 100)
            reached_cls = " reached" if migrated >= cumulative else ""
            label = "C" + str(c["id"])

            # Stagger vertically if too close to previous marker (< 5% apart)
            top_offset = 0
            if marker_pct - prev_pct < 5:
                stagger = not stagger
                if stagger:
                    top_offset = 14
            else:
                stagger = False

            markers_html += (
                '<div class="progress-marker' + reached_cls + '" '
                'style="left:' + str(round(marker_pct, 1)) + '%;'
                'top:' + str(top_offset) + 'px">'
                + label + '</div>'
            )
            prev_pct = marker_pct

    st.markdown(
        '<div class="progress-container">'
        '<div class="progress-bar-bg">'
        '<div class="progress-bar-fill on-track" style="width:' + str(round(fill_pct, 1)) + '%"></div>'
        '</div>'
        '<div class="progress-markers">' + markers_html + '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    today = datetime.now().date()
    # Derive next cluster milestone from roadmap
    if roadmap:
        cumulative = 0
        next_cluster_name = ""
        next_cluster_target = 0
        next_cluster_date = None
        for c in roadmap["clusters"]:
            cumulative += parse_hotel_count(c["hotels"])
            if cumulative > migrated:
                next_cluster_name = c["name"]
                next_cluster_target = cumulative
                next_cluster_date = datetime.strptime(c["target_date"], "%Y-%m-%d").date()
                break

        days_left = (next_cluster_date - today).days if next_cluster_date else None

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Migriert", f"{migrated:,}".replace(",", "."))
        with col2:
            st.metric("Nächstes Cluster-Ziel", next_cluster_name, delta=f"{next_cluster_target:,}".replace(",", ".") + " kumulativ")
        with col3:
            if days_left is not None:
                delta_color = "inverse" if days_left < 0 else "normal"
                delta_text = "überfällig" if days_left < 0 else next_cluster_date.strftime("%d.%m.%Y")
                st.metric("Tage bis Ziel", abs(days_left), delta=delta_text, delta_color=delta_color)
            else:
                st.metric("Tage bis Ziel", "–")
        with col4:
            st.metric("Verbleibend", f"{remaining:,}".replace(",", "."))
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Migriert", migrated)
        with col2:
            st.metric("Verbleibend", remaining)

st.divider()

# --- 2. Cluster-Übersicht als Timeline ---
section_header("Cluster-Roadmap", "Stand: " + (roadmap.get("updated", "") if roadmap else ""))

if roadmap:
    today = datetime.now().date()
    clusters = roadmap["clusters"]
    max_hotels = max(parse_hotel_count(c["hotels"]) for c in clusters)

    html = '<div class="cluster-timeline">'

    for c in clusters:
        hotel_count = parse_hotel_count(c["hotels"])
        bar_pct = round(hotel_count / max_hotels * 100, 1) if max_hotels > 0 else 0
        status = c["status"]
        target_date = datetime.strptime(c["target_date"], "%Y-%m-%d").date()

        # CSS classes
        item_cls = ""
        bar_cls = "bar-planned"
        status_cls = "st-planned"
        status_text = "Geplant"
        if status == "done":
            item_cls = " is-done"
            bar_cls = "bar-done"
            status_cls = "st-done"
            status_text = "Abgeschlossen"
        elif status == "active":
            item_cls = " is-active"
            bar_cls = "bar-active"
            status_cls = "st-active"
            status_text = "Aktiv"

        # Target date formatting
        kw = target_date.isocalendar()[1]
        target_str = "KW " + str(kw)
        target_sub = target_date.strftime("%d.%m.%Y")

        # Days info for active/planned
        date_html = ""
        if status == "active":
            days = (target_date - today).days
            if days < 0:
                date_html = '<span class="cl-date-overdue">' + str(abs(days)) + ' Tage überfällig</span>'
            elif days <= 21:
                date_html = '<span class="cl-date-warn">noch ' + str(days) + ' Tage</span>'
            else:
                date_html = '<span>noch ' + str(days) + ' Tage</span>'
        elif status == "planned":
            days = (target_date - today).days
            date_html = '<span>in ' + str(days) + ' Tagen</span>'

        # Hotel count display
        hotel_display = c["hotels"]
        if hotel_count >= 1000:
            hotel_display = f"{hotel_count:,}".replace(",", ".")
        if c["hotels"].endswith("+"):
            hotel_display += "+"

        html += (
            '<div class="cluster-item' + item_cls + '">'

            # Left: name + status
            '<div class="cluster-left">'
            '<div class="cl-name">' + c["name"] + '</div>'
            '<div class="cl-status ' + status_cls + '">' + status_text + '</div>'
            '</div>'

            # Center: description + bar + meta
            '<div class="cluster-center">'
            '<div class="cl-desc">' + c["desc"] + '</div>'
            '<div class="cl-bar-row">'
            '<div class="cl-bar-bg"><div class="cl-bar-fill ' + bar_cls + '" style="width:' + str(bar_pct) + '%"></div></div>'
            '<div class="cl-hotel-count">' + hotel_display + ' Hotels</div>'
            '</div>'
            '<div class="cl-meta">' + date_html + '</div>'
            '</div>'

            # Right: target date
            '<div class="cluster-right">'
            '<div class="cl-target">' + target_str + '</div>'
            '<div class="cl-target-sub">' + target_sub + '</div>'
            '</div>'

            '</div>'
        )

    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
else:
    st.info("Keine Roadmap-Daten gefunden. Bitte data/roadmap.json erstellen.")

st.divider()

# --- 3. Timeline ---
section_header("Timeline", "Migrations-Verlauf")

timeline = load_csv("timeline.csv")

if not timeline.empty:
    timeline["datum"] = pd.to_datetime(timeline["datum"])
    timeline["kumulativ"] = timeline["neue_hotels"].cumsum()

    # Add projected cluster completions as reference lines
    if roadmap:
        last_actual_date = timeline["datum"].max()
        last_actual_count = int(timeline["kumulativ"].iloc[-1])

        # Build projected dataframe from roadmap
        proj_rows = [{"datum": last_actual_date, "projected": last_actual_count}]
        cumulative = 0
        for c in roadmap["clusters"]:
            cumulative += parse_hotel_count(c["hotels"])
            target_date = pd.Timestamp(c["target_date"])
            if target_date > last_actual_date:
                proj_rows.append({"datum": target_date, "projected": cumulative})

        projected = pd.DataFrame(proj_rows)

        # Merge actual + projected
        chart_data = timeline[["datum", "kumulativ"]].rename(columns={"kumulativ": "Ist"})
        chart_data = chart_data.merge(projected.rename(columns={"projected": "Soll (Roadmap)"}), on="datum", how="outer")
        chart_data = chart_data.sort_values("datum").set_index("datum")
        chart_data["Soll (Roadmap)"] = chart_data["Soll (Roadmap)"].interpolate(method="index")

        st.line_chart(chart_data, color=["#6366f1", "#d4d4d8"])
    else:
        st.area_chart(timeline.set_index("datum")["kumulativ"], color="#6366f1")
