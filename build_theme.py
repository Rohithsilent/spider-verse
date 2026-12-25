#!/usr/bin/env python3
"""Build a Spider-Verse (Miles Morales) GRUB2 theme from a 16:9 wallpaper."""
import argparse
import math
import random
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = Path(__file__).resolve().parent
SRC_BG = BASE_DIR / "background.png"
OUT_DIR = BASE_DIR
PREVIEW_PATH = BASE_DIR / "preview.png"
FONTS_DIR = BASE_DIR / "fonts"

W, H = 1920, 1080
BAR_H = 68
WEST_W = 200
CENTER_W = 730
EAST_W = 170

# Spider-Verse palette matched directly to the wallpaper
NAVY = (10, 12, 26)
NAVY_MID = (18, 20, 42)
RED = (232, 28, 56)
RED_BRIGHT = (248, 42, 66)
CYAN = (64, 232, 222)
CYAN_GLOW = (110, 252, 244)
TEXT_SELECTED = "#54f5ec"   # Neon Spider-Verse cyan on the midnight-navy brush bar
TEXT_NORMAL = "#15122e"     # Deep suit-indigo ink over the vibrant pink/cyan skyline
TEXT_HINT = "#15122e"
TEXT_TIMEOUT = "#c81632"    # Bold Spider-Verse crimson countdown


def make_background() -> Image.Image:
    im = Image.open(SRC_BG).convert("RGB")
    im = im.resize((W, H), Image.Resampling.LANCZOS)

    # Keep the vibrant Spider-Verse skyline bright & crisp for dark indigo ink text
    out = im
    out.save(OUT_DIR / "background.png", optimize=True)
    return out


def draw_spider_emblem(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    """Draw a stylized Spider-Verse spray-painted red spider emblem."""
    rng = random.Random(42)

    # Soft dark halo behind emblem so it pops sharply against halftone dots
    halo_r = 26
    for r in range(halo_r, 8, -2):
        alpha = int(40 * (1 - r / halo_r))
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(6, 6, 14, alpha))

    # Central body (slightly angular Spider-Verse silhouette)
    head = [(cx, cy - 11), (cx + 4, cy - 6), (cx + 3, cy - 1), (cx, cy + 1), (cx - 3, cy - 1), (cx - 4, cy - 6)]
    abdomen = [(cx, cy + 0), (cx + 6, cy + 6), (cx + 5, cy + 14), (cx, cy + 19), (cx - 5, cy + 14), (cx - 6, cy + 6)]
    draw.polygon(head, fill=(*RED_BRIGHT, 255))
    draw.polygon(abdomen, fill=(*RED_BRIGHT, 255))

    # 8 jagged legs (4 per side)
    leg_paths = [
        # Upper pair reaching up high
        [(cx - 3, cy - 4), (cx - 12, cy - 14), (cx - 10, cy - 26)],
        [(cx + 3, cy - 4), (cx + 12, cy - 14), (cx + 10, cy - 26)],
        # Upper-mid pair sweeping wide
        [(cx - 4, cy - 2), (cx - 17, cy - 10), (cx - 21, cy - 19)],
        [(cx + 4, cy - 2), (cx + 17, cy - 10), (cx + 21, cy - 19)],
        # Lower-mid pair sweeping down-out
        [(cx - 5, cy + 3), (cx - 19, cy + 0), (cx - 22, cy + 13)],
        [(cx + 5, cy + 3), (cx + 19, cy + 0), (cx + 22, cy + 13)],
        # Lower pair dripping sharply downward
        [(cx - 4, cy + 8), (cx - 13, cy + 12), (cx - 11, cy + 25)],
        [(cx + 4, cy + 8), (cx + 13, cy + 12), (cx + 11, cy + 25)],
    ]
    for pts in leg_paths:
        draw.line(pts, fill=(*RED_BRIGHT, 255), width=3, joint="curve")
        # Thin sharp tapered tip extension
        draw.line([pts[1], pts[2]], fill=(*RED, 235), width=2)

    # Spray-paint drips hanging below spider
    for dx, dl in [(-11, 8), (-2, 10), (11, 7), (20, 5)]:
        draw.line([(cx + dx, cy + 15), (cx + dx, cy + 15 + dl)], fill=(*RED, 195), width=2)
        draw.ellipse((cx + dx - 1, cy + 14 + dl, cx + dx + 1, cy + 16 + dl), fill=(*RED, 210))

    # Subtle splatter specks around the spider
    for _ in range(28):
        ang = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(10, 28)
        sx = cx + math.cos(ang) * dist
        sy = cy + math.sin(ang) * dist
        sr = rng.uniform(0.7, 1.8)
        draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(*RED_BRIGHT, rng.randint(120, 230)))


