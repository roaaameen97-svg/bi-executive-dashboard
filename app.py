"""Executive BI Dashboard - Superstore Sales (2009-2012)
Run: streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------- config
st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "superstore_sales.csv"  # relative path
PALETTE = ["#38bdf8", "#a78bfa", "#34d399", "#fbbf24", "#f87171", "#fb923c"]

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.6rem;}
    div[data-testid="stMetric"] {background:#131c31; border:1px solid #243049;
        padding:14px 16px; border-radius:12px;}
    .insight {background:linear-gradient(135deg,#10233f,#17304f); border-left:4px solid #38bdf8;
        padding:14px 18px; border-radius:10px; line-height:1.6;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- data
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Order Date", "Ship Date"])
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    df["Days to Ship"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["Discount Band"] = pd.cut(
        df["Discount"], [-0.001, 0.02, 0.05, 0.08, 0.11],
        labels=["0-2%", "3-5%", "6-8%", "9-10%"],
    )
    df["Product Base Margin"] = df["Product Base Margin"].fillna(df["Product Base Margin"].median())
    return df


df = load_data(DATA_PATH)


def money(v: float) -> str:
    return f"${v/1e6:,.2f}M" if abs(v) >= 1e6 else f"${v/1e3:,.1f}K"


# ---------------------------------------------------------------- sidebar filters
st.sidebar.title("🔎 Filters")
years = sorted(df["Year"].unique())
sel_years = st.sidebar.slider("Order year", min(years), max(years), (min(years), max(years)))
sel_region = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
sel_seg = st.sidebar.multiselect("Customer segment", sorted(df["Customer Segment"].unique()), default=sorted(df["Customer Segment"].unique()))
sel_cat = st.sidebar.multiselect("Product category", sorted(df["Product Category"].unique()), default=sorted(df["Product Category"].unique()))
sel_ship = st.sidebar.multiselect("Ship mode", sorted(df["Ship Mode"].unique()), default=sorted(df["Ship Mode"].unique()))

mask = (
    df["Year"].between(*sel_years)
    & df["Region"].isin(sel_region)
    & df["Customer Segment"].isin(sel_seg)
    & df["Product Category"].isin(sel_cat)
    & df["Ship Mode"].isin(sel_ship)
)
fdf = df[mask]

st.title("📊 Executive BI Dashboard")
st.caption("Superstore Sales dataset · 8,399 order lines · 2009-2012 · Canada")

# ---------------------------------------------------------------- empty state
if fdf.empty:
    st.warning("No data matches the current filters. Select at least one value in every filter "
               "or widen the year range.", icon="⚠️")
    st.stop()


# ---------------------------------------------------------------- KPI cards
def kpis(d: pd.DataFrame) -> dict:
    sales, profit = d["Sales"].sum(), d["Profit"].sum()
    return {
        "sales": sales, "profit": profit,
        "margin": profit / sales if sales else 0,
        "orders": d["Order ID"].nunique(),
        "aov": sales / d["Order ID"].nunique(),
    }


cur = kpis(fdf)
base = kpis(df)  # whole dataset = benchmark / target
last_year = fdf["Year"].max()
prev = fdf[fdf["Year"] == last_year - 1]
yoy = lambda key: ((kpis(fdf[fdf["Year"] == last_year])[key] / kpis(prev)[key] - 1) * 100) if len(prev) else None

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", money(cur["sales"]), f"{yoy('sales'):+.1f}% YoY" if yoy("sales") is not None else None)
c2.metric("Total Profit", money(cur["profit"]), f"{yoy('profit'):+.1f}% YoY" if yoy("profit") is not None else None)
c3.metric("Profit Margin", f"{cur['margin']:.1%}", f"{(cur['margin']-base['margin'])*100:+.1f} pp vs overall")
c4.metric("Orders", f"{cur['orders']:,}", f"{cur['orders']/base['orders']:.0%} of all orders", delta_color="off")
c5.metric("Avg Order Value", f"${cur['aov']:,.0f}", f"{(cur['aov']/base['aov']-1)*100:+.1f}% vs overall")

st.divider()

# ---------------------------------------------------------------- visuals
tab1, tab2, tab3 = st.tabs(["📈 Trend", "📊 Comparison", "🔬 Relationship & Drilldown"])

with tab1:
    monthly = fdf.groupby("Month")[["Sales", "Profit"]].sum().reset_index()
    monthly["Sales (3M avg)"] = monthly["Sales"].rolling(3, min_periods=1).mean()
    metric = st.radio("Metric", ["Sales", "Profit"], horizontal=True)
    fig = px.line(monthly, x="Month", y=[metric, f"{metric} (3M avg)"] if metric == "Sales" else [metric],
                  markers=True, color_discrete_sequence=PALETTE, title=f"Monthly {metric}")
    fig.update_layout(legend_title_text="", yaxis_title=metric, hovermode="x unified")
    st.plotly_chart(fig, width="stretch")

with tab2:
    dim = st.selectbox("Compare by", ["Product Category", "Product Sub-Category", "Region", "Customer Segment", "Ship Mode"])
    comp = fdf.groupby(dim)[["Sales", "Profit"]].sum().reset_index().sort_values("Profit")
    fig = px.bar(comp, y=dim, x="Profit", color="Profit", orientation="h",
                 color_continuous_scale=["#f87171", "#fbbf24", "#34d399"],
                 title=f"Profit by {dim} (red = loss-making)", hover_data={"Sales": ":,.0f"})
    fig.update_layout(height=max(380, 28 * len(comp) + 120), coloraxis_showscale=False)
    st.plotly_chart(fig, width="stretch")

with tab3:
    left, right = st.columns(2)
    with left:
        samp = fdf.sample(min(len(fdf), 3000), random_state=1)
        fig = px.scatter(samp, x="Discount", y="Profit", color="Product Category", opacity=0.55,
                         trendline="ols", color_discrete_sequence=PALETTE,
                         title="Discount vs Profit (sample of 3,000 lines)")
        fig.update_yaxes(range=[samp["Profit"].quantile(0.01), samp["Profit"].quantile(0.99)])
        st.plotly_chart(fig, width="stretch")
    with right:
        tree = fdf.groupby(["Region", "Province", "Product Category"])["Sales"].sum().reset_index()
        tree = tree[tree["Sales"] > 0]
        fig = px.sunburst(tree, path=["Region", "Province", "Product Category"], values="Sales",
                          color_discrete_sequence=PALETTE, title="Drilldown: Region → Province → Category (click to zoom)")
        st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------- automated insight
st.subheader("💡 Automated Insight")
by_cat = fdf.groupby("Product Category")["Profit"].sum()
by_reg = fdf.groupby("Region")[["Sales", "Profit"]].sum()
by_reg["m"] = by_reg["Profit"] / by_reg["Sales"]
by_sub = fdf.groupby("Product Sub-Category")["Profit"].sum()
loss_subs = by_sub[by_sub < 0].sort_values()
corr = fdf["Discount"].corr(fdf["Profit"])
band = fdf.groupby("Discount Band", observed=True)["Profit"].mean()
truck = fdf[fdf["Ship Mode"] == "Delivery Truck"]

lines = [
    f"<b>{by_cat.idxmax()}</b> is the top profit driver ({money(by_cat.max())}), while <b>{by_cat.idxmin()}</b> earns the least ({money(by_cat.min())}).",
    f"<b>{by_reg['m'].idxmax()}</b> has the best margin ({by_reg['m'].max():.1%}); <b>{by_reg['m'].idxmin()}</b> the weakest ({by_reg['m'].min():.1%}).",
]
if len(loss_subs):
    lines.append("Loss-making sub-categories: " + ", ".join(f"<b>{k}</b> ({money(v)})" for k, v in loss_subs.head(3).items()) + ".")
if len(band) > 1:
    lines.append(f"Average profit per line falls from ${band.iloc[0]:,.0f} at {band.index[0]} discount to ${band.iloc[-1]:,.0f} at {band.index[-1]} (correlation {corr:+.2f}).")
if len(truck):
    lines.append(f"Delivery Truck orders return only {truck['Profit'].sum()/truck['Sales'].sum():.1%} margin versus {cur['margin']:.1%} overall.")
st.markdown("<div class='insight'>" + "<br>".join("• " + l for l in lines) + "</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------- download
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=fdf.drop(columns=["Month", "Discount Band"]).to_csv(index=False).encode("utf-8"),
    file_name="filtered_superstore.csv", mime="text/csv",
)
with st.expander("Preview filtered rows"):
    st.dataframe(fdf.head(200), width="stretch")
