"""Утилита: Трекер привычек."""
import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime, timedelta
import json
from pathlib import Path


class Habit:
    def __init__(self, id: int, name: str, created_at: str):
        self.id = id
        self.name = name
        self.created_at = created_at
        self.completions = {}

    def mark(self, date_str: str, status: str) -> bool:
        if date_str in self.completions:
            return False
        self.completions[date_str] = status
        return True

    def get_current_streak(self) -> int:
        if not self.completions:
            return 0
        streak = 0
        today = datetime.now().date()
        for i in range(365):
            check_date = today - timedelta(days=i)
            date_str = check_date.strftime("%Y-%m-%d")
            if date_str in self.completions:
                if self.completions[date_str] == "completed":
                    streak += 1
                else:
                    break
            elif i == 0:
                continue
            else:
                break
        return streak

    def get_best_streak(self) -> int:
        if not self.completions:
            return 0
        best = 0
        current = 0
        for date_str in sorted(self.completions.keys()):
            if self.completions[date_str] == "completed":
                current += 1
                best = max(best, current)
            else:
                current = 0
        return best

    def to_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name,
            "created_at": self.created_at, "completions": self.completions
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Habit":
        habit = cls(data["id"], data["name"], data["created_at"])
        habit.completions = data.get("completions", {})
        return habit


class HabitTracker(tk.Frame):
    DATA_FILE = "habits_data.json"

    def __init__(self, master):
        super().__init__(master, bg="white")
        self.habits = {}
        self.next_id = 1
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        tk.Label(self, text="📊 Трекер привычек",
                font=("Arial", 24, "bold"), bg="white").pack(pady=20)

        # Панель управления
        control_frame = tk.Frame(self, bg="white")
        control_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(control_frame, text="Название привычки:", bg="white").pack(side="left", padx=5)
        self.habit_entry = tk.Entry(control_frame, width=30)
        self.habit_entry.pack(side="left", padx=5)

        tk.Button(control_frame, text="➕ Добавить", command=self._add_habit,
                 bg="#27ae60", fg="white", padx=10).pack(side="left", padx=5)

        tk.Button(control_frame, text="💾 Экспорт", command=self._export_data,
                 bg="#3498db", fg="white", padx=10).pack(side="left", padx=5)

        tk.Button(control_frame, text="📥 Импорт", command=self._import_data,
                 bg="#f39c12", fg="white", padx=10).pack(side="left", padx=5)

        # Список привычек
        self.habits_frame = tk.Frame(self, bg="white")
        self.habits_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Статистика
        self.stats_label = tk.Label(self, text="", font=("Arial", 12), bg="white")
        self.stats_label.pack(pady=10)

    def _add_habit(self):
        name = self.habit_entry.get().strip()
        if not name:
            messagebox.showwarning("Внимание", "Введите название привычки")
            return

        habit = Habit(self.next_id, name, datetime.now().strftime("%Y-%m-%d"))
        self.habits[self.next_id] = habit
        self.next_id += 1

        self.habit_entry.delete(0, "end")
        self._save_data()
        self._refresh_habits_list()

    def _refresh_habits_list(self):
        for widget in self.habits_frame.winfo_children():
            widget.destroy()

        for habit in sorted(self.habits.values(), key=lambda h: h.id):
            self._create_habit_row(habit)

        self._update_stats()

    def _create_habit_row(self, habit: Habit):
        row_frame = tk.Frame(self.habits_frame, bg="#ecf0f1", relief="ridge", bd=1)
        row_frame.pack(fill="x", pady=5, padx=10)

        tk.Label(row_frame, text=f"📌 {habit.name}",
                font=("Arial", 14, "bold"), bg="#ecf0f1").pack(side="left", padx=10, pady=10)

        current = habit.get_current_streak()
        best = habit.get_best_streak()
        tk.Label(row_frame, text=f"🔥 Текущая: {current} дн. | 🏆 Лучшая: {best} дн.",
                bg="#ecf0f1", fg="orange" if current > 0 else "gray").pack(side="left", padx=10)

        btn_frame = tk.Frame(row_frame, bg="#ecf0f1")
        btn_frame.pack(side="right", padx=10)

        today = datetime.now().strftime("%Y-%m-%d")
        already_marked = today in habit.completions

        if not already_marked:
            tk.Button(btn_frame, text="✅", width=5,
                     command=lambda: self._mark_habit(habit.id, "completed"),
                     bg="#27ae60", fg="white").pack(side="left", padx=2)
            tk.Button(btn_frame, text="⏭️", width=5,
                     command=lambda: self._mark_habit(habit.id, "skipped"),
                     bg="#95a5a6", fg="white").pack(side="left", padx=2)

        tk.Button(btn_frame, text="✏️", width=5,
                 command=lambda: self._edit_habit(habit.id)).pack(side="left", padx=2)
        tk.Button(btn_frame, text="🗑️", width=5,
                 command=lambda: self._delete_habit(habit.id),
                 bg="#e74c3c", fg="white").pack(side="left", padx=2)

        if today in habit.completions:
            status = "✅" if habit.completions[today] == "completed" else "⏭️"
            tk.Label(row_frame, text=status, font=("Arial", 20), bg="#ecf0f1").pack(side="right", padx=10)

    def _mark_habit(self, habit_id: int, status: str):
        habit = self.habits.get(habit_id)
        if not habit:
            return
        today = datetime.now().strftime("%Y-%m-%d")
        if habit.mark(today, status):
            self._save_data()
            self._refresh_habits_list()

    def _edit_habit(self, habit_id: int):
        habit = self.habits.get(habit_id)
        if not habit:
            return
        new_name = simpledialog.askstring("Редактировать", "Новое название:", initialvalue=habit.name)
        if new_name and new_name.strip():
            habit.name = new_name.strip()
            self._save_data()
            self._refresh_habits_list()

    def _delete_habit(self, habit_id: int):
        if messagebox.askyesno("Подтверждение", "Удалить привычку?"):
            if habit_id in self.habits:
                del self.habits[habit_id]
                self._save_data()
                self._refresh_habits_list()

    def _update_stats(self):
        total = len(self.habits)
        today = datetime.now().strftime("%Y-%m-%d")
        completed = sum(1 for h in self.habits.values()
                       if today in h.completions and h.completions[today] == "completed")
        self.stats_label.configure(text=f"📊 Всего: {total} | ✅ Выполнено сегодня: {completed}/{total}")

    def _save_data(self):
        data = {"habits": [h.to_dict() for h in self.habits.values()], "next_id": self.next_id}
        with open(self.DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _load_data(self):
        if not Path(self.DATA_FILE).exists():
            return
        try:
            with open(self.DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            for h_data in data.get("habits", []):
                habit = Habit.from_dict(h_data)
                self.habits[habit.id] = habit
            self.next_id = data.get("next_id", 1)
            self._refresh_habits_list()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

    def _export_data(self):
        from tkinter import filedialog
        file_path = filedialog.asksaveasfilename(defaultextension=".json",
                                                 filetypes=[("JSON", "*.json")])
        if file_path:
            self._save_data()
            import shutil
            shutil.copy(self.DATA_FILE, file_path)
            messagebox.showinfo("Экспорт", "Данные экспортированы")

    def _import_data(self):
        from tkinter import filedialog
        file_path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if file_path:
            try:
                import shutil
                shutil.copy(file_path, self.DATA_FILE)
                self.habits.clear()
                self._load_data()
                messagebox.showinfo("Импорт", "Данные импортированы")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось импортировать: {e}")