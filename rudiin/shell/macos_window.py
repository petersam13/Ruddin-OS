"""macOS-style app window — traffic lights, draggable titlebar."""
import tkinter as tk

_drag = {}

def make_window(root, title, width, height, resizable=True):
    win = tk.Toplevel(root)
    win.title(title)
    win.configure(bg="#1c1c24")
    win.resizable(resizable, resizable)
    win.overrideredirect(True)

    # Center on screen
    root.update_idletasks()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x  = (sw - width)  // 2
    y  = (sh - height) // 2
    win.geometry(f"{width}x{height}+{x}+{y}")
    win.config(highlightthickness=1, highlightbackground="#36364a")
    win.attributes("-topmost", True)

    # ── Title bar ──────────────────────────────────────────────────────
    bar = tk.Frame(win, bg="#252530", height=42)
    bar.pack(fill="x")
    bar.pack_propagate(False)

    # Traffic lights
    lights = tk.Frame(bar, bg="#252530")
    lights.pack(side="left", padx=14)

    def _dot(color, hover_c, cmd):
        size = 14
        c = tk.Canvas(lights, width=size, height=size,
                      bg="#252530", bd=0, highlightthickness=0, cursor="hand2")
        oid = c.create_oval(1, 1, size-1, size-1, fill=color, outline="")
        c.bind("<Enter>",    lambda _: c.itemconfig(oid, fill=hover_c))
        c.bind("<Leave>",    lambda _: c.itemconfig(oid, fill=color))
        c.bind("<Button-1>", lambda _: cmd())
        return c

    _dot("#ff5f57", "#ff8580", win.destroy ).pack(side="left", pady=14, padx=(0,6))
    _dot("#febc2e", "#fecf6a", win.iconify ).pack(side="left", pady=14, padx=(0,6))
    _dot("#27c93f", "#5de16b", lambda: None).pack(side="left", pady=14)

    # Title (centered)
    tk.Label(bar, text=title, font=("Segoe UI", 13),
             fg="#909099", bg="#252530").pack(expand=True)

    # Drag to move
    def _start(e):
        _drag["x"] = e.x_root - win.winfo_x()
        _drag["y"] = e.y_root - win.winfo_y()
    def _move(e):
        win.geometry(f"+{e.x_root-_drag['x']}+{e.y_root-_drag['y']}")

    bar.bind("<ButtonPress-1>", _start)
    bar.bind("<B1-Motion>",     _move)

    # Divider
    tk.Frame(win, bg="#2e2e3c", height=1).pack(fill="x")

    # Content
    content = tk.Frame(win, bg="#1c1c24")
    content.pack(fill="both", expand=True)

    # Close on Escape
    win.bind("<Escape>", lambda _: win.destroy())

    return win, content
