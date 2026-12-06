import json
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ==========================================
# 1. WEBSITE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Reliance Insights",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "reliance_intelligence.db"

REPORT_DATE = "March 31, 2026"

LAVENDER = "#A49ADB"
MINT = "#8BC5AF"
BLUE = "#91B8E6"
PEACH = "#E6B18C"
PINK = "#DDA6C5"

COLORS = [
    LAVENDER,
    MINT,
    BLUE,
    PEACH,
    PINK
]

BOARD_COLORS = {
    "Independent Director": LAVENDER,
    "Executive Director": MINT,
    "Non-Executive Director": BLUE,
    "Chairman & Managing Director, RIL": PEACH
}

RELATIONSHIP_COLORS = {
    "Subsidiary": LAVENDER,
    "Associate/Joint Venture": PEACH
}


# ==========================================
# 2. WEBSITE STYLING
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FC;
    color: #29334B;
}

[data-testid="stHeader"] {
    background-color: #F5F7FC;
}

[data-testid="stSidebar"] {
    display: none;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1600px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1 {
    color: #343B65 !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2, h3 {
    color: #454D73 !important;
    font-weight: 650 !important;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E0E5EF;
    border-radius: 16px;
    padding: 20px;
    min-height: 120px;
    box-shadow: 0 3px 10px rgba(70, 80, 120, 0.05);
}

[data-testid="stMetricValue"] {
    color: #343B65;
    font-weight: 750;
}

[data-testid="stMetricLabel"] {
    color: #64748B;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 16px;
    border-color: #E0E5EF;
}

[data-testid="stSegmentedControl"] {
    background-color: #FFFFFF;
    border: 1px solid #E0E5EF;
    border-radius: 14px;
    padding: 10px;
}

[data-testid="stSegmentedControl"] button {
    border-radius: 9px;
    font-weight: 600;
}

[data-testid="stSegmentedControl"] button:hover {
    background-color: #E9E5FA;
    color: #454D73;
}

.stButton button,
.stDownloadButton button,
.stLinkButton a {
    background-color: #E9E5FA;
    color: #454D73 !important;
    border: 1px solid #D8D2F0;
    border-radius: 10px;
    font-weight: 600;
}

.stButton button:hover,
.stDownloadButton button:hover,
.stLinkButton a:hover {
    background-color: #A49ADB;
    color: white !important;
    border-color: #A49ADB;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E0E5EF;
    border-radius: 12px;
}

[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border-radius: 12px;
}

hr {
    border-color: #E0E5EF;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. LOAD DATABASE
# ==========================================

@st.cache_data(show_spinner=False)
def load_data(database_version):

    connection = sqlite3.connect(
        DB.as_uri() + "?mode=ro",
        uri=True
    )

    try:

        tables = {}

        table_names = [
            "company_profile",
            "leadership",
            "business_segments",
            "subsidiaries",
            "sources",
            "ai_insights"
        ]

        for name in table_names:

            tables[name] = pd.read_sql_query(
                f'SELECT * FROM "{name}"',
                connection
            )

        return tables

    finally:

        connection.close()


try:

    tables = load_data(
        DB.stat().st_mtime_ns
    )

    company = tables["company_profile"].iloc[0]

    board = tables["leadership"]

    businesses = tables["business_segments"]

    entities = tables["subsidiaries"]

    sources = tables["sources"]

    ai = tables["ai_insights"].iloc[0]

except Exception as error:

    st.error(
        f"Unable to load the research database: {error}"
    )

    st.stop()


# ==========================================
# 4. CALCULATE KEY METRICS
# ==========================================

total_directors = len(board)

total_businesses = len(businesses)

total_entities = len(entities)

total_sources = len(sources)

total_subsidiaries = int(
    entities["relationship_type"]
    .eq("Subsidiary")
    .sum()
)

total_associates = int(
    entities["relationship_type"]
    .eq("Associate/Joint Venture")
    .sum()
)

independent_directors = int(
    board["designation"]
    .eq("Independent Director")
    .sum()
)

independent_percentage = (
    independent_directors / total_directors * 100
    if total_directors else 0
)

research_date = str(
    sources["date_accessed"].max()
)


# ==========================================
# 5. DATA QUALITY CALCULATIONS
# ==========================================

coverage = []

missing_fields = []

total_duplicates = 0

for name, df in tables.items():

    if name == "ai_insights":

        continue

    dataset_name = (
        name.replace("_", " ").title()
    )

    missing_mask = (
        df.isna()
        |
        df.astype(str).apply(
            lambda col: col.str.strip().eq("")
        )
    )

    missing = int(
        missing_mask.sum().sum()
    )

    available = df.size - missing

    total_duplicates += int(
        df.duplicated().sum()
    )

    coverage.append({
        "Dataset": dataset_name,
        "Records": len(df),
        "Columns": len(df.columns),
        "Available": available,
        "Missing": missing,
        "Completeness": (
            available / df.size * 100
            if df.size else 0
        )
    })

    for field, count in missing_mask.sum().items():

        if count > 0:

            missing_fields.append({
                "Dataset": dataset_name,
                "Field": field,
                "Missing values": int(count)
            })


coverage = pd.DataFrame(coverage)

missing_df = pd.DataFrame(
    missing_fields,
    columns=[
        "Dataset",
        "Field",
        "Missing values"
    ]
)

total_available = int(
    coverage["Available"].sum()
)

total_missing = int(
    coverage["Missing"].sum()
)

total_cells = (
    total_available + total_missing
)

total_records = int(
    coverage["Records"].sum()
)

completeness = (
    total_available / total_cells * 100
    if total_cells else 0
)


# ==========================================
# 6. REUSABLE FUNCTIONS
# ==========================================

def display_value(value):

    if pd.isna(value):

        return "Not collected"

    if not str(value).strip():

        return "Not collected"

    return str(value)


def chart(fig, height=350):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#343B65",
            size=12
        ),
        height=height,
        margin=dict(
            l=20,
            r=25,
            t=25,
            b=40
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_color="#343B65"
        )
    )

    fig.update_xaxes(
        gridcolor="#EDF0F5"
    )

    fig.update_yaxes(
        gridcolor="#EDF0F5"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        theme=None
    )


