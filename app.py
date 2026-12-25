import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Zippto Night Owl · Executive Control Tower",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- PURE TRANSPARENT GLOSSY (GLASSMORPHISM) THEME ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Deep midnight ambient canvas */
.stApp {
    background:
        radial-gradient(circle at 12% 18%, rgba(99, 102, 241, 0.24) 0%, transparent 42%),
        radial-gradient(circle at 88% 12%, rgba(236, 72, 153, 0.16) 0%, transparent 38%),
        radial-gradient(circle at 75% 85%, rgba(6, 182, 212, 0.18) 0%, transparent 45%),
        radial-gradient(circle at 20% 80%, rgba(139, 92, 246, 0.14) 0%, transparent 40%),
        linear-gradient(135deg, #060814 0%, #0b1024 45%, #070b18 100%);
    background-attachment: fixed;
    color: #f1f5f9;
}

/* Frosted glass sidebar */
section[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, 0.36) !important;
    backdrop-filter: blur(24px) saturate(160%) !important;
    -webkit-backdrop-filter: blur(24px) saturate(160%) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.12) !important;
}

section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #e2e8f0;
    letter-spacing: -0.02em;
}

/* Hide default chrome */
#MainMenu, footer, header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Glossy hero banner */
.glass-hero {
    background: linear-gradient(135deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.03) 100%);
    backdrop-filter: blur(22px) saturate(180%);
    -webkit-backdrop-filter: blur(22px) saturate(180%);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 20px;
    padding: 22px 28px;
    margin-bottom: 18px;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.25);
}

.hero-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #a5f3fc;
    background: rgba(6, 182, 212, 0.15);
    border: 1px solid rgba(6, 182, 212, 0.4);
    margin-bottom: 8px;
}

.hero-title {
    font-size: 2.0rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    margin: 0;
    background: linear-gradient(90deg, #ffffff 0%, #c7d2fe 55%, #67e8f9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    color: rgba(226, 232, 240, 0.78);
    font-size: 0.92rem;
    margin-top: 6px;
}

/* Pure transparent glossy KPI cards */
.kpi-card {
    background: linear-gradient(145deg, rgba(255,255,255,0.11) 0%, rgba(255,255,255,0.03) 100%);
    backdrop-filter: blur(18px) saturate(160%);
    -webkit-backdrop-filter: blur(18px) saturate(160%);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 16px;
    padding: 16px 18px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.22);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    margin-bottom: 12px;
}

.kpi-card:hover {
    transform: translateY(-3px);
    border-color: rgba(165, 243, 252, 0.45);
    box-shadow: 0 14px 40px rgba(6, 182, 212, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.32);
}

.kpi-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: rgba(203, 213, 225, 0.78);
    margin-bottom: 6px;
}

.kpi-value {
    font-size: 1.6rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #ffffff;
    line-height: 1.15;
}

