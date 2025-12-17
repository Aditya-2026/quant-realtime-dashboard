import sqlite3
from threading import Lock

DB_NAME = "data/market.db"


class DBManager:
    def __init__(self):
        self.conn = sqlite3.connect(DB_NAME, check_same_thread=False, timeout=30.0)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.lock = Lock()
        self._create_table()

    def _create_table(self):
        with self.lock:
            cursor = self.conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ticks (
                    timestamp TEXT,
                    symbol TEXT,
                    price REAL,
                    qty REAL
                )
            """)
            self.conn.commit()

    def insert_ticks(self, ticks):
        if not ticks:
            return

        with self.lock:
            cursor = self.conn.cursor()
            cursor.executemany(
                "INSERT INTO ticks VALUES (?, ?, ?, ?)",
                [
                    (
                        tick["timestamp"].isoformat(),
                        tick["symbol"],
                        tick["price"],
                        tick["qty"]
                    )
                    for tick in ticks
                ]
            )
            self.conn.commit()