def export_csv(df, filename):

    st.download_button(
        label="⬇ Download CSV",
        data=df.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=filename,
        mime="text/csv",
        key=filename
    )


def show_table(df, link="source_url"):

    column_config = {}

    if link in df.columns:

        column_config[link] = (
            st.column_config.LinkColumn(
                "Official source",
                display_text="Open source ↗"
            )
        )

    st.dataframe(
        df,
        hide_index=True,
        width="stretch",
        column_config=column_config
    )


# ==========================================
# 7. LEADERSHIP BAR CHART
# ==========================================

def leadership_bar_chart():

    counts = (
        board["designation"]
        .value_counts()
        .rename_axis("Designation")
        .reset_index(name="Members")
    )

    fig = px.bar(
        counts,
        x="Members",
        y="Designation",
        orientation="h",
        color="Designation",
        text="Members",
        color_discrete_map=BOARD_COLORS
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Number of directors",
        yaxis_title=None
    )

    fig.update_yaxes(
        autorange="reversed",
        automargin=True,
        tickfont=dict(
            color="#475569",
            size=12
        )
    )

    fig.update_xaxes(
        dtick=1,
        range=[
            0,
            max(counts["Members"], default=1) + 1
        ]
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            size=14,
            color="#343B65"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    chart(fig, 350)


# ==========================================
# 8. LEADERSHIP DONUT CHART
# ==========================================

def leadership_donut_chart():

    counts = (
        board["designation"]
        .value_counts()
        .rename_axis("Designation")
        .reset_index(name="Members")
    )

    fig = px.pie(
        counts,
        names="Designation",
        values="Members",
        hole=0.62,
        color="Designation",
        color_discrete_map=BOARD_COLORS
    )

    fig.update_traces(
        textinfo="percent+value",
        marker=dict(
            line=dict(
                color="white",
                width=3
            )
        )
    )

    fig.add_annotation(
        text=f"<b>{total_directors}</b><br>Directors",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(
            size=20,
            color="#343B65"
        )
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=-0.15,
            x=0.5,
            xanchor="center"
        )
    )

    chart(fig, 400)


# ==========================================
# 9. CORPORATE STRUCTURE DONUT CHART
# ==========================================