.kpi-delta-pos { color: #34d399; font-size: 0.76rem; font-weight: 600; margin-top: 5px; }
.kpi-delta-neg { color: #fb7185; font-size: 0.76rem; font-weight: 600; margin-top: 5px; }
.kpi-delta-neu { color: #94a3b8; font-size: 0.76rem; font-weight: 500; margin-top: 5px; }

/* Glossy container panels */
.glass-panel {
    background: linear-gradient(145deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0.02) 100%);
    backdrop-filter: blur(18px) saturate(150%);
    -webkit-backdrop-filter: blur(18px) saturate(150%);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.18);
    margin-bottom: 14px;
}

/* Transparent pill tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    padding: 6px;
    backdrop-filter: blur(14px);
}

.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    color: rgba(226, 232, 240, 0.78);
    font-weight: 600;
    padding: 8px 16px;
    background: transparent;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.45), rgba(6, 182, 212, 0.35)) !important;
    border: 1px solid rgba(255, 255, 255, 0.25) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.28);
}

/* Glossy chart wrapper */
div[data-testid="stPlotlyChart"] {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 16px;
    padding: 8px;
    backdrop-filter: blur(14px);
}
</style>
""", unsafe_allow_html=True)


def style_plotly(fig, height=360):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#e2e8f0", size=12),
        title_font=dict(size=15, color="#f8fafc"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.08)",
                   zerolinecolor="rgba(255,255,255,0.18)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.08)",
                   zerolinecolor="rgba(255,255,255,0.18)"),
        margin=dict(l=20, r=20, t=44, b=20),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    return fig


def kpi_html(label, value, delta_text="", delta_type="neu"):
    cls = {"pos": "kpi-delta-pos",
           "neg": "kpi-delta-neg"}.get(delta_type, "kpi-delta-neu")
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="{cls}">{delta_text}</div>
    </div>
    """


@st.cache_data
def load_data():
    agg = pd.read_csv("data/processed/orders_agg.csv")
    rep = pd.read_csv("data/processed/night_repeat.csv")
    sc = pd.read_csv("data/processed/city_store_cost.csv")
    return agg, rep, sc


agg, rep, sc = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.markdown("## 🦉 Control Tower")
st.sidebar.caption("Filter every chart & KPI live")

launch_only = st.sidebar.toggle("Since Launch Only (Wks 9–16)", value=True)
df_f = agg[agg["since_launch"] == True].copy() if launch_only else agg.copy()

all_cities = sorted(df_f["city"].unique())
all_bands = sorted(df_f["hour_band"].unique())
all_weeks = sorted(df_f["week_num"].unique())
all_groups = sorted(df_f["experiment_group"].unique())

cities = st.sidebar.multiselect("Cities", all_cities, default=all_cities)
hour_bands = st.sidebar.multiselect("Hour Bands", all_bands, default=all_bands)
weeks = st.sidebar.multiselect("Weeks", all_weeks, default=all_weeks)
exp_groups = st.sidebar.multiselect(
    "Experiment Group", all_groups, default=all_groups)

st.sidebar.markdown("---")
st.sidebar.markdown("""
**Decision Snapshot**
- **Verdict:** Optimize & Focus
- **Keep:** Bengaluru & Mumbai
- **Consolidate:** Hyderabad & Gurugram
- **Promo:** Stop blanket free delivery
""")

mask = (
    df_f["city"].isin(cities)
    & df_f["hour_band"].isin(hour_bands)
    & df_f["week_num"].isin(weeks)
    & df_f["experiment_group"].isin(exp_groups)
)
f = df_f[mask].copy()

if f.empty:
    st.warning(
        "No data matches your current filter selection. Please widen the filters.")
    st.stop()

# Store cost adjustment for filtered night slice
selected_post_weeks = sorted([w for w in weeks if w >= 9])
city_sc_map = sc.set_index("city")["weekly_store_cost"].to_dict()
total_night_store_cost = (
    sum(city_sc_map.get(c, 0) for c in cities) * len(selected_post_weeks)
    if "Night (00:00–04:00)" in hour_bands else 0.0
)

# --- HERO HEADER ---
st.markdown("""
<div class="glass-hero">
    <div class="hero-badge">India AI Open Round 2 · Data Analyst (Build)</div>
   <h1 class="hero-title"><span style="-webkit-text-fill-color: initial; background: none;">🦉</span> Zippto Night Owl · Executive Control Tower</h1>
    <div class="hero-sub">
        Do midnight–4 AM orders make or lose money? Interactive unit economics, A/B novelty readout &amp; CFO profit-path simulator across 4 cities.
    </div>
</div>
""", unsafe_allow_html=True)

# --- KPI STRIP ---
total_orders = int(f["orders"].sum())
total_gmv = f["gmv"].sum()
aov = total_gmv / total_orders if total_orders else 0
on_time_pct = (f["on_time_orders"].sum() /
               total_orders * 100) if total_orders else 0
total_cm = f["net_rev"].sum() - f["rider_cost"].sum() - \
    f["packaging_cost"].sum() - total_night_store_cost
cm_per_order = total_cm / total_orders if total_orders else 0

rep_f = rep[rep["city"].isin(
    cities) & rep["experiment_group"].isin(exp_groups)]
repeat_rate = (rep_f["repeat_customers"].sum(
) / rep_f["night_customers"].sum() * 100) if rep_f["night_customers"].sum() else 0

gmv_fmt = f"₹{total_gmv / 1e7:.2f} Cr" if total_gmv >= 1e7 else f"₹{total_gmv / 1e5:.1f} L"
cm_delta_type = "pos" if cm_per_order >= 0 else "neg"
cm_delta_lbl = "Margin Positive" if cm_per_order >= 0 else "Margin Negative"

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.markdown(kpi_html("Delivered Orders",
            f"{total_orders:,}", f"{len(selected_post_weeks) or len(weeks)} wk window", "neu"), unsafe_allow_html=True)
c2.markdown(kpi_html("Gross GMV", gmv_fmt,
            f"₹{total_gmv:,.0f}", "neu"), unsafe_allow_html=True)
c3.markdown(kpi_html(
    "AOV", f"₹{aov:,.2f}", "per delivered order", "neu"), unsafe_allow_html=True)
c4.markdown(kpi_html("CM / Order", f"₹{cm_per_order:,.2f}",
            cm_delta_lbl, cm_delta_type), unsafe_allow_html=True)
c5.markdown(kpi_html("On-Time %", f"{on_time_pct:.2f}%", "vs promised SLA",
            "pos" if on_time_pct >= 75 else "neg"), unsafe_allow_html=True)
c6.markdown(kpi_html("Night Repeat %", f"{repeat_rate:.2f}%", "2+ night orders",
            "pos" if repeat_rate >= 70 else "neu"), unsafe_allow_html=True)

# --- TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Unit Economics",
    "🎚️ Profit-Path Simulator",
    "🧪 Experiment & Novelty",
    "🔎 Drill-Down",
    "💬 Ask the Data",
])

