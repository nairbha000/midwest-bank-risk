-- 05: The rate cycle through net interest margin (NIM).
-- Median NIM by size tier at three points: before hikes, after the
-- fastest hikes (deposit costs catching up), and today.
SELECT
    size_tier,
    COUNT(DISTINCT cert) FILTER (WHERE qtr = DATE '2026-06-30')            AS banks_today,
    ROUND(MEDIAN(nim_pct) FILTER (WHERE qtr = DATE '2021-12-31'), 2)       AS nim_2021q4,
    ROUND(MEDIAN(nim_pct) FILTER (WHERE qtr = DATE '2023-12-31'), 2)       AS nim_2023q4,
    ROUND(MEDIAN(nim_pct) FILTER (WHERE qtr = DATE '2026-06-30'), 2)       AS nim_2026q2,
    ROUND(MEDIAN(nim_pct) FILTER (WHERE qtr = DATE '2026-06-30')
        - MEDIAN(nim_pct) FILTER (WHERE qtr = DATE '2021-12-31'), 2)       AS change_since_2021_pts
FROM panel
GROUP BY size_tier
ORDER BY size_tier;