def corporate_donut_chart():

    counts = (
        entities["relationship_type"]
        .value_counts()
        .rename_axis("Relationship")
        .reset_index(name="Companies")
    )

    fig = px.pie(
        counts,
        names="Relationship",
        values="Companies",
        hole=0.65,
        color="Relationship",
        color_discrete_map=RELATIONSHIP_COLORS
    )

    fig.update_traces(
        textinfo="percent+value",
        marker=dict(
            line=dict(
                color="#FFFFFF",
                width=3
            )
        )
    )

    fig.add_annotation(
        text=f"<b>{total_entities}</b><br>Companies",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(
            size=22,
            color="#343B65"
        )
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=-0.15,
            x=0.5,
            xanchor="center"
        )
    )

    chart(fig, 350)


# ==========================================
# 10. CORPORATE STRUCTURE TREEMAP
# ==========================================

def corporate_treemap():

    counts = (
        entities["relationship_type"]
        .value_counts()
        .rename_axis("Relationship")
        .reset_index(name="Companies")
    )

    fig = px.treemap(
        counts,
        path=["Relationship"],
        values="Companies",
        color="Relationship",
        color_discrete_map=RELATIONSHIP_COLORS
    )

    fig.update_traces(
        textinfo="label+value+percent root",
        textfont=dict(
            size=15,
            color="#343B65"
        ),
        marker=dict(
            line=dict(
                color="white",
                width=4
            )
        )
    )

    chart(fig, 320)


# ==========================================
# 11. DATA COMPLETENESS GAUGE
# ==========================================

def completeness_gauge():

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=completeness,
            number=dict(
                suffix="%",
                valueformat=".2f",
                font=dict(
                    size=38,
                    color="#343B65"
                )
            ),
            gauge=dict(
                axis=dict(
                    range=[0, 100]
                ),
                bar=dict(
                    color=MINT
                ),
                bgcolor="#FFFFFF",
                borderwidth=0,
                steps=[
                    {
                        "range": [0, 50],
                        "color": "#FBEBDD"
                    },
                    {
                        "range": [50, 80],
                        "color": "#E9E5FA"
                    },
                    {
                        "range": [80, 100],
                        "color": "#E1F1E9"
                    }
                ]
            )
        )
    )

    chart(fig, 300)


# ==========================================
# 12. RESEARCH COVERAGE BAR CHART
# ==========================================

def research_coverage_chart():

    sorted_data = coverage.sort_values(
        "Records"
    )

    fig = px.bar(
        sorted_data,
        x="Records",
        y="Dataset",
        orientation="h",
        color="Dataset",
        text="Records",
        color_discrete_sequence=COLORS
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Number of records",
        yaxis_title=None
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig.update_xaxes(
        range=[
            0,
            max(coverage["Records"], default=1) * 1.2
        ]
    )

    fig.update_yaxes(
        automargin=True
    )

    chart(fig, 300)


# ==========================================
# 13. DATASET COMPLETENESS CHART
# ==========================================

def dataset_completeness_chart():

    fig = px.bar(
        coverage,
        x="Dataset",
        y="Completeness",
        color="Dataset",
        text=coverage["Completeness"].map(
            lambda number: f"{number:.1f}%"
        ),
        color_discrete_sequence=COLORS
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title=None,
        yaxis_title="Completeness (%)"
    )

    fig.update_yaxes(
        range=[0, 115]
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    chart(fig, 340)


# ==========================================
# 14. AVAILABLE VS MISSING DATA
# ==========================================

def available_missing_chart():

    data = pd.DataFrame({
        "Status": [
            "Available",
            "Missing"
        ],
        "Cells": [
            total_available,
            total_missing
        ]
    })

    fig = px.pie(
        data,
        names="Status",
        values="Cells",
        hole=0.6,
        color="Status",
        color_discrete_map={
            "Available": MINT,
            "Missing": PEACH
        }
    )

    fig.update_traces(
        textinfo="percent+value"
    )

    fig.add_annotation(
        text=f"<b>{total_cells:,}</b><br>Data cells",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(
            size=20,
            color="#343B65"
        )
    )

    chart(fig, 320)


# ==========================================
# 15. STACKED DATA QUALITY CHART
# ==========================================

def stacked_quality_chart():

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            name="Available",
            x=coverage["Dataset"],
            y=coverage["Available"],
            marker_color=MINT
        )
    )

    fig.add_trace(
        go.Bar(
            name="Missing",
            x=coverage["Dataset"],
            y=coverage["Missing"],
            marker_color=PEACH
        )
    )

    fig.update_layout(
        barmode="stack",
        xaxis_title=None,
        yaxis_title="Number of data cells",
        legend=dict(
            orientation="h",
            y=1.12
        )
    )

    chart(fig, 350)


