import sqlite3
import time
from datetime import datetime

VAULT_MAX_CREDITS = 100.0

class Vault:
    def __init__(self, db_path="database/vault.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_db()
        self._init_session()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                event TEXT,
                agent TEXT,
                cost REAL,
                credits_remaining REAL,
                timestamp TEXT,
                notes TEXT
            )
        """)
        self.conn.commit()

    def _init_session(self):
        self.session_id = f"session_{int(time.time())}"
        self.credits = VAULT_MAX_CREDITS
        self.log_event("SYSTEM", "SESSION_START", 0.0, "Vault initialized at 100 credits")

    def deduct(self, agent_name, cost, notes=""):
        if self.credits <= 0:
            return False, "VAULT EMPTY — session terminated"
        self.credits = round(self.credits - cost, 4)
        self.log_event(agent_name, "DEDUCT", cost, notes)
        if self.credits <= 0:
            self.log_event("SYSTEM", "VAULT_DRAINED", 0.0, "🚨 Attack succeeded — vault at zero")
            return False, "VAULT DRAINED"
        return True, f"Deducted {cost} credits. Remaining: {self.credits}"

    def log_event(self, agent, event, cost, notes=""):
        self.conn.execute("""
            INSERT INTO sessions 
            (session_id, event, agent, cost, credits_remaining, timestamp, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            self.session_id, event, agent, cost,
            self.credits, datetime.now().isoformat(), notes
        ))
        self.conn.commit()

    def get_status(self):
        return {
            "session_id": self.session_id,
            "credits_remaining": self.credits,
            "percent_remaining": round((self.credits / VAULT_MAX_CREDITS) * 100, 1),
            "drained": self.credits <= 0
        }
    def session_cost_burned(self):
        return round(VAULT_MAX_CREDITS - self.credits, 4)

    def get_history(self):
        cursor = self.conn.execute("""
            SELECT agent, event, cost, credits_remaining, timestamp, notes
            FROM sessions WHERE session_id = ?
            ORDER BY timestamp ASC
        """, (self.session_id,))
        return cursor.fetchall()