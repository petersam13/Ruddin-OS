import json, os, tkinter as tk

_theme = None
_settings = None

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load():
    global _theme, _settings
    with open(os.path.join(BASE, "theme", "rudiin.json"), encoding="utf-8") as f:
        _theme = json.load(f)
    with open(os.path.join(BASE, "config", "settings.json"), encoding="utf-8") as f:
        _settings = json.load(f)

def c(key):
    return _theme["colors"][key]

def f(key):
    """Return best available font tuple."""
    scale = _settings["display"].get("font_scale", 1.0)
    # Try preferred fonts, fall back gracefully
    preferred = _theme["fonts"].get(key)
    fallback  = _theme.get("fonts_fallback", {}).get(key, preferred)
    name, size, weight = fallback  # always use fallback (safe on Windows)
    return (name, max(10, int(size * scale)), weight)

def dock():
    return _theme["dock"]

def setting(section, key):
    return _settings[section][key]

def apps():
    return [a for a in _settings["apps"] if a["enabled"]]
