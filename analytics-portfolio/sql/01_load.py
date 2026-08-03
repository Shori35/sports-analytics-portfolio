# -*- coding: utf-8 -*-
"""
01_load.py — ETL: create the `sports_analytics` database (if needed), (re)build the schema
from schema.sql, and load every mart in warehouse/marts/ into PostgreSQL.

Prereq: sql/.env with DATABASE_URL (see .env.example). Run: python sql/01_load.py
"""
import os, re
import pandas as pd
from sqlalchemy import create_engine, text
from db import database_url

HERE = os.path.dirname(os.path.abspath(__file__))
MARTS = os.path.join(HERE, "..", "warehouse", "marts")
URL = database_url()

# tables to load: mart file name -> fully-qualified table
TABLES = ["dim_analyses", "mlb_hitter_seasons", "nba_player_seasons",
          "nfl_qb_2025", "mlb_fielding_oaa", "nba_clutch"]


def ensure_database():
    """Create the target DB by connecting to the server's default 'postgres' database."""
    m = re.search(r"/([^/?]+)(\?|$)", URL)
    dbname = m.group(1)
    admin_url = URL.replace("/" + dbname, "/postgres")
    admin = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        exists = c.execute(text("SELECT 1 FROM pg_database WHERE datname=:n"), {"n": dbname}).scalar()
        if not exists:
            c.execute(text(f'CREATE DATABASE "{dbname}"'))
            print(f"Created database {dbname}")
        else:
            print(f"Database {dbname} already exists")
    admin.dispose()


def main():
    ensure_database()
    eng = create_engine(URL)
    # (re)build schema + tables
    with eng.begin() as c:
        c.execute(text(open(os.path.join(HERE, "schema.sql"), encoding="utf-8").read()))
    print("Schema built from schema.sql")
    # load marts (append into the pre-created tables)
    for t in TABLES:
        df = pd.read_csv(os.path.join(MARTS, t + ".csv"))
        df.to_sql(t, eng, schema="sports", if_exists="append", index=False, method="multi", chunksize=1000)
        print(f"  loaded sports.{t:24s} {len(df):5d} rows")
    with eng.connect() as c:
        n = c.execute(text("SELECT COUNT(*) FROM sports.mlb_hitter_seasons")).scalar()
    print(f"Done. Sanity check: sports.mlb_hitter_seasons has {n} rows.")
    eng.dispose()


if __name__ == "__main__":
    main()
