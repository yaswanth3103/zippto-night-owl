# Zippto Night Owl: Are Late-Night Orders Making or Losing Money?
**India AI Open Round 2 · Data Analyst (Gen AI) — Build**  
**Author:** Yaswanth Korlepara | **Repo:** `https://github.com/yaswanth3103/zippto-night-owl`

---

## Page 1 — CFO Memo (M6)
**To:** CFO, Zippto  
**From:** Data Analytics  
**Date:** December 2026  
**Decision:** **Optimize & Focus — Do NOT kill Night Owl nationwide, and STOP free-delivery subsidies.**

Late-night orders (00:00–04:00 IST) currently lose **-₹21.52 per order** overall, but the loss is driven by fixed store costs spread over low volume in two cities and a value-destroying free-delivery promo—not a broken core model.

### Three Pieces of Evidence
1. **Unit economics are city-dependent:** Fixed night store cost is **₹2,060,800** across 16 night-enabled stores (56 nights × ₹2,300/night). **Bengaluru is nearly break-even (-₹1.77/order, 10,070 orders)** and **Mumbai is close (-₹9.41/order, 8,973 orders)**, while **Hyderabad (-₹52.14/order, 5,061 orders)** and **Gurugram (-₹50.65/order, 5,239 orders)** drag the blended margin down.
2. **Free delivery burns margin for a temporary novelty spike:** While free delivery lifted night orders/user by **+14.85%** (0.7467 vs 0.6501, $p = 1.66 \times 10^{-10}$), weekly lift decayed from **+36.57% in Week 9 to -0.03% in Week 16**. Meanwhile, pre-store contribution margin per user fell **-30.96%** (₹27.82 vs ₹40.30, $p = 5.50 \times 10^{-48}$), with no meaningful gain in conversion ($p = 0.377$) or AOV ($p = 0.707$).
3. **No daytime halo effect yet, despite high night repeat:** While **85.72%** of night buyers placed 2+ night orders, their post-launch daytime order rate (**3.439 orders/user**) is virtually identical to non-night buyers (**3.437 orders/user**).

### Key Risks & Next Actions
* **Action:** Keep all 4 night-enabled stores open in Bengaluru & Mumbai; consolidate Hyderabad & Gurugram to 2 higher-density hub stores each and end blanket free delivery.
* **Risks:** (1) Consolidating stores in Hyderabad/Gurugram could slightly worsen on-time % (currently 80.31% at night vs 66.58% by day); (2) Ending free delivery could trigger short-term churn among habitual night users (monitor Weeks 17–20 carefully); (3) Higher night refund rate (2.72% vs 1.81% day) needs operational review.

---

## M1 — Data Quality Audit
Raw `orders.csv` contained **340,249 rows** across 16 weeks (2026-08-03 to 2026-11-22).

| Issue Found | Rows Affected | Fix Applied |
|---|---|---|
| **Mixed UTC & IST timestamps** (`source_system = 'legacy_pos'`) | 102,224 raw rows | Parsed `Z` timestamps as UTC and shifted `+05:30` (`+330 min`) to IST *before* filtering. |
| **City spelling & trailing whitespace** (13 variants → 4 cities) | Across table | Applied `LOWER(TRIM(city))` mapping (`bangalore`/`blr`→Bengaluru, `bombay`→Mumbai, `gurgaon`→Gurugram, `hyd`→Hyderabad). |
| **Cross-system duplicates** | 3,702 rows removed | Deduplicated on `(order_id, status)` *after* normalizing timestamps & city spellings (naive exact dedup caught only 1,133). |
| **Test orders** (`is_test = TRUE`) | 917 rows removed | Filtered out after deduplication. |
| **Refund rows** (`status = 'REFUNDED'`, negative GMV) | 10,128 raw rows | Stripped `-R` suffix from `order_id` to join back to delivered orders for net GMV and refund rate. |

Final clean **DELIVERED** orders (all 16 weeks): **316,981**.

---

## M2 — Unit Economics (Since Launch: 28 Sep – 22 Nov 2026)
Formula: `Net Revenue = 0.22 × (GMV − discount) + delivery_fee`  
`CM = Net Revenue − rider_cost − ₹7 packaging − fixed night store cost (₹2,300/store/night)`

* **Night (00:00–04:00 IST):** 29,343 orders | AOV ₹475.08 | Rider cost ₹58/order | Fixed store cost ₹2,060,800 (16 stores × 56 nights) | **CM/order: -₹21.52**
* **Day (04:00–00:00 IST):** 144,383 orders | AOV ₹575.30 | Rider cost ₹34–₹42/order | **CM/order: +₹97.17**
* **Night CM/order by City:** Bengaluru **-₹1.77** | Mumbai **-₹9.41** | Gurugram **-₹50.65** | Hyderabad **-₹52.14**

