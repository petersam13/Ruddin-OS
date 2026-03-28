"""macOS-style dock with icon magnification."""
import tkinter as tk
import math
from shell import theme_engine as T

_HIGHLIGHTS = {
    "#1a74e8": "#5aa8ff",
    "#ff9500": "#ffcc55",
    "#fc3c44": "#ff7a80",
    "#2c2c3a": "#58586a",
    "#ffd60a": "#ffe566",
    "#1c1c2a": "#484860",
    "#34c759": "#60e880",
    "#8e8e93": "#b8b8c0",
}

def _hi(color):
    return _HIGHLIGHTS.get(color, "#aaaacc")

def _dk(color):
    h = color.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{max(0,r-45):02x}{max(0,g-45):02x}{max(0,b-45):02x}"


class Dock(tk.Canvas):
    BASE   = 58
    PEAK   = 86
    SPREAD = 95
    PAD_X  = 13
    PAD_Y  = 10

    def __init__(self, parent, apps, on_launch):
        self._apps      = apps
        self._on_launch = on_launch
        self._mouse_x   = -99999
        self._hover_idx = None
        self._running   = set()

        h = self.PEAK + self.PAD_Y * 2 + 36

        super().__init__(
            parent, height=h,
            bg="#0a3878",
            bd=0, highlightthickness=0,
        )

        self.bind("<Motion>",    self._on_motion)
        self.bind("<Leave>",     self._on_leave)
        self.bind("<Button-1>",  self._on_click)
        # Redraw whenever the dock is resized (e.g. when window resizes)
        self.bind("<Configure>", self._on_configure)

    def _on_configure(self, event):
        if event.width > 100:
            self._redraw()

    # ── Geometry ───────────────────────────────────────────────────────

    def _icon_size(self, cx):
        if self._mouse_x < -9000:
            return float(self.BASE)
        dist = abs(self._mouse_x - cx)
        t = math.exp(-(dist ** 2) / (2 * self.SPREAD ** 2))
        return self.BASE + (self.PEAK - self.BASE) * t

    def _positions(self):
        cw = self.winfo_width()
        if cw < 100:
            return []
        n = len(self._apps)

        step = self.BASE + self.PAD_X
        est  = [cw / 2 + (i - (n - 1) / 2) * step for i in range(n)]
        sizes = [self._icon_size(e) for e in est]

        total = sum(sizes) + self.PAD_X * (n - 1)
        x = (cw - total) / 2
        out = []
        for sz in sizes:
            out.append((x + sz / 2, sz))
            x += sz + self.PAD_X
        return out

    # ── Rendering ─────────────────────────────────────────────────────

    def _redraw(self):
        self.delete("all")
        positions = self._positions()
        if not positions:
            return

        ch = self.winfo_height()
        if ch < 10:
            ch = self.PEAK + self.PAD_Y * 2 + 36

        dock_bot = ch - 8
        dock_top = dock_bot - self.PEAK - self.PAD_Y * 2

        # Dock pill
        px1 = positions[0][0]  - positions[0][1]  / 2 - self.PAD_X
        px2 = positions[-1][0] + positions[-1][1] / 2 + self.PAD_X

        self._pill(px1-2, dock_top-2, px2+2, dock_bot+2, r=24, fill="#404858", outline="")
        self._pill(px1,   dock_top,   px2,   dock_bot,   r=22, fill="#1c1e26",
                   outline="#363848", width=1)
        self._pill(px1+3, dock_top+2, px2-3, dock_top+7, r=3,  fill="#505568", outline="")

        # Icons
        for i, (cx, sz) in enumerate(positions):
            ib  = dock_bot - self.PAD_Y
            it  = ib - sz
            mid = (it + ib) / 2

            app   = self._apps[i]
            color = app.get("color", "#555568")
            hi    = _hi(color)
            dk    = _dk(color)

            # Shadow
            self.create_oval(cx - sz*0.40, ib+1, cx + sz*0.40, ib + sz*0.13,
                             fill="#0a0e18", outline="")

            # Base icon square
            self._rsq(cx, mid, sz, sz, fill=color, outline="")

            # Top highlight (upper ~38% of icon)
            hi_h = sz * 0.38
            self._rsq(cx, it + hi_h/2, sz*0.95, hi_h, fill=hi, outline="")

            # Bottom shadow strip (lower ~20%)
            dk_h = sz * 0.20
            self._rsq(cx, ib - dk_h/2, sz*0.95, dk_h, fill=dk, outline="")

            # Emoji
            fsz = max(10, int(sz * 0.56))
            self.create_text(cx, mid,
                             text=app["icon"],
                             font=("Segoe UI Emoji", fsz),
                             fill="white")

            # Running dot
            if i in self._running:
                dy = ib + 5
                self.create_oval(cx-3, dy, cx+3, dy+6, fill="#d0d0e0", outline="")

        # Hover label
        if self._hover_idx is not None and 0 <= self._hover_idx < len(positions):
            cx, _  = positions[self._hover_idx]
            name   = self._apps[self._hover_idx]["label"]
            lw     = max(len(name) * 9 + 32, 60)
            lh     = 26
            ly     = dock_top - 8
            self._pill(cx - lw//2, ly-lh, cx + lw//2, ly, r=8,
                       fill="#1e2030", outline="#3a3c50")
            self.create_text(cx, ly - lh//2, text=name,
                             font=("Segoe UI", 12), fill="#dde0f0")

    # ── Shape helpers ──────────────────────────────────────────────────

    def _pill(self, x1, y1, x2, y2, r=16, **kw):
        r = min(r, (x2-x1)/2, (y2-y1)/2)
        pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
               x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
               x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _rsq(self, cx, cy, w, h, r_frac=0.22, **kw):
        """Rounded rectangle centered at (cx,cy) with given width and height."""
        r    = min(w, h) * r_frac
        x1, y1 = cx - w/2, cy - h/2
        x2, y2 = cx + w/2, cy + h/2
        pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
               x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
               x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        return self.create_polygon(pts, smooth=True, **kw)

    # ── Events ─────────────────────────────────────────────────────────

    def _on_motion(self, e):
        self._mouse_x   = e.x
        self._hover_idx = self._hit(e.x, e.y)
        self._redraw()

    def _on_leave(self, _=None):
        self._mouse_x   = -99999
        self._hover_idx = None
        self._redraw()

    def _on_click(self, e):
        idx = self._hit(e.x, e.y)
        if idx is None:
            return
        self._running.add(idx)
        self._redraw()
        app_id = self._apps[idx]["id"]
        self.after(140, lambda: self._on_launch(app_id))

    def _hit(self, mx, my):
        positions = self._positions()
        ch = self.winfo_height()
        db = ch - 8
        for i, (cx, sz) in enumerate(positions):
            ib = db - self.PAD_Y
            it = ib - sz
            if (cx - sz/2 - 8) <= mx <= (cx + sz/2 + 8) and (it-6) <= my <= (ib+8):
                return i
        return None
