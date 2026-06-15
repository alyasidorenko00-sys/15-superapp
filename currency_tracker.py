"""Утилита: Курсы валют (демо-данные)."""
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta


class CurrencyTracker(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="white")
        self._setup_ui()
        self._load_demo_data()

    def _setup_ui(self):
        tk.Label(self, text="📈 Курсы валют ЦБ РФ (7 дней)",
                font=("Arial", 20, "bold"), bg="white").pack(pady=20)

        # Таблица
        table_frame = tk.Frame(self, bg="white")
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("Дата", "USD", "EUR", "CNY")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")

        self.tree.pack(fill="both", expand=True)

        # Статистика
        self.stats_label = tk.Label(self, text="", font=("Arial", 12), bg="white")
        self.stats_label.pack(pady=10)

    def _load_demo_data(self):
        # Демо-данные (вместо API)
        dates = []
        usd = [92.1, 91.8, 92.5, 93.0, 92.7, 91.9, 92.3, 92.6]
        eur = [100.2, 99.8, 101.1, 102.0, 101.5, 100.4, 100.8, 101.2]
        cny = [12.7, 12.5, 12.8, 13.0, 12.9, 12.6, 12.7, 12.8]

        today = datetime.now()
        for i in range(7, -1, -1):
            d = today - timedelta(days=i)
            dates.append(d.strftime("%d.%m"))

        for i in range(len(dates)):
            self.tree.insert("", "end", values=(
                dates[i],
                f"{usd[i]:.2f} ₽",
                f"{eur[i]:.2f} ₽",
                f"{cny[i]:.2f} ₽"
            ))

        avg_usd = sum(usd) / len(usd)
        avg_eur = sum(eur) / len(eur)
        avg_cny = sum(cny) / len(cny)

        self.stats_label.configure(
            text=f"📊 Средний USD: {avg_usd:.2f} ₽ | "
                 f"Средний EUR: {avg_eur:.2f} ₽ | "
                 f"Средний CNY: {avg_cny:.2f} ₽"
        )