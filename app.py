"""Ядро SuperApp на стандартном tkinter."""
import tkinter as tk
from tkinter import ttk, messagebox


class SuperApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SuperApp v1.0")
        self.root.geometry("900x600")

        self._build_sidebar()
        self._build_content()
        self._register_utilities()
        self.active_frame = None
        self._navigate("currency")

    def _build_sidebar(self):
        sidebar = tk.Frame(self.root, bg="#2c3e50", width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="🧩 SuperApp", font=("Arial", 20, "bold"),
                bg="#2c3e50", fg="white").pack(pady=20)

        items = [
            ("currency", "📈 Курсы валют"),
            ("habits", "📊 Трекер привычек"),
            ("weather", "🌤️ Погода (скоро)"),
            ("converter", "🔄 Конвертер (скоро)"),
            ("tasks", "📝 Задачи (скоро)"),
            ("music", "🎵 Плеер (скоро)")
        ]

        self.nav_buttons = {}
        for key, text in items:
            btn = tk.Button(sidebar, text=text, bg="#2c3e50", fg="white",
                           activebackground="#34495e", activeforeground="white",
                           relief="flat", padx=20, pady=10,
                           command=lambda k=key: self._navigate(k))
            btn.pack(fill="x", padx=5, pady=2)
            self.nav_buttons[key] = btn

    def _build_content(self):
        self.content = tk.Frame(self.root, bg="white")
        self.content.pack(side="right", fill="both", expand=True, padx=20, pady=20)

    def _register_utilities(self):
        from currency_tracker import CurrencyTracker
        from habit_tracker import HabitTracker
        self.utils = {
            "currency": CurrencyTracker,
            "habits": HabitTracker,
            "weather": None,
            "converter": None,
            "tasks": None,
            "music": None
        }

    def _navigate(self, key):
        if self.active_frame:
            self.active_frame.destroy()

        for btn in self.nav_buttons.values():
            btn.configure(bg="#2c3e50")
        self.nav_buttons[key].configure(bg="#34495e")

        util_class = self.utils.get(key)
        if util_class:
            self.active_frame = util_class(self.content)
            self.active_frame.pack(fill="both", expand=True)
        else:
            self.active_frame = tk.Frame(self.content, bg="white")
            tk.Label(self.active_frame, text="🛠️ В разработке",
                    font=("Arial", 24), bg="white").pack(expand=True)
            self.active_frame.pack(fill="both", expand=True)

    def run(self):
        self.root.mainloop()