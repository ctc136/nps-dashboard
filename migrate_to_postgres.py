import os
import sqlite3
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

load_dotenv(override=True)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env")

# Read from SQLite
sqlite_conn = sqlite3.connect("nps.db")
sqlite_cursor = sqlite_conn.cursor()
sqlite_cursor.execute("SELECT park_name, year, recreation_visitors FROM visits")
rows = sqlite_cursor.fetchall()
sqlite_conn.close()

# Connect to Postgres and insert
pg_conn = psycopg2.connect(DATABASE_URL, connect_timeout=10, sslmode="require")
pg_cursor = pg_conn.cursor()

pg_cursor.execute("""
    CREATE TABLE IF NOT EXISTS visits (
        park_name TEXT,
        year INTEGER,
        recreation_visitors INTEGER
    )
""")

execute_values(
    pg_cursor,
    "INSERT INTO visits (park_name, year, recreation_visitors) VALUES %s",
    rows
)

pg_conn.commit()
pg_cursor.close()
pg_conn.close()

print(f"Inserted {len(rows)} rows into Postgres.")
