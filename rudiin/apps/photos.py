"""Rudiin Bilder — bildvisare."""
import tkinter as tk
from tkinter import filedialog
import os
from shell.macos_window import make_window
from shell.notification  import notify

BG      = "#141420"
TOOLBAR = "#1e1e2a"
BORDER  = "#2e2e3e"
ACCENT  = "#2a6dd4"
TEXT    = "#e8e8f0"
TEXT2   = "#9090a8"
TEXT3   = "#505068"

SUPPORTED = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tiff")

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def launch(root):
    win, content = make_window(root, "Bilder", 1020, 680)
    win.configure(bg=BG); content.configure(bg=BG)
    state = {"images": [], "idx": 0, "photo": None}

    # Toolbar
    tb = tk.Frame(content, bg=TOOLBAR, height=46)
    tb.pack(fill="x")
    tb.pack_propagate(False)

    def tb_btn(text, cmd, accent=False):
        bg = ACCENT if accent else "#2e2e40"
        b = tk.Label(tb, text=text, font=("Segoe UI", 12),
                     fg=TEXT, bg=bg, padx=16, pady=10, cursor="hand2")
        b.bind("<Button-1>", lambda _: cmd())
        b.bind("<Enter>", lambda _: b.config(bg=_lighten(bg)))
        b.bind("<Leave>", lambda _: b.config(bg=bg))
        return b

    def _lighten(c):
        h = c.lstrip("#")
        r, g, b = (min(255, int(h[i:i+2], 16) + 22) for i in (0, 2, 4))
        return f"#{r:02x}{g:02x}{b:02x}"

    def prev_img():
        if state["images"]:
            state["idx"] = (state["idx"] - 1) % len(state["images"])
            show()

    def next_img():
        if state["images"]:
            state["idx"] = (state["idx"] + 1) % len(state["images"])
            show()

    def open_folder():
        folder = filedialog.askdirectory(parent=win, title="Välj bildmapp")
        if not folder:
            return
        imgs = sorted([
            os.path.join(folder, f) for f in os.listdir(folder)
            if f.lower().endswith(SUPPORTED)
        ])
        if not imgs:
            notify(root, "Inga bilder hittades i den mappen.", kind="warning")
            return
        state["images"] = imgs
        state["idx"] = 0
        notify(root, f"{len(imgs)} bilder laddade.", kind="success")
        win.after(80, show)

    tb_btn("◀  Föregående", prev_img).pack(side="left", padx=(10, 2), pady=4)
    tb_btn("Nästa  ▶",      next_img).pack(side="left", padx=2,       pady=4)

    lbl_info = tk.Label(tb, text="Ingen bild vald", font=("Segoe UI", 12),
                        fg=TEXT2, bg=TOOLBAR)
    lbl_info.pack(side="left", padx=16)

    tb_btn("📁  Öppna mapp", open_folder, accent=True).pack(side="right", padx=10, pady=4)

    tk.Frame(content, bg=BORDER, height=1).pack(fill="x")

    # Image canvas
    canvas = tk.Canvas(content, bg=BG, bd=0, highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    def show():
        if not state["images"]:
            return
        path = state["images"][state["idx"]]
        canvas.delete("all")
        cw = canvas.winfo_width()  or 960
        ch = canvas.winfo_height() or 580

        if not HAS_PIL:
            canvas.create_text(cw//2, ch//2,
                text="Installera Pillow för bildvisning:\npip install Pillow",
                fill=TEXT2, font=("Segoe UI", 14), justify="center")
            return
        try:
            img = Image.open(path)
            img.thumbnail((cw - 20, ch - 20), Image.LANCZOS)
            state["photo"] = ImageTk.PhotoImage(img)
            canvas.create_image(cw//2, ch//2, anchor="center", image=state["photo"])
        except Exception as e:
            canvas.create_text(cw//2, ch//2,
                text=f"Kunde inte öppna bilden.\n{e}",
                fill="#e05050", font=("Segoe UI", 13), justify="center")

        name  = os.path.basename(path)
        count = f"{state['idx']+1} / {len(state['images'])}"
        lbl_info.config(text=f"{name}   {count}")

    # Placeholder
    canvas.create_text(500, 300,
        text="📁  Öppna en mapp med bilder",
        fill=TEXT3, font=("Segoe UI", 16))

    win.bind("<Left>",  lambda _: prev_img())
    win.bind("<Right>", lambda _: next_img())
