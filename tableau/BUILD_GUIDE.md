# Building the Tableau Public dashboard

Three files in this folder feed the dashboard:

| File | Grain | Use it for |
|---|---|---|
| `bank_risk_scorecard.csv` | One row per bank (2026 Q2) | Map, top-15 table, score distribution |
| `state_trends.csv` | One row per state per quarter | Trend lines |
| `bank_quarter_panel.csv` | One row per bank per quarter | Drill-down on a single bank |

## Sheet 1: Risk map
1. Connect to `bank_risk_scorecard.csv`.
2. Drag **City** and **State** to Detail. In Edit Locations, set Country = United States.
3. Color by **Risk Score** (orange-blue diverging, reversed so high = orange). Size by **Assets Mm**.
4. Tooltip: Name, Cash Pct, Securities Pct, Equity Pct, Deposits Vs 2022 Peak Pct.

## Sheet 2: Top 15 table
1. Same source. Filter **Risk Rank** ≤ 15.
2. Rows: Risk Rank, Name, State. Columns (text): Cash Pct, Securities Pct, Loan To Deposit Pct, Equity Pct, Deposits Vs 2022 Peak Pct, Risk Score.

## Sheet 3: Margins through the rate cycle
1. Connect to `state_trends.csv`.
2. Columns: **Qtr** (continuous, exact date). Rows: **Median Nim Pct**. Color: **State**.
3. Add a reference line at 2023-03-31 labeled "SVB failure".

## Sheet 4: Deposits
1. Same source. Rows: **Total Deposits Bn**. Color: State.
2. Note in the caption that BMO's Bank of the West deal adds ~$90B to Illinois in 2023 Q1.

## Dashboard
- Title: "Which Midwest banks are most exposed after the rate shock?"
- Layout: map (left, large), top-15 table (right), two trend lines underneath.
- Add a State filter that applies to all sheets using related sources.
- Publish to Tableau Public, then paste the link into the README and your resume.
