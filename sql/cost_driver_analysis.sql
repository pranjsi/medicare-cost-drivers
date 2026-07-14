-- Medicare Geographic Variation: cost-driver analysis
-- Engine: DuckDB (reads the cleaned CSVs directly)
-- Standardized payments exclude Medicare's geographic price adjustments,
-- so the variation analyzed here reflects utilization and care mix.

-- ---------------------------------------------------------------
-- Q1. How wide is state-level variation in the latest year?
-- ---------------------------------------------------------------
-- name: q1_state_spread
WITH latest AS (
    SELECT max(year) AS yr FROM read_csv_auto('data/clean/state_profile.csv')
)
SELECT
    year,
    round(min(total_stdzd_pymt_pc), 0)                          AS min_pc,
    round(max(total_stdzd_pymt_pc), 0)                          AS max_pc,
    round(max(total_stdzd_pymt_pc) / min(total_stdzd_pymt_pc), 2) AS max_min_ratio,
    round(quantile_cont(total_stdzd_pymt_pc, 0.5), 0)           AS median_pc
FROM read_csv_auto('data/clean/state_profile.csv'), latest
WHERE year = latest.yr
GROUP BY year;

-- ---------------------------------------------------------------
-- Q2. Top and bottom five states by standardized per-capita spend
-- ---------------------------------------------------------------
-- name: q2_top_bottom_states
WITH latest AS (
    SELECT max(year) AS yr FROM read_csv_auto('data/clean/state_profile.csv')
),
ranked AS (
    SELECT
        state,
        total_stdzd_pymt_pc,
        pct_dual_eligible,
        avg_age,
        ip_stays_per_1000,
        er_visits_per_1000,
        rank() OVER (ORDER BY total_stdzd_pymt_pc DESC) AS spend_rank
    FROM read_csv_auto('data/clean/state_profile.csv'), latest
    WHERE year = latest.yr
)
SELECT * FROM ranked
WHERE spend_rank <= 5 OR spend_rank > (SELECT count(*) - 5 FROM ranked)
ORDER BY spend_rank;

-- ---------------------------------------------------------------
-- Q3. Which service categories drive the gap between the highest-
--     and lowest-spending states? (decomposition of the difference)
-- ---------------------------------------------------------------
-- name: q3_gap_decomposition
WITH latest AS (
    SELECT max(year) AS yr FROM read_csv_auto('data/clean/state_spending_long.csv')
),
extremes AS (
    SELECT
        max_by(state, total_stdzd_pymt_pc) AS hi_state,
        min_by(state, total_stdzd_pymt_pc) AS lo_state
    FROM read_csv_auto('data/clean/state_profile.csv'), latest
    WHERE year = latest.yr
),
by_cat AS (
    SELECT
        s.service_category,
        max(CASE WHEN s.state = e.hi_state THEN s.stdzd_pymt_pc END) AS hi_pc,
        max(CASE WHEN s.state = e.lo_state THEN s.stdzd_pymt_pc END) AS lo_pc
    FROM read_csv_auto('data/clean/state_spending_long.csv') s, extremes e, latest
    WHERE s.year = latest.yr AND s.state IN (e.hi_state, e.lo_state)
    GROUP BY s.service_category
)
SELECT
    service_category,
    round(hi_pc, 0)          AS high_state_pc,
    round(lo_pc, 0)          AS low_state_pc,
    round(hi_pc - lo_pc, 0)  AS gap_contribution,
    round(100.0 * (hi_pc - lo_pc) / sum(hi_pc - lo_pc) OVER (), 1) AS pct_of_total_gap
FROM by_cat
ORDER BY gap_contribution DESC;

-- ---------------------------------------------------------------
-- Q4. National spending growth by category, first vs latest year
-- ---------------------------------------------------------------
-- name: q4_category_growth
WITH bounds AS (
    SELECT min(year) AS y0, max(year) AS y1
    FROM read_csv_auto('data/clean/state_spending_long.csv')
),
cat_year AS (
    SELECT service_category, year, avg(stdzd_pymt_pc) AS avg_pc
    FROM read_csv_auto('data/clean/state_spending_long.csv')
    GROUP BY service_category, year
)
SELECT
    c.service_category,
    round(max(CASE WHEN c.year = b.y0 THEN c.avg_pc END), 0) AS pc_start,
    round(max(CASE WHEN c.year = b.y1 THEN c.avg_pc END), 0) AS pc_end,
    round(100.0 * (max(CASE WHEN c.year = b.y1 THEN c.avg_pc END)
                 - max(CASE WHEN c.year = b.y0 THEN c.avg_pc END))
                 / nullif(max(CASE WHEN c.year = b.y0 THEN c.avg_pc END), 0), 1)
        AS pct_change
FROM cat_year c, bounds b
GROUP BY c.service_category
ORDER BY pct_change DESC;

-- ---------------------------------------------------------------
-- Q5. Does dual-eligible share track spending? (state quartiles)
-- ---------------------------------------------------------------
-- name: q5_dual_eligible_quartiles
WITH latest AS (
    SELECT max(year) AS yr FROM read_csv_auto('data/clean/state_profile.csv')
),
q AS (
    SELECT
        state,
        total_stdzd_pymt_pc,
        pct_dual_eligible,
        ntile(4) OVER (ORDER BY pct_dual_eligible) AS dual_quartile
    FROM read_csv_auto('data/clean/state_profile.csv'), latest
    WHERE year = latest.yr AND pct_dual_eligible IS NOT NULL
)
SELECT
    dual_quartile,
    count(*)                                   AS states,
    round(avg(pct_dual_eligible) * 100, 1)     AS avg_dual_pct,
    round(avg(total_stdzd_pymt_pc), 0)         AS avg_stdzd_pymt_pc
FROM q
GROUP BY dual_quartile
ORDER BY dual_quartile;

-- ---------------------------------------------------------------
-- Q6. COVID-era dip and recovery in national per-capita spending
-- ---------------------------------------------------------------
-- name: q6_covid_trend
SELECT
    year,
    round(total_stdzd_pymt_pc, 0) AS total_stdzd_pymt_pc,
    round(100.0 * (total_stdzd_pymt_pc / lag(total_stdzd_pymt_pc) OVER (ORDER BY year) - 1), 1)
        AS yoy_pct_change
FROM read_csv_auto('data/clean/national_trend.csv')
ORDER BY year;
