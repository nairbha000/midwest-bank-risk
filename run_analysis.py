"""Load FDIC call-report data into DuckDB, run every SQL file in sql/, and save results.

Usage: python run_analysis.py
Outputs: outputs/*.csv (query results), tableau/*.csv (dashboard extracts), bank_risk.duckdb
"""
from pathlib import Path
import duckdb

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs"
TAB = ROOT / "tableau"


def connect(db_path=ROOT / "bank_risk.duckdb"):
    con = duckdb.connect(str(db_path))
    files = sorted(str(p) for p in RAW.glob("fdic_[A-Z][A-Z].csv"))
    con.execute(f"""
        CREATE OR REPLACE TABLE fin AS
        SELECT CERT AS cert, ID AS id, STALP AS stalp, REPDTE AS repdte, ASSET AS asset, DEP AS dep,
               DEPDOM AS depdom, LNLSNET AS lnlsnet, SC AS sc, CHBAL AS chbal, EQ AS eq,
               NETINC AS netinc, NIMY AS nimy, ROA AS roa, ROE AS roe
        FROM read_csv({files}, header=true, types={{'REPDTE':'VARCHAR','ID':'VARCHAR'}})
    """)
    con.execute(f"""
        CREATE OR REPLACE TABLE inst AS
        SELECT CERT AS cert, NAME AS name, CITY AS city, STALP AS inst_state, ACTIVE AS active
        FROM read_csv('{RAW / "fdic_institutions.csv"}', header=true)
    """)
    return con


def sql(name):
    return (ROOT / "sql" / name).read_text()


def main():
    OUT.mkdir(exist_ok=True)
    TAB.mkdir(exist_ok=True)
    con = connect()
    results = {}

    results["01_data_quality"] = con.sql(sql("01_data_quality.sql")).df()
    con.execute(sql("02_panel.sql"))
    con.execute("CREATE OR REPLACE TABLE deposit_flight AS " + sql("04_deposit_flight.sql").split("\n", 3)[3])
    con.execute(sql("09_risk_score.sql"))

    for name in ["03_state_trends", "04_deposit_flight", "05_nim_cycle", "06_securities_vs_deposits",
                 "07_consolidation", "08_deposit_shocks", "10_top_risk_and_peers"]:
        results[name] = con.sql(sql(name + ".sql")).df()
    results["09_risk_score"] = con.sql("SELECT * FROM risk_score ORDER BY risk_rank").df()

    for name, df in results.items():
        df.to_csv(OUT / f"{name}.csv", index=False)

    # Tableau extracts: one tidy panel, one latest-quarter scorecard, one state trend table
    con.sql("SELECT * FROM panel ORDER BY state, name, qtr").df().to_csv(TAB / "bank_quarter_panel.csv", index=False)
    results["09_risk_score"].to_csv(TAB / "bank_risk_scorecard.csv", index=False)
    results["03_state_trends"].to_csv(TAB / "state_trends.csv", index=False)
    con.close()
    return results


if __name__ == "__main__":
    for name, df in main().items():
        print(f"\n== {name} ({len(df)} rows)")
        print(df.head(15).to_string(index=False))