def make_full_bar() -> Image.Image:
    """Create one unified seamless 990x74 Spider-Verse brush bar, then slice into W/C/E."""
    rng = random.Random(2026)
    total_w = WEST_W + CENTER_W + EAST_W
    bar = Image.new("RGBA", (total_w, BAR_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(bar)

    # --- 1. Build organic jagged brush polygon ---
    top_y_base = 10
    bot_y_base = BAR_H - 12

    top_pts = []
    bot_pts = []
    for x in range(0, WEST_W + CENTER_W + 40, 6):
        # Smooth organic roughness
        t_jit = rng.uniform(-1.6, 1.6)
        b_jit = rng.uniform(-1.8, 1.8)
        if x > WEST_W + CENTER_W - 20:
            # Slight downward slant / break at the start of the torn tip
            prog = (x - (WEST_W + CENTER_W - 20)) / 60.0
            t_jit += rng.uniform(-2.5, 4.0) * prog
            b_jit -= rng.uniform(-1.0, 4.0) * prog
        top_pts.append((x, top_y_base + t_jit))
        bot_pts.append((x, bot_y_base + b_jit))

    # --- 2. Red glitch underlay peeking slightly behind top/right edges ---
    red_top = [(x, y - rng.uniform(0.5, 2.2)) for x, y in top_pts]
    red_bot = [(x, y + rng.uniform(0.0, 1.2)) for x, y in bot_pts]
    red_layer = Image.new("RGBA", (total_w, BAR_H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(red_layer)
    rd.polygon(red_top + list(reversed(red_bot)), fill=(*RED, 165))

    # Torn red dry-brush streaks extending into the east tip
    tip_start = WEST_W + CENTER_W - 5
    for _ in range(18):
        sy = rng.uniform(top_y_base - 1, bot_y_base - 1)
        sh = rng.uniform(1.5, 5.5)
        length = rng.uniform(35, EAST_W - 10) * (1.0 - 0.35 * abs((sy - BAR_H / 2) / (BAR_H / 2)))
        alpha = rng.randint(175, 245)
        rd.polygon([
            (tip_start - 12, sy),
            (tip_start + length, sy + rng.uniform(-2.0, 2.0)),
            (tip_start + length * rng.uniform(0.6, 0.92), sy + sh),
            (tip_start - 12, sy + sh),
        ], fill=(*RED_BRIGHT, alpha))

    # --- 3. Cyan neon chromatic-aberration edge peeking along bottom & right ---
    cyan_layer = Image.new("RGBA", (total_w, BAR_H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cyan_layer)
    cyan_pts_top = [(x, bot_y_base - 4 + rng.uniform(-1.0, 1.0)) for x in range(0, WEST_W + CENTER_W + 70, 8)]
    cyan_pts_bot = [(x, bot_y_base + 5.5 + rng.uniform(-1.2, 2.4)) for x in range(0, WEST_W + CENTER_W + 70, 8)]
    cd.polygon(cyan_pts_top + list(reversed(cyan_pts_bot)), fill=(*CYAN, 235))

    # Extra crisp cyan dry-brush streaks along bottom-left and bottom-tip
    for _ in range(12):
        sx = rng.uniform(0, 220)
        sy = bot_y_base + rng.uniform(2, 8)
        ex = sx + rng.uniform(45, 160)
        cd.line([(sx, sy), (ex, sy + rng.uniform(-1.5, 1.5))], fill=(*CYAN_GLOW, rng.randint(140, 235)), width=rng.randint(1, 3))
    for _ in range(10):
        sy = bot_y_base + rng.uniform(-10, 6)
        ex = tip_start + rng.uniform(45, EAST_W - 22)
        cd.line([(tip_start - 40, sy), (ex, sy + rng.uniform(-1.5, 1.5))], fill=(*CYAN, rng.randint(160, 240)), width=rng.randint(2, 4))

    # Subtle glow behind cyan edge
    cyan_glow = cyan_layer.filter(ImageFilter.GaussianBlur(radius=2.2))

    # --- 4. Dark navy main brush body (deep midnight silhouette) ---
    navy_layer = Image.new("RGBA", (total_w, BAR_H), (0, 0, 0, 0))
    nd = ImageDraw.Draw(navy_layer)
    nd.polygon(top_pts + list(reversed(bot_pts)), fill=(*NAVY, 246))

    # Jagged dark bristles extending into the east tip
    for _ in range(28):
        sy = rng.uniform(top_y_base + 1, bot_y_base - 3)
        sh = rng.uniform(1.8, 6.0)
        length = rng.uniform(25, EAST_W - 34) * (1.0 - 0.30 * abs((sy - BAR_H / 2) / (BAR_H / 2)))
        nd.polygon([
            (tip_start - 18, sy),
            (tip_start + length, sy + rng.uniform(-1.8, 1.8)),
            (tip_start + length * rng.uniform(0.55, 0.88), sy + sh),
            (tip_start - 18, sy + sh),
        ], fill=(*NAVY, rng.randint(210, 252)))

    # --- 5. Comic halftone dots clipped cleanly inside the brush silhouette ---
    dot_layer = Image.new("RGBA", (total_w, BAR_H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot_layer)

    # Left-side crimson halftone fading smoothly from x=0 to x=135
    spacing = 8
    for row, y in enumerate(range(top_y_base + 2, bot_y_base - 1, spacing)):
        offset = (spacing // 2) if (row % 2) else 0
        for x in range(offset, 135, spacing):
            strength = max(0.0, 1.0 - x / 130.0) ** 0.9
            if strength <= 0.10:
                continue
            r = 1.0 + 2.3 * strength
            alpha = int(195 * strength)
            dd.ellipse((x - r, y - r, x + r, y + r), fill=(*RED, alpha))

    # Right-side crimson halftone strictly near the torn tip transition
    ht_start = WEST_W + CENTER_W - 140
    ht_end = WEST_W + CENTER_W + 90
    for row, y in enumerate(range(top_y_base + 2, bot_y_base - 1, spacing)):
        offset = (spacing // 2) if (row % 2) else 0
        for x in range(ht_start + offset, ht_end, spacing):
            if x < ht_start:
                continue
            prog = (x - ht_start) / float(ht_end - ht_start)
            strength = math.sin(min(1.0, prog) * math.pi) ** 0.85
            if strength <= 0.14:
                continue
            r = 1.0 + 2.3 * strength
            col = RED if prog < 0.72 else RED_BRIGHT
            alpha = int(185 * strength)
            dd.ellipse((x - r, y - r, x + r, y + r), fill=(*col, alpha))

    # Mask inner halftone dots strictly by navy alpha so there is zero rectangular edge
    navy_alpha = navy_layer.split()[3]
    dot_a = np.asarray(dot_layer.split()[3], dtype=np.float32)
    mask_a = np.asarray(navy_alpha, dtype=np.float32) / 255.0
    dot_layer.putalpha(Image.fromarray(np.clip(dot_a * mask_a, 0, 255).astype(np.uint8)))

    # Separate fine red/cyan splatter dots right past the tip (outside mask)
    splat_layer = Image.new("RGBA", (total_w, BAR_H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(splat_layer)
    for _ in range(40):
        sx = rng.uniform(WEST_W + CENTER_W + 25, total_w - 8)
        sy = rng.uniform(top_y_base - 3, bot_y_base + 5)
        sr = rng.uniform(0.8, 2.3)
        col = RED_BRIGHT if rng.random() < 0.74 else CYAN
        sd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(*col, rng.randint(120, 235)))

    # Composite layers in exact z-order
    bar = Image.alpha_composite(bar, cyan_glow)
    bar = Image.alpha_composite(bar, cyan_layer)
    bar = Image.alpha_composite(bar, red_layer)
    bar = Image.alpha_composite(bar, navy_layer)
    bar = Image.alpha_composite(bar, dot_layer)
    bar = Image.alpha_composite(bar, splat_layer)

    # Spray-painted red Spider-Verse emblem right beside the text
    emblem_layer = Image.new("RGBA", (total_w, BAR_H), (0, 0, 0, 0))
    ed = ImageDraw.Draw(emblem_layer)
    draw_spider_emblem(ed, WEST_W - 40, BAR_H // 2)
    bar = Image.alpha_composite(bar, emblem_layer)

    # Keep select_c completely clean & uniform vertically behind the text (no distracting dots under glyphs)
    # Wait: leave subtle right-end halftone fade starting at x = WEST_W + CENTER_W - 150!
    # Slice cleanly into W, C, E
    west = bar.crop((0, 0, WEST_W, BAR_H))
    center = bar.crop((WEST_W, 0, WEST_W + CENTER_W, BAR_H))
    east = bar.crop((WEST_W + CENTER_W, 0, total_w, BAR_H))

    west.save(OUT_DIR / "select_w.png", optimize=True)
    center.save(OUT_DIR / "select_c.png", optimize=True)
    east.save(OUT_DIR / "select_e.png", optimize=True)
    return bar


def make_transparent_menu_box() -> None:
    """Invisible 9-slice menu box: menu_w=320 indents text, menu_e=190 reserves room for select_e tip."""
    Image.new("RGBA", (WEST_W, 8), (0, 0, 0, 0)).save(OUT_DIR / "menu_w.png")
    Image.new("RGBA", (EAST_W, 8), (0, 0, 0, 0)).save(OUT_DIR / "menu_e.png")
    for part in ("c", "n", "s", "nw", "ne", "sw", "se"):
        Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(OUT_DIR / f"menu_{part}.png")


def make_transparent_terminal_box() -> None:
    """100% transparent 9-slice terminal-box so pressing Enter never flashes a black rectangle."""
    for part in ("c", "n", "s", "e", "w", "nw", "ne", "sw", "se"):
        Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(OUT_DIR / f"blank_{part}.png")


def build_fonts() -> None:
    mkfont = "grub2-mkfont" if subprocess.run(["which", "grub2-mkfont"], capture_output=True).returncode == 0 else "grub-mkfont"
    fonts = [
        (str(FONTS_DIR / "SpaceGrotesk-Bold.ttf"), 22, "Space Grotesk Bold", "space_grotesk_bold_22.pf2"),
        (str(FONTS_DIR / "SpaceGrotesk-Medium.ttf"), 17, "Space Grotesk Medium", "space_grotesk_med_17.pf2"),
        (str(FONTS_DIR / "SpaceGrotesk-Medium.ttf"), 15, "Space Grotesk Term", "space_grotesk_term_15.pf2"),
    ]
    for src, size, name, out_name in fonts:
        subprocess.run(
            [mkfont, "-s", str(size), "-n", name, "-o", str(OUT_DIR / out_name), src],
            check=True,
        )


def write_theme_txt() -> None:
    theme = f"""# Spider-Verse (Miles Morales) GRUB2 Theme - 1920x1080
desktop-image: "background.png"
desktop-image-scale-method: "crop"
desktop-color: "#0a0d1c"
title-text: ""
terminal-font: "Space Grotesk Term Regular 15"
terminal-box: "blank_*.png"
terminal-left: "0%"
terminal-top: "0%"
terminal-width: "100%"
terminal-height: "100%"
terminal-border: "0"

+ boot_menu {{
    left = 0
    top = 24%
    width = {WEST_W + CENTER_W + EAST_W}
    height = 50%
    item_font = "Space Grotesk Bold Bold 22"
    item_color = "{TEXT_NORMAL}"
    selected_item_font = "Space Grotesk Bold Bold 22"
    selected_item_color = "{TEXT_SELECTED}"
    item_height = {BAR_H}
    item_padding = 0
    item_spacing = 6
    icon_width = 0
    icon_height = 0
    item_icon_space = 0
    selected_item_pixmap_style = "select_*.png"
    scrollbar = false
}}

+ label {{
    left = {WEST_W}
    top = 89%
    width = 60%
    height = 24
    font = "Space Grotesk Medium Regular 17"
    color = "{TEXT_HINT}"
    align = "left"
    text = "Use ↑ and ↓ to select which entry is highlighted. Press Enter to boot."
}}

+ label {{
    id = "__timeout__"
    left = {WEST_W}
    top = 92%
    width = 300
    height = 24
    font = "Space Grotesk Medium Regular 17"
    color = "{TEXT_TIMEOUT}"
    align = "left"
    text = "Timeout: %ds"
}}
"""
    (OUT_DIR / "theme.txt").write_text(theme)


def make_preview(bg: Image.Image, full_bar: Image.Image) -> None:
    canvas = bg.convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    font_menu = ImageFont.truetype(str(FONTS_DIR / "SpaceGrotesk-Bold.ttf"), 22)
    font_hint = ImageFont.truetype(str(FONTS_DIR / "SpaceGrotesk-Medium.ttf"), 17)

    entries = [
        "Fedora Linux (7.3.10-300.fc45.x86_64) 45 (Workstation Edition)",
        "Fedora Linux (7.3.10-200.fc44.x86_64) 44 (Workstation Edition)",
        "Fedora Linux (0-rescue-0123456789abcdef0123456789abcdef) 43",
        "Windows Boot Manager (on /dev/nvme0n1p1)",
        "UEFI Firmware Settings",
    ]

    menu_top = int(H * 0.24)
    text_x = WEST_W
    step_y = BAR_H + 6

    for idx, label in enumerate(entries):
        bbox = draw.textbbox((0, 0), label, font=font_menu)
        print(f"  entry width {bbox[2] - bbox[0]:3d}px / {CENTER_W}px : {label}")
        y = menu_top + idx * step_y
        if idx == 0:
            canvas.alpha_composite(full_bar, (0, y))
            draw = ImageDraw.Draw(canvas)
            draw.text((text_x + 2, y + BAR_H // 2), label, font=font_menu, fill=TEXT_SELECTED, anchor="lm")
        else:
            draw.text((text_x + 2, y + BAR_H // 2), label, font=font_menu, fill=TEXT_NORMAL, anchor="lm")

    hint_x = WEST_W
    draw.text(
        (hint_x, int(H * 0.89)),
        "Use ↑ and ↓ to select which entry is highlighted. Press Enter to boot.",
        font=font_hint,
        fill=TEXT_HINT,
    )
    draw.text(
        (hint_x, int(H * 0.92)),
        "Timeout: 10s",
        font=font_hint,
        fill=TEXT_TIMEOUT,
    )

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(PREVIEW_PATH, optimize=True)


def main() -> None:
    global SRC_BG, OUT_DIR, PREVIEW_PATH, FONTS_DIR
    parser = argparse.ArgumentParser(description="Build the Spider-Verse GRUB2 theme assets.")
    parser.add_argument("--bg", type=Path, default=SRC_BG, help="Source wallpaper path (default: ./background.png)")
    parser.add_argument("--out", type=Path, default=OUT_DIR, help="Output theme directory (default: script directory)")
    parser.add_argument("--fonts-dir", type=Path, default=FONTS_DIR, help="Directory with SpaceGrotesk-Bold.ttf and SpaceGrotesk-Medium.ttf")
    parser.add_argument("--preview", type=Path, default=PREVIEW_PATH, help="Output preview PNG path")
    parser.add_argument("--skip-fonts", action="store_true", help="Skip regenerating .pf2 fonts and preview font check")
    args = parser.parse_args()

    SRC_BG = args.bg.resolve()
    OUT_DIR = args.out.resolve()
    FONTS_DIR = args.fonts_dir.resolve()
    PREVIEW_PATH = args.preview.resolve()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bg = make_background()
    full_bar = make_full_bar()
    for pattern in ("menu_*.png", "fira_sans_*.pf2"):
        for old in OUT_DIR.glob(pattern):
            old.unlink()
    make_transparent_terminal_box()
    if not args.skip_fonts:
        build_fonts()
        write_theme_txt()
        make_preview(bg, full_bar)
    else:
        write_theme_txt()
    print("Built Spider-Verse GRUB theme at", OUT_DIR)
    if not args.skip_fonts:
        print("Preview saved to", PREVIEW_PATH)


if __name__ == "__main__":
    main()
