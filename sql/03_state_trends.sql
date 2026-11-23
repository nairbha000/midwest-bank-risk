-- 03: How did each state's banking system change, quarter by quarter?
-- Totals are summed; ratios use the median bank so a few giants don't dominate.
SELECT
    state,
    qtr,
    COUNT(*)                                   AS banks,
    ROUND(SUM(asset) / 1e6, 1)                 AS total_assets_bn,
    ROUND(SUM(dep)   / 1e6, 1)                 AS total_deposits_bn,
    ROUND(MEDIAN(nim_pct), 2)                  AS median_nim_pct,
    ROUND(MEDIAN(roa_pct), 2)                  AS median_roa_pct,
    ROUND(MEDIAN(securities_pct_assets), 1)    AS median_securities_pct,
    ROUND(MEDIAN(cash_pct_assets), 1)          AS median_cash_pct
FROM panel
GROUP BY state, qtr
ORDER BY state, qtr;