with tab1:
    col_l, col_r = st.columns(2)
    with col_l:
        # Unit Economics Waterfall (Total ₹ Lakhs)
        wf_net_rev = f["net_rev"].sum() / 1e5
        wf_rider = -f["rider_cost"].sum() / 1e5
        wf_pack = -f["packaging_cost"].sum() / 1e5
        wf_store = -total_night_store_cost / 1e5
        wf_cm = total_cm / 1e5

        fig_wf = go.Figure(go.Waterfall(
            orientation="v",
            measure=["absolute", "relative", "relative", "relative", "total"],
            x=["Net Revenue", "Rider Cost", "Packaging",
                "Night Store Cost", "Contribution Margin"],
            y=[wf_net_rev, wf_rider, wf_pack, wf_store, wf_cm],
            text=[f"₹{wf_net_rev:.1f}L", f"-₹{abs(wf_rider):.1f}L", f"-₹{abs(wf_pack):.1f}L",
                  f"-₹{abs(wf_store):.1f}L", f"₹{wf_cm:.1f}L"],
            textposition="outside",
            connector={"line": {"color": "rgba(255,255,255,0.22)"}},
            increasing={"marker": {"color": "#22d3ee"}},
            decreasing={"marker": {"color": "#fb7185"}},
            totals={"marker": {"color": "#34d399" if wf_cm >= 0 else "#f43f5e"}},
        ))
        fig_wf.update_layout(title="Unit Economics Waterfall (₹ Lakhs)")
        st.plotly_chart(style_plotly(fig_wf), use_container_width=True)

    with col_r:
        night_f = f[f["is_night"] == True]
        if not night_f.empty and selected_post_weeks:
            nc = night_f.groupby("city", as_index=False).agg(
                orders=("orders", "sum"),
                net_rev=("net_rev", "sum"),
                rider_cost=("rider_cost", "sum"),
                packaging_cost=("packaging_cost", "sum"),
            )
            nc["store_cost"] = nc["city"].map(
                city_sc_map).fillna(0) * len(selected_post_weeks)
            nc["cm_per_order"] = (nc["net_rev"] - nc["rider_cost"] -
                                  nc["packaging_cost"] - nc["store_cost"]) / nc["orders"]
            nc = nc.sort_values("cm_per_order")
            fig_nc = px.bar(
                nc, x="city", y="cm_per_order", color="cm_per_order",
                color_continuous_scale=["#f43f5e", "#fb923c", "#34d399"],
                text=nc["cm_per_order"].map(lambda v: f"₹{v:.2f}"),
                title="Night CM / Order by City (incl. Fixed Store Cost)",
                labels={"city": "City", "cm_per_order": "CM/Order (₹)"},
            )
            fig_nc.update_traces(textposition="outside")
            fig_nc.update_coloraxes(showscale=False)
            st.plotly_chart(style_plotly(fig_nc), use_container_width=True)
        else:
            st.info(
                "Select Night (00:00–04:00) and at least one post-launch week (9–16) to view night city CM.")

    # Hour band comparison
    hb = f.groupby("hour_band", as_index=False).agg(
        orders=("orders", "sum"),
        net_rev=("net_rev", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
    )
    hb["cm_per_order"] = (hb["net_rev"] - hb["rider_cost"] -
                          hb["packaging_cost"]) / hb["orders"]
    fig_hb = px.bar(
        hb.sort_values("cm_per_order", ascending=False),
        x="hour_band", y="cm_per_order", color="cm_per_order",
        color_continuous_scale=["#fb7185", "#fbbf24", "#22d3ee"],
        text=hb.sort_values("cm_per_order", ascending=False)[
            "cm_per_order"].map(lambda v: f"₹{v:.2f}"),
        title="Contribution Margin / Order by Hour Band (pre-fixed store cost)",
        labels={"hour_band": "Hour Band", "cm_per_order": "CM/Order (₹)"},
    )
    fig_hb.update_traces(textposition="outside")
    fig_hb.update_coloraxes(showscale=False)
    st.plotly_chart(style_plotly(fig_hb, height=320), use_container_width=True)

with tab2:
    st.markdown("""
    <div class="glass-panel">
        <h3 style="margin:0;color:#ffffff;">🎚️ Interactive CFO Profit-Path Simulator (Night Owl)</h3>
        <p style="margin:4px 0 0 0;color:rgba(226,232,240,0.78);font-size:0.9rem;">
            Test operational levers on the <b>29,343 actual post-launch night orders</b> (baseline: <b>-₹21.52/order</b>) to find the exact path to break-even.
        </p>
    </div>
    """, unsafe_allow_html=True)

    sim_base = agg[(agg["since_launch"] == True) &
                   (agg["is_night"] == True)].copy()
    sc_base = sc.set_index("city")["night_stores"].to_dict()

    s_col1, s_col2 = st.columns([1, 1.35])
    with s_col1:
        fee_add = st.slider(
            "Extra Night Delivery Fee per Order (₹)", 0, 50, 20, step=5)
        rider_save = st.slider(
            "Rider Cost Efficiency Saving (₹/order)", 0, 20, 6, step=2)
        stores_blr = st.slider("Bengaluru Night Stores Open", 1, 4, 4)
        stores_mum = st.slider("Mumbai Night Stores Open", 1, 4, 4)
        stores_gur = st.slider("Gurugram Night Stores Open", 1, 4, 2)
        stores_hyd = st.slider("Hyderabad Night Stores Open", 1, 4, 2)
        demand_drop = st.slider(
            "Assumed Volume Impact from Fee/Consolidation (%)", -25, 0, -5, step=1)

    sim_stores = {
        "Bengaluru": stores_blr, "Mumbai": stores_mum,
        "Gurugram": stores_gur, "Hyderabad": stores_hyd
    }
    vol_mult = 1 + (demand_drop / 100.0)

    sim_rows = []
    for city, grp in sim_base.groupby("city"):
        ord_c = grp["orders"].sum() * vol_mult
        net_rev_c = (grp["net_rev"].sum() * vol_mult) + (ord_c * fee_add)
        rider_c = (grp["rider_cost"].sum() * vol_mult) - (ord_c * rider_save)
        pack_c = grp["packaging_cost"].sum() * vol_mult
        store_c = sim_stores[city] * 56 * 2300
        cm_c = net_rev_c - rider_c - pack_c - store_c
        sim_rows.append({"city": city, "orders": int(
            round(ord_c)), "cm_total": cm_c, "cm_per_order": cm_c / ord_c})

    sim_df = pd.DataFrame(sim_rows)
    sim_total_cm = sim_df["cm_total"].sum()
    sim_total_ord = sim_df["orders"].sum()
    sim_cm_per_ord = sim_total_cm / sim_total_ord

    with s_col2:
        g_col1, g_col2 = st.columns(2)
        g_col1.markdown(
            kpi_html(
                "Simulated CM / Order",
                f"₹{sim_cm_per_ord:,.2f}",
                f"{sim_cm_per_ord - (-21.52):+.2f} vs baseline (-₹21.52)",
                "pos" if sim_cm_per_ord >= 0 else "neg",
            ),
            unsafe_allow_html=True,
        )
        g_col2.markdown(
            kpi_html(
                "8-Week Total Night Profit",
                f"₹{sim_total_cm / 1e5:,.2f} L",
                "Profitable!" if sim_total_cm >= 0 else "Still burning cash",
                "pos" if sim_total_cm >= 0 else "neg",
            ),
            unsafe_allow_html=True,
        )

        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=sim_cm_per_ord,
            delta={"reference": -21.52, "valueformat": "+.2f"},
            number={"prefix": "₹", "valueformat": ".2f"},
            title={"text": "Simulated Night CM / Order vs Break-Even (₹0)"},
            gauge={
                "axis": {"range": [-60, 60], "tickcolor": "#cbd5e1"},
                "bar": {"color": "#34d399" if sim_cm_per_ord >= 0 else "#fb7185"},
                "bgcolor": "rgba(255,255,255,0.05)",
                "steps": [
                    {"range": [-60, 0], "color": "rgba(244,63,94,0.22)"},
                    {"range": [0, 60], "color": "rgba(52,211,153,0.22)"},
                ],
                "threshold": {"line": {"color": "#ffffff", "width": 3}, "value": 0},
            },
        ))
        st.plotly_chart(style_plotly(fig_gauge, height=270),
                        use_container_width=True)

        fig_sim_city = px.bar(
            sim_df.sort_values("cm_per_order"),
            x="city", y="cm_per_order", color="cm_per_order",
            color_continuous_scale=["#fb7185", "#fbbf24", "#34d399"],
            text=sim_df.sort_values("cm_per_order")[
                "cm_per_order"].map(lambda v: f"₹{v:.2f}"),
            title="Simulated Night CM / Order by City",
        )
        fig_sim_city.add_hline(y=0, line_dash="dash",
                               line_color="rgba(255,255,255,0.5)")
        fig_sim_city.update_traces(textposition="outside")
        fig_sim_city.update_coloraxes(showscale=False)
        st.plotly_chart(style_plotly(fig_sim_city, height=250),
                        use_container_width=True)

