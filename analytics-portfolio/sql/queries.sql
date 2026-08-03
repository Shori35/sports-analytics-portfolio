-- queries.sql — analytical SQL showcase over the sports warehouse (PostgreSQL).
-- Demonstrates CTEs, window functions (RANK / LAG / PERCENT_RANK / moving averages),
-- conditional aggregation and cross-table joins. Run with 02_run_queries.py (prints each).

-- ============================================================================
-- Q1. Luckiest hitters per season: rank by wOBA minus xwOBA (regression signal)
--     Window: RANK() OVER (PARTITION BY year ORDER BY ...)
-- ============================================================================
SELECT year, player, pa, woba, xwoba, woba_minus_xwoba AS luck,
       RANK() OVER (PARTITION BY year ORDER BY woba_minus_xwoba DESC) AS luck_rank
FROM   sports.mlb_hitter_seasons
WHERE  pa >= 300 AND year = 2025
ORDER  BY luck DESC
LIMIT  10;

-- ============================================================================
-- Q2. Does over-performance regress? Compare a hitter's "luck" in year N to their
--     ACTUAL wOBA change into year N+1 (LAG/LEAD across seasons per player).
-- ============================================================================
WITH seq AS (
    SELECT player_id, player, year, woba, xwoba, woba_minus_xwoba AS luck,
           LEAD(woba)  OVER (PARTITION BY player_id ORDER BY year) AS woba_next,
           LEAD(year)  OVER (PARTITION BY player_id ORDER BY year) AS year_next
    FROM   sports.mlb_hitter_seasons
    WHERE  pa >= 300
)
SELECT CASE WHEN luck >  0.015 THEN '1_lucky (>+15)'
            WHEN luck < -0.015 THEN '3_unlucky (<-15)'
            ELSE '2_neutral' END          AS luck_bucket,
       COUNT(*)                            AS n,
       ROUND(AVG(luck)::numeric, 3)        AS avg_luck,
       ROUND(AVG(woba_next - woba)::numeric, 3) AS avg_next_year_woba_change
FROM   seq
WHERE  woba_next IS NOT NULL AND year_next = year + 1
GROUP  BY luck_bucket
ORDER  BY luck_bucket;
-- Expect: lucky hitters decline next year, unlucky ones rise -> regression to the mean.

-- ============================================================================
-- Q3. Best defenders by position, with percentile WITHIN position
--     Window: PERCENT_RANK() OVER (PARTITION BY position ...)
-- ============================================================================
SELECT player, team, position, oaa, runs_prevented,
       ROUND((PERCENT_RANK() OVER (PARTITION BY position ORDER BY oaa))::numeric, 2) AS pos_pctile
FROM   sports.mlb_fielding_oaa
WHERE  oaa >= 8
ORDER  BY oaa DESC
LIMIT  12;

-- ============================================================================
-- Q4. NBA aging curve in SQL: average per-36 production & efficiency by age
--     (cross-sectional; the delta-method version lives in the Python module)
-- ============================================================================
SELECT age,
       COUNT(*)                        AS player_seasons,
       ROUND(AVG(pts36), 2)            AS avg_pts36,
       ROUND(AVG(ts_pct), 1)           AS avg_ts_pct
FROM   sports.nba_player_seasons
WHERE  min >= 1000
GROUP  BY age
HAVING COUNT(*) >= 20
ORDER  BY age;

-- ============================================================================
-- Q5. NFL QB value x accuracy quadrants vs league average (CTE + CASE)
-- ============================================================================
WITH lg AS (
    SELECT AVG(epa_per_db) AS avg_epa, AVG(cpoe) AS avg_cpoe
    FROM   sports.nfl_qb_2025 WHERE dropbacks >= 250
)
SELECT q.player, q.team, q.dropbacks,
       ROUND(q.epa_per_db, 3) AS epa_db, ROUND(q.cpoe, 1) AS cpoe,
       CASE WHEN q.epa_per_db >= lg.avg_epa AND q.cpoe >= lg.avg_cpoe THEN 'elite'
            WHEN q.epa_per_db >= lg.avg_epa AND q.cpoe <  lg.avg_cpoe THEN 'value_beyond_accuracy'
            WHEN q.epa_per_db <  lg.avg_epa AND q.cpoe >= lg.avg_cpoe THEN 'accurate_limited'
            ELSE 'struggling' END AS quadrant
FROM   sports.nfl_qb_2025 q CROSS JOIN lg
WHERE  q.dropbacks >= 250
ORDER  BY q.epa_per_db DESC;

-- ============================================================================
-- Q6. Clutch reputation vs reality: who elevates / shrinks the most
-- ============================================================================
(SELECT 'elevates' AS kind, player, team, clutch_fga, clutch_ts, overall_ts, ts_delta
 FROM sports.nba_clutch WHERE clutch_fga >= 40 ORDER BY ts_delta DESC LIMIT 5)
UNION ALL
(SELECT 'shrinks' AS kind, player, team, clutch_fga, clutch_ts, overall_ts, ts_delta
 FROM sports.nba_clutch WHERE clutch_fga >= 40 ORDER BY ts_delta ASC LIMIT 5);

-- ============================================================================
-- Q7. 3-year moving average of a hitter's xwOBA (skill trend)
--     Window frame: AVG(...) OVER (... ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
--     Subject = the best 2025 xwOBA hitter AMONG those with >=5 seasons on record.
-- ============================================================================
WITH veterans AS (
    SELECT player_id FROM sports.mlb_hitter_seasons
    GROUP BY player_id HAVING COUNT(*) >= 5
),
pick AS (
    SELECT h.player_id
    FROM   sports.mlb_hitter_seasons h JOIN veterans v USING (player_id)
    WHERE  h.year = 2025
    ORDER  BY h.xwoba DESC
    LIMIT  1
)
SELECT h.player, h.year, h.xwoba,
       ROUND(AVG(h.xwoba) OVER (ORDER BY h.year
                                ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 3) AS xwoba_3yr_avg
FROM   sports.mlb_hitter_seasons h JOIN pick USING (player_id)
ORDER  BY h.year;

-- ============================================================================
-- Q8. Portfolio catalog: analyses per sport, with signature count
-- ============================================================================
SELECT sport,
       COUNT(*)                         AS n_analyses,
       SUM(is_signature)                AS signature_projects,
       STRING_AGG(analysis, ' | ' ORDER BY analysis_id) FILTER (WHERE is_signature = 1) AS signatures
FROM   sports.dim_analyses
GROUP  BY sport
ORDER  BY n_analyses DESC;
