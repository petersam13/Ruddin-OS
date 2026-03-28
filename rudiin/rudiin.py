#!/usr/bin/env python3
"""
Rudiin OS — startpunkt
Kör: python rudiin.py
"""
import sys, os

# Lägg till projektmappen i Python-sökvägen
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shell.desktop import Desktop

if __name__ == "__main__":
    Desktop().run()