# ==========================================
# 16. TOP NAVIGATION BAR
# ==========================================

st.title("📊 Reliance Insights")

st.caption(
    "Company Intelligence & Analytics Dashboard"
)

page = st.segmented_control(
    "Explore",
    [
        "Overview",
        "Leadership",
        "Businesses",
        "Companies",
        "AI Insights",
        "Data Quality",
        "Research Sources",
        "About"
    ],
    default="Overview",
    selection_mode="single",
    label_visibility="collapsed",
    key="top_navigation"
)

if page is None:

    page = "Overview"


left, middle, right = st.columns([4, 1, 1])

with left:

    st.caption(
        f"Research accessed: {research_date}"
    )

with middle:

    st.link_button(
        "Official website ↗",
        "https://www.ril.com/"
    )

with right:

    if st.button("↻ Reload data"):

        st.cache_data.clear()

        st.rerun()


st.divider()


# ==========================================
# 17. OVERVIEW DASHBOARD
# ==========================================

if page == "Overview":

    st.title("Discover Reliance")

    st.write(
        "Explore the leadership, businesses and "
        "corporate ecosystem behind Reliance "
        "Industries Limited."
    )

    st.caption("Growth is Life")

    a, b, c, d = st.columns(4)

    a.metric(
        "👥 Board members",
        total_directors
    )

    b.metric(
        "💼 Business segments",
        total_businesses
    )

    c.metric(
        "🏢 Subsidiaries",
        total_subsidiaries
    )

    d.metric(
        "🤝 Associates & JVs",
        total_associates
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "🌐 Related companies",
        total_entities
    )

    b.metric(
        "📁 Research records",
        total_records
    )

    c.metric(
        "📚 Research sources",
        total_sources
    )

    d.metric(
        "📊 Data completeness",
        f"{completeness:.2f}%"
    )

    st.caption(
        f"Corporate relationship reporting date: "
        f"{REPORT_DATE}"
    )

    with st.expander("View company profile"):

        a, b = st.columns(2)

        with a:

            st.write(
                "**Company:**",
                display_value(
                    company["company_name"]
                )
            )

            st.write(
                "**Founder:**",
                display_value(
                    company["founder"]
                )
            )

            st.write(
                "**Chairman:**",
                display_value(
                    company["chairman"]
                )
            )

            st.write(
                "**Motto:**",
                display_value(
                    company["motto"]
                )
            )

        with b:

            st.write(
                "**Corporate office:**",
                display_value(
                    company["corporate_office"]
                )
            )

            st.write(
                "**Registered office:**",
                display_value(
                    company["registered_office"]
                )
            )

            st.write(
                "**Email:**",
                display_value(
                    company["email"]
                )
            )

            st.write(
                "**Phone:**",
                display_value(
                    company["phone"]
                )
            )

        st.write(
            "**Industry and operations:**",
            display_value(
                company["industry"]
            )
        )

        st.link_button(
            "Visit Reliance website ↗",
            company["website"]
        )

    st.divider()

    st.header("Company Analytics")

    left, right = st.columns([1.2, 1])

    with left:

        with st.container(border=True):

            st.subheader(
                "Leadership composition"
            )

            leadership_bar_chart()

    with right:

        with st.container(border=True):

            st.subheader(
                "Corporate structure"
            )

            corporate_donut_chart()

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Board representation"
            )

            leadership_donut_chart()

    with right:

        with st.container(border=True):

            st.subheader(
                "Corporate relationship treemap"
            )

            corporate_treemap()

            st.caption(
                "Area represents the number "
                "of related companies."
            )

    st.header("Research Analytics")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Data completeness"
            )

            completeness_gauge()

            st.caption(
                "Includes optional research fields."
            )

    with right:

        with st.container(border=True):

            st.subheader(
                "Research coverage"
            )

            research_coverage_chart()

    with st.container(border=True):

        st.subheader(
            "Completeness by dataset"
        )

        dataset_completeness_chart()

    st.header("Key Research Insights")

    a, b, c = st.columns(3)

    with a:

        with st.container(border=True):

            st.subheader("👥 Leadership")

            st.write(
                f"{independent_percentage:.1f}% "
                "of board members are "
                "independent directors."
            )

    with b:

        with st.container(border=True):

            st.subheader("💼 Business")

            st.write(
                f"Reliance operates across "
                f"{total_businesses} identified "
                "business segments."
            )

    with c:

        with st.container(border=True):

            st.subheader("🏢 Corporate network")

            st.write(
                f"The official relationship list "
                f"contains {total_entities} "
                "related companies."
            )

    st.info(
        "This dashboard presents stored company "
        "research data. Financial and historical "
        "performance data are not included."
    )


