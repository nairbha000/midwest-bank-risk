-- 08: Sharp quarterly deposit drops. LAG compares each quarter with the
-- one before; a drop of 10%+ in a single quarter is flagged.
WITH qoq AS (
    SELECT cert, name, state, qtr, dep,
           LAG(dep) OVER (PARTITION BY cert ORDER BY qtr) AS prev_dep
    FROM panel
)
SELECT
    CAST(year(qtr) AS VARCHAR) || '-Q' || CAST(quarter(qtr) AS VARCHAR) AS quarter,
    COUNT(*) FILTER (WHERE prev_dep IS NOT NULL)            AS banks,
    COUNT(*) FILTER (WHERE (dep - prev_dep) * 1.0 / prev_dep <= -0.10) AS banks_down_10pct_plus,
    ROUND(MEDIAN((dep - prev_dep) * 100.0 / prev_dep), 2)   AS median_qoq_change_pct
FROM qoq
WHERE prev_dep IS NOT NULL
GROUP BY qtr
ORDER BY qtr;
