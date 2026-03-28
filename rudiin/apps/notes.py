"""Rudiin Anteckningar — enkel anteckningsbok."""
import tkinter as tk
import json, os
from datetime import datetime
from shell.macos_window import make_window
from shell.notification  import notify
from shell import theme_engine as T

BASE      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "config", "notes.json")

BG      = "#1c1c24"
SIDEBAR = "#16161e"
SURFACE = "#252530"
BORDER  = "#32323e"
ACCENT  = "#4a9fff"
TEXT    = "#e8e8f0"
TEXT2   = "#9090a8"
TEXT3   = "#505068"

def _load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []

def _save(notes):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2, ensure_ascii=False)


def launch(root):
    notes   = _load()
    sel_idx = [None]

    win, content = make_window(root, "Anteckningar", 860, 580)
    win.configure(bg=BG)
    content.configure(bg=BG)

    # ── Layout ────────────────────────────────────────────────────────
    pane = tk.Frame(content, bg=BG)
    pane.pack(fill="both", expand=True)

    # Left sidebar
    sidebar = tk.Frame(pane, bg=SIDEBAR, width=240)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    # Sidebar header
    sh = tk.Frame(sidebar, bg=SIDEBAR)
    sh.pack(fill="x", padx=12, pady=(14, 8))
    tk.Label(sh, text="Anteckningar", font=("Segoe UI", 14, "bold"),
             fg=TEXT, bg=SIDEBAR).pack(side="left")

    new_btn = tk.Label(sh, text="＋", font=("Segoe UI", 18),
                       fg=ACCENT, bg=SIDEBAR, cursor="hand2")
    new_btn.pack(side="right")

    tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x")

    # Notes list
    list_frame = tk.Frame(sidebar, bg=SIDEBAR)
    list_frame.pack(fill="both", expand=True)

    # Right editor
    tk.Frame(pane, bg=BORDER, width=1).pack(side="left", fill="y")

    editor_frame = tk.Frame(pane, bg=BG)
    editor_frame.pack(side="left", fill="both", expand=True)

    # Title entry
    title_var = tk.StringVar()
    title_entry = tk.Entry(editor_frame, textvariable=title_var,
                           font=("Segoe UI", 18, "bold"),
                           bg=BG, fg=TEXT, insertbackground=TEXT,
                           bd=0, relief="flat", highlightthickness=0)
    title_entry.pack(fill="x", padx=20, pady=(18, 4))

    tk.Frame(editor_frame, bg=BORDER, height=1).pack(fill="x", padx=20)

    # Timestamp label
    ts_var = tk.StringVar(value="")
    tk.Label(editor_frame, textvariable=ts_var,
             font=("Segoe UI", 11), fg=TEXT3, bg=BG).pack(anchor="w", padx=20, pady=4)

    # Text body
    body = tk.Text(editor_frame,
                   font=("Segoe UI", 14), bg=BG, fg=TEXT,
                   insertbackground=TEXT, bd=0, relief="flat",
                   wrap="word", padx=20, pady=8,
                   highlightthickness=0, selectbackground=ACCENT,
                   spacing1=2, spacing3=2)
    body.pack(fill="both", expand=True)

    # Save bar
    save_bar = tk.Frame(editor_frame, bg=SURFACE, height=44)
    save_bar.pack(fill="x", side="bottom")
    save_bar.pack_propagate(False)

    def _save_btn_make(parent, text, color, cmd):
        b = tk.Label(parent, text=text, font=("Segoe UI", 12),
                     fg=TEXT, bg=color, padx=18, pady=10, cursor="hand2")
        b.bind("<Button-1>", lambda _: cmd())
        b.bind("<Enter>", lambda _: b.config(bg=_lighten(color)))
        b.bind("<Leave>", lambda _: b.config(bg=color))
        return b

    def _lighten(c):
        h = c.lstrip("#")
        r, g, b = (min(255, int(h[i:i+2], 16) + 20) for i in (0, 2, 4))
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── List rendering ────────────────────────────────────────────────

    def _render_list():
        for w in list_frame.winfo_children():
            w.destroy()
        if not notes:
            tk.Label(list_frame, text="Inga anteckningar ännu.\nTryck ＋ för att skapa.",
                     font=("Segoe UI", 12), fg=TEXT3, bg=SIDEBAR,
                     justify="center").pack(pady=40)
            return
        for i, note in enumerate(notes):
            is_sel = (i == sel_idx[0])
            row_bg = SURFACE if is_sel else SIDEBAR

            row = tk.Frame(list_frame, bg=row_bg, cursor="hand2")
            row.pack(fill="x", padx=6, pady=2)

            if is_sel:
                tk.Frame(row, bg=ACCENT, width=3).pack(side="left", fill="y")

            inner = tk.Frame(row, bg=row_bg, padx=10, pady=10)
            inner.pack(fill="x", side="left", expand=True)

            title_txt = note.get("title") or "Ingen rubrik"
            preview   = (note.get("body") or "").replace("\n", " ")[:40]
            ts        = note.get("ts", "")

            tk.Label(inner, text=title_txt, font=("Segoe UI", 12, "bold"),
                     fg=TEXT, bg=row_bg, anchor="w").pack(fill="x")
            tk.Label(inner, text=preview or "Tom anteckning",
                     font=("Segoe UI", 11), fg=TEXT2, bg=row_bg,
                     anchor="w").pack(fill="x")
            tk.Label(inner, text=ts[:10], font=("Segoe UI", 10),
                     fg=TEXT3, bg=row_bg, anchor="w").pack(fill="x")

            def _click(idx=i):
                _select(idx)

            for w in (row, inner) + tuple(inner.winfo_children()):
                try:
                    w.bind("<Button-1>", lambda e, f=_click: f())
                except Exception:
                    pass

            # Hover
            def _enter(e, r=row, i_=inner, bg=row_bg):
                if i != sel_idx[0]:
                    hbg = "#202030"
                    r.config(bg=hbg); i_.config(bg=hbg)
                    for c in i_.winfo_children(): c.config(bg=hbg)
            def _leave(e, r=row, i_=inner, bg=row_bg):
                if i != sel_idx[0]:
                    r.config(bg=bg); i_.config(bg=bg)
                    for c in i_.winfo_children(): c.config(bg=bg)
            row.bind("<Enter>",  _enter); inner.bind("<Enter>",  _enter)
            row.bind("<Leave>",  _leave); inner.bind("<Leave>",  _leave)

    def _select(idx):
        sel_idx[0] = idx
        note = notes[idx]
        title_var.set(note.get("title", ""))
        body.delete("1.0", "end")
        body.insert("1.0", note.get("body", ""))
        ts_var.set(note.get("ts", ""))
        _render_list()

    def _new_note():
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        notes.insert(0, {"title": "Ny anteckning", "body": "", "ts": ts})
        _save(notes)
        _select(0)

    def _save_note():
        if sel_idx[0] is None:
            return
        notes[sel_idx[0]]["title"] = title_var.get().strip() or "Utan rubrik"
        notes[sel_idx[0]]["body"]  = body.get("1.0", "end-1c")
        notes[sel_idx[0]]["ts"]    = datetime.now().strftime("%Y-%m-%d %H:%M")
        _save(notes)
        _render_list()
        notify(root, "Anteckning sparad!", kind="success")

    def _delete_note():
        if sel_idx[0] is None:
            return
        notes.pop(sel_idx[0])
        sel_idx[0] = None
        title_var.set(""); body.delete("1.0", "end"); ts_var.set("")
        _save(notes)
        _render_list()
        notify(root, "Anteckning borttagen.", kind="info")

    _save_btn_make(save_bar, "  💾  Spara  ", "#2a6dd4", _save_note).pack(
        side="left", padx=10, pady=6)
    _save_btn_make(save_bar, "  🗑  Ta bort  ", "#8c2020", _delete_note).pack(
        side="left", pady=6)

    new_btn.bind("<Button-1>", lambda _: _new_note())

    # Auto-save on typing (debounced)
    _autosave_id = [None]
    def _on_type(e=None):
        if _autosave_id[0]:
            win.after_cancel(_autosave_id[0])
        _autosave_id[0] = win.after(2000, _save_note)
    body.bind("<Key>", _on_type)
    title_entry.bind("<Key>", _on_type)

    # Keyboard shortcuts
    win.bind("<Control-s>", lambda _: _save_note())
    win.bind("<Control-n>", lambda _: _new_note())

    _render_list()

    # Select first note if exists
    if notes:
        _select(0)
    else:
        title_entry.focus_set()
