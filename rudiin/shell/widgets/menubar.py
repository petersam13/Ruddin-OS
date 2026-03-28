import tkinter as tk
from datetime import datetime
from shell import theme_engine as T

DAYS   = ["Mån","Tis","Ons","Tor","Fre","Lör","Sön"]
MONTHS = ["","jan","feb","mar","apr","maj","jun",
          "jul","aug","sep","okt","nov","dec"]

class Menubar(tk.Frame):
    H = 28

    def __init__(self, parent, on_shutdown):
        super().__init__(parent, bg="#1a1a1f", height=self.H,
                         bd=0, highlightthickness=0)
        self.pack_propagate(False)
        self._on_shutdown = on_shutdown
        self._build()
        self._tick()

    def _build(self):
        BG = "#1a1a1f"

        # ── Left ──────────────────────────────────────────────────
        left = tk.Frame(self, bg=BG)
        left.pack(side="left", padx=0)

        # Apple-style logo
        lbl_apple = tk.Label(left, text="", font=("Segoe UI Emoji", 14),
                             fg="#f0f0f5", bg=BG, padx=14, cursor="hand2")
        lbl_apple.pack(side="left")
        lbl_apple.bind("<Button-1>", lambda _: self._on_shutdown())
        lbl_apple.bind("<Enter>", lambda _: lbl_apple.config(fg="#888"))
        lbl_apple.bind("<Leave>", lambda _: lbl_apple.config(fg="#f0f0f5"))

        # App name
        tk.Label(left, text="Rudiin", font=("Segoe UI", 13, "bold"),
                 fg="#f0f0f5", bg=BG, padx=4).pack(side="left")

        # Menu items (decorative)
        for item in ["Arkiv", "Visa", "Hjälp"]:
            lbl = tk.Label(left, text=item, font=("Segoe UI", 13),
                           fg="#c0c0cc", bg=BG, padx=10, cursor="hand2")
            lbl.pack(side="left")
            lbl.bind("<Enter>", lambda e, l=lbl: l.config(fg="#ffffff"))
            lbl.bind("<Leave>", lambda e, l=lbl: l.config(fg="#c0c0cc"))

        # ── Right ─────────────────────────────────────────────────
        right = tk.Frame(self, bg=BG)
        right.pack(side="right", padx=4)

        # Status icons
        for icon, tip in [("🔋", "Batteri"), ("📶", "WiFi")]:
            tk.Label(right, text=icon, font=("Segoe UI Emoji", 11),
                     fg="#a0a0b0", bg=BG, padx=4).pack(side="right")

        # Divider
        tk.Frame(right, bg="#3a3a48", width=1, height=16).pack(side="right", pady=6, padx=4)

        # Clock — updates every minute
        self.lbl_time = tk.Label(right, text="",
                                  font=("Segoe UI", 13),
                                  fg="#f0f0f5", bg=BG, padx=8)
        self.lbl_time.pack(side="right")

        # Bottom border
        tk.Frame(self, bg="#2a2a35", height=1).pack(side="bottom", fill="x")

    def _tick(self):
        now = datetime.now()
        day   = DAYS[now.weekday()]
        month = MONTHS[now.month]
        self.lbl_time.config(
            text=f"{day} {now.day} {month}   {now.strftime('%H:%M')}"
        )
        self.after(15000, self._tick)
