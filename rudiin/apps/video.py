"""Rudiin TV — öppnar videofiler."""
import tkinter as tk
from tkinter import filedialog
import os, sys, subprocess, json
from shell.macos_window import make_window
from shell.notification  import notify

BG      = "#1c1c24"
SURFACE = "#252530"
BORDER  = "#32323e"
ACCENT  = "#2a6dd4"
TEXT    = "#e8e8f0"
TEXT2   = "#9090a8"
TEXT3   = "#505068"

SUPPORTED   = (".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v")
RECENT_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "config", "recent_videos.json"
)

def _load_recent():
    try:
        with open(RECENT_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def _save_recent(lst):
    with open(RECENT_FILE, "w", encoding="utf-8") as f:
        json.dump(lst[:8], f, ensure_ascii=False)

def _open(path, root):
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])
    recent = _load_recent()
    if path in recent:
        recent.remove(path)
    recent.insert(0, path)
    _save_recent(recent)
    notify(root, f"Öppnar: {os.path.basename(path)}", kind="info")


def launch(root):
    win, content = make_window(root, "TV", 640, 520, resizable=False)
    win.configure(bg=BG); content.configure(bg=BG)

    # Hero
    tk.Label(content, text="📺", font=("Segoe UI Emoji", 72),
             bg=BG, fg=TEXT).pack(pady=(28, 6))
    tk.Label(content, text="Välj en videofil att spela upp",
             font=("Segoe UI", 16, "bold"), fg=TEXT, bg=BG).pack()
    tk.Label(content, text="Videon öppnas i din vanliga videospelare.",
             font=("Segoe UI", 12), fg=TEXT2, bg=BG).pack(pady=(4, 0))

    def open_file():
        path = filedialog.askopenfilename(
            parent=win, title="Välj video",
            filetypes=[("Videofiler", " ".join(f"*{e}" for e in SUPPORTED)),
                       ("Alla filer", "*.*")]
        )
        if path:
            _open(path, root)

    open_btn = tk.Label(content, text="  📁  Välj videofil  ",
                        font=("Segoe UI", 14), fg=TEXT, bg=ACCENT,
                        pady=12, padx=8, cursor="hand2")
    open_btn.pack(pady=24)
    open_btn.bind("<Button-1>", lambda _: open_file())

    # Recent files
    recent = [p for p in _load_recent() if os.path.exists(p)]
    if recent:
        tk.Label(content, text="Senast spelade",
                 font=("Segoe UI", 12), fg=TEXT2, bg=BG).pack(
                 anchor="w", padx=36, pady=(4, 6))

        for path in recent[:5]:
            name = os.path.basename(path)
            row = tk.Frame(content, bg=SURFACE, cursor="hand2",
                           highlightthickness=1, highlightbackground=BORDER)
            row.pack(fill="x", padx=36, pady=3)
            lbl = tk.Label(row, text=f"  ▶  {name}", font=("Segoe UI", 12),
                           fg=TEXT, bg=SURFACE, anchor="w", padx=8, pady=10)
            lbl.pack(fill="x")

            def _enter(e, r=row, l=lbl):
                r.config(highlightbackground=ACCENT); l.config(fg=ACCENT)
            def _leave(e, r=row, l=lbl):
                r.config(highlightbackground=BORDER); l.config(fg=TEXT)

            for w in (row, lbl):
                w.bind("<Enter>",    _enter)
                w.bind("<Leave>",    _leave)
                w.bind("<Button-1>", lambda e, p=path: _open(p, root))
