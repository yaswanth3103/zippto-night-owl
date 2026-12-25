import os
import duckdb
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

os.makedirs("reports/figures", exist_ok=True)
con = duckdb.connect("zippto.duckdb")

# Pull cleaned data directly from DuckDB
deliv = con.execute("""
    SELECT
        d.*,
        rc.rider_cost_per_order AS rider_cost,
        cs.packaging_cost_per_order AS packaging_cost,
        cs.gross_margin_on_goods * (d.gmv - d.discount) + d.delivery_fee AS net_rev,
        CAST(FLOOR(DATEDIFF('day', TIMESTAMP '2026-08-03 00:00:00', d.created_at_ist) / 7) + 1 AS INT) AS week_num
    FROM orders_clean d
    JOIN cost_rider_by_hour rc ON d.hour_ist = rc.hour
    CROSS JOIN cost_sheet cs
    WHERE d.status = 'DELIVERED'
""").df()

deliv["cm_before_store"] = deliv["net_rev"] - \
    deliv["rider_cost"] - deliv["packaging_cost"]
exp = con.execute("SELECT * FROM experiment_assignment").df()
customers = con.execute("SELECT customer_id, city FROM customers").df()

# 1. SRM & City Balance
counts = exp["experiment_group"].value_counts()
n_free, n_ctrl = int(counts["free_delivery"]), int(counts["control"])
chi2_srm, p_srm = stats.chisquare([n_free, n_ctrl])
print(
    f"=== M4: SRM CHECK ===\nfree_delivery={n_free:,}, control={n_ctrl:,}, chi2={chi2_srm:.4f}, p={p_srm:.4f}")

exp_c = exp.merge(customers, on="customer_id", how="left")
ct = pd.crosstab(exp_c["city"], exp_c["experiment_group"])
chi2_city, p_city, _, _ = stats.chi2_contingency(ct)
print(f"\n=== CITY BALANCE ===\n{ct}\nchi2={chi2_city:.4f}, p={p_city:.4f}")

# 2. User-level Experiment Metrics (Night orders since launch)
night_l = deliv[deliv["since_launch"] & deliv["is_night"]].copy()
night_u = night_l.groupby("customer_id").agg(
    night_orders=("order_id", "count"),
    night_gmv=("gmv", "sum"),
    night_cm=("cm_before_store", "sum"),
).reset_index()

exp_u = exp.merge(night_u, on="customer_id", how="left").fillna(0)
exp_u["converted"] = (exp_u["night_orders"] > 0).astype(int)


def welch_ci(g1, g2, label):
    m1, m2 = g1.mean(), g2.mean()
    diff = m1 - m2
    se = np.sqrt(g1.var(ddof=1)/len(g1) + g2.var(ddof=1)/len(g2))
    _, p_val = stats.ttest_ind(g1, g2, equal_var=False)
    ci_l, ci_h = diff - 1.96 * se, diff + 1.96 * se
    lift = (diff / m2 * 100) if m2 != 0 else np.nan
    print(
        f"{label:28s} | free={m1:8.4f} | ctrl={m2:8.4f} | diff={diff:+8.4f} | 95%CI=[{ci_l:+.4f}, {ci_h:+.4f}] | lift={lift:+6.2f}% | p={p_val:.3e}")


f_u = exp_u[exp_u["experiment_group"] == "free_delivery"]
c_u = exp_u[exp_u["experiment_group"] == "control"]
night_l_exp = night_l.merge(
    exp[["customer_id", "experiment_group"]], on="customer_id", how="left")

print("\n=== M4: EXPERIMENT READOUT (NIGHT, SINCE LAUNCH) ===")
welch_ci(f_u["converted"], c_u["converted"], "Conversion rate")
welch_ci(f_u["night_orders"], c_u["night_orders"], "Night orders / user")
welch_ci(f_u.loc[f_u["night_orders"] > 0, "night_orders"],
         c_u.loc[c_u["night_orders"] > 0, "night_orders"], "Orders / night buyer")
