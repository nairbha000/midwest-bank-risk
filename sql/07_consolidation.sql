-- 07: Consolidation. Which banks stopped reporting (merged or closed)
-- between 2021 and today, and how did they look in 2021 versus survivors?
WITH last_seen AS (
    SELECT cert, MAX(qtr) AS last_qtr FROM panel GROUP BY cert
),
start AS (
    SELECT * FROM panel WHERE qtr = DATE '2021-03-31'
)
SELECT
    CASE WHEN l.last_qtr = (SELECT MAX(qtr) FROM panel) THEN 'Still reporting' ELSE 'Exited' END AS status,
    COUNT(*)                                 AS banks,
    ROUND(MEDIAN(s.asset) / 1e3, 0)          AS median_assets_mm_2021,
    ROUND(MEDIAN(s.roa_pct), 2)              AS median_roa_2021,
    ROUND(MEDIAN(s.equity_pct_assets), 1)    AS median_equity_pct_2021,
    ROUND(MEDIAN(s.loan_to_deposit_pct), 1)  AS median_ltd_2021
FROM start s JOIN last_seen l USING (cert)
GROUP BY 1
ORDER BY 1;
