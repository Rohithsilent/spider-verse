#!/usr/bin/env bash
set -euo pipefail

THEME_NAME="spider-verse"
THEME_SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TIMEOUT="${1:-10}"

if [[ "$EUID" -ne 0 ]]; then
    echo "Please run with sudo: sudo $0 [timeout_seconds]"
    exit 1
fi

# Detect distro GRUB paths and mkconfig command
if command -v grub2-mkconfig >/dev/null 2>&1; then
    GRUB_MKCONFIG="grub2-mkconfig"
    THEME_DST="/usr/share/grub/themes/$THEME_NAME"
    GRUB_CFG="/boot/grub2/grub.cfg"
elif command -v grub-mkconfig >/dev/null 2>&1; then
    GRUB_MKCONFIG="grub-mkconfig"
    THEME_DST="/boot/grub/themes/$THEME_NAME"
    GRUB_CFG="/boot/grub/grub.cfg"
else
    echo "Error: neither grub2-mkconfig nor grub-mkconfig was found."
    exit 1
fi

echo "[1/4] Copying theme to $THEME_DST..."
rm -rf "$THEME_DST"
mkdir -p "$THEME_DST"
cp -f \
    "$THEME_SRC"/background.png \
    "$THEME_SRC"/theme.txt \
    "$THEME_SRC"/*.pf2 \
    "$THEME_SRC"/select_*.png \
    "$THEME_SRC"/blank_*.png \
    "$THEME_DST/"
chmod 755 "$THEME_DST"
chmod 644 "$THEME_DST"/*
if command -v restorecon >/dev/null 2>&1; then
    restorecon -Rv "$THEME_DST" >/dev/null 2>&1 || true
fi

echo "[2/4] Backing up /etc/default/grub -> /etc/default/grub.bak..."
cp -n /etc/default/grub /etc/default/grub.bak

echo "[3/4] Updating /etc/default/grub (theme, 1920x1080, timeout=${TIMEOUT}s)..."
if grep -q '^GRUB_THEME=' /etc/default/grub; then
    sed -i "s|^GRUB_THEME=.*|GRUB_THEME=\"$THEME_DST/theme.txt\"|" /etc/default/grub
else
    echo "GRUB_THEME=\"$THEME_DST/theme.txt\"" >> /etc/default/grub
fi

if grep -q '^GRUB_GFXMODE=' /etc/default/grub; then
    sed -i 's|^GRUB_GFXMODE=.*|GRUB_GFXMODE=1920x1080x32|' /etc/default/grub
else
    echo 'GRUB_GFXMODE=1920x1080x32' >> /etc/default/grub
fi

if grep -q '^GRUB_TIMEOUT=' /etc/default/grub; then
    sed -i "s|^GRUB_TIMEOUT=.*|GRUB_TIMEOUT=${TIMEOUT}|" /etc/default/grub
else
    echo "GRUB_TIMEOUT=${TIMEOUT}" >> /etc/default/grub
fi

echo "[4/4] Rebuilding $GRUB_CFG..."
"$GRUB_MKCONFIG" -o "$GRUB_CFG"

echo "Done! Reboot to enjoy your Spider-Verse GRUB menu."
echo "(To revert: sudo cp /etc/default/grub.bak /etc/default/grub && sudo $GRUB_MKCONFIG -o $GRUB_CFG)"
