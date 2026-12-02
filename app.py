from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ------------------------------------------------------------------
# Page Configuration & Styling
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Egypt Retail Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #101b36, #0b1224);
        border: 1px solid rgba(96, 165, 250, 0.25);
        padding: 14px 18px;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# Cached Data Loader (Relative Path Only - Cloud Safe)
# ------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    data_path = Path(__file__).parent / "data" / "egypt_retail_sales.csv"
    df = pd.read_csv(data_path)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Year"] = df["Date"].dt.year
    df["YearMonth"] = df["Date"].dt.to_period("M").astype(str)
    df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)
    df["Profit_Margin_Pct"] = (df["Profit_EGP"] / df["Revenue_EGP"]) * 100
    return df


df = load_data()

# ------------------------------------------------------------------
# Sidebar OLAP Slice & Dice Filters
# ------------------------------------------------------------------
st.sidebar.header("🧊 OLAP Slice & Dice Filters")

years = sorted(df["Year"].unique().tolist())
selected_years = st.sidebar.multiselect("Select Year(s)", options=years, default=years)

branches = sorted(df["Branch"].unique().tolist())
selected_branches = st.sidebar.multiselect("Select Branch(es)", options=branches, default=branches)

categories = sorted(df["Category"].unique().tolist())
selected_categories = st.sidebar.multiselect("Select Category(ies)", options=categories, default=categories)

channels = sorted(df["Channel"].unique().tolist())
selected_channels = st.sidebar.multiselect("Select Sales Channel(s)", options=channels, default=channels)

filtered = df[
    df["Year"].isin(selected_years)
    & df["Branch"].isin(selected_branches)
    & df["Category"].isin(selected_categories)
    & df["Channel"].isin(selected_channels)
]

# Guard against empty filter selections
if filtered.empty:
    st.warning("⚠️ No records match your current filter selection. Please select at least one option in each sidebar filter.")
    st.stop()

# ------------------------------------------------------------------
# Header & Executive KPI Cards (With Period Context / Targets)
# ------------------------------------------------------------------
st.title("📊 Egypt Retail Executive BI Dashboard")
st.caption("Interactive OLAP Analytics • Revenue, Profitability, Marketing ROAS & Branch Health")

total_rev = filtered["Revenue_EGP"].sum()
total_prof = filtered["Profit_EGP"].sum()
avg_margin = (total_prof / total_rev) * 100
avg_rating = filtered["Customer_Rating"].mean()
blended_roas = total_rev / filtered["Marketing_Spend_EGP"].sum()

# YoY comparison if 2026 & 2025 exist in selection, else benchmark delta
rev_2026 = filtered[filtered["Year"] == 2026]["Revenue_EGP"].sum()
rev_2025_h1 = filtered[(filtered["Year"] == 2025) & (filtered["Date"].dt.month <= 6)]["Revenue_EGP"].sum()
yoy_delta = f"{((rev_2026 - rev_2025_h1) / rev_2025_h1 * 100):+.1f}% H1 YoY" if (rev_2026 > 0 and rev_2025_h1 > 0) else "Filtered Period"

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"EGP {total_rev / 1e6:,.2f}M", yoy_delta)
k2.metric("Net Profit", f"EGP {total_prof / 1e6:,.2f}M", f"ROAS {blended_roas:.1f}x")
k3.metric("Profit Margin", f"{avg_margin:.1f}%", f"{avg_margin - 24.0:+.1f} pts vs 24% Target")
k4.metric("Customer CSAT", f"{avg_rating:.2f} / 5.0", f"{avg_rating - 4.20:+.2f} vs 4.20 Benchmark")

# ------------------------------------------------------------------
# Automated Business Insight & Alert Engine
# ------------------------------------------------------------------
branch_perf = (
    filtered.groupby("Branch", as_index=False)
    .agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"), Rating=("Customer_Rating", "mean"))
)
branch_perf["Margin"] = (branch_perf["Profit"] / branch_perf["Revenue"]) * 100

top_branch = branch_perf.sort_values("Revenue", ascending=False).iloc[0]
low_csat_branches = branch_perf[branch_perf["Rating"] < 4.15]

ins_col1, ins_col2 = st.columns(2)
with ins_col1:
    st.success(
        f"🏆 **Top Revenue Leader:** **{top_branch['Branch']}** generated "
        f"**EGP {top_branch['Revenue'] / 1e6:.2f}M** ({top_branch['Margin']:.1f}% margin, ⭐ {top_branch['Rating']:.2f} CSAT)."
    )
with ins_col2:
    if not low_csat_branches.empty:
        worst = low_csat_branches.sort_values("Rating").iloc[0]
        st.warning(
            f"⚠️ **Action Needed:** **{worst['Branch']}** rating averaged **{worst['Rating']:.2f} / 5.0** "
            f"with **{worst['Margin']:.1f}%** margin. Audit fulfillment & electronics warranty claims."
        )
    else:
        st.info("✅ **Healthy Operations:** All selected branches meet customer satisfaction targets (≥ 4.15 / 5.0).")

st.divider()

# ------------------------------------------------------------------
# Dashboard Tabs (Overview, Marketing & Drilldown, Scorecard & Export)
# ------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📈 Executive Overview", "🎯 ROAS & Hierarchical Drilldown", "🏆 Branch Scorecard & Data Export"])

