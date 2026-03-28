import tkinter as tk
from shell import theme_engine as T

class ConfirmDialog:
    def __init__(self, root, title, message, on_yes, on_no=None):
        self._on_yes = on_yes
        self._on_no  = on_no

        self.win = tk.Toplevel(root)
        self.win.title(title)
        self.win.configure(bg="#1e1e24")
        self.win.resizable(False, False)
        self.win.grab_set()
        self.win.attributes("-topmost", True)
        self.win.overrideredirect(True)

        root.update_idletasks()
        w, h = 420, 220
        rx = root.winfo_x() + (root.winfo_width()  - w) // 2
        ry = root.winfo_y() + (root.winfo_height() - h) // 2
        self.win.geometry(f"{w}x{h}+{rx}+{ry}")
        self.win.config(highlightthickness=1, highlightbackground="#3a3a48")

        # Icon + Title
        top = tk.Frame(self.win, bg="#1e1e24")
        top.pack(pady=(28, 8))
        tk.Label(top, text="⚠️", font=("Segoe UI Emoji", 28),
                 bg="#1e1e24", fg="#f0f0f5").pack()
        tk.Label(top, text=title, font=("Segoe UI", 15, "bold"),
                 fg="#f0f0f5", bg="#1e1e24").pack(pady=(6, 0))

        tk.Label(self.win, text=message, font=("Segoe UI", 13),
                 fg="#a0a0b8", bg="#1e1e24", wraplength=360).pack(pady=(4, 24))

        btn_row = tk.Frame(self.win, bg="#1e1e24")
        btn_row.pack()

        self._btn(btn_row, "Avbryt",     "#2a2a38", self._no).pack(side="left", padx=8)
        self._btn(btn_row, "Ja, stäng av", "#e03030", self._yes).pack(side="left", padx=8)

    def _btn(self, parent, text, color, cmd):
        f = tk.Frame(parent, bg=color, cursor="hand2")
        lbl = tk.Label(f, text=text, font=("Segoe UI", 13),
                       fg="#f0f0f5", bg=color, padx=24, pady=9, cursor="hand2")
        lbl.pack()
        for w in (f, lbl):
            w.bind("<Button-1>", lambda _: cmd())
        return f

    def _yes(self):
        self.win.destroy()
        if self._on_yes: self._on_yes()

    def _no(self):
        self.win.destroy()
        if self._on_no: self._on_no()