# ==========================================
# 18. LEADERSHIP PAGE
# ==========================================

elif page == "Leadership":

    st.title("👥 Leadership")

    st.write(
        "Explore the board of directors and "
        "their official company profiles."
    )

    a, b, c = st.columns(3)

    a.metric(
        "Total directors",
        total_directors
    )

    b.metric(
        "Independent directors",
        independent_directors
    )

    c.metric(
        "Independent representation",
        f"{independent_percentage:.1f}%"
    )

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Leadership composition"
            )

            leadership_bar_chart()

    with right:

        with st.container(border=True):

            st.subheader(
                "Designation distribution"
            )

            leadership_donut_chart()

    st.divider()

    st.header("Director Directory")

    a, b = st.columns(2)

    with a:

        search = st.text_input(
            "Search director",
            placeholder="Enter director name"
        )

    with b:

        designation = st.selectbox(
            "Filter by designation",
            ["All"] + sorted(
                board["designation"]
                .dropna()
                .unique()
                .tolist()
            )
        )

    filtered = board.copy()

    if search:

        filtered = filtered[
            filtered["name"].str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ]

    if designation != "All":

        filtered = filtered[
            filtered["designation"]
            == designation
        ]

    st.caption(
        f"Showing {len(filtered)} "
        f"of {total_directors} directors"
    )

    if filtered.empty:

        st.warning(
            "No matching directors found."
        )

    else:

        show_table(
            filtered[
                [
                    "name",
                    "designation",
                    "source_url"
                ]
            ]
        )

        st.subheader("Director Profile")

        selected = st.selectbox(
            "Select a director",
            filtered["name"].tolist()
        )

        person = filtered[
            filtered["name"] == selected
        ].iloc[0]

        with st.container(border=True):

            st.subheader(
                person["name"]
            )

            st.write(
                "**Designation:**",
                person["designation"]
            )

            st.link_button(
                "View official profile ↗",
                person["source_url"]
            )

    export_csv(
        filtered,
        "leadership.csv"
    )

    st.caption(
        "Department and LinkedIn information "
        "were not collected."
    )


# ==========================================
# 19. BUSINESS SEGMENTS PAGE
# ==========================================

elif page == "Businesses":

    st.title("💼 Business Segments")

    st.write(
        "Explore the different industries "
        "and business operations of Reliance."
    )

    st.metric(
        "Total business segments",
        total_businesses
    )

    icons = {
        "Energy": "⚡",
        "Petrochemicals": "🧪",
        "Retail": "🛍️",
        "Digital Services-Jio": "📱",
        "New Energy & New Materials": "🌱",
        "Media & Entertainment": "🎬"
    }

    st.subheader("Business Portfolio")

    rows = businesses.to_dict(
        orient="records"
    )

    for start in range(0, len(rows), 2):

        columns = st.columns(2)

        for col, row in zip(
            columns,
            rows[start:start + 2]
        ):

            with col:

                with st.container(border=True):

                    name = row["segment_name"]

                    icon = icons.get(
                        name,
                        "💼"
                    )

                    st.subheader(
                        f"{icon} {name}"
                    )

                    st.write(
                        row["description"]
                    )

                    st.link_button(
                        "Explore business ↗",
                        row["source_url"]
                    )

    st.divider()

    st.subheader("Business Portfolio Map")

    names = businesses[
        "segment_name"
    ].tolist()

    fig = go.Figure(
        go.Sunburst(
            labels=[
                "Reliance Industries"
            ] + names,
            parents=[
                ""
            ] + [
                "Reliance Industries"
            ] * len(names),
            values=[
                len(names)
            ] + [
                1
            ] * len(names),
            branchvalues="total",
            marker=dict(
                colors=[
                    "#E9E5FA",
                    LAVENDER,
                    MINT,
                    BLUE,
                    PEACH,
                    PINK,
                    "#B8D9D2"
                ],
                line=dict(
                    color="white",
                    width=3
                )
            ),
            textfont=dict(
                color="#343B65",
                size=13
            ),
            hovertemplate=(
                "%{label}<extra></extra>"
            )
        )
    )

    chart(fig, 500)

    st.caption(
        "Each segment is represented equally. "
        "The chart shows business categories, "
        "not revenue or market share."
    )

    export_csv(
        businesses,
        "business_segments.csv"
    )