with tab1:
    c1, c2 = st.columns([1.2, 1.0])

    # Visual 1: Dual-Axis Monthly Trend (Revenue Bars + Margin % Line)
    with c1:
        st.subheader("Monthly Revenue vs. Profit Margin %")
        monthly = (
            filtered.groupby("YearMonth", as_index=False)
            .agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
            .sort_values("YearMonth")
        )
        monthly["Margin_Pct"] = (monthly["Profit"] / monthly["Revenue"]) * 100

        fig_dual = make_subplots(specs=[[{"secondary_y": True}]])
        fig_dual.add_trace(
            go.Bar(
                x=monthly["YearMonth"],
                y=monthly["Revenue"],
                name="Revenue (EGP)",
                marker_color="#3B82F6",
            ),
            secondary_y=False,
        )
        fig_dual.add_trace(
            go.Scatter(
                x=monthly["YearMonth"],
                y=monthly["Margin_Pct"],
                name="Profit Margin %",
                mode="lines+markers",
                line=dict(color="#10B981", width=3),
            ),
            secondary_y=True,
        )
        fig_dual.update_layout(
            hovermode="x unified",
            template="plotly_dark",
            height=390,
            margin=dict(l=10, r=10, t=25, b=10),
            legend=dict(orientation="h", y=1.12),
        )
        fig_dual.update_yaxes(title_text="Revenue (EGP)", secondary_y=False)
        fig_dual.update_yaxes(title_text="Margin %", secondary_y=True)
        st.plotly_chart(fig_dual, use_container_width=True)

    # Visual 2: Ranked Horizontal Bar Chart (Color-Encoded Margin %)
    with c2:
        st.subheader("Category Scale vs. Profitability")
        cat_df = (
            filtered.groupby("Category", as_index=False)
            .agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
            .sort_values("Revenue", ascending=True)
        )
        cat_df["Margin_Pct"] = (cat_df["Profit"] / cat_df["Revenue"]) * 100

        fig_bar = px.bar(
            cat_df,
            x="Revenue",
            y="Category",
            orientation="h",
            color="Margin_Pct",
            color_continuous_scale="Tealgrn",
            text_auto=".3s",
            template="plotly_dark",
            labels={"Revenue": "Revenue (EGP)", "Margin_Pct": "Margin %"},
        )
        fig_bar.update_layout(height=390, margin=dict(l=10, r=10, t=25, b=10))
        st.plotly_chart(fig_bar, use_container_width=True)

with tab2:
    c3, c4 = st.columns([1.15, 1.0])

    # Visual 3: 4D Bubble Scatter with OLS Trendline
    with c3:
        st.subheader("Marketing Spend vs. Revenue (Bubble = Profit)")
        scatter_df = (
            filtered.groupby(["Branch", "Category"], as_index=False)
            .agg(
                Marketing_Spend_EGP=("Marketing_Spend_EGP", "sum"),
                Revenue_EGP=("Revenue_EGP", "sum"),
                Profit_EGP=("Profit_EGP", "sum"),
            )
        )
        fig_scatter = px.scatter(
            scatter_df,
            x="Marketing_Spend_EGP",
            y="Revenue_EGP",
            size="Profit_EGP",
            color="Category",
            hover_name="Branch",
            trendline="ols",
            template="plotly_dark",
            labels={"Marketing_Spend_EGP": "Marketing Spend (EGP)", "Revenue_EGP": "Revenue (EGP)"},
        )
        fig_scatter.update_layout(height=410, margin=dict(l=10, r=10, t=25, b=10))
        st.plotly_chart(fig_scatter, use_container_width=True)

    # Visual 4: Interactive OLAP Sunburst Drilldown (Branch -> Category -> Channel)
    with c4:
        st.subheader("Interactive OLAP Sunburst Drill-Down")
        fig_sun = px.sunburst(
            filtered,
            path=["Branch", "Category", "Channel"],
            values="Revenue_EGP",
            color="Profit_Margin_Pct",
            color_continuous_scale="RdYlGn",
            template="plotly_dark",
        )
        fig_sun.update_layout(height=410, margin=dict(l=10, r=10, t=25, b=10))
        st.plotly_chart(fig_sun, use_container_width=True)

with tab3:
    st.subheader("Executive Branch Scorecard (Inline Progress & Monthly Sparklines)")

    # Build sparkline arrays per branch
    monthly_branch = (
        filtered.groupby(["Branch", "YearMonth"], as_index=False)["Revenue_EGP"]
        .sum()
        .sort_values("YearMonth")
    )
    trend_map = (
        monthly_branch.groupby("Branch")["Revenue_EGP"]
        .apply(lambda s: [round(x / 1e6, 2) for x in s.tolist()])
        .to_dict()
    )

    scorecard = branch_perf.copy().sort_values("Revenue", ascending=False)
    scorecard["Revenue_M"] = scorecard["Revenue"] / 1e6
    scorecard["Monthly_Trend"] = scorecard["Branch"].map(trend_map)
    scorecard = scorecard[["Branch", "Revenue_M", "Margin", "Rating", "Monthly_Trend"]]

    max_rev_m = max(15.0, float(scorecard["Revenue_M"].max()) * 1.1)

    st.dataframe(
        scorecard,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Branch": st.column_config.TextColumn("Branch"),
            "Revenue_M": st.column_config.ProgressColumn(
                "Revenue (EGP Millions)", format="EGP %.2fM", min_value=0, max_value=max_rev_m
            ),
            "Margin": st.column_config.NumberColumn("Profit Margin", format="%.1f%%"),
            "Rating": st.column_config.NumberColumn("CSAT Rating", format="⭐ %.2f"),
            "Monthly_Trend": st.column_config.LineChartColumn("Monthly Revenue Trend (M)"),
        },
    )

    st.markdown("### 📥 Export Filtered OLAP Slice")
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Transactions (CSV)",
        data=csv_bytes,
        file_name="filtered_egypt_retail_sales.csv",
        mime="text/csv",
    )
