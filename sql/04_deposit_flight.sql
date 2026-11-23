-- 04: Deposit flight. For each bank still reporting today, compare its
-- peak deposits during the 2021-2022 cash glut with its lowest point in
-- 2023-2024 (after rates rose and SVB failed) and with today.
WITH peak AS (
    SELECT cert, MAX(dep) AS peak_dep
    FROM panel
    WHERE qtr BETWEEN DATE '2021-12-31' AND DATE '2022-12-31'
    GROUP BY cert
),
trough AS (
    SELECT cert, MIN(dep) AS trough_dep
    FROM panel
    WHERE qtr BETWEEN DATE '2023-01-01' AND DATE '2024-12-31'
    GROUP BY cert
),
latest AS (
    SELECT * FROM panel WHERE qtr = (SELECT MAX(qtr) FROM panel)
)
SELECT
    l.cert, l.name, l.city, l.state, l.size_tier,
    ROUND(p.peak_dep / 1e3, 1)                               AS peak_deposits_mm,
    ROUND(t.trough_dep / 1e3, 1)                             AS trough_deposits_mm,
    ROUND(l.dep / 1e3, 1)                                    AS latest_deposits_mm,
    ROUND((t.trough_dep - p.peak_dep) * 100.0 / p.peak_dep, 1) AS peak_to_trough_pct,
    ROUND((l.dep - p.peak_dep) * 100.0 / p.peak_dep, 1)        AS peak_to_latest_pct
FROM latest l
JOIN peak   p USING (cert)
JOIN trough t USING (cert)
ORDER BY peak_to_trough_pct;
