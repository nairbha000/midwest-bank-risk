# Midwest Bank Risk: SQL Analysis of FDIC Call Report Data

[![tests](https://github.com/nairbha000/midwest-bank-risk/actions/workflows/tests.yml/badge.svg)](https://github.com/nairbha000/midwest-bank-risk/actions/workflows/tests.yml) ![Python](https://img.shields.io/badge/python-3.11-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

Which Wisconsin, Minnesota and Illinois banks came out of the 2022–23 rate shock most exposed, and what happened to the region's banks along the way?

I loaded five years of FDIC quarterly call report data (858 banks, 22 quarters, 17,201 bank-quarters) into DuckDB and answered the question with ten SQL queries.

![Deposit shocks](charts/deposit_shocks.png)
![Net interest margin by size](charts/nim_by_size.png)

## What I found

1. **The SVB quarter was the worst for deposit runs.** In 2023 Q1, 20 banks lost 10% or more of their deposits in a single quarter, more than in any other quarter from 2021 to 2026 (`08_deposit_shocks.sql`).
2. **150 banks disappeared, about 1 in 6.** Of the 855 banks reporting in 2021 Q1, 150 had stopped reporting by 2026 Q2, mostly through mergers. They started out smaller than the survivors (median $149M vs. $232M in assets) and less profitable (median ROA 0.94% vs. 1.19%) (`07_consolidation.sql`).
3. **Higher rates eventually helped margins at every size.** Median net interest margin is higher today than in 2021 Q4 for every size tier. Banks with $250M–$1B in assets were the exception in the middle of the cycle: their margin was flat in 2023 (3.19% → 3.18%) while deposit costs caught up, before rising to 3.74% (`05_nim_cycle.sql`).
4. **Holding a lot of securities did not, by itself, predict deposit loss.** I split banks into quartiles by their 2021 securities share. Banks with the least and the most securities were both more likely to lose 15%+ of deposits (22% and 19% of banks) than the middle two quartiles (12–13%) (`06_securities_vs_deposits.sql`).
5. **A composite score flags the most exposed banks today.** Six measures, each converted to a percentile: low cash, high securities, high loan-to-deposit ratio, thin equity, deposits still below their 2022 peak, and margin squeeze. The top-ranked bank holds 1.8% of assets in cash, 6.0% equity, and deposits 33% below its 2022 peak (`09_risk_score.sql`, `10_top_risk_and_peers.sql`).

## How the SQL builds up

| File | What it does | SQL concepts |
|---|---|---|
| `01_data_quality.sql` | Checks duplicates, missing values, impossible balance sheets, unmatched names | `FILTER`, `UNION ALL`, `LEFT JOIN` |
| `02_panel.sql` | Clean bank-quarter table with ratios and size tiers | Joins, `CASE`, date parsing |
| `03_state_trends.sql` | State totals and median ratios by quarter | `GROUP BY`, `MEDIAN` |
| `04_deposit_flight.sql` | Peak (2021–22) → trough (2023–24) → today deposits per bank | CTEs, multi-join |
| `05_nim_cycle.sql` | Margin at three points in the rate cycle by size tier | Conditional aggregation |
| `06_securities_vs_deposits.sql` | Securities share quartiles vs. deposit drawdown | `NTILE` window function |
| `07_consolidation.sql` | Banks that exited vs. survivors | CTEs, subqueries |
| `08_deposit_shocks.sql` | Quarter-over-quarter deposit drops of 10%+ | `LAG` window function |
| `09_risk_score.sql` | Six-factor risk score and rank | `PERCENT_RANK`, `RANK` |
| `10_top_risk_and_peers.sql` | Top 15, plus rank within state and size tier | `PARTITION BY`, `QUALIFY` |

## Run it

```bash
pip install -r requirements.txt
python run_analysis.py      # runs every query, writes outputs/
python make_charts.py       # builds the charts in charts/
python -m pytest -q         # 7 data checks, also run by GitHub Actions on every push
```

## Data

FDIC BankFind Suite API, quarterly call report data, 2021 Q1 to 2026 Q2, for banks headquartered in WI, MN and IL. Dollar amounts are in thousands, as reported. Raw files are in `data/raw/`.

## Limitations

- **No uninsured deposit data.** The fields I pulled don't include uninsured deposits, which were central to SVB. Deposit outflows are used as the observed outcome instead.
- **No direct unrealized-loss measure.** Thin equity partly reflects unrealized securities losses, but the score doesn't separate them out.
- **Specialty banks are included.** Bankers' banks, trust banks and banks that grew through acquisitions behave differently from community banks. Read their results with that in mind.
- **One merger moves the Illinois totals.** BMO's acquisition of Bank of the West added about $90B of assets to the Illinois total in 2023 Q1.
- **The score measures exposure, not failure.** It ranks banks on six public ratios relative to their peers. It is not a prediction that any bank will fail.