welch_ci(f_u["night_cm"], c_u["night_cm"], "Night CM/user (pre-store)")
welch_ci(night_l_exp.loc[night_l_exp["experiment_group"] == "free_delivery", "gmv"],
         night_l_exp.loc[night_l_exp["experiment_group"] == "control", "gmv"], "Order AOV (GMV)")
welch_ci(night_l_exp.loc[night_l_exp["experiment_group"] == "free_delivery", "cm_before_store"],
         night_l_exp.loc[night_l_exp["experiment_group"] == "control", "cm_before_store"], "Order CM (pre-store)")

# 3. Novelty Effect Check (Weeks 9-16)
wk = night_l_exp.groupby(["week_num", "experiment_group"]
                         ).size().unstack(fill_value=0)
wk["free_per_user"] = wk["free_delivery"] / n_free
wk["ctrl_per_user"] = wk["control"] / n_ctrl
wk["lift_pct"] = (wk["free_per_user"] - wk["ctrl_per_user"]
                  ) / wk["ctrl_per_user"] * 100
print("\n=== NOVELTY CHECK (WEEK-OVER-WEEK) ===")
print(wk[["free_delivery", "control", "free_per_user",
      "ctrl_per_user", "lift_pct"]].round(4))

# Plot Novelty Decay
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(wk.index, wk["lift_pct"], marker="o", linewidth=2.5,
        color="#e63946", label="% Lift (Free Delivery vs Control)")
ax.axhline(0, color="black", linestyle="--", linewidth=1)
ax.set_title("Free-Delivery Lift Over Time: Clear Novelty Decay (Weeks 9–16)",
             fontsize=12, fontweight="bold")
ax.set_xlabel("Experiment Week")
ax.set_ylabel("Night Orders/User Lift (%)")
ax.grid(True, alpha=0.3)
ax.legend()
plt.tight_layout()
plt.savefig("reports/figures/novelty_decay.png", dpi=150)
plt.close()

# 4. Bonus: Halo Effect (Day orders post-launch)
day_l = deliv[deliv["since_launch"] & (~deliv["is_night"])]
day_u = day_l.groupby("customer_id")[
    "order_id"].count().rename("day_orders_post")
halo = exp[["customer_id"]].merge(night_u[["customer_id", "night_orders"]], on="customer_id", how="left").merge(
    day_u, on="customer_id", how="left").fillna(0)
halo["is_night_user"] = halo["night_orders"] > 0
print("\n=== BONUS: HALO EFFECT (DAY ORDERS POST-LAUNCH) ===")
print(halo.groupby("is_night_user")["day_orders_post"].agg(
    ["count", "mean", "median"]).round(4))

# 5. Bonus: Simple 4-week Night Demand Forecast (Linear trend on Weeks 9-16)
wk_total = wk["free_delivery"] + wk["control"]
x = wk_total.index.values
y = wk_total.values
slope, intercept = np.polyfit(x, y, 1)
future_weeks = np.array([17, 18, 19, 20])
forecast = np.round(slope * future_weeks + intercept).astype(int)
print("\n=== BONUS: 4-WEEK NIGHT DEMAND FORECAST (LINEAR TREND) ===")
for w, f in zip(future_weeks, forecast):
    print(f"Week {w}: {f:,} projected night orders")

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(x, y, marker="o", linewidth=2, color="#1d3557",
        label="Actual Night Orders (Wks 9–16)")
ax.plot(future_weeks, forecast, marker="s", linestyle="--",
        linewidth=2, color="#f4a261", label="Forecast (Wks 17–20)")
ax.set_title("Night Order Volume & 4-Week Linear Forecast",
             fontsize=12, fontweight="bold")
ax.set_xlabel("Week Number")
ax.set_ylabel("Night Orders")
ax.grid(True, alpha=0.3)
ax.legend()
plt.tight_layout()
plt.savefig("reports/figures/night_demand_forecast.png", dpi=150)
plt.close()

con.close()
print("\nSaved charts to reports/figures/novelty_decay.png and reports/figures/night_demand_forecast.png")
