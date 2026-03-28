import tkinter as tk
from datetime import datetime
from shell import theme_engine as T

DAYS_SV   = ["Måndag","Tisdag","Onsdag","Torsdag","Fredag","Lördag","Söndag"]
MONTHS_SV = ["","januari","februari","mars","april","maj","juni",
             "juli","augusti","september","oktober","november","december"]

class ClockWidget(tk.Frame):
    def __init__(self, parent):
        bg = "#060609"
        super().__init__(parent, bg=bg, bd=0, highlightthickness=0)
        self._bg = bg
        self._build()
        self._tick()

    def _build(self):
        # Large time
        self.lbl_time = tk.Label(
            self, text="00:00",
            font=("Segoe UI Light", 86, "normal"),
            fg="#f0f0f5", bg=self._bg,
        )
        self.lbl_time.pack()

        # Date below — slightly smaller, muted
        self.lbl_date = tk.Label(
            self, text="",
            font=("Segoe UI", 18, "normal"),
            fg="#8888aa", bg=self._bg,
        )
        self.lbl_date.pack(pady=(0, 6))

    def _tick(self):
        now = datetime.now()
        self.lbl_time.config(text=now.strftime("%H:%M"))
        day   = DAYS_SV[now.weekday()]
        month = MONTHS_SV[now.month]
        self.lbl_date.config(text=f"{day} {now.day} {month}")
        self.after(5000, self._tick)
