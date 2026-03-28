"""Rudiin Musik — musikspelare."""
import tkinter as tk
from tkinter import filedialog
import os
from shell.macos_window import make_window
from shell.notification  import notify

BG      = "#1c1c24"
SURFACE = "#252530"
BORDER  = "#32323e"
ACCENT  = "#fc3c44"
TEXT    = "#e8e8f0"
TEXT2   = "#9090a8"
TEXT3   = "#505068"

SUPPORTED = (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac")

try:
    import pygame
    pygame.mixer.init()
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False


def launch(root):
    win, content = make_window(root, "Musik", 520, 560, resizable=False)
    win.configure(bg=BG); content.configure(bg=BG)
    state = {"tracks": [], "idx": 0, "playing": False, "paused": False}

    # Album art area
    art_frame = tk.Frame(content, bg=SURFACE, width=200, height=200)
    art_frame.pack(pady=(24, 0))
    art_frame.pack_propagate(False)
    tk.Label(art_frame, text="🎵", font=("Segoe UI Emoji", 80),
             bg=SURFACE, fg=ACCENT).pack(expand=True)

    # Track info
    lbl_title = tk.Label(content, text="Ingen musik vald",
                         font=("Segoe UI", 15, "bold"), fg=TEXT, bg=BG,
                         wraplength=420)
    lbl_title.pack(pady=(16, 2))

    lbl_status = tk.Label(content, text="Välj en musikmapp för att börja",
                          font=("Segoe UI", 12), fg=TEXT2, bg=BG)
    lbl_status.pack()

    # Progress bar (cosmetic)
    prog_bg = tk.Frame(content, bg=SURFACE, height=4)
    prog_bg.pack(fill="x", padx=48, pady=16)
    prog_bar = tk.Frame(prog_bg, bg=ACCENT, height=4, width=0)
    prog_bar.pack(side="left", fill="y")

    def _animate_bar():
        if state["playing"] and not state["paused"]:
            cw = prog_bg.winfo_width() or 400
            cur = prog_bar.winfo_width()
            nw  = (cur + 2) % cw
            prog_bar.config(width=nw)
        win.after(80, _animate_bar)
    win.after(200, _animate_bar)

    # Controls
    ctrl = tk.Frame(content, bg=BG)
    ctrl.pack(pady=4)

    def ctrl_lbl(text, cmd, size=22):
        l = tk.Label(ctrl, text=text, font=("Segoe UI Emoji", size),
                     fg=TEXT, bg=BG, cursor="hand2")
        l.bind("<Button-1>", lambda _: cmd())
        l.bind("<Enter>", lambda _: l.config(fg=ACCENT))
        l.bind("<Leave>", lambda _: l.config(fg=TEXT))
        return l

    def prev_track():
        if state["tracks"]:
            state["idx"] = (state["idx"] - 1) % len(state["tracks"])
            _play()

    def next_track():
        if state["tracks"]:
            state["idx"] = (state["idx"] + 1) % len(state["tracks"])
            _play()

    def toggle():
        if not state["tracks"]:
            return
        if not HAS_PYGAME:
            notify(root, "Installera pygame:  pip install pygame", kind="warning")
            return
        if state["paused"]:
            pygame.mixer.music.unpause()
            state.update(paused=False, playing=True)
            btn_play.config(text="⏸")
            lbl_status.config(text="Spelar ♪")
        elif state["playing"]:
            pygame.mixer.music.pause()
            state.update(paused=True)
            btn_play.config(text="▶")
            lbl_status.config(text="Pausad")
        else:
            _play()

    def _play():
        if not state["tracks"] or not HAS_PYGAME:
            return
        p = state["tracks"][state["idx"]]
        pygame.mixer.music.load(p)
        pygame.mixer.music.play()
        state.update(playing=True, paused=False)
        prog_bar.config(width=0)
        name = os.path.splitext(os.path.basename(p))[0]
        lbl_title.config(text=name)
        lbl_status.config(text=f"Spår {state['idx']+1} av {len(state['tracks'])}")
        btn_play.config(text="⏸")

    def stop():
        if HAS_PYGAME:
            pygame.mixer.music.stop()
        state.update(playing=False, paused=False)
        btn_play.config(text="▶")
        lbl_status.config(text="Stoppad")
        prog_bar.config(width=0)

    def open_folder():
        folder = filedialog.askdirectory(parent=win, title="Välj musikmapp")
        if not folder:
            return
        tracks = sorted([
            os.path.join(folder, f) for f in os.listdir(folder)
            if f.lower().endswith(SUPPORTED)
        ])
        if not tracks:
            notify(root, "Inga musikfiler hittades.", kind="warning")
            return
        state["tracks"] = tracks
        state["idx"]    = 0
        notify(root, f"{len(tracks)} låtar hittades!", kind="success")
        _play()

    ctrl_lbl("⏮", prev_track, 20).pack(side="left", padx=14)
    btn_play = ctrl_lbl("▶", toggle, 26)
    btn_play.pack(side="left", padx=16)
    ctrl_lbl("⏹", stop, 20).pack(side="left", padx=8)
    ctrl_lbl("⏭", next_track, 20).pack(side="left", padx=14)

    # Open folder button
    open_btn = tk.Label(content, text="  📁  Öppna musikmapp  ",
                        font=("Segoe UI", 13), fg=TEXT, bg=SURFACE,
                        pady=12, cursor="hand2",
                        highlightthickness=1, highlightbackground=BORDER)
    open_btn.pack(pady=20)
    open_btn.bind("<Button-1>", lambda _: open_folder())
    open_btn.bind("<Enter>", lambda _: open_btn.config(bg="#32323e"))
    open_btn.bind("<Leave>", lambda _: open_btn.config(bg=SURFACE))

    if not HAS_PYGAME:
        tk.Label(content, text="⚠  pip install pygame  krävs för uppspelning",
                 font=("Segoe UI", 11), fg="#f0a820", bg=BG).pack()
