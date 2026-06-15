"""Юнит-тесты для трекера привычек."""
from datetime import datetime, timedelta

from habit_tracker import Habit


class TestHabit:
    def test_create_habit(self):
        habit = Habit(1, "Чтение", "2026-05-01")
        assert habit.id == 1
        assert habit.name == "Чтение"

    def test_mark_habit(self):
        habit = Habit(1, "Спорт", "2026-05-01")
        today = datetime.now().strftime("%Y-%m-%d")
        assert habit.mark(today, "completed") is True
        assert habit.completions[today] == "completed"

    def test_mark_twice_same_day(self):
        habit = Habit(1, "Медитация", "2026-05-01")
        today = datetime.now().strftime("%Y-%m-%d")
        assert habit.mark(today, "completed") is True
        assert habit.mark(today, "skipped") is False

    def test_current_streak_zero(self):
        habit = Habit(1, "Бег", "2026-05-01")
        assert habit.get_current_streak() == 0

    def test_current_streak_consecutive(self):
        habit = Habit(1, "Зарядка", "2026-05-01")
        for i in range(5):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            habit.completions[date] = "completed"
        assert habit.get_current_streak() == 5

    def test_best_streak(self):
        habit = Habit(1, "Вода", "2026-05-01")
        for i in range(10):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            habit.completions[date] = "completed"
        assert habit.get_best_streak() == 10

    def test_to_from_dict(self):
        habit = Habit(1, "Чтение", "2026-05-01")
        today = datetime.now().strftime("%Y-%m-%d")
        habit.mark(today, "completed")
        data = habit.to_dict()
        restored = Habit.from_dict(data)
        assert restored.id == habit.id
        assert restored.completions == habit.completions