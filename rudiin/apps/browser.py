"""Rudiin Internet — webbläsare med snabbval."""
import tkinter as tk
import webbrowser
from shell.macos_window import make_window
from shell.notification  import notify

BG      = "#1c1c24"
SURFACE = "#252530"
BORDER  = "#32323e"
ACCENT  = "#2a6dd4"
ACCENT2 = "#4a8dff"
TEXT    = "#e8e8f0"
TEXT2   = "#9090a8"
TEXT3   = "#505068"

BOOKMARKS = [
    ("🔍", "Google",      "https://www.google.com"),
    ("📰", "SVT Nyheter", "https://www.svt.se/nyheter"),
    ("🌦", "SMHI Väder",  "https://www.smhi.se"),
    ("📺", "SVT Play",    "https://www.svtplay.se"),
    ("🎵", "Spotify",     "https://open.spotify.com"),
    ("📧", "Gmail",       "https://mail.google.com"),
]

def launch(root):
    win, content = make_window(root, "Internet", 880, 600)
    win.configure(bg=BG); content.configure(bg=BG)

    # URL bar
    url_bar = tk.Frame(content, bg=SURFACE, pady=10)
    url_bar.pack(fill="x", padx=0, pady=0)

    tk.Label(url_bar, text="🌐", font=("Segoe UI Emoji", 15),
             bg=SURFACE, fg=TEXT2).pack(side="left", padx=(14, 6))

    url_var = tk.StringVar()
    entry = tk.Entry(url_bar, textvariable=url_var,
                     font=("Segoe UI", 14), bg="#141420",
                     fg=TEXT, insertbackground=TEXT, bd=0, relief="flat",
                     highlightthickness=1, highlightbackground=BORDER)
    entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

    def go():
        url = url_var.get().strip()
        if not url:
            return
        if not url.startswith("http"):
            url = "https://" + url
        webbrowser.open(url)
        notify(root, "Öppnar webbläsaren...", kind="info")

    go_btn = tk.Label(url_bar, text="  Öppna →  ", font=("Segoe UI", 13),
                      fg=TEXT, bg=ACCENT, cursor="hand2", pady=8)
    go_btn.pack(side="left", padx=(0, 12))
    go_btn.bind("<Button-1>", lambda _: go())
    go_btn.bind("<Enter>", lambda _: go_btn.config(bg=ACCENT2))
    go_btn.bind("<Leave>", lambda _: go_btn.config(bg=ACCENT))
    entry.bind("<Return>", lambda _: go())

    tk.Frame(content, bg=BORDER, height=1).pack(fill="x")

    # Bookmarks section
    tk.Label(content, text="Snabbval", font=("Segoe UI", 13),
             fg=TEXT2, bg=BG).pack(anchor="w", padx=20, pady=(16, 8))

    grid = tk.Frame(content, bg=BG)
    grid.pack(fill="x", padx=14)

    for i, (icon, name, url) in enumerate(BOOKMARKS):
        def open_bm(u=url, n=name):
            webbrowser.open(u)
            notify(root, f"Öppnar {n}...", kind="info")

        card = tk.Frame(grid, bg=SURFACE, cursor="hand2",
                        highlightthickness=1, highlightbackground=BORDER)
        card.grid(row=i // 3, column=i % 3, padx=6, pady=6, sticky="ew")

        inner = tk.Frame(card, bg=SURFACE, padx=14, pady=12)
        inner.pack(fill="x")

        tk.Label(inner, text=icon, font=("Segoe UI Emoji", 22),
                 bg=SURFACE, fg=TEXT).pack(side="left")
        tk.Label(inner, text=f"  {name}", font=("Segoe UI", 13),
                 bg=SURFACE, fg=TEXT).pack(side="left")

        def _on_enter(e, c=card):  c.config(highlightbackground=ACCENT2)
        def _on_leave(e, c=card):  c.config(highlightbackground=BORDER)

        for w in (card, inner) + tuple(inner.winfo_children()):
            try:
                w.bind("<Enter>",    _on_enter)
                w.bind("<Leave>",    _on_leave)
                w.bind("<Button-1>", lambda e, f=open_bm: f())
            except Exception:
                pass

    for c in range(3):
        grid.columnconfigure(c, weight=1)

    tk.Label(content, text="Webbsidan öppnas i din vanliga webbläsare.",
             font=("Segoe UI", 11), fg=TEXT3, bg=BG).pack(pady=18)
