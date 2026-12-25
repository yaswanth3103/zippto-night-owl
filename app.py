import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Zippto Night Owl Analytics",
                   page_icon="🦉", layout="wide")


@st.cache_data
def load_data():
    agg = pd.read_csv("data/processed/orders_agg.csv")
    rep = pd.read_csv("data/processed/night_repeat.csv")
    sc = pd.read_csv("data/processed/city_store_cost.csv")
    return agg, rep, sc


agg, rep, sc = load_data()

# Sidebar Filters (M5)
st.sidebar.title("Filters")
launch_only = st.sidebar.checkbox("Since Launch Only (Weeks 9–16)", value=True)
if launch_only:
    df_f = agg[agg["since_launch"] == True].copy()
else:
    df_f = agg.copy()

cities = st.sidebar.multiselect("City", sorted(
    df_f["city"].unique()), default=sorted(df_f["city"].unique()))
hour_bands = st.sidebar.multiselect("Hour Band", sorted(
    df_f["hour_band"].unique()), default=sorted(df_f["hour_band"].unique()))
weeks = st.sidebar.multiselect("Week", sorted(
    df_f["week_num"].unique()), default=sorted(df_f["week_num"].unique()))
exp_groups = st.sidebar.multiselect("Experiment Group", sorted(
    df_f["experiment_group"].unique()), default=sorted(df_f["experiment_group"].unique()))

mask = (
    df_f["city"].isin(cities)
    & df_f["hour_band"].isin(hour_bands)
    & df_f["week_num"].isin(weeks)
    & df_f["experiment_group"].isin(exp_groups)
)
f = df_f[mask].copy()

# Store cost adjustment for filtered night slice
selected_post_weeks = sorted([w for w in weeks if w >= 9])
city_sc_map = sc.set_index("city")["weekly_store_cost"].to_dict()
total_night_store_cost = sum(city_sc_map.get(c, 0) for c in cities) * len(
    selected_post_weeks) if "Night (00:00–04:00)" in hour_bands else 0.0

st.title("🦉 Zippto Night Owl: Unit Economics & Experiment Readout")
st.caption("India AI Open Round 2 · Data Analyst (Build) · Are midnight–4 AM orders making or losing money?")

if f.empty:
    st.warning(
        "No data matches your current filter selection. Please widen the filters.")
    st.stop()

# KPI Row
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

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("GMV (₹)", f"₹{total_gmv:,.0f}")
c3.metric("AOV (₹)", f"₹{aov:,.2f}")
c4.metric("CM / Order", f"₹{cm_per_order:,.2f}")
c5.metric("On-Time %", f"{on_time_pct:.2f}%")
c6.metric("Night Repeat %", f"{repeat_rate:.2f}%")

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Unit Economics", "🧪 Experiment & Novelty", "📈 Drill-Down Table", "💬 Ask the Data (Bonus)"])

