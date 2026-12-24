-- Q1: Delivered orders after cleaning (all 16 weeks)
SELECT COUNT(*) AS delivered_orders_all_16_weeks
FROM orders_clean
WHERE status = 'DELIVERED';

-- Q2: Net GMV (GMV minus refunds) by city since launch, ranked
WITH deliv AS (
    SELECT * FROM orders_clean
    WHERE status = 'DELIVERED' AND since_launch = TRUE
),
ref AS (
    SELECT REPLACE(order_id, '-R', '') AS base_order_id, SUM(gmv) AS refund_gmv
    FROM orders_clean
    WHERE status = 'REFUNDED'
    GROUP BY 1
)
SELECT
    d.city_clean,
    ROUND(SUM(d.gmv + COALESCE(r.refund_gmv, 0)), 2) AS net_gmv
FROM deliv d
LEFT JOIN ref r ON d.order_id = r.base_order_id
GROUP BY 1
ORDER BY net_gmv DESC;

-- Q3: Share of orders since launch that are night orders (%)
SELECT
    ROUND(100.0 * SUM(CASE WHEN is_night THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_order_share_pct,
    SUM(CASE WHEN is_night THEN 1 ELSE 0 END) AS night_orders,
    COUNT(*) AS total_orders
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch = TRUE;

-- Q4: Average order value (GMV) of night and day orders since launch
SELECT
    CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS band,
    ROUND(AVG(gmv), 2) AS aov_gmv
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch = TRUE
GROUP BY 1;

-- Q5: On-time % for night and day orders since launch
SELECT
    CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS band,
    ROUND(100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END), 2) AS on_time_pct
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch = TRUE
GROUP BY 1;

-- Q6: Contribution margin per order (Night vs Day since launch, incl. 0-order store-nights)
WITH deliv AS (
    SELECT
        d.*,
        rc.rider_cost_per_order AS rider_cost,
        cs.packaging_cost_per_order AS packaging_cost,
        cs.gross_margin_on_goods * (d.gmv - d.discount) + d.delivery_fee AS net_rev
    FROM orders_clean d
    JOIN cost_rider_by_hour rc ON d.hour_ist = rc.hour
    CROSS JOIN cost_sheet cs
    WHERE d.status = 'DELIVERED' AND d.since_launch = TRUE
),
night_store_cost AS (
    SELECT
        COUNT(*) * 56 * (SELECT night_store_cost_per_store_per_night_inr FROM cost_sheet) AS total_store_cost
    FROM stores
    WHERE night_enabled = TRUE
)
SELECT
    CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS band,
    COUNT(*) AS orders,
    ROUND(
        (SUM(net_rev - rider_cost - packaging_cost) - CASE WHEN is_night THEN MAX(nsc.total_store_cost) ELSE 0 END)
        / COUNT(*),
    2) AS cm_per_order
FROM deliv
CROSS JOIN night_store_cost nsc
GROUP BY is_night;

-- Q7: Contribution margin per night order by city (most negative first)
WITH night_orders AS (
    SELECT
        d.city_clean,
        rc.rider_cost_per_order AS rider_cost,
        cs.packaging_cost_per_order AS packaging_cost,
        cs.gross_margin_on_goods * (d.gmv - d.discount) + d.delivery_fee AS net_rev
    FROM orders_clean d
    JOIN cost_rider_by_hour rc ON d.hour_ist = rc.hour
    CROSS JOIN cost_sheet cs
    WHERE d.status = 'DELIVERED' AND d.since_launch = TRUE AND d.is_night = TRUE
),
city_store_cost AS (
    SELECT
        city,
        COUNT(*) * 56 * (SELECT night_store_cost_per_store_per_night_inr FROM cost_sheet) AS store_cost
    FROM stores
    WHERE night_enabled = TRUE
    GROUP BY city
)
SELECT
    n.city_clean,
    COUNT(*) AS night_orders,
    ROUND((SUM(n.net_rev - n.rider_cost - n.packaging_cost) - c.store_cost) / COUNT(*), 2) AS cm_per_night_order
FROM night_orders n
JOIN city_store_cost c ON n.city_clean = c.city
GROUP BY n.city_clean, c.store_cost
ORDER BY cm_per_night_order ASC;

-- Q8: Night repeat rate (2+ night orders since launch)
WITH cust AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED' AND since_launch = TRUE AND is_night = TRUE
    GROUP BY 1
)
SELECT
    ROUND(100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_rate_pct,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
    COUNT(*) AS total_night_customers
FROM cust;

-- Q9: Refund rate (refunded GMV as % of GMV) night vs day since launch
WITH deliv AS (
    SELECT order_id, is_night, gmv FROM orders_clean
    WHERE status = 'DELIVERED' AND since_launch = TRUE
),
ref AS (
    SELECT REPLACE(order_id, '-R', '') AS base_order_id, SUM(gmv) AS refund_gmv
    FROM orders_clean
    WHERE status = 'REFUNDED'
    GROUP BY 1
)
SELECT
    CASE WHEN d.is_night THEN 'Night' ELSE 'Day' END AS band,
    ROUND(-100.0 * SUM(COALESCE(r.refund_gmv, 0)) / SUM(d.gmv), 2) AS refund_rate_pct
FROM deliv d
LEFT JOIN ref r ON d.order_id = r.base_order_id
GROUP BY 1;

-- Q10: Duplicate order rows removed
SELECT (SELECT COUNT(*) FROM raw_orders) - (SELECT COUNT(*) FROM orders_dedup) AS duplicate_rows_removed;

-- Q11: Raw rows stamped in UTC
SELECT COUNT(*) AS raw_utc_rows
FROM raw_orders
WHERE created_at LIKE '%Z';

-- Q12: Experiment night orders per assigned user & % lift
WITH night_by_user AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED' AND since_launch = TRUE AND is_night = TRUE
    GROUP BY 1
),
summary AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        ROUND(AVG(COALESCE(n.night_orders, 0)), 4) AS night_orders_per_user
    FROM experiment_assignment e
    LEFT JOIN night_by_user n ON e.customer_id = n.customer_id
    GROUP BY 1
)
SELECT * FROM summary;