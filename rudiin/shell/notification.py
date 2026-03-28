import tkinter as tk
from shell import theme_engine as T

class Notification:
    """macOS-style notification — slides in from top-right."""

    W, H = 340, 72

    def __init__(self, root, message, kind="info", duration=3500):
        colors = {
            "info":    T.c("accent"),
            "success": T.c("green"),
            "warning": T.c("yellow"),
            "error":   T.c("red"),
        }
        icons = {
            "info":    "ℹ️",
            "success": "✓",
            "warning": "⚠",
            "error":   "✕",
        }
        color = colors.get(kind, T.c("accent"))
        icon  = icons.get(kind, "ℹ️")

        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg=T.c("surface"))

        # Position: top-right, off-screen initially
        root.update_idletasks()
        rx = root.winfo_x() + root.winfo_width()
        ry = root.winfo_y() + 36   # below menubar
        start_x = rx
        end_x   = rx - self.W - 16

        self.win.geometry(f"{self.W}x{self.H}+{start_x}+{ry}")

        # Border highlight
        self.win.config(highlightthickness=1, highlightbackground=T.c("border"))

        # Accent strip top
        tk.Frame(self.win, bg=color, height=3).pack(fill="x")

        body = tk.Frame(self.win, bg=T.c("surface"))
        body.pack(fill="both", expand=True, padx=14, pady=10)

        tk.Label(body, text=icon, font=("Segoe UI Emoji", 18),
                 fg=color, bg=T.c("surface")).pack(side="left", padx=(0, 10))

        tk.Label(body, text=message, font=T.f("small"),
                 fg=T.c("text"), bg=T.c("surface"),
                 wraplength=240, justify="left", anchor="w").pack(side="left", fill="x")

        # Slide in
        self._slide(start_x, end_x, ry, steps=12, delay=15)
        self.win.after(duration, self._close)

    def _slide(self, cur_x, end_x, y, steps, delay):
        if steps <= 0 or cur_x <= end_x:
            self.win.geometry(f"{self.W}x{self.H}+{end_x}+{y}")
            return
        new_x = cur_x + (end_x - cur_x) // 3
        try:
            self.win.geometry(f"{self.W}x{self.H}+{new_x}+{y}")
            self.win.after(delay, lambda: self._slide(new_x, end_x, y, steps - 1, delay))
        except Exception:
            pass

    def _close(self):
        try:
            self.win.destroy()
        except Exception:
            pass


def notify(root, message, kind="info"):
    Notification(root, message, kind)