---

## M3 — The 12 Business Questions (Queries in `sql/02_questions_1_to_12.sql`)

| # | Question | Verified Answer |
|---|---|---|
| 1 | Delivered orders after cleaning (all 16 weeks) | **316,981** |
| 2 | Net GMV by city since launch (ranked) | 1. Bengaluru **₹32,123,771.74** · 2. Mumbai **₹29,164,027.49** · 3. Gurugram **₹17,017,372.66** · 4. Hyderabad **₹16,815,852.52** |
| 3 | Night order share since launch (%) | **16.89%** (29,343 / 173,726) |
| 4 | AOV (GMV) Night vs Day since launch | Night **₹475.08** · Day **₹575.30** |
| 5 | On-time % Night vs Day since launch | Night **80.31%** · Day **66.58%** |
| 6 | Contribution margin/order Night vs Day | Night **-₹21.52** · Day **+₹97.17** |
| 7 | Most negative CM/night order city | **Hyderabad (-₹52.14)** |
| 8 | Night repeat rate (2+ night orders) | **85.72%** (7,687 / 8,968) |
| 9 | Refund rate (refunded GMV % of GMV) | Night **2.72%** · Day **1.81%** |
| 10 | Duplicate order rows removed | **3,702** |
| 11 | Raw rows stamped in UTC | **102,224** |
| 12 | Experiment: night orders/user & % lift | Free Delivery **0.7467** (n=21,098) vs Control **0.6501** (n=20,902) · Lift **+14.85%** |

---

## M4 — Experiment Readout (Free Delivery vs Control)
* **Randomisation Checks:** SRM passed (`21,098` vs `20,902`, $\chi^2 = 0.9147, p = 0.3389$). City balance passed ($\chi^2 = 2.4062, p = 0.4925$).
* **Treatment Effects (Welch's t-test, 95% CI):**
  * **Conversion rate:** `21.53%` vs `21.18%` (`+1.67%`, $p = 0.377$, not significant)
  * **Night orders / user:** `0.7467` vs `0.6501` (`+14.85%`, 95% CI `[+0.0670, +0.1262]`, $p = 1.66 \times 10^{-10}$)
  * **Order AOV (GMV):** `₹475.54` vs `₹474.54` (`+0.21%`, $p = 0.707$, not significant)
  * **Night CM / user (pre-store):** `₹27.82` vs `₹40.30` (**-30.96%**, 95% CI `[-₹14.16, -₹10.80]`, $p = 5.50 \times 10^{-48}$)
* **Novelty Decay:** Lift dropped monotonically from **+36.57% (Wk 9)** → **+27.19% (Wk 10)** → **+12.05% (Wk 11)** → **-0.03% (Wk 16)**. Charts saved in `reports/figures/novelty_decay.png`.

---

## Bonus Analysis (+30 pts)
1. **Halo Effect:** Night buyers averaged **3.439 day orders** post-launch vs **3.437** for non-night buyers — no evidence of a daytime halo.
2. **4-Week Night Demand Forecast:** Linear trend saved in `reports/figures/night_demand_forecast.png`.
3. **Interactive "Ask the Data" Chat & Profit-Path Simulator:** Live inside the Streamlit dashboard (`https://zippto-night-owl-zt8uq8fpex7nyaa7r7vx4s.streamlit.app`).

---

## M7 — AI Judgment
* **Where AI helped:** Rapidly scaffolding the DuckDB SQL pipeline, statistical Welch t-tests, Plotly/Streamlit dashboard layout, and CFO memo structure.
* **How I checked it:** Independently cross-verified all 12 Q&A numbers between Python (`pandas`) and DuckDB SQL, inspected raw edge cases (`city` strings, `created_at` formats, `-R` refund links), and ran SRM + week-over-week novelty checks instead of trusting the headline p-value.
* **One real mistake caught:** A naive `drop_duplicates()` on raw rows caught only **1,133** exact duplicates, missing **2,569** cross-system duplicates whose timestamps or city spellings differed (`source_system = 'legacy_pos'` vs `'app'`). Normalizing first and deduplicating on `(order_id, status)` caught all **3,702** duplicates. Also, DuckDB's `read_csv_auto` initially inferred `created_at` as `TIMESTAMP WITH TIME ZONE`, breaking `strptime()`; explicitly forcing `types={'created_at': 'VARCHAR'}` fixed both UTC conversion and the Q11 count.