with tab3:
    wk_exp = agg[(agg["since_launch"] == True) & (
        agg["is_night"] == True) & (agg["city"].isin(cities))]
    wk_p = wk_exp.groupby(["week_num", "experiment_group"],
                          as_index=False)["orders"].sum()
    if not wk_p.empty:
        piv = wk_p.pivot(index="week_num",
                         columns="experiment_group", values="orders").fillna(0)
        if "free_delivery" in piv.columns and "control" in piv.columns:
            piv["free_per_user"] = piv["free_delivery"] / 21098
            piv["ctrl_per_user"] = piv["control"] / 20902
            piv["lift_pct"] = (piv["free_per_user"] -
                               piv["ctrl_per_user"]) / piv["ctrl_per_user"] * 100
            piv = piv.reset_index()

            ec1, ec2 = st.columns(2)
            with ec1:
                fig_nov = px.line(
                    piv, x="week_num", y="lift_pct", markers=True,
                    title="Novelty Decay: % Lift (Wk 9 +36.6% → Wk 16 -0.03%)",
                    labels={"week_num": "Experiment Week",
                            "lift_pct": "Orders/User Lift (%)"},
                )
                fig_nov.update_traces(
                    line=dict(color="#22d3ee", width=3), marker=dict(size=9, color="#ec4899"))
                fig_nov.add_hline(y=0, line_dash="dash",
                                  line_color="rgba(255,255,255,0.45)")
                st.plotly_chart(style_plotly(fig_nov),
                                use_container_width=True)

            with ec2:
                fig_vol = go.Figure()
                fig_vol.add_trace(go.Scatter(
                    x=piv["week_num"], y=piv["free_per_user"], mode="lines+markers",
                    name="Free Delivery", line=dict(color="#34d399", width=3),
                ))
                fig_vol.add_trace(go.Scatter(
                    x=piv["week_num"], y=piv["ctrl_per_user"], mode="lines+markers",
                    name="Control", line=dict(color="#818cf8", width=3),
                ))
                fig_vol.update_layout(
                    title="Weekly Night Orders per Assigned User")
                st.plotly_chart(style_plotly(fig_vol),
                                use_container_width=True)

    st.markdown("""
    <div class="glass-panel">
        <h4 style="margin:0 0 8px 0;color:#ffffff;">Statistical Readout (Welch's t-test · 95% CI)</h4>
        <ul style="margin:0;color:rgba(226,232,240,0.88);line-height:1.7;">
            <li><b>Randomisation / SRM:</b> 21,098 vs 20,902 (χ² = 0.9147, p = 0.3389) — clean split. City balance p = 0.4925.</li>
            <li><b>Night orders / user:</b> Free Delivery <b>0.7467</b> vs Control <b>0.6501</b> (<b>+14.85% lift</b>, p = 1.66×10⁻¹⁰).</li>
            <li><b>Night CM / user (pre-store):</b> Free Delivery <b>₹27.82</b> vs Control <b>₹40.30</b> (<b>-30.96%</b>, p = 5.50×10⁻⁴⁸).</li>
            <li><b>Conversion &amp; AOV:</b> Not statistically significant (conversion p = 0.377; AOV p = 0.707).</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with tab4:
    st.subheader("City × Hour Band Drill-Down")
    dd = f.groupby(["city", "hour_band"], as_index=False).agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum"),
        net_rev=("net_rev", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        on_time_orders=("on_time_orders", "sum"),
    )
    dd["AOV (₹)"] = (dd["gmv"] / dd["orders"]).round(2)
    dd["On-Time %"] = (dd["on_time_orders"] / dd["orders"] * 100).round(2)
    dd["CM/Order pre-store (₹)"] = ((dd["net_rev"] - dd["rider_cost"] -
                                     dd["packaging_cost"]) / dd["orders"]).round(2)
    st.dataframe(
        dd[["city", "hour_band", "orders", "gmv",
            "AOV (₹)", "On-Time %", "CM/Order pre-store (₹)"]],
        use_container_width=True,
        hide_index=True,
    )

with tab5:
    st.markdown("""
    <div class="glass-panel">
        <h3 style="margin:0;color:#ffffff;">💬 Ask the Data (Executive Q&amp;A)</h3>
        <p style="margin:4px 0 0 0;color:rgba(226,232,240,0.75);font-size:0.88rem;">
            Instant verified answers backed by DuckDB SQL &amp; statistical tests.
        </p>
    </div>
    """, unsafe_allow_html=True)

    suggestions = ["Worst city?", "Are nights losing money?", "Experiment lift?",
                   "Novelty effect?", "Repeat & halo effect?", "Refund rate?"]
    scols = st.columns(len(suggestions))
    clicked = None
    for idx, label in enumerate(suggestions):
        if scols[idx].button(label, use_container_width=True):
            clicked = label

    q = st.text_input("Or type your own question:", value=clicked or "")
    if q:
        ql = q.lower()
        if "worst" in ql or "hyderabad" in ql or "city" in ql:
            st.success("**Hyderabad** has the most negative night CM/order at **-₹52.14** (vs Gurugram -₹50.65, Mumbai -₹9.41, Bengaluru -₹1.77). All 4 cities carry the same ₹515,200 fixed store cost (4 stores × 56 nights × ₹2,300), but Hyderabad has only 5,061 night orders vs Bengaluru's 10,070.")
        elif "margin" in ql or "cm" in ql or "losing" in ql or "making" in ql:
            st.success("Since launch, **Night orders lose -₹21.52/order** (incl. ₹2,060,800 fixed store cost across 896 store-nights), while **Day orders earn +₹97.17/order**.")
        elif "experiment" in ql or "free delivery" in ql or "lift" in ql:
            st.success("Free delivery lifted night orders/user by **+14.85%** (0.7467 vs 0.6501, p=1.66e-10), but **reduced pre-store CM/user by -30.96%** (₹27.82 vs ₹40.30). No significant change in conversion (p=0.38) or AOV (p=0.71).")
        elif "novelty" in ql or "week" in ql:
            st.success(
                "Strong **novelty effect**: weekly lift started at **+36.57% in Week 9**, dropped to **+12.05% in Week 11**, and hit **-0.03% in Week 16**.")
        elif "repeat" in ql or "habit" in ql or "halo" in ql:
            st.success("Night repeat rate is **85.72%** (7,687 / 8,968 night buyers placed 2+ orders). However, **no daytime halo effect** was found: night buyers averaged 3.439 day orders post-launch vs 3.437 for non-night buyers.")
        elif "refund" in ql:
            st.success(
                "Refund rate since launch is **2.72% for Night** vs **1.81% for Day** (refunded GMV as % of GMV).")
        else:
            st.info(
                "Try asking about: `margin`, `worst city`, `experiment`, `novelty`, `repeat`, `halo`, or `refunds`.")
