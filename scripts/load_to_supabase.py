"""Memuat dataset dashboard ke database PostgreSQL (mis. Supabase) agar dapat dibaca Metabase.

Pemakaian (dari folder submission):
    # macOS/Linux
    export DATABASE_URL="postgresql://postgres.xxxx:PASSWORD@aws-0-xx.pooler.supabase.com:5432/postgres"
    # Windows PowerShell
    $env:DATABASE_URL="postgresql://postgres.xxxx:PASSWORD@aws-0-xx.pooler.supabase.com:5432/postgres"
    python scripts/load_to_supabase.py
"""
import os
import sys

import pandas as pd
from sqlalchemy import create_engine, text

url = os.environ.get("DATABASE_URL")
if not url:
    sys.exit("Set dulu environment variable DATABASE_URL (lihat docstring).")
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql://", 1)

engine = create_engine(url)
tables = {"students": "data/students_dashboard.csv", "enrolled_risk": "data/enrolled_risk_scores.csv"}

for table, path in tables.items():
    df = pd.read_csv(path)
    df.to_sql(table, engine, if_exists="replace", index=False)
    with engine.connect() as conn:
        n = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
    print(f"Tabel '{table}': {len(df)} baris dikirim, {n} baris terbaca di database.")