# ==========================================
# 20. COMPANY EXPLORER PAGE
# ==========================================

elif page == "Companies":

    st.title("🏢 Company Explorer")

    st.caption(
        f"Official relationship list as of "
        f"{REPORT_DATE}"
    )

    a, b, c = st.columns(3)

    a.metric(
        "Related companies",
        total_entities
    )

    b.metric(
        "Subsidiaries",
        total_subsidiaries
    )

    c.metric(
        "Associates & JVs",
        total_associates
    )

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Relationship distribution"
            )

            corporate_donut_chart()

    with right:

        with st.container(border=True):

            st.subheader(
                "Corporate relationship map"
            )

            corporate_treemap()

    st.divider()

    st.header("Search Companies")

    a, b, c = st.columns([2, 1, 1])

    with a:

        search = st.text_input(
            "Company name",
            placeholder="Try Jio, Retail or Energy"
        )

    with b:

        relationship = st.selectbox(
            "Relationship type",
            ["All"] + sorted(
                entities["relationship_type"]
                .dropna()
                .unique()
                .tolist()
            )
        )

    with c:

        sorting = st.selectbox(
            "Sort by",
            [
                "A–Z",
                "Z–A"
            ]
        )

    filtered = entities.copy()

    if search:

        filtered = filtered[
            filtered["company_name"]
            .str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ]

    if relationship != "All":

        filtered = filtered[
            filtered["relationship_type"]
            == relationship
        ]

    filtered = filtered.sort_values(
        "company_name",
        ascending=(sorting == "A–Z")
    )

    st.caption(
        f"Showing {len(filtered)} "
        f"of {total_entities} companies"
    )

    if filtered.empty:

        st.warning(
            "No matching companies found. "
            "Try another search."
        )

    else:

        filtered_counts = (
            filtered["relationship_type"]
            .value_counts()
            .rename_axis("Relationship")
            .reset_index(name="Matches")
        )

        with st.container(border=True):

            st.subheader(
                "Filtered company distribution"
            )

            fig = px.bar(
                filtered_counts,
                x="Relationship",
                y="Matches",
                text="Matches",
                color="Relationship",
                color_discrete_map=(
                    RELATIONSHIP_COLORS
                )
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title=None,
                yaxis_title="Matching companies"
            )

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            chart(fig, 300)

        st.subheader("Company Directory")

        show_table(
            filtered[
                [
                    "company_name",
                    "relationship_type",
                    "source_url"
                ]
            ]
        )

        st.subheader("Company Details")

        options = list(
            zip(
                filtered["company_name"],
                filtered["relationship_type"]
            )
        )

        selected = st.selectbox(
            "Select a company",
            options,
            format_func=lambda item: (
                f"{item[0]} — {item[1]}"
            )
        )

        selected_company = filtered[
            filtered["company_name"].eq(
                selected[0]
            )
            &
            filtered["relationship_type"].eq(
                selected[1]
            )
        ].iloc[0]

        with st.container(border=True):

            st.subheader(
                selected_company["company_name"]
            )

            st.write(
                "**Relationship:**",
                selected_company[
                    "relationship_type"
                ]
            )

            st.write(
                "**Description:**",
                display_value(
                    selected_company["description"]
                )
            )

            st.link_button(
                "View official relationship list ↗",
                selected_company["source_url"]
            )

    export_csv(
        filtered,
        "related_companies.csv"
    )

    st.caption(
        "Associates and joint ventures are "
        "grouped together in the official source. "
        "Company links lead to the official "
        "relationship list rather than individual "
        "company websites."
    )


# ==========================================
# 21. AI INSIGHTS PAGE
# ==========================================

