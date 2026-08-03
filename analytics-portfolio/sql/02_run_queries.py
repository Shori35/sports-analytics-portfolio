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
# split on the banner comments so each labelled query runs separately
blocks = re.split(r"\n-- =+\n", sql)
for blk in blocks:
    lines = [l for l in blk.splitlines() if l.strip()]
    if not lines:
        continue
    title = next((l.lstrip("- ").strip() for l in lines if l.strip().startswith("-- Q")), None)
    stmt = "\n".join(l for l in blk.splitlines() if not l.strip().startswith("--")).strip().rstrip(";")
    if not stmt:
        continue
    print("\n" + "=" * 90)
    if title:
        print(title)
    print("=" * 90)
    try:
        print(pd.read_sql(stmt + ";", eng).to_string(index=False))
    except Exception as e:
        print("ERROR:", type(e).__name__, e)
eng.dispose()
