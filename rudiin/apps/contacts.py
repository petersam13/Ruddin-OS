"""Rudiin Kontakter — kontaktbok."""
import tkinter as tk
import json, os
from shell.macos_window import make_window
from shell.notification  import notify

BG      = "#1c1c24"
SIDEBAR = "#16161e"
SURFACE = "#252530"
BORDER  = "#32323e"
ACCENT  = "#34c759"
ACCENT2 = "#5ae080"
TEXT    = "#e8e8f0"
TEXT2   = "#9090a8"
TEXT3   = "#505068"

BASE      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "config", "contacts.json")

def _load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []

def _save(contacts):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=2, ensure_ascii=False)


def launch(root):
    contacts = _load()
    sel_idx  = [None]

    win, content = make_window(root, "Kontakter", 820, 580)
    win.configure(bg=BG); content.configure(bg=BG)

    # ── Two-pane layout ───────────────────────────────────────────────
    sidebar = tk.Frame(content, bg=SIDEBAR, width=250)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    sh = tk.Frame(sidebar, bg=SIDEBAR)
    sh.pack(fill="x", padx=12, pady=(14, 8))
    tk.Label(sh, text="Kontakter", font=("Segoe UI", 14, "bold"),
             fg=TEXT, bg=SIDEBAR).pack(side="left")
    new_lbl = tk.Label(sh, text="＋", font=("Segoe UI", 18),
                       fg=ACCENT, bg=SIDEBAR, cursor="hand2")
    new_lbl.pack(side="right")

    tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x")

    list_frame = tk.Frame(sidebar, bg=SIDEBAR)
    list_frame.pack(fill="both", expand=True)

    tk.Frame(content, bg=BORDER, width=1).pack(side="left", fill="y")

    # Right: editor
    right = tk.Frame(content, bg=BG)
    right.pack(side="left", fill="both", expand=True, padx=28, pady=20)

    # Avatar
    avatar = tk.Label(right, text="👤", font=("Segoe UI Emoji", 48),
                      bg=BG, fg=TEXT2)
    avatar.pack(pady=(8, 16))

    # Fields
    fields = {}
    for label, key in [("Namn", "name"), ("Telefon", "phone"),
                        ("E-post", "email"), ("Anteckning", "note")]:
        tk.Label(right, text=label, font=("Segoe UI", 11),
                 fg=TEXT2, bg=BG).pack(anchor="w", pady=(10, 2))
        var = tk.StringVar()
        e = tk.Entry(right, textvariable=var, font=("Segoe UI", 14),
                     bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                     bd=0, relief="flat",
                     highlightthickness=1, highlightbackground=BORDER)
        e.pack(fill="x", ipady=8, padx=1)
        fields[key] = var

    # ── List rendering ────────────────────────────────────────────────

    def _render():
        for w in list_frame.winfo_children():
            w.destroy()
        if not contacts:
            tk.Label(list_frame, text="Inga kontakter.\nTryck ＋ för att lägga till.",
                     font=("Segoe UI", 12), fg=TEXT3, bg=SIDEBAR,
                     justify="center").pack(pady=40)
            return
        for i, c in enumerate(contacts):
            is_sel = (i == sel_idx[0])
            row_bg = SURFACE if is_sel else SIDEBAR

            row = tk.Frame(list_frame, bg=row_bg, cursor="hand2")
            row.pack(fill="x", padx=6, pady=2)
            if is_sel:
                tk.Frame(row, bg=ACCENT, width=3).pack(side="left", fill="y")

            inner = tk.Frame(row, bg=row_bg, padx=10, pady=10)
            inner.pack(fill="x", side="left", expand=True)

            name   = c.get("name") or "Okänd"
            phone  = c.get("phone", "")
            initials = (name[0].upper() if name else "?")

            # Initials badge
            badge = tk.Canvas(inner, width=34, height=34, bg=row_bg,
                              bd=0, highlightthickness=0)
            badge.pack(side="left", padx=(0, 8))
            badge.create_oval(1, 1, 33, 33, fill=ACCENT, outline="")
            badge.create_text(17, 17, text=initials,
                              font=("Segoe UI", 13, "bold"), fill="#0a1a0a")

            info = tk.Frame(inner, bg=row_bg)
            info.pack(side="left", fill="x")
            tk.Label(info, text=name, font=("Segoe UI", 12, "bold"),
                     fg=TEXT, bg=row_bg, anchor="w").pack(fill="x")
            tk.Label(info, text=phone or "Ingen telefon", font=("Segoe UI", 11),
                     fg=TEXT2, bg=row_bg, anchor="w").pack(fill="x")

            def _click(idx=i): _select(idx)

            for w in (row, inner, badge, info) + tuple(info.winfo_children()):
                try:
                    w.bind("<Button-1>", lambda e, f=_click: f())
                except Exception:
                    pass

    def _select(idx):
        sel_idx[0] = idx
        c = contacts[idx]
        for k, v in fields.items():
            v.set(c.get(k, ""))
        _render()

    def _new():
        for v in fields.values():
            v.set("")
        sel_idx[0] = None
        _render()

    def _save_contact():
        name = fields["name"].get().strip()
        if not name:
            notify(root, "Namn krävs.", kind="warning")
            return
        data = {k: v.get().strip() for k, v in fields.items()}
        if sel_idx[0] is not None:
            contacts[sel_idx[0]] = data
        else:
            contacts.append(data)
            sel_idx[0] = len(contacts) - 1
        _save(contacts)
        _render()
        notify(root, f"'{name}' sparad!", kind="success")

    def _delete():
        if sel_idx[0] is None:
            return
        contacts.pop(sel_idx[0])
        sel_idx[0] = None
        _new()
        _save(contacts)
        notify(root, "Kontakt borttagen.", kind="info")

    new_lbl.bind("<Button-1>", lambda _: _new())

    # Buttons
    btn_row = tk.Frame(right, bg=BG)
    btn_row.pack(fill="x", pady=18)

    for text, cmd, color in [("Spara", _save_contact, ACCENT),
                               ("Ny",    _new,          "#2a6dd4"),
                               ("Ta bort", _delete,     "#8c2020")]:
        b = tk.Label(btn_row, text=text, font=("Segoe UI", 12),
                     fg=TEXT, bg=color, padx=20, pady=8, cursor="hand2")
        b.pack(side="left", padx=4)
        b.bind("<Button-1>", lambda e, f=cmd: f())

    _render()
    if contacts:
        _select(0)
