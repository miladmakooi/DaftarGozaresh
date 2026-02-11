# db.py
import os
import sqlite3
import shutil
from utils import DATABASE_DIR, BACKUP_DIR, ensure_dirs, current_jalali_year, logger

ensure_dirs()

class DatabaseManager:
    def __init__(self, year=None):
        self.year = year or current_jalali_year()
        self.db_path = os.path.join(DATABASE_DIR, f"reports_{self.year}.db")
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dt TEXT NOT NULL,
                name TEXT NOT NULL,
                shift TEXT NOT NULL,
                fault TEXT NOT NULL,
                desc TEXT NOT NULL,
                permit_no TEXT NOT NULL,
                location TEXT NOT NULL,
                route TEXT NOT NULL
            )""")
            for col in ["dt", "name", "permit_no"]:
                cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{col} ON reports({col})")
            conn.commit()

    def change_year(self, year: int):
        self.year = year
        self.db_path = os.path.join(DATABASE_DIR, f"reports_{year}.db")
        self._init_db()

    def _validate_year(self, dt: str):
        if not dt.startswith(str(self.year)):
            raise ValueError("سال گزارش با دیتابیس فعلی مطابقت ندارد")

    def get_all_reports(self, limit=None):
        limit = limit or 999999
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM reports ORDER BY id DESC LIMIT ?", (limit,))
            rows = cur.fetchall()
        return [dict(r) for r in rows]

    def add_report(self, name, shift, fault, desc, permit_no, location, route, dt):
        self._validate_year(dt)
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""INSERT INTO reports
                (dt, name, shift, fault, desc, permit_no, location, route)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (dt, name, shift, fault, desc, permit_no, location, route))
            conn.commit()
            return cur.lastrowid

    def get_report_by_id(self, report_id: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM reports WHERE id = ?", (report_id,))
            row = cur.fetchone()
        return dict(row) if row else None

    def update_report(self, report_id, name, shift, fault, desc, permit_no, location, route):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""UPDATE reports SET
                name=?, shift=?, fault=?, desc=?, permit_no=?, location=?, route=?
                WHERE id=?""",
                (name, shift, fault, desc, permit_no, location, route, report_id))
            conn.commit()

    def delete_reports(self, ids: list):
        if not ids: return
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.executemany("DELETE FROM reports WHERE id=?", [(i,) for i in ids])
            conn.commit()

    def backup_database(self, backup_path):
        try:
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Backup created: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return False

    def close(self):
        pass  # اتصال‌ها با with بسته می‌شوند، نیازی به close نیست