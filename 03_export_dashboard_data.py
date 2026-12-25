import os
import duckdb
import pandas as pd

os.makedirs("data/processed", exist_ok=True)
con = duckdb.connect("zippto.duckdb")

# 1. Aggregated order metrics for fast filtering in Streamlit (City x Hour Band x Week x Experiment Group)
df_agg = con.execute("""
    WITH base AS (
        SELECT
            d.order_id,
            d.customer_id,
            d.city_clean AS city,
            d.hour_ist,
            CASE
                WHEN d.hour_ist BETWEEN 0 AND 3 THEN 'Night (00:00–04:00)'
                WHEN d.hour_ist BETWEEN 4 AND 5 THEN 'Early Morning (04:00–06:00)'
                WHEN d.hour_ist BETWEEN 6 AND 21 THEN 'Day (06:00–22:00)'
                ELSE 'Late Evening (22:00–00:00)'
            END AS hour_band,
            d.is_night,
            d.since_launch,
            CAST(FLOOR(DATEDIFF('day', TIMESTAMP '2026-08-03 00:00:00', d.created_at_ist) / 7) + 1 AS INT) AS week_num,
            e.experiment_group,
            d.gmv,
            d.discount,
            d.delivery_fee,
            CASE WHEN d.delivered_minutes <= d.promised_minutes THEN 1 ELSE 0 END AS is_on_time,
            rc.rider_cost_per_order AS rider_cost,
            cs.packaging_cost_per_order AS packaging_cost,
            cs.gross_margin_on_goods * (d.gmv - d.discount) + d.delivery_fee AS net_rev
        FROM orders_clean d
        JOIN experiment_assignment e ON d.customer_id = e.customer_id
        JOIN cost_rider_by_hour rc ON d.hour_ist = rc.hour
        CROSS JOIN cost_sheet cs
        WHERE d.status = 'DELIVERED'
    )
    SELECT
        city,
        hour_band,
        is_night,
        since_launch,
        week_num,
        experiment_group,
        COUNT(*) AS orders,
        COUNT(DISTINCT customer_id) AS unique_customers,
        SUM(gmv) AS gmv,
        SUM(discount) AS discount,
        SUM(delivery_fee) AS delivery_fee,
        SUM(net_rev) AS net_rev,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost,
        SUM(is_on_time) AS on_time_orders
    FROM base
    GROUP BY 1, 2, 3, 4, 5, 6
    ORDER BY 5, 1, 2, 6
""").df()
df_agg.to_csv("data/processed/orders_agg.csv", index=False)

# 2. Night repeat rate by city & experiment group (since launch)
df_repeat = con.execute("""
    WITH cust AS (
        SELECT
            d.city_clean AS city,
            e.experiment_group,
            d.customer_id,
            COUNT(*) AS night_orders
        FROM orders_clean d
        JOIN experiment_assignment e ON d.customer_id = e.customer_id
        WHERE d.status = 'DELIVERED' AND d.since_launch = TRUE AND d.is_night = TRUE
        GROUP BY 1, 2, 3
    )
    SELECT
        city,
        experiment_group,
        COUNT(*) AS night_customers,
        SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers
    FROM cust
    GROUP BY 1, 2
""").df()
df_repeat.to_csv("data/processed/night_repeat.csv", index=False)

# 3. Night store cost per city per week (16 night-enabled stores = 4 per city, 7 nights/week, INR 2,300/night)
df_store_cost = con.execute("""
    SELECT
        city,
        COUNT(*) AS night_stores,
        COUNT(*) * 7 * (SELECT night_store_cost_per_store_per_night_inr FROM cost_sheet) AS weekly_store_cost
    FROM stores
    WHERE night_enabled = TRUE
    GROUP BY 1
""").df()
df_store_cost.to_csv("data/processed/city_store_cost.csv", index=False)

con.close()
print("Exported:")
print(" - data/processed/orders_agg.csv:", len(df_agg), "rows")
print(" - data/processed/night_repeat.csv:", len(df_repeat), "rows")
print(" - data/processed/city_store_cost.csv:", len(df_store_cost), "rows")
