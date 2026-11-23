-- 02: Clean bank-quarter panel with the ratios used everywhere else.
-- FDIC reports dollars in thousands.
CREATE OR REPLACE TABLE panel AS
SELECT
    f.cert,
    COALESCE(i.name, 'FDIC cert ' || f.cert) AS name,
    i.city,
    f.stalp                                        AS state,
    strptime(f.repdte, '%Y%m%d')::DATE             AS qtr,
    f.asset, f.dep, f.lnlsnet AS loans, f.sc AS securities, f.chbal AS cash, f.eq AS equity,
    f.nimy                                         AS nim_pct,
    f.roa                                          AS roa_pct,
    f.roe                                          AS roe_pct,
    f.chbal * 100.0 / f.asset                      AS cash_pct_assets,
    f.sc    * 100.0 / f.asset                      AS securities_pct_assets,
    f.eq    * 100.0 / f.asset                      AS equity_pct_assets,
    f.lnlsnet * 100.0 / NULLIF(f.dep, 0)           AS loan_to_deposit_pct,
    CASE WHEN f.asset >= 10000000 THEN '4. $10B+'
         WHEN f.asset >=  1000000 THEN '3. $1B-$10B'
         WHEN f.asset >=   250000 THEN '2. $250M-$1B'
         ELSE                          '1. Under $250M' END AS size_tier
FROM fin f
LEFT JOIN inst i USING (cert);