elif page == "AI Insights":

    st.title("✨ AI Research Insights")

    st.write(
        "AI-generated company intelligence "
        "based on collected research datasets "
        "and statistical analysis."
    )

    a, b = st.columns(2)

    with a:

        with st.container(border=True):

            st.caption("AI PROVIDER")

            st.subheader(
                ai["ai_provider"]
            )

    with b:

        with st.container(border=True):

            st.caption("AI MODEL")

            st.subheader(
                ai["ai_model"]
            )

    st.caption(
        f'Generated: {ai["generated_at"]}'
    )

    st.warning(
        display_value(
            ai["review_status"]
        )
    )

    tab1, tab2, tab3 = st.tabs([
        "AI Report",
        "Research Statistics",
        "AI Methodology"
    ])

    with tab1:

        with st.container(border=True):

            st.markdown(
                ai["ai_generated_insights"]
            )

        st.download_button(
            "⬇ Download AI report",
            data=ai[
                "ai_generated_insights"
            ],
            file_name="reliance_ai_report.md",
            mime="text/markdown"
        )

    with tab2:

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.subheader(
                    "Leadership statistics"
                )

                leadership_bar_chart()

        with right:

            with st.container(border=True):

                st.subheader(
                    "Corporate statistics"
                )

                corporate_donut_chart()

        with st.container(border=True):

            st.subheader(
                "Research dataset coverage"
            )

            research_coverage_chart()

    with tab3:

        st.subheader(
            "How AI generates the report"
        )

        steps = [
            (
                "1. Data Collection",
                "Collect information from "
                "official company webpages."
            ),
            (
                "2. Data Cleaning",
                "Validate and organize the "
                "collected research datasets."
            ),
            (
                "3. Statistical Analysis",
                "Calculate company metrics "
                "and data distributions."
            ),
            (
                "4. AI Processing",
                "Provide structured research "
                "information to Google Gemini."
            ),
            (
                "5. Database Storage",
                "Save the generated report "
                "inside the SQLite database."
            ),
            (
                "6. Visualization",
                "Display the report and charts "
                "through the Streamlit website."
            )
        ]

        for title, description in steps:

            with st.container(border=True):

                st.subheader(title)

                st.write(description)

        with st.expander(
            "View AI input files"
        ):

            try:

                input_files = json.loads(
                    ai["source_files"]
                )

                for filename in input_files:

                    st.code(
                        filename,
                        language="text"
                    )

            except (
                TypeError,
                json.JSONDecodeError
            ):

                st.write(
                    ai["source_files"]
                )

    st.caption(
        "This page displays a previously generated "
        "AI report. Opening the website does not "
        "make another Gemini API call."
    )


# ==========================================
# 22. DATA QUALITY PAGE
# ==========================================

elif page == "Data Quality":

    st.title("📊 Data Quality")

    st.write(
        "Monitor dataset completeness, "
        "missing information and duplicate records."
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Total data cells",
        f"{total_cells:,}"
    )

    b.metric(
        "Available cells",
        f"{total_available:,}"
    )

    c.metric(
        "Missing cells",
        total_missing
    )

    d.metric(
        "Duplicate rows",
        total_duplicates
    )

    st.progress(
        completeness / 100
    )

    st.caption(
        f"Overall completeness: "
        f"{completeness:.2f}%"
    )

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Completeness score"
            )

            completeness_gauge()

    with right:

        with st.container(border=True):

            st.subheader(
                "Available vs missing data"
            )

            available_missing_chart()

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Dataset completeness"
            )

            dataset_completeness_chart()

    with right:

        with st.container(border=True):

            st.subheader(
                "Research record distribution"
            )

            research_coverage_chart()

    with st.container(border=True):

        st.subheader(
            "Available and missing cells by dataset"
        )

        stacked_quality_chart()

    st.divider()

    st.header("Missing Information")

    if missing_df.empty:

        st.success(
            "No missing fields found."
        )

    else:

        with st.container(border=True):

            fig = px.bar(
                missing_df,
                x="Missing values",
                y="Field",
                orientation="h",
                color="Dataset",
                text="Missing values",
                color_discrete_sequence=COLORS
            )

            fig.update_layout(
                xaxis_title="Missing values",
                yaxis_title=None
            )

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            fig.update_yaxes(
                automargin=True
            )

            fig.update_xaxes(
                range=[
                    0,
                    missing_df[
                        "Missing values"
                    ].max() * 1.2
                ]
            )

            chart(fig, 380)

        show_table(
            missing_df
        )

        export_csv(
            missing_df,
            "missing_information.csv"
        )

    st.header("Dataset Inventory")

    inventory = coverage.copy()

    inventory["Completeness"] = (
        inventory["Completeness"]
        .round(2)
    )

    st.dataframe(
        inventory,
        hide_index=True,
        width="stretch",
        column_config={
            "Completeness":
                st.column_config.ProgressColumn(
                    "Completeness (%)",
                    min_value=0,
                    max_value=100,
                    format="%.2f%%"
                )
        }
    )

    export_csv(
        inventory,
        "data_quality_report.csv"
    )

    st.info(
        "Completeness includes optional fields. "
        "Missing values have not been fabricated. "
        "Completeness does not measure independent "
        "factual accuracy."
    )


