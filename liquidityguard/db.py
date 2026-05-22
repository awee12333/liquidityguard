import sqlite3
from .config import DB_PATH
def get_db(path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path or DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS analyses (
        run_id TEXT PRIMARY KEY, pool_name TEXT, health_status TEXT,
        rebalance_needed INTEGER DEFAULT 0, summary TEXT, timestamp TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS token_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, agent_name TEXT,
        prompt_tokens INTEGER DEFAULT 0, completion_tokens INTEGER DEFAULT 0,
        total_tokens INTEGER DEFAULT 0, model TEXT, timestamp TEXT DEFAULT (datetime('now'))
    );""")
    conn.commit()
    return conn
