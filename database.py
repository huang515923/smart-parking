import sqlite3
from datetime import datetime

DB_PATH = "parking.db"


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS active_vehicles (
                plate TEXT PRIMARY KEY,
                entry_time TEXT NOT NULL
            )
            """
        )
        conn.commit()


def normalize_plate(raw: str) -> str:
    return raw.strip().upper()


def is_parked(plate: str) -> bool:
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT 1 FROM active_vehicles WHERE plate = ?",
            (plate,),
        )
        return cur.fetchone() is not None


def add_vehicle(plate: str, entry_time: datetime):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO active_vehicles (plate, entry_time) VALUES (?, ?)",
            (plate, entry_time.isoformat()),
        )
        conn.commit()


def get_entry_time(plate: str):
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT entry_time FROM active_vehicles WHERE plate = ?",
            (plate,),
        )
        row = cur.fetchone()
        return datetime.fromisoformat(row[0]) if row else None


def remove_vehicle(plate: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM active_vehicles WHERE plate = ?", (plate,))
        conn.commit()


def get_all_active():
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT plate, entry_time FROM active_vehicles ORDER BY entry_time ASC"
        )
        return [(r[0], datetime.fromisoformat(r[1])) for r in cur.fetchall()]