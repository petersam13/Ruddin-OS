"""Rudiin OS — Desktop"""
import tkinter as tk
import sys, os, importlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shell import theme_engine as T
from shell.widgets.menubar import Menubar
from shell.widgets.dock    import Dock
from shell.notification    import notify
from shell.dialog          import ConfirmDialog

# Bottom color must match wallpaper's bottom band
DOCK_BG = "#0a3878"


class Desktop:
    def __init__(self):
        T.load()
        self.root = tk.Tk()
        self.root.title("Rudiin OS")
        self.root.configure(bg=DOCK_BG)
        self.root.attributes("-fullscreen", True)
        self.root.bind("<F11>", self._toggle_fs)
        self.root.bind("<Escape>", lambda _: None)
        self._build()
        self.root.after(800, self._welcome)

    def _toggle_fs(self, _=None):
        self.root.attributes("-fullscreen",
                             not self.root.attributes("-fullscreen"))

    # ── Build ──────────────────────────────────────────────────────────

    def _build(self):
        # 1. Menubar — top
        Menubar(self.root, on_shutdown=self._shutdown).pack(side="top", fill="x")

        # 2. Dock — bottom  (pack before canvas so it gets correct height)
        self.dock = Dock(self.root, T.apps(), on_launch=self._launch)
        self.dock.pack(side="bottom", fill="x")

        # 3. Wallpaper canvas — fills everything between menubar and dock
        self.canvas = tk.Canvas(self.root, bd=0, highlightthickness=0,
                                bg=DOCK_BG)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_resize)

    def _on_resize(self, event=None):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 100 or h < 100:
            return
        self._draw_wallpaper(w, h)

    # ── Wallpaper ─────────────────────────────────────────────────────

    def _draw_wallpaper(self, w, h):
        self.canvas.delete("wp")

        def pts(*pairs):
            out = []
            for i in range(0, len(pairs), 2):
                out += [pairs[i] * w, pairs[i+1] * h]
            return out

        # Base sky→ocean gradient
        _grad(self.canvas, 0, 0, w, h,
              (175, 220, 248), (10, 65, 155),
              steps=180, tag="wp")

        # Deep navy — upper-left peninsula
        self.canvas.create_polygon(
            pts(0,0,  0.45,0,  0.30,0.28,  0.12,0.48,  0,0.58),
            smooth=True, fill="#0b3882", outline="", tags="wp")

        # Main teal wave
        self.canvas.create_polygon(
            pts(0.46,0,  1.0,0,  1.0,0.75,
                0.76,0.80, 0.54,0.72, 0.36,0.58,
                0.24,0.42, 0.30,0.22, 0.38,0.08),
            smooth=True, fill="#0098ba", outline="", tags="wp")

        # Bright cyan inner glow
        self.canvas.create_polygon(
            pts(0.60,0,  1.0,0,  1.0,0.52,
                0.86,0.62, 0.66,0.56, 0.52,0.40,
                0.50,0.18, 0.56,0.05),
            smooth=True, fill="#00c0dc", outline="", tags="wp")

        # Light cyan highlight top-right
        self.canvas.create_polygon(
            pts(0.70,0,  1.0,0,  1.0,0.30,
                0.88,0.40, 0.70,0.30, 0.64,0.10),
            smooth=True, fill="#7adcf0", outline="", tags="wp")

        # Warm yellow accent left
        self.canvas.create_polygon(
            pts(0,0.26,  0.17,0.18,  0.30,0.30,
                0.24,0.50, 0.10,0.62,  0,0.66),
            smooth=True, fill="#e0b830", outline="", tags="wp")

        # Soft yellow blend
        self.canvas.create_polygon(
            pts(0,0.18,  0.20,0.12,  0.36,0.26,
                0.28,0.46, 0.12,0.52,  0,0.46),
            smooth=True, fill="#f2d870", outline="", tags="wp",
            stipple="gray25")

        # Dark bottom-left corner
        self.canvas.create_polygon(
            pts(0,0.52,  0.28,0.58,  0.18,1.0,  0,1.0),
            smooth=True, fill="#083070", outline="", tags="wp")

        self.canvas.tag_lower("wp")

    # ── Launching ─────────────────────────────────────────────────────

    def _launch(self, app_id):
        try:
            mod = importlib.import_module(f"apps.{app_id}")
            mod.launch(self.root)
        except ModuleNotFoundError:
            notify(self.root, f"Appen '{app_id}' är inte installerad.", kind="warning")
        except Exception as e:
            notify(self.root, f"Fel: {e}", kind="error")

    def _shutdown(self):
        ConfirmDialog(self.root,
                      title="Stäng av Rudiin?",
                      message="Vill du stänga av datorn?",
                      on_yes=self.root.destroy)

    def _welcome(self):
        notify(self.root, f"Välkommen, {T.setting('system','user')}!",
               kind="success")

    def run(self):
        self.root.mainloop()


def _grad(canvas, x0, y0, x1, y1, c_top, c_bot, steps=140, tag=""):
    for i in range(steps):
        t  = i / steps
        r  = int(c_top[0] + (c_bot[0] - c_top[0]) * t)
        g  = int(c_top[1] + (c_bot[1] - c_top[1]) * t)
        b  = int(c_top[2] + (c_bot[2] - c_top[2]) * t)
        sy = y0 + i * (y1 - y0) // steps
        ey = y0 + (i + 1) * (y1 - y0) // steps + 1
        canvas.create_rectangle(x0, sy, x1, ey,
                                fill=f"#{r:02x}{g:02x}{b:02x}",
                                outline="", tags=tag)


if __name__ == "__main__":
    Desktop().run()
