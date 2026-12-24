import duckdb
import pandas as pd
import json

# Load raw files into DuckDB
con = duckdb.connect("zippto.duckdb")

RAW = "data/raw"
con.execute(
    "CREATE OR REPLACE TABLE raw_orders AS SELECT * FROM read_csv_auto('data/raw/orders.csv', sample_size=-1, types={'created_at': 'VARCHAR'});")
con.execute(
    f"CREATE OR REPLACE TABLE customers AS SELECT * FROM read_csv_auto('{RAW}/customers.csv');")
con.execute(
    f"CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv_auto('{RAW}/stores.csv');")
con.execute(
    f"CREATE OR REPLACE TABLE riders AS SELECT * FROM read_csv_auto('{RAW}/riders.csv');")
con.execute(
    f"CREATE OR REPLACE TABLE experiment_assignment AS SELECT * FROM read_csv_auto('{RAW}/experiment_assignment.csv');")
con.execute(
    f"CREATE OR REPLACE TABLE cost_rider_by_hour AS SELECT * FROM read_csv_auto('{RAW}/cost_rider_by_hour.csv');")

with open(f"{RAW}/cost_sheet.json") as f:
    cs = json.load(f)

con.execute("CREATE OR REPLACE TABLE cost_sheet AS SELECT ? AS gross_margin_on_goods, ? AS packaging_cost_per_order, ? AS night_store_cost_per_store_per_night_inr;", [
    cs["gross_margin_on_goods"],
    cs["packaging_cost_per_order"],
    cs["night_store_cost_per_store_per_night_inr"],
])

# Build cleaned orders table:
# 1. Standardize city spelling + trim whitespace
# 2. Convert legacy_pos UTC timestamps ('Z') to IST (+05:30 = +330 minutes; India has no DST)
# 3. Deduplicate on (order_id, status)
# 4. Remove test orders (is_test = TRUE)
con.execute("""
CREATE OR REPLACE TABLE orders_normalized AS
SELECT
    order_id,
    customer_id,
    store_id,
    rider_id,
    CASE LOWER(TRIM(city))
        WHEN 'bengaluru' THEN 'Bengaluru'
        WHEN 'bangalore' THEN 'Bengaluru'
        WHEN 'blr'       THEN 'Bengaluru'
        WHEN 'mumbai'    THEN 'Mumbai'
        WHEN 'bombay'    THEN 'Mumbai'
        WHEN 'gurugram'  THEN 'Gurugram'
        WHEN 'gurgaon'   THEN 'Gurugram'
        WHEN 'hyderabad' THEN 'Hyderabad'
        WHEN 'hyd'       THEN 'Hyderabad'
        ELSE TRIM(city)
    END AS city_clean,
    CASE
        WHEN source_system = 'legacy_pos'
            THEN CAST(strptime(created_at, '%Y-%m-%dT%H:%M:%SZ') AS TIMESTAMP) + INTERVAL 330 MINUTE
        ELSE CAST(created_at AS TIMESTAMP)
    END AS created_at_ist,
    source_system,
    status,
    gmv,
    discount,
    delivery_fee,
    promo_code,
    promised_minutes,
    delivered_minutes,
    is_test
FROM raw_orders;
""")

con.execute("""
CREATE OR REPLACE TABLE orders_dedup AS
SELECT * EXCLUDE (rn)
FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id, status ORDER BY created_at_ist) AS rn
    FROM orders_normalized
)
WHERE rn = 1;
""")

con.execute("""
CREATE OR REPLACE TABLE orders_clean AS
SELECT
    *,
    DATE_TRUNC('day', created_at_ist) AS date_ist,
    EXTRACT(HOUR FROM created_at_ist) AS hour_ist,
    CASE WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3 THEN TRUE ELSE FALSE END AS is_night,
    CASE WHEN created_at_ist >= TIMESTAMP '2026-09-28 00:00:00' THEN TRUE ELSE FALSE END AS since_launch
FROM orders_dedup
WHERE is_test = FALSE;
""")

# Summary audit counts (M1)
raw_cnt = con.execute("SELECT COUNT(*) FROM raw_orders").fetchone()[0]
dedup_cnt = con.execute("SELECT COUNT(*) FROM orders_dedup").fetchone()[0]
clean_cnt = con.execute("SELECT COUNT(*) FROM orders_clean").fetchone()[0]
utc_cnt = con.execute(
    "SELECT COUNT(*) FROM raw_orders WHERE created_at LIKE '%Z'").fetchone()[0]
deliv_cnt = con.execute(
    "SELECT COUNT(*) FROM orders_clean WHERE status = 'DELIVERED'").fetchone()[0]

print(f"Raw rows:              {raw_cnt:,}")
print(f"Raw UTC rows (Q11):    {utc_cnt:,}")
print(f"Duplicates removed:    {raw_cnt - dedup_cnt:,} (Q10)")
print(f"Test rows removed:     {dedup_cnt - clean_cnt:,}")
print(f"Clean total rows:      {clean_cnt:,}")
print(f"Clean DELIVERED (Q1):  {deliv_cnt:,}")

con.close()
