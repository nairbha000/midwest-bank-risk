"""Data checks that run on every push (same idea as the Brent project's CI)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import run_analysis as ra

con = ra.connect(":memory:")
con.execute(ra.sql("02_panel.sql"))


def q(s):
    return con.execute(s).fetchall()[0][0]


def test_no_duplicate_bank_quarters():
    assert q("SELECT COUNT(*) - COUNT(DISTINCT id) FROM fin") == 0


def test_assets_positive():
    assert q("SELECT COUNT(*) FROM fin WHERE asset <= 0 OR asset IS NULL") == 0


def test_balance_sheet_sane():
    # equity can't exceed assets; domestic deposits can't exceed total deposits
    assert q("SELECT COUNT(*) FROM fin WHERE eq > asset OR depdom > dep") == 0


def test_22_quarters():
    assert q("SELECT COUNT(DISTINCT repdte) FROM fin") == 22


def test_every_panel_row_named():
    assert q("SELECT COUNT(*) FROM panel WHERE name IS NULL") == 0


def test_ratios_in_range():
    assert q("SELECT COUNT(*) FROM panel WHERE cash_pct_assets < 0 OR cash_pct_assets > 100 "
             "OR securities_pct_assets < 0 OR securities_pct_assets > 100") == 0


def test_risk_score_between_0_and_1():
    con.execute("CREATE OR REPLACE TABLE deposit_flight AS " + ra.sql("04_deposit_flight.sql").split("\n", 3)[3])
    con.execute(ra.sql("09_risk_score.sql"))
    assert q("SELECT COUNT(*) FROM risk_score WHERE risk_score < 0 OR risk_score > 1") == 0
