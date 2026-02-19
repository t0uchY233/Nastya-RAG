from __future__ import annotations

import streamlit as st

from app.db import init_db
from app.services import add_habit, get_today_statuses, list_habits, set_habit_completion

st.set_page_config(page_title="Личный трекер привычек", page_icon="✅", layout="centered")

init_db()

st.title("Личный трекер привычек")
st.caption("Простой MVP: добавляй привычки и отмечай выполнение на сегодня.")

with st.form("create_habit_form", clear_on_submit=True):
    st.subheader("Новая привычка")
    title = st.text_input("Название", placeholder="Например: Выпить 2 литра воды")
    description = st.text_area("Описание", placeholder="Коротко: зачем и как выполняется привычка")
    submitted = st.form_submit_button("Добавить")

if submitted:
    if not title.strip():
        st.warning("Введите название привычки.")
    else:
        add_habit(title, description)
        st.success("Привычка добавлена.")

st.divider()
st.subheader("Сегодня")

habits = list_habits()
statuses = get_today_statuses()

if not habits:
    st.info("Привычек пока нет. Добавьте первую выше.")

for habit in habits:
    checked = statuses.get(habit.id).completed if habit.id in statuses else False
    is_done = st.checkbox(
        label=habit.title,
        value=checked,
        key=f"habit_{habit.id}",
        help=habit.description if habit.description else None,
    )

    if is_done != checked:
        set_habit_completion(habit.id, is_done)
