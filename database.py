import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("customers.db")
SAMPLE_CUSTOMERS = [
    ("ABCDE1234F", "Rahul Sharma", "14/05/2002"),
    ("FGHIJ5678K", "Priya Verma", "09/11/1998"),
    ("LMNOP9012Q", "Arjun Mehta", "22/01/1995"),
    ("RSTUV3456W", "Ananya Iyer", "30/07/2000"),
]


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS customers (
                     pan TEXT PRIMARY KEY, name TEXT NOT NULL, dob TEXT NOT NULL)""")
        conn.executemany("INSERT OR IGNORE INTO customers (pan, name, dob) VALUES (?, ?, ?)",
                         SAMPLE_CUSTOMERS)


def fetch_customer(pan: str):
    normalized_pan = (pan or "").upper().replace(" ", "")
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT pan, name, dob FROM customers WHERE pan = ?", (normalized_pan,)).fetchone()
    return dict(row) if row else None
