-- 10: The 15 most exposed banks, plus each bank's rank within its own
-- state and size tier, so a small rural bank is compared with its peers.
SELECT
    risk_rank, name, city, state, size_tier, assets_mm,
    cash_pct, securities_pct, loan_to_deposit_pct, equity_pct,
    deposits_vs_2022_peak_pct, nim_change_pts, risk_score,
    RANK() OVER (PARTITION BY state, size_tier ORDER BY risk_score DESC) AS rank_in_state_tier,
    COUNT(*) OVER (PARTITION BY state, size_tier)                        AS peers_in_state_tier
FROM risk_score
QUALIFY risk_rank <= 15
ORDER BY risk_rank;
