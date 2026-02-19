from dataclasses import dataclass


@dataclass(slots=True)
class Habit:
    id: int
    title: str
    description: str


@dataclass(slots=True)
class HabitStatus:
    habit_id: int
    completed: bool
