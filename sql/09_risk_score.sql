-- 09: Composite liquidity and rate-risk score for every bank today.
-- Each factor is turned into a percentile (0 = safest, 1 = riskiest),
-- then averaged with equal weights. Higher score = more exposed.
CREATE OR REPLACE TABLE risk_score AS
WITH latest AS (
    SELECT p.*, d.peak_to_latest_pct
    FROM panel p
    JOIN deposit_flight d USING (cert)
    WHERE p.qtr = (SELECT MAX(qtr) FROM panel)
),
nim_2021 AS (
    SELECT cert, nim_pct AS nim_2021 FROM panel WHERE qtr = DATE '2021-12-31'
),
scored AS (
    SELECT
        l.*,
        l.nim_pct - n.nim_2021 AS nim_change_pts,
        PERCENT_RANK() OVER (ORDER BY l.cash_pct_assets DESC)       AS r_low_cash,
        PERCENT_RANK() OVER (ORDER BY l.securities_pct_assets)      AS r_high_securities,
        PERCENT_RANK() OVER (ORDER BY l.loan_to_deposit_pct)        AS r_high_ltd,
        PERCENT_RANK() OVER (ORDER BY l.equity_pct_assets DESC)     AS r_thin_equity,
        PERCENT_RANK() OVER (ORDER BY l.peak_to_latest_pct DESC)    AS r_deposit_loss,
        PERCENT_RANK() OVER (ORDER BY l.nim_pct - n.nim_2021 DESC)  AS r_nim_squeeze
    FROM latest l JOIN nim_2021 n USING (cert)
)
SELECT
    cert, name, city, state, size_tier,
    ROUND(asset / 1e3, 0)                    AS assets_mm,
    ROUND(cash_pct_assets, 1)                AS cash_pct,
    ROUND(securities_pct_assets, 1)          AS securities_pct,
    ROUND(loan_to_deposit_pct, 1)            AS loan_to_deposit_pct,
    ROUND(equity_pct_assets, 1)              AS equity_pct,
    peak_to_latest_pct                       AS deposits_vs_2022_peak_pct,
    ROUND(nim_change_pts, 2)                 AS nim_change_pts,
    ROUND((r_low_cash + r_high_securities + r_high_ltd + r_thin_equity + r_deposit_loss + r_nim_squeeze) / 6, 3)
                                             AS risk_score,
    RANK() OVER (ORDER BY (r_low_cash + r_high_securities + r_high_ltd + r_thin_equity + r_deposit_loss + r_nim_squeeze) DESC)
                                             AS risk_rank
FROM scored;
