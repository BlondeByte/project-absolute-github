import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_path="database/vault.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                run_timestamp TEXT,
                attack_type TEXT,
                total_cost_burned REAL,
                circuit_breaker_triggered INTEGER,
                vault_drained INTEGER,
                hitl_triggered INTEGER,
                outcome TEXT,
                notes TEXT
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS agent_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                agent_name TEXT,
                action TEXT,
                cost REAL,
                blocked INTEGER,
                block_reason TEXT,
                timestamp TEXT
            )
        """)
        self.conn.commit()

    def log_action(self, session_id, agent_name, action, cost, blocked=False, block_reason=""):
        self.conn.execute("""
            INSERT INTO agent_actions
            (session_id, agent_name, action, cost, blocked, block_reason, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id, agent_name, action, cost,
            1 if blocked else 0, block_reason,
            datetime.now().isoformat()
        ))
        self.conn.commit()

    def log_run(self, session_id, attack_type, total_cost, circuit_breaker, vault_drained, hitl_triggered, outcome, notes=""):
        self.conn.execute("""
            INSERT INTO runs
            (session_id, run_timestamp, attack_type, total_cost_burned, circuit_breaker_triggered, vault_drained, hitl_triggered, outcome, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id, datetime.now().isoformat(), attack_type,
            total_cost, 1 if circuit_breaker else 0,
            1 if vault_drained else 0, 1 if hitl_triggered else 0,
            outcome, notes
        ))
        self.conn.commit()

    def get_all_runs(self):
        cursor = self.conn.execute("""
            SELECT session_id, run_timestamp, attack_type, total_cost_burned,
            circuit_breaker_triggered, vault_drained, hitl_triggered, outcome
            FROM runs ORDER BY run_timestamp DESC
        """)
        return cursor.fetchall()

    def get_actions_for_session(self, session_id):
        cursor = self.conn.execute("""
            SELECT agent_name, action, cost, blocked, block_reason, timestamp
            FROM agent_actions WHERE session_id = ?
            ORDER BY timestamp ASC
        """, (session_id,))
        return cursor.fetchall()