# ==========================================
# 23. RESEARCH SOURCES PAGE
# ==========================================

elif page == "Research Sources":

    st.title("📚 Research Sources")

    st.write(
        "Official company webpages used "
        "during the research and data "
        "collection process."
    )

    a, b = st.columns(2)

    a.metric(
        "Official research sources",
        total_sources
    )

    b.metric(
        "Research records",
        total_records
    )

    st.divider()

    for index, row in sources.iterrows():

        with st.container(border=True):

            st.caption(
                f"SOURCE {index + 1:02d}"
            )

            st.subheader(
                row["information_collected"]
            )

            st.write(
                "**Date accessed:**",
                row["date_accessed"]
            )

            st.link_button(
                "Visit official source ↗",
                row["website_url"]
            )

            with st.expander(
                "View source information"
            ):

                st.write(
                    "**Original webpage title:**",
                    row["source_name"]
                )

                st.write(
                    "**Source URL:**",
                    row["website_url"]
                )

    st.subheader("Complete Source Directory")

    show_table(
        sources,
        link="website_url"
    )

    export_csv(
        sources,
        "research_sources.csv"
    )

    st.caption(
        "The official board webpage title "
        "contains older director names. "
        "Leadership records were extracted "
        "from the actual webpage content."
    )


# ==========================================
# 24. ABOUT PAGE
# ==========================================

elif page == "About":

    st.title("About Reliance Insights")

    st.write(
        "Reliance Insights is an independent "
        "company intelligence and data analytics "
        "platform that combines automated web "
        "scraping, structured datasets, artificial "
        "intelligence, database management and "
        "interactive visualizations."
    )

    st.header("Project Overview")

    a, b, c = st.columns(3)

    a.metric(
        "Research records",
        total_records
    )

    b.metric(
        "Research sources",
        total_sources
    )

    c.metric(
        "Website sections",
        8
    )

    st.header("Technologies Used")

    technologies = [
        (
            "🐍 Python",
            "Core programming and automation."
        ),
        (
            "🌐 Requests",
            "Retrieving official webpage content."
        ),
        (
            "🔍 BeautifulSoup",
            "HTML parsing and information extraction."
        ),
        (
            "📊 Pandas",
            "Data cleaning and statistical analysis."
        ),
        (
            "🗄️ SQLite",
            "Structured database storage."
        ),
        (
            "✨ Google Gemini",
            "AI-generated company intelligence."
        ),
        (
            "📈 Plotly",
            "Interactive charts and graphs."
        ),
        (
            "💻 Streamlit",
            "Website and dashboard development."
        )
    ]

    for start in range(
        0,
        len(technologies),
        2
    ):

        columns = st.columns(2)

        for col, technology in zip(
            columns,
            technologies[start:start + 2]
        ):

            with col:

                with st.container(border=True):

                    st.subheader(
                        technology[0]
                    )

                    st.write(
                        technology[1]
                    )

    st.header("Project Workflow")

    stages = [
        "Official company websites",
        "Automated web scraping",
        "Structured CSV datasets",
        "Data cleaning and validation",
        "Statistical analysis",
        "Google Gemini AI processing",
        "SQLite database storage",
        "Interactive Streamlit dashboard"
    ]

    for number, stage in enumerate(
        stages,
        start=1
    ):

        with st.container(border=True):

            st.write(
                f"**{number:02d}. {stage}**"
            )

        if number < len(stages):

            st.caption("↓")

    st.header("Research Limitations")

    st.markdown("""
    - The dashboard displays stored research
      rather than live company information.

    - Financial and historical performance
      data are not included.

    - Some optional research fields are missing.

    - AI-generated interpretations require
      factual review.

    - Corporate relationship data has a
      specific reporting date.

    - External links depend on the availability
      of the original company websites.

    - This is an independent research project,
      not an official Reliance website.
    """)


# ==========================================
# 25. WEBSITE FOOTER
# ==========================================

st.divider()

st.caption(
    "Reliance Insights • "
    "Independent Company Intelligence Dashboard • "
    "Research & Analytics"
)

# Runtime testing with the local database is required.
# External source availability has not been independently tested.
