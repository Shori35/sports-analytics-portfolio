# -*- coding: utf-8 -*-
"""db.py — connection helper. Reads DATABASE_URL from the environment or sql/.env (gitignored).
Never hard-code credentials; the .env file stays out of git."""
import os


def _load_env():
    here = os.path.dirname(os.path.abspath(__file__))
    envp = os.path.join(here, ".env")
    if os.path.exists(envp):
        for line in open(envp, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def database_url():
    _load_env()
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit(
            "DATABASE_URL yok. sql/.env dosyasi olusturun (bkz. sql/.env.example):\n"
            "  DATABASE_URL=postgresql+psycopg2://postgres:SIFRE@localhost:5432/sports_analytics")
    return url
