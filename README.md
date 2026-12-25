# Spider-Verse GRUB2 Theme

A custom 1920×1080 **Spider-Verse (Miles Morales)** GRUB2 bootloader theme featuring a comic halftone selection bar, spray-painted red spider emblem, **Space Grotesk** typography, and wallpaper-matched colors.

![Spider-Verse GRUB2 Theme Preview](preview.png)

## Features

- **Custom selection bar** (`select_{w,c,e}.png`): midnight-navy brush bar (`#0a0c1a`) with clipped crimson halftone dots, torn brush tip, neon cyan bottom streak (`#40e8de`), and red spray-painted spider emblem.
- **Wallpaper-matched typography**:
  - **Space Grotesk Bold** (`22px`) for boot entries
  - **Space Grotesk Medium** (`17px` / `15px`) for hint, countdown, and GRUB terminal
  - Neon cyan (`#54f5ec`) highlighted entry, deep suit-indigo (`#15122e`) unselected text & hint, crimson (`#c81632`) timeout counter.
- **Full-width unclipped labels**: `730px` center segment fits long Fedora kernel titles like `Fedora Linux (7.3.10-300.fc45.x86_64) 45 (Workstation Edition)` cleanly with no `menu_pixmap_style` double-padding.
- **Transparent terminal box** (`blank_*.png`): 9-slice transparent PNGs prevent the solid black rectangle flash when pressing Enter.
- **GRUB 2 strict compatibility**: integer pixel/percentage layout values, non-interlaced 32-bit RGBA PNG slices, verified `.pf2` font names with `↑`/`↓` glyphs, and SELinux context restore (`restorecon`) on Fedora.

## Installation

Supports Fedora/RHEL (`grub2-mkconfig`), Arch/Manjaro (`grub-mkconfig`), and Ubuntu/Debian (adjust `GRUB_CFG` if needed).

```bash
git clone https://github.com/Rohithsilent/spider-verse-grub-theme.git
cd spider-verse-grub-theme
sudo ./install.sh 10
```

The optional numeric argument sets `GRUB_TIMEOUT` in seconds (default: `10`).

`install.sh` automatically:
1. Installs theme assets to `/usr/share/grub/themes/spider-verse` (Fedora) or `/boot/grub/themes/spider-verse` (Arch/Debian-family).
2. Backs up `/etc/default/grub` to `/etc/default/grub.bak` (without overwriting an existing backup).
3. Sets `GRUB_THEME`, `GRUB_GFXMODE=1920x1080x32`, and `GRUB_TIMEOUT`.
4. Regenerates `grub.cfg`.

## Revert / Uninstall

**Fedora / RHEL:**
```bash
sudo cp /etc/default/grub.bak /etc/default/grub
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
sudo rm -rf /usr/share/grub/themes/spider-verse
```

**Arch / Manjaro / Ubuntu / Debian:**
```bash
sudo cp /etc/default/grub.bak /etc/default/grub
sudo grub-mkconfig -o /boot/grub/grub.cfg
sudo rm -rf /boot/grub/themes/spider-verse
```

## Rebuilding Assets

You only need this if you want to customize the colors, bar dimensions, or wallpaper.

Requirements: Python 3, `pillow`, `numpy`, and `grub2-mkfont` (or `grub-mkfont`).

```bash
# Regenerate bar, blank slices, and theme.txt without touching fonts
python3 build_theme.py --skip-fonts

# Full rebuild including Space Grotesk .pf2 fonts and preview.png
# Place SpaceGrotesk-Bold.ttf and SpaceGrotesk-Medium.ttf inside ./fonts/
python3 build_theme.py --bg path/to/wallpaper.jpg --fonts-dir ./fonts
```

## Credits & License

- Theme scripts, layout, and generated UI assets (`build_theme.py`, `install.sh`, `theme.txt`, `select_*.png`, `blank_*.png`) are licensed under the [MIT License](LICENSE).
- **[Space Grotesk](https://github.com/floriankarsten/space-grotesk)** by Florian Karsten is licensed under the SIL Open Font License 1.1.
- The Miles Morales / Spider-Verse background artwork belongs to its original creator and respective rights holders; it is included strictly for personal desktop/bootloader customization.
