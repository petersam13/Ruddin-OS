"""Rudiin Kalkylator — stor och lättanvänd."""
import tkinter as tk
from shell.macos_window import make_window
from shell.notification  import notify

BG      = "#1c1c24"
DISP_BG = "#141420"
BTN_NUM = "#2e2e3e"
BTN_OP  = "#3a3a5a"
BTN_AC  = "#505068"
BTN_EQ  = "#2a6dd4"
TEXT    = "#f0f0fa"
TEXT2   = "#a0a0c0"

def launch(root):
    win, content = make_window(root, "Kalkylator", 380, 560, resizable=False)
    win.configure(bg=BG)
    content.configure(bg=BG)

    expr    = [""]   # current expression string
    just_eq = [False]

    # ── Display ───────────────────────────────────────────────────────
    disp = tk.Frame(content, bg=DISP_BG)
    disp.pack(fill="x", padx=0, pady=0)

    hist_var = tk.StringVar(value="")
    tk.Label(disp, textvariable=hist_var,
             font=("Segoe UI", 13), fg=TEXT2, bg=DISP_BG,
             anchor="e").pack(fill="x", padx=16, pady=(16, 0))

    main_var = tk.StringVar(value="0")
    tk.Label(disp, textvariable=main_var,
             font=("Segoe UI", 36, "bold"), fg=TEXT, bg=DISP_BG,
             anchor="e").pack(fill="x", padx=16, pady=(0, 16))

    tk.Frame(content, bg="#28283a", height=1).pack(fill="x")

    # ── Button grid ───────────────────────────────────────────────────
    grid = tk.Frame(content, bg=BG)
    grid.pack(fill="both", expand=True, padx=6, pady=6)

    # Layout: (label, colspan, bg, text_color, action)
    ROWS = [
        [("AC",  1, BTN_AC,  TEXT,  "ac"),
         ("±",   1, BTN_AC,  TEXT,  "neg"),
         ("%",   1, BTN_AC,  TEXT,  "pct"),
         ("÷",   1, BTN_OP,  TEXT,  "/")],

        [("7",   1, BTN_NUM, TEXT,  "7"),
         ("8",   1, BTN_NUM, TEXT,  "8"),
         ("9",   1, BTN_NUM, TEXT,  "9"),
         ("×",   1, BTN_OP,  TEXT,  "*")],

        [("4",   1, BTN_NUM, TEXT,  "4"),
         ("5",   1, BTN_NUM, TEXT,  "5"),
         ("6",   1, BTN_NUM, TEXT,  "6"),
         ("−",   1, BTN_OP,  TEXT,  "-")],

        [("1",   1, BTN_NUM, TEXT,  "1"),
         ("2",   1, BTN_NUM, TEXT,  "2"),
         ("3",   1, BTN_NUM, TEXT,  "3"),
         ("+",   1, BTN_OP,  TEXT,  "+")],

        [("0",   2, BTN_NUM, TEXT,  "0"),
         (",",   1, BTN_NUM, TEXT,  "."),
         ("=",   1, BTN_EQ,  TEXT,  "=")],
    ]

    def _btn(parent, label, colspan, bg, fg, action, row, col):
        PAD = 4
        f = tk.Frame(parent, bg=bg, cursor="hand2")
        f.grid(row=row, column=col, columnspan=colspan,
               padx=PAD, pady=PAD, sticky="nsew")

        lbl = tk.Label(f, text=label, font=("Segoe UI", 22, "bold"),
                       fg=fg, bg=bg, cursor="hand2")
        lbl.pack(expand=True, fill="both", ipady=10)

        def press(_=None):
            _handle(action)

        def enter(_): f.config(bg=_lighten(bg)); lbl.config(bg=_lighten(bg))
        def leave(_): f.config(bg=bg);           lbl.config(bg=bg)

        f.bind("<Button-1>",   press)
        lbl.bind("<Button-1>", press)
        f.bind("<Enter>",      enter); lbl.bind("<Enter>", enter)
        f.bind("<Leave>",      leave); lbl.bind("<Leave>", leave)

    def _lighten(c):
        h = c.lstrip("#")
        r, g, b = (min(255, int(h[i:i+2], 16) + 28) for i in (0, 2, 4))
        return f"#{r:02x}{g:02x}{b:02x}"

    # Build grid
    for ri, row_def in enumerate(ROWS):
        grid.rowconfigure(ri, weight=1)
        col = 0
        for label, colspan, bg, fg, action in row_def:
            _btn(grid, label, colspan, bg, fg, action, ri, col)
            col += colspan
    for c in range(4):
        grid.columnconfigure(c, weight=1)

    # ── Logic ─────────────────────────────────────────────────────────

    def _handle(action):
        e = expr[0]

        if action == "ac":
            expr[0] = ""
            hist_var.set("")
            main_var.set("0")
            just_eq[0] = False
            return

        if action == "neg":
            try:
                val = float(_eval(e) if e else "0")
                expr[0] = str(-val if val != int(-val) else int(-val))
                main_var.set(expr[0])
            except Exception:
                pass
            return

        if action == "pct":
            try:
                val = float(_eval(e) if e else "0") / 100
                expr[0] = str(val if val != int(val) else int(val))
                main_var.set(expr[0])
            except Exception:
                pass
            return

        if action == "=":
            if not e:
                return
            try:
                result = _eval(e)
                hist_var.set(_pretty(e) + " =")
                expr[0] = str(result)
                main_var.set(_fmt(result))
                just_eq[0] = True
            except ZeroDivisionError:
                main_var.set("Delat med 0")
                expr[0] = ""
            except Exception:
                main_var.set("Fel")
                expr[0] = ""
            return

        # Digit or operator
        if just_eq[0] and action in "0123456789.":
            expr[0] = ""
            hist_var.set("")
        just_eq[0] = False

        expr[0] += action
        # Show clean version
        display = expr[0].replace("*", "×").replace("/", "÷").replace("-", "−")
        main_var.set(display)

    def _eval(e):
        result = eval(e, {"__builtins__": {}})  # noqa: S307
        if isinstance(result, float) and result == int(result):
            return int(result)
        return result

    def _fmt(val):
        s = str(val)
        if "." in s and len(s) > 12:
            return f"{val:.8g}"
        return s

    def _pretty(e):
        return e.replace("*", "×").replace("/", "÷").replace("-", "−")

    # Keyboard input
    def _key(e):
        k = e.char
        if k in "0123456789.+-":
            _handle(k)
        elif k in "*/":
            _handle(k)
        elif e.keysym in ("Return", "KP_Enter"):
            _handle("=")
        elif e.keysym == "BackSpace":
            if expr[0]:
                expr[0] = expr[0][:-1]
                main_var.set(expr[0] or "0")
        elif e.keysym == "Escape":
            _handle("ac")

    win.bind("<Key>", _key)
    win.focus_set()
