"""Rudiin Inställningar."""
import tkinter as tk
import json, os
from shell.macos_window import make_window
from shell.notification  import notify

BG      = "#1c1c24"
SIDEBAR = "#16161e"
SURFACE = "#252530"
BORDER  = "#32323e"
ACCENT  = "#2a6dd4"
TEXT    = "#e8e8f0"
TEXT2   = "#9090a8"
TEXT3   = "#505068"

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG  = os.path.join(BASE, "config", "settings.json")


def launch(root):
    with open(CFG, encoding="utf-8") as f:
        cfg = json.load(f)

    win, content = make_window(root, "Inställningar", 660, 520, resizable=False)
    win.configure(bg=BG); content.configure(bg=BG)

    # ── Sidebar ───────────────────────────────────────────────────────
    sidebar = tk.Frame(content, bg=SIDEBAR, width=190)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="Inställningar", font=("Segoe UI", 13, "bold"),
             fg=TEXT, bg=SIDEBAR).pack(anchor="w", padx=14, pady=(16, 4))
    tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x")

    SECTIONS = [("👤", "Konto"), ("🎨", "Utseende"), ("♿", "Tillgänglighet")]
    active = [0]
    s_rows = []

    def _select_section(idx):
        active[0] = idx
        for i, (row, icon_lbl, txt_lbl) in enumerate(s_rows):
            is_sel = (i == idx)
            bg = ACCENT if is_sel else SIDEBAR
            row.config(bg=bg); icon_lbl.config(bg=bg); txt_lbl.config(bg=bg)

    for i, (icon, label) in enumerate(SECTIONS):
        row = tk.Frame(sidebar, bg=SIDEBAR, cursor="hand2")
        row.pack(fill="x", padx=6, pady=2)
        icon_lbl = tk.Label(row, text=icon, font=("Segoe UI Emoji", 14),
                            bg=SIDEBAR, fg=TEXT, padx=8, pady=10)
        icon_lbl.pack(side="left")
        txt_lbl = tk.Label(row, text=label, font=("Segoe UI", 13),
                           bg=SIDEBAR, fg=TEXT, pady=10)
        txt_lbl.pack(side="left")
        s_rows.append((row, icon_lbl, txt_lbl))
        idx_cap = i
        for w in (row, icon_lbl, txt_lbl):
            w.bind("<Button-1>", lambda e, n=idx_cap: _select_section(n))

    _select_section(0)

    tk.Frame(content, bg=BORDER, width=1).pack(side="left", fill="y")

    # ── Main area ─────────────────────────────────────────────────────
    main = tk.Frame(content, bg=BG)
    main.pack(side="left", fill="both", expand=True, padx=28, pady=22)

    # Vars
    name_var  = tk.StringVar(value=cfg["system"]["user"])
    scale_var = tk.DoubleVar(value=cfg["display"].get("font_scale", 1.0))
    hc_var    = tk.BooleanVar(value=cfg["display"].get("high_contrast", False))
    fs_var    = tk.BooleanVar(value=cfg["display"].get("fullscreen", True))

    def field_label(text):
        tk.Label(main, text=text, font=("Segoe UI", 11),
                 fg=TEXT2, bg=BG).pack(anchor="w", pady=(14, 3))

    def text_field(var):
        e = tk.Entry(main, textvariable=var, font=("Segoe UI", 14),
                     bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                     bd=0, relief="flat",
                     highlightthickness=1, highlightbackground=BORDER)
        e.pack(fill="x", ipady=8, padx=1)

    def toggle_field(var, label):
        row = tk.Frame(main, bg=BG)
        row.pack(fill="x", pady=(14, 0))
        tk.Label(row, text=label, font=("Segoe UI", 13),
                 fg=TEXT, bg=BG).pack(side="left")
        tk.Checkbutton(row, variable=var, bg=BG, fg=TEXT,
                       selectcolor=ACCENT, activebackground=BG,
                       highlightthickness=0).pack(side="right")

    field_label("Ditt namn")
    text_field(name_var)

    field_label("Textstorlek")
    scale_row = tk.Frame(main, bg=BG)
    scale_row.pack(fill="x")
    tk.Scale(scale_row, variable=scale_var, from_=0.8, to=1.6,
             resolution=0.1, orient="horizontal", length=300,
             bg=BG, fg=TEXT, troughcolor=SURFACE,
             highlightthickness=0, bd=0, sliderrelief="flat",
             activebackground=ACCENT).pack(side="left")
    sz_lbl = tk.Label(scale_row, font=("Segoe UI", 12), fg=TEXT2, bg=BG)
    sz_lbl.pack(side="left", padx=8)
    def _update_sz_lbl(*_):
        sz_lbl.config(text=f"{scale_var.get():.1f}×")
    scale_var.trace_add("write", _update_sz_lbl)
    _update_sz_lbl()

    toggle_field(hc_var, "Hög kontrast")
    toggle_field(fs_var,  "Helskärmsläge vid start")

    def save():
        cfg["system"]["user"]          = name_var.get().strip() or "Användare"
        cfg["display"]["font_scale"]   = round(scale_var.get(), 1)
        cfg["display"]["high_contrast"] = hc_var.get()
        cfg["display"]["fullscreen"]   = fs_var.get()
        with open(CFG, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
        notify(root, "Inställningar sparade! Starta om för att se ändringar.", kind="success")
        win.destroy()

    save_btn = tk.Label(main, text="  Spara inställningar  ",
                        font=("Segoe UI", 13), fg=TEXT, bg=ACCENT,
                        pady=12, cursor="hand2")
    save_btn.pack(pady=24, anchor="w")
    save_btn.bind("<Button-1>", lambda _: save())

    win.bind("<Return>", lambda _: save())
