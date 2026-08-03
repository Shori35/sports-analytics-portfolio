# -*- coding: utf-8 -*-
"""
02_run_queries.py — run each statement in queries.sql and print the result as a table.
Makes the SQL layer reproducible/verifiable. Run: python sql/02_run_queries.py
"""
import os, re
import pandas as pd
from sqlalchemy import create_engine
from db import database_url

pd.set_option("display.width", 180); pd.set_option("display.max_columns", 30)
HERE = os.path.dirname(os.path.abspath(__file__))
eng = create_engine(database_url())

sql = open(os.path.join(HERE, "queries.sql"), encoding="utf-8").read()
# split on each "-- Qn. <title>" header; keep the title, drop other comment lines
parts = re.split(r"-- (Q\d+\..*)", sql)
for i in range(1, len(parts), 2):
    title = parts[i].strip()
    body = parts[i + 1] if i + 1 < len(parts) else ""
    stmt = "\n".join(l for l in body.splitlines() if not l.strip().startswith("--")).strip().rstrip(";")
    if not stmt:
        continue
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)
    try:
        print(pd.read_sql(stmt + ";", eng).to_string(index=False))
    except Exception as e:
        print("ERROR:", type(e).__name__, e)
eng.dispose()
