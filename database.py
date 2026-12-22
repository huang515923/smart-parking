import csv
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
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS parking_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plate TEXT NOT NULL,
                entry_time TEXT,
                exit_time TEXT,
                hours INTEGER DEFAULT 0,
                fee INTEGER DEFAULT 0,
                status TEXT NOT NULL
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


def add_log(plate: str, entry_time, exit_time, hours: int, fee: int, status: str):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO parking_logs (plate, entry_time, exit_time, hours, fee, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                plate,
                entry_time.isoformat() if entry_time else None,
                exit_time.isoformat() if exit_time else None,
                hours,
                fee,
                status,
            ),
        )
        conn.commit()


def get_logs():
    with get_conn() as conn:
        cur = conn.execute(
            """
            SELECT plate, entry_time, exit_time, hours, fee, status
            FROM parking_logs
            ORDER BY id DESC
            """
        )
        return cur.fetchall()


def export_logs_csv(filepath: str):
    rows = get_logs()
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["車牌", "進場時間", "出場時間", "計費時數", "金額", "狀態"])
        writer.writerows(rows)