from __future__ import annotations

from datetime import date

from app.db import get_connection
from app.models import Habit, HabitStatus


def add_habit(title: str, description: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO habits(title, description) VALUES (?, ?)",
            (title.strip(), description.strip()),
        )


def list_habits() -> list[Habit]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, description FROM habits ORDER BY id DESC"
        ).fetchall()

    return [Habit(id=row["id"], title=row["title"], description=row["description"]) for row in rows]


def get_today_statuses(today: date | None = None) -> dict[int, HabitStatus]:
    target_day = (today or date.today()).isoformat()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT habit_id, is_completed
            FROM habit_completions
            WHERE completed_on = ?
            """,
            (target_day,),
        ).fetchall()

    return {
        row["habit_id"]: HabitStatus(habit_id=row["habit_id"], completed=bool(row["is_completed"]))
        for row in rows
    }


def set_habit_completion(habit_id: int, completed: bool, today: date | None = None) -> None:
    target_day = (today or date.today()).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO habit_completions(habit_id, completed_on, is_completed)
            VALUES (?, ?, ?)
            ON CONFLICT(habit_id, completed_on)
            DO UPDATE SET is_completed = excluded.is_completed
            """,
            (habit_id, target_day, int(completed)),
        )
