-- 06: Did banks that loaded up on securities in the 2021 low-rate
-- environment lose more deposits later? Bucket banks by their 2021 Q4
-- securities share (quartiles) and compare deposit outcomes.
WITH base AS (
    SELECT cert, securities_pct_assets AS sec_2021
    FROM panel WHERE qtr = DATE '2021-12-31'
),
flight AS (
    SELECT cert, peak_to_trough_pct FROM deposit_flight
),
bucketed AS (
    SELECT b.cert, b.sec_2021, f.peak_to_trough_pct,
           NTILE(4) OVER (ORDER BY b.sec_2021) AS sec_quartile
    FROM base b JOIN flight f USING (cert)
)
SELECT
    sec_quartile,
    COUNT(*)                                   AS banks,
    ROUND(MIN(sec_2021), 1)                    AS min_securities_pct,
    ROUND(MAX(sec_2021), 1)                    AS max_securities_pct,
    ROUND(MEDIAN(peak_to_trough_pct), 1)       AS median_deposit_drawdown_pct,
    ROUND(AVG(CASE WHEN peak_to_trough_pct <= -15 THEN 1 ELSE 0 END) * 100, 1)
                                               AS pct_banks_losing_15pct_plus
FROM bucketed
GROUP BY sec_quartile
ORDER BY sec_quartile;
