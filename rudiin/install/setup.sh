#!/bin/bash
# ══════════════════════════════════════════════
#  Rudiin OS — Installationsskript för Alpine Linux
# ══════════════════════════════════════════════
set -e

echo ""
echo "  ╔══════════════════════════════════╗"
echo "  ║      Rudiin OS — Installation    ║"
echo "  ╚══════════════════════════════════╝"
echo ""

# Uppdatera och installera beroenden
apk update && apk upgrade
apk add --no-cache \
    python3 py3-pip py3-tkinter \
    ttf-dejavu font-noto-emoji \
    xorg-server xf86-video-vesa \
    openbox xdotool \
    alsa-utils pulseaudio \
    firefox-esr \
    vlc \
    git curl

# Python-paket
pip3 install --no-cache-dir \
    pillow \
    pygame

# Kopiera Rudiin till /opt/
mkdir -p /opt/rudiin
cp -r "$(dirname "$0")/.." /opt/rudiin/

# Autostart med openbox
mkdir -p /etc/xdg/openbox
cat > /etc/xdg/openbox/autostart <<'AUTOSTART'
# Rudiin OS autostart
python3 /opt/rudiin/rudiin.py &
AUTOSTART

# Startskript
cat > /usr/local/bin/rudiin <<'SCRIPT'
#!/bin/bash
cd /opt/rudiin
exec python3 rudiin.py "$@"
SCRIPT
chmod +x /usr/local/bin/rudiin

echo ""
echo "  ✓ Rudiin OS installerat!"
echo "  Starta med: rudiin"
echo ""