with tab1:
    col_l, col_r = st.columns(2)
    with col_l:
        st.subheader("CM / Order by Hour Band (pre-store cost)")
        hb = f.groupby("hour_band", as_index=False).agg(
            orders=("orders", "sum"),
            net_rev=("net_rev", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum")
        )
        hb["cm_per_order"] = (
            hb["net_rev"] - hb["rider_cost"] - hb["packaging_cost"]) / hb["orders"]
        fig_hb = px.bar(hb, x="hour_band", y="cm_per_order", color="cm_per_order",
                        color_continuous_scale="RdYlGn", text_auto=".2f",
                        labels={"hour_band": "Hour Band", "cm_per_order": "CM/Order (₹)"})
        st.plotly_chart(fig_hb, use_container_width=True)

    with col_r:
        st.subheader("Night CM / Order by City (incl. Store Cost)")
        night_f = f[f["is_night"] == True]
        if not night_f.empty and selected_post_weeks:
            nc = night_f.groupby("city", as_index=False).agg(
                orders=("orders", "sum"),
                net_rev=("net_rev", "sum"),
                rider_cost=("rider_cost", "sum"),
                packaging_cost=("packaging_cost", "sum")
            )
            nc["store_cost"] = nc["city"].map(
                city_sc_map).fillna(0) * len(selected_post_weeks)
            nc["cm_per_order"] = (nc["net_rev"] - nc["rider_cost"] -
                                  nc["packaging_cost"] - nc["store_cost"]) / nc["orders"]
            fig_nc = px.bar(nc.sort_values("cm_per_order"), x="city", y="cm_per_order", color="cm_per_order",
                            color_continuous_scale="RdYlGn", text_auto=".2f",
                            labels={"city": "City", "cm_per_order": "Night CM/Order (₹)"})
            st.plotly_chart(fig_nc, use_container_width=True)
        else:
            st.info(
                "Select Night (00:00–04:00) and at least one post-launch week (9–16) to view night city CM.")

with tab2:
    st.subheader(
        "Weekly Night Orders: Free Delivery vs Control (Novelty Effect)")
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
            fig_nov = px.line(piv, x="week_num", y="lift_pct", markers=True,
                              title="Week-over-Week % Lift (Drops from +36.6% in Wk 9 to ~0% by Wk 16)",
                              labels={"week_num": "Week", "lift_pct": "Lift (%)"})
            fig_nov.add_hline(y=0, line_dash="dash", line_color="gray")
            st.plotly_chart(fig_nov, use_container_width=True)
    st.markdown("""
    **Experiment Summary (Since Launch, Night Orders):**
    * **Randomisation:** SRM check `21,098` vs `20,902` ($\\chi^2 = 0.91, p = 0.34$) — passed.
    * **Night orders / assigned user:** Free Delivery `0.7467` vs Control `0.6501` (**+14.85% lift**, $p = 1.66 \\times 10^{-10}$).
    * **Night CM / user (pre-store):** Free Delivery `₹27.82` vs Control `₹40.30` (**-30.96%**, $p = 5.50 \\times 10^{-48}$).
    * **Verdict:** Headline lift is driven by a **novelty effect** that decays to ~0% by Week 16 while burning margin.
    """)

with tab3:
    st.subheader("City × Hour Band Drill-Down")
    dd = f.groupby(["city", "hour_band"], as_index=False).agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum"),
        net_rev=("net_rev", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        on_time_orders=("on_time_orders", "sum")
    )
    dd["aov"] = (dd["gmv"] / dd["orders"]).round(2)
    dd["on_time_pct"] = (dd["on_time_orders"] / dd["orders"] * 100).round(2)
    dd["cm_pre_store_per_order"] = (
        (dd["net_rev"] - dd["rider_cost"] - dd["packaging_cost"]) / dd["orders"]).round(2)
    st.dataframe(dd[["city", "hour_band", "orders", "gmv", "aov",
                 "on_time_pct", "cm_pre_store_per_order"]], use_container_width=True)

with tab4:
    st.subheader("Ask the Data")
    q = st.text_input(
        "Ask a question about Zippto Night Owl (e.g., 'worst city', 'margin', 'experiment', 'novelty', 'repeat rate', 'refunds'):")
    if q:
        ql = q.lower()
        if "worst" in ql or "hyderabad" in ql or "city" in ql:
            st.success("**Hyderabad** has the most negative night CM/order at **-₹52.14** (vs Gurugram -₹50.65, Mumbai -₹9.41, Bengaluru -₹1.77). All 4 cities share the same ₹515,200 fixed night store cost (4 stores × 56 nights × ₹2,300), but Hyderabad has only 5,061 night orders vs Bengaluru's 10,070.")
        elif "margin" in ql or "cm" in ql or "losing" in ql or "making" in ql:
            st.success("Since launch, **Night orders lose -₹21.52/order** (incl. ₹2,060,800 fixed night store cost across 896 store-nights), while **Day orders earn +₹97.17/order**.")
        elif "experiment" in ql or "free delivery" in ql or "lift" in ql:
            st.success("Free delivery lifted night orders/user by **+14.85%** (0.7467 vs 0.6501, p=1.66e-10), but **reduced pre-store CM/user by -30.96%** (₹27.82 vs ₹40.30). No significant change in conversion (p=0.38) or AOV (p=0.71).")
        elif "novelty" in ql or "week" in ql:
            st.success("Yes, there is a strong **novelty effect**: weekly lift started at **+36.57% in Week 9**, faded to **+12.05% in Week 11**, and hit **-0.03% in Week 16**.")
        elif "repeat" in ql or "habit" in ql or "halo" in ql:
            st.success("Night repeat rate is **85.72%** (7,687 / 8,968 night buyers placed 2+ orders). However, **no daytime halo effect** was found: night buyers averaged 3.439 day orders post-launch vs 3.437 for non-night buyers.")
        elif "refund" in ql:
            st.success(
                "Refund rate since launch is **2.72% for Night** vs **1.81% for Day** (refunded GMV as % of GMV).")
        else:
            st.info(
                "Try asking about: `margin`, `worst city`, `experiment`, `novelty`, `repeat rate`, `halo`, or `refunds`.")
