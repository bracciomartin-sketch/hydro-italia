"""Create an empty HydroponicsDB.db (schema + plant reference data) next to this script.

Usage:  python database/init_db.py
"""
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("HYDRO_DB_PATH", os.path.join(HERE, "HydroponicsDB.db"))

if os.path.exists(DB_PATH):
    raise SystemExit(f"{DB_PATH} already exists, delete it first if you want a fresh database.")

with open(os.path.join(HERE, "init.sql"), encoding="utf-8") as f:
    sql = f.read()

conn = sqlite3.connect(DB_PATH)
conn.executescript(sql)
conn.close()
print(f"Database created at {DB_PATH}")
