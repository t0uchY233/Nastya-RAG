from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path("data/habits.db")


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS habit_completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                completed_on TEXT NOT NULL,
                is_completed INTEGER NOT NULL DEFAULT 1,
                UNIQUE(habit_id, completed_on),
                FOREIGN KEY(habit_id) REFERENCES habits(id)
            );
            """
        )
