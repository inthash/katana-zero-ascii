"""
Katana ZERO ASCII CRT GIF Pack 01 — Title & Chronos
----------------------------------------------------
Generates 4 museum-grade neo-noir ASCII CRT GIFs:
  01_title_screen        — Katana ZERO — Title Screen
  02_chronos_bullet_time — Chronos — Bullet Time
  03_vhs_rewind          — VHS Rewind — No, That Won't Work
  04_zero_apartment_rain — Third District Apartment
"""
from __future__ import annotations

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\New\katana_zero_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E

# ---------------------------------------------------------------------------
# Shared Canvas Standard
# ---------------------------------------------------------------------------
COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX, H_PX = COLS * 4, int(round(ROWS * 4 * ASP))  # 416 x 285 square-pixel buffer
CATEGORY = "Title & Chronos"
PAL = E.PAL


def new_canvas(bg: E.RGB = PAL["void"]) -> E.AsciiCanvas:
    return E.AsciiCanvas(COLS, ROWS, bg=bg, aspect=ASP)


def new_rgba() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def add_loop_rain(
    cv: E.AsciiCanvas,
    frame_idx: int,
    n_frames: int,
    count: int = 64,
    color: E.RGB = (96, 200, 255),
    wind: float = 0.35,
    cycles_y: int = 2,
    ch: str = "/",
    seed: int = 42,
    glow: float = 0.14,
    clip_rect: tuple[int, int, int, int] | None = None,
    slow_frac: float | None = None,
) -> None:
    """Seamless-looping slanted neon rain."""
    rng = random.Random(seed)
    x0, y0, x1, y1 = clip_rect if clip_rect else (0, 0, cv.cols - 1, cv.rows - 1)
    w = max(1, x1 - x0 + 1)
    h = max(1, y1 - y0 + 1)
    t = frame_idx / float(n_frames)
    for _ in range(count):
        bx = rng.uniform(0, w)
        by = rng.uniform(0, h)
        mult = rng.choice((1, 2)) if slow_frac is None else 1
        bright = rng.uniform(0.38, 1.0)
        if slow_frac is not None:
            dy = slow_frac * h * t * rng.uniform(0.5, 1.15)
            dx = dy * wind
        else:
            dy = h * (cycles_y * mult) * t
            dx = dy * wind
        y = int(y0 + (by + dy) % h)
        x = int(x0 + (bx - dx) % w)
        col = E.scale_rgb(color, bright)
        if x0 <= x <= x1 and y0 <= y <= y1:
            cv.set_cell(x, y, ch, col, glow=glow * bright)
            if bright > 0.80 and y - 1 >= y0:
                tx = x + (1 if wind > 0.12 else 0)
                if x0 <= tx <= x1:
                    cv.set_cell(
                        tx, y - 1,
                        "`" if wind > 0.12 else "|",
                        E.scale_rgb(color, bright * 0.44),
                        glow=glow * 0.25,
                    )


def add_loop_stars(
    cv: E.AsciiCanvas,
    frame_idx: int,
    n_frames: int,
    count: int = 38,
    color: E.RGB = (176, 206, 255),
    max_y: int = 20,
    seed: int = 7,
) -> None:
    rng = random.Random(seed)
    phase_t = (2.0 * math.pi * frame_idx) / float(n_frames)
    for _ in range(count):
        x = rng.randint(0, cv.cols - 1)
        y = rng.randint(0, max(0, max_y - 1))
        ph = rng.uniform(0.0, 2.0 * math.pi)
        freq = rng.choice((1, 2))
        tw = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(freq * phase_t + ph))
        ch = "+" if tw > 0.90 else ("*" if tw > 0.65 else ".")
        if cv.chars[y, x] == 32:
            cv.set_cell(x, y, ch, E.scale_rgb(color, tw), glow=0.14 * tw)


def shift_canvas_region(cv: E.AsciiCanvas, dx: int, dy: int = 0) -> None:
    if dx == 0 and dy == 0:
        return
    cv.chars = np.roll(cv.chars, (dy, dx), axis=(0, 1))
    cv.fg = np.roll(cv.fg, (dy, dx), axis=(0, 1))
    cv.bg = np.roll(cv.bg, (dy, dx), axis=(0, 1))
    cv.glow = np.roll(cv.glow, (dy, dx), axis=(0, 1))


# ===========================================================================
# PIECE 1: 01_title_screen — Katana ZERO — Title Screen
# ===========================================================================
def _draw_title_skyline_and_sun(frame_idx: int, n_frames: int) -> Image.Image:
    """Paint atmospheric synthwave sun + brighter rim-lit New Mecca skyline."""
    img, dr = new_rgba()
    t = frame_idx / float(n_frames)
    pulse = 0.5 + 0.5 * math.sin(2.0 * math.pi * t)

    # Synthwave moon / sunset halo behind the logo
    sun_cx, sun_cy, sun_r = 208, 152, 76
    for r in range(sun_r, 0, -2):
        u = 1.0 - r / float(sun_r)
        col = E.lerp_rgb((150, 32, 165), (255, 86, 178), u * 0.9)
        a = int(125 * (0.55 + 0.45 * u))
        dr.ellipse((sun_cx - r, sun_cy - r, sun_cx + r, sun_cy + r), fill=(*col, a))

    # Sunset horizontal slits across lower half of sun
    for y in range(sun_cy - sun_r, sun_cy + sun_r):
        dy = y - sun_cy
        if abs(dy) >= sun_r:
            continue
        half_w = int(math.sqrt(max(0, sun_r * sun_r - dy * dy)))
        v = (y - (sun_cy - sun_r)) / float(2 * sun_r)
        if v > 0.50:
            slit_phase = (v - 0.50) * 14.0
            if (slit_phase % 1.0) < min(0.68, 0.16 + (v - 0.50) * 0.95):
                dr.line((sun_cx - half_w, y, sun_cx + half_w, y), fill=(0, 0, 0, 0))
                continue
        col = E.lerp_rgb((255, 198, 114), (224, 42, 134), E.clamp01(v * 1.15))
        a = int(85 * (1.0 - 0.22 * v))
        dr.line((sun_cx - half_w, y, sun_cx + half_w, y), fill=(*col, a))

    # Perspective synthwave horizon grid in lower center (y=198..285)
    hy = 198
    dr.rectangle((0, hy, W_PX, H_PX), fill=(12, 6, 26, 235))
    for off, col, a in ((0, (255, 96, 206), 255), (2, (0, 236, 255), 210), (-1, (255, 36, 142), 160)):
        dr.line((0, hy + off, W_PX, hy + off), fill=(*col, a), width=2)
    for i in range(-12, 13):
        bx = sun_cx + i * 38
        tx = sun_cx + i * 7
        c = PAL["magenta"] if i % 2 == 0 else PAL["cyan"]
        dr.line((tx, hy + 2, bx, H_PX), fill=(*c, 190 if i % 2 == 0 else 135), width=2 if i % 4 == 0 else 1)
    grid_scroll = (t * 2.0) % 1.0
    for k in range(9):
        u = ((k + grid_scroll) / 9.0) ** 1.80
        gy = int(hy + 2 + u * (H_PX - hy - 4))
        c = E.lerp_rgb(PAL["purple"], PAL["hot_pink"], u)
        dr.line((0, gy, W_PX, gy), fill=(*c, int(115 + 130 * u)), width=1)

    # New Mecca silhouetted skyline framing LEFT & RIGHT boldly with glowing neon edges
    towers = [
        (-4, 34, 130, PAL["magenta"], PAL["cyan"], True, 0.0),
        (26, 28, 150, PAL["cyan"], PAL["magenta"], False, 0.3),
        (50, 36, 116, PAL["magenta"], PAL["gold"], True, 0.5),
        (82, 26, 172, PAL["cyan"], PAL["cyan_soft"], False, 0.1),
        (104, 24, 198, PAL["hot_pink"], PAL["magenta"], False, 0.7),
        (124, 28, 224, PAL["cyan"], PAL["cyan"], False, 0.2),
        # Open valley in center for [ PRESS START ] and horizon grid
        (264, 26, 226, PAL["hot_pink"], PAL["magenta"], False, 0.4),
        (286, 26, 196, PAL["cyan"], PAL["cyan"], False, 0.8),
        (308, 30, 166, PAL["magenta"], PAL["gold"], True, 0.2),
        (334, 36, 114, PAL["cyan"], PAL["magenta"], True, 0.6),
        (366, 28, 148, PAL["magenta"], PAL["cyan"], False, 0.9),
        (388, 32, 126, PAL["cyan"], PAL["hot_pink"], True, 0.35),
    ]
    for x0, w, ty, rim, win_c, ant, bph in towers:
        dr.rectangle((x0, ty, x0 + w, H_PX), fill=(12, 8, 26, 255))
        if x0 < sun_cx:
            dr.line((x0 + w, ty, x0 + w, H_PX), fill=(*rim, 255), width=3)
            dr.line((x0, ty, x0 + w, ty), fill=(*rim, 220), width=2)
        else:
            dr.line((x0, ty, x0, H_PX), fill=(*rim, 255), width=3)
            dr.line((x0, ty, x0 + w, ty), fill=(*rim, 220), width=2)

        if ant:
            ax = x0 + w // 2
            dr.line((ax, ty - 20, ax, ty), fill=(*PAL["silver"], 220), width=2)
            if math.sin(2.0 * math.pi * (t + bph)) > 0.30:
                dr.ellipse((ax - 3, ty - 23, ax + 3, ty - 17), fill=(255, 48, 72, 255))

        wrng = random.Random(x0 * 31 + ty)
        for wy in range(ty + 8, H_PX - 10, 9):
            if wrng.random() < 0.22:
                continue
            for wx in range(x0 + 4, x0 + w - 5, 7):
                if wrng.random() < 0.48:
                    wc = win_c if wrng.random() < 0.72 else (PAL["cyan"] if win_c != PAL["cyan"] else PAL["hot_pink"])
                    tw = 0.78 + 0.22 * wrng.random()
                    dr.rectangle((wx, wy, wx + 3, wy + 4), fill=(*E.scale_rgb(wc, tw), 255))

    # Vertical glowing neon signs on hero flank towers
    for sx, sy0, sy1, col in (
        (56, 134, 178, PAL["magenta"]),
        (344, 132, 180, PAL["cyan"]),
    ):
        dr.rectangle((sx, sy0, sx + 7, sy1), fill=(*col, 255))
        dr.rectangle((sx + 2, sy0 + 3, sx + 5, sy1 - 3), fill=(255, 244, 252, 255))

    return img


def build_01_title_screen() -> dict:
    n_frames = 32
    frames: list[Image.Image] = []
    ascii_key: E.AsciiCanvas | None = None
    durs: list[int] = []

    spark_rng = random.Random(101)
    sparks = []
    for _ in range(34):
        u = spark_rng.uniform(0.05, 0.95)
        sx = E.lerp(18, 86, u)
        sy = E.lerp(22, 10, u)
        vx = spark_rng.uniform(-2.4, 3.6) + 1.3
        vy = spark_rng.uniform(-2.0, 2.0) - 0.5
        col = spark_rng.choice((PAL["white"], PAL["hot_pink"], PAL["cyan"], PAL["gold"], PAL["magenta"]))
        ch = spark_rng.choice(("*", "+", ".", "'", "`"))
        sparks.append((sx, sy, vx, vy, col, ch, spark_rng.uniform(0.7, 1.25)))

    # Pre-bake KATANA & ZERO canvases so we can give tight per-glyph dark halo (no boxy rectangle!)
    k_cv = new_canvas(PAL["void"])
    k_cv.chars.fill(32)
    k_bounds = k_cv.draw_big_text(
        "KATANA",
        cx=52,
        y0=5,
        fill_ch="#",
        fg=PAL["white"],
        fg_bottom=PAL["cyan"],
        shadow_fg=(16, 98, 148),
        glow=0.62,
        scale_x=2,
        scale_y=1,
        spacing=2,
        edge_ch="%",
    )
    z_cv = new_canvas(PAL["void"])
    z_cv.chars.fill(32)
    z_cv.draw_big_text(
        "ZERO",
        cx=52,
        y0=12,
        fill_ch="@",
        fg=PAL["hot_pink"],
        fg_bottom=PAL["crimson"],
        shadow_fg=(118, 12, 46),
        glow=0.68,
        scale_x=2,
        scale_y=2,
        spacing=3,
        edge_ch="#",
    )

    for fi in range(n_frames):
        cv = new_canvas(PAL["night"])
        t = fi / float(n_frames)
        for y in range(ROWS):
            if y < 14:
                cv.bg[y, :] = E.lerp_rgb((8, 4, 22), (24, 8, 46), y / 14.0)
            elif y < 26:
                cv.bg[y, :] = E.lerp_rgb((24, 8, 46), (62, 16, 68), (y - 14) / 12.0)
            else:
                cv.bg[y, :] = E.lerp_rgb((20, 8, 38), (8, 4, 18), (y - 26) / 12.0)

        add_loop_stars(cv, fi, n_frames, count=36, color=(190, 212, 255), max_y=21, seed=19)

        bg_img = _draw_title_skyline_and_sun(fi, n_frames)
        cv.composite_raster_ascii(
            bg_img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.19,
            glow_thresh=0.48,
            glow_scale=0.64,
            bg_mix=0.38,
        )

        pulse = 0.5 + 0.5 * math.sin(2.0 * math.pi * t)
        cv.add_glow_radial(52, 14, 34, PAL["magenta"], strength=0.18, tint_bg=0.06)
        cv.add_glow_radial(52, 8, 28, PAL["cyan"], strength=0.14, tint_bg=0.04)

        # Seamless rain (crisp foreground streaks + clean GIF compression)
        add_loop_rain(cv, fi, n_frames, count=36, color=PAL["cyan_soft"], wind=0.35, cycles_y=2, seed=42, glow=0.12)
        add_loop_rain(cv, fi, n_frames, count=12, color=PAL["hot_pink"], wind=0.35, cycles_y=2, seed=77, glow=0.11)

        is_antic = fi in (12, 13)
        is_slash = 14 <= fi <= 24
        is_hitstop = fi in (17, 18)
        cleave_dx = 3 if fi == 17 else (2 if fi == 18 else (1 if 19 <= fi <= 22 else 0))

        # Tight per-glyph halo behind KATANA so stars & sun wrap organically around letters!
        glint_x = int(E.lerp(k_bounds[0] - 4, k_bounds[2] + 4, fi / 11.0)) if fi < 12 else -999
        for y in range(4, 12):
            for x in range(12, 92):
                code = int(k_cv.chars[y, x])
                if code == 32:
                    continue
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        cv.blend_bg(x + ox, y + oy, (8, 4, 20), 0.58 if (ox or oy) else 0.80)
        for y in range(4, 12):
            for x in range(12, 92):
                code = int(k_cv.chars[y, x])
                if code == 32:
                    continue
                fg_c = tuple(int(v) for v in k_cv.fg[y, x])
                gl = 0.62 if code == ord("#") else 0.25
                if code == ord("#") and abs((x - glint_x) + (y - 7) * 0.7) < 1.8:
                    fg_c = PAL["white"]
                    gl = 0.95
                cv.set_cell(x, y, chr(code), fg_c, glow=gl)

        # Flanking neon accent bars beside ZERO
        bar_col_l = PAL["cyan"] if not is_hitstop else PAL["white"]
        bar_col_r = PAL["magenta"] if not is_hitstop else PAL["white"]
        cv.put_text(13, 16, "=============+", bar_col_l, glow=0.45)
        cv.put_text(78, 16, "+=============", bar_col_r, glow=0.45)
        cv.put_text(15, 17, "-----------+", PAL["cyan_dim"], glow=0.25)
        cv.put_text(78, 17, "+-----------", PAL["purple"], glow=0.25)

        # Composite ZERO with diagonal cleave shift during hit-stop
        for y in range(11, 24):
            for x in range(22, 84):
                code = int(z_cv.chars[y, x])
                if code == 32:
                    continue
                cut_y = 24.0 - (x - 15.0) * (16.0 / 74.0)
                sx = x + (cleave_dx if (cleave_dx and y < cut_y) else 0)
                if 0 <= sx < COLS:
                    cv.blend_bg(sx, y, (8, 4, 18), 0.78)
                    fg_c = tuple(int(v) for v in z_cv.fg[y, x])
                    if is_hitstop and abs(y - cut_y) < 1.2:
                        fg_c = PAL["white"]
                    cv.set_cell(sx, y, chr(code), fg_c, glow=0.68 if code == ord("@") else 0.28)

        # Anticipation sparkle
        if is_antic:
            sp_r = 3 if fi == 12 else 5
            cv.add_glow_radial(17, 23, sp_r * 2.0, PAL["white"], strength=0.88)
            cv.put_text(16, 23, "-*-", PAL["white"], glow=0.95)
            cv.set_cell(17, 22, "|", PAL["cyan"], glow=0.85)
            cv.set_cell(17, 24, "|", PAL["hot_pink"], glow=0.85)

        # Razor-sharp diagonal katana slash across ZERO
        p0, p1, p2 = (14.0, 24.0), (52.0, 15.2), (90.0, 8.0)
        if is_slash:
            if fi == 14:
                prog, tail, mw = 0.42, 0.0, 1.7
            elif fi == 15:
                prog, tail, mw = 0.80, 0.0, 2.0
            elif fi == 16:
                prog, tail, mw = 1.0, 0.0, 2.1
            elif fi == 17:
                prog, tail, mw = 1.0, 0.0, 2.2
            elif fi == 18:
                prog, tail, mw = 1.0, 0.06, 2.0
            else:
                u = (fi - 18) / 6.0
                prog, tail, mw = 1.0, 0.14 + 0.82 * u, max(0.5, 1.8 * (1.0 - 0.72 * u))
            cv.add_glow_segment(
                E.lerp(p0[0], p2[0], tail),
                E.lerp(p0[1], p2[1], tail),
                E.lerp(p0[0], p2[0], prog),
                E.lerp(p0[1], p2[1], prog),
                radius=4.5 if is_hitstop else 3.4,
                color=PAL["magenta"] if not is_hitstop else PAL["hot_pink"],
                strength=0.78 if is_hitstop else 0.56,
                tint_bg=0.18,
            )
            cv.draw_bezier_slash(
                p0, p1, p2,
                color_outer=PAL["crimson"] if fi < 19 else PAL["hot_pink"],
                color_core=PAL["white"],
                max_width=mw,
                progress=prog,
                tail=tail,
                glow=0.92 if is_hitstop else 0.80,
            )

        # Falling pink/white sparks
        if 17 <= fi <= 27:
            age = fi - 17
            fade = max(0.0, 1.0 - age / 10.5)
            for sx, sy, vx, vy, col, ch, sm in sparks:
                px = sx + vx * age * 0.62 * sm
                py = sy + vy * age * 0.42 * sm + 0.095 * age * age
                if 2 <= px < COLS - 2 and 2 <= py < ROWS - 3:
                    cv.set_cell(int(px), int(py), ch, E.scale_rgb(col, fade), glow=0.70 * fade)

        # Blinking [ PRESS START ]
        blink_on = ((fi // 5) % 2 == 0) or is_hitstop
        ps_text = "[ PRESS START ]"
        if blink_on:
            cv.fill_rect(52 - 8, 27, 52 + 8, 27, ch=None, bg=(12, 6, 24))
            cv.put_text_center(27, ps_text, PAL["warm_white"] if not is_hitstop else PAL["white"], glow=0.60)
        else:
            cv.put_text_center(27, ps_text, PAL["steel"], glow=0.10)

        cv.put_text_center(29, "NEW MECCA // 199X", E.scale_rgb(PAL["cyan_soft"], 0.78), glow=0.20)

        if fi == 17:
            shift_canvas_region(cv, 1, -1)
        elif fi == 18:
            shift_canvas_region(cv, -1, 0)

        cv.add_vhs_hud(fi, mode="PLAY", tape_label="TAPE 00 // NEW MECCA", accent=PAL["white"], rec_color=PAL["magenta"])

        if fi == 17:
            ascii_key = cv.copy()

        chrom = 3 if is_hitstop else (2 if fi in (16, 19) else 0)
        v_tear = 0.18 if fi == 17 else (0.10 if fi == 18 else 0.0)
        t_rgb = (255, 190, 224) if is_hitstop else None
        t_alpha = 0.14 if fi == 17 else (0.07 if fi == 18 else 0.0)
        frames.append(
            E.render_canvas(
                cv,
                font_size=FONT_SIZE,
                scanlines=0.14,
                bloom_strength=0.68 if not is_hitstop else 0.80,
                bloom_radius=7.5,
                chromatic=chrom,
                vignette=0.26,
                vhs_tear=v_tear,
                frame_seed=fi,
                tint_rgb=t_rgb,
                tint_alpha=t_alpha,
            )
        )

        if fi < 12:
            durs.append(95)
        elif fi < 14:
            durs.append(65)
        elif fi < 17:
            durs.append(50)
        elif fi == 17:
            durs.append(130)
        elif fi == 18:
            durs.append(100)
        elif fi < 25:
            durs.append(75)
        else:
            durs.append(100)

    assert ascii_key is not None
    return E.export_piece(
        ROOT,
        "01_title_screen",
        "Katana ZERO — Title Screen",
        CATEGORY,
        "Neo-noir synthwave title screen over New Mecca skyline with slanted neon rain, cleaved ZERO logo slash, hit-stop sparks, and VHS HUD.",
        frames,
        ascii_key,
        durations_ms=durs,
        colors=96,
        tags=("title", "logo", "synthwave", "new-mecca", "slash", "vhs"),
    )


# ===========================================================================
# PIECE 2: 02_chronos_bullet_time — Chronos — Bullet Time
# ===========================================================================
def _draw_zero_dash_rgba(
    dr: ImageDraw.ImageDraw,
    ox: float,
    oy: float,
    t: float,
    swing_phase: float,
    ghost: bool = False,
) -> None:
    """
    Sleek, dynamic, anime-proportioned Subject Zero in low heroic dash lunge:
      - Long sweeping black hair + unmistakable flowing ponytail + BRIGHT YELLOW hairband
      - Warm apricot skin (sharp face profile + bare right sword arm)
      - BLACK one-sleeved kimono with bold gleaming GOLD collar, obi & wide left sleeve cuff
      - Smooth tapered black hakama trousers + brown sandals
      - High-contrast cyan rim-lighting around every silhouette edge
    """
    def C(rgb: E.RGB, a: int = 255) -> tuple[int, int, int, int]:
        if ghost:
            return (0, 210, 255, int(a * 0.18))
        return (rgb[0], rgb[1], rgb[2], a)

    hair_dark = (22, 24, 38)
    hair_hi = (78, 128, 186)
    robe_dark = (28, 30, 48)
    robe_mid = (62, 68, 96)
    gold = (255, 214, 62)
    gold_hi = (255, 244, 152)
    skin = (244, 192, 158)
    skin_sh = (188, 126, 98)
    sandal = (146, 88, 52)
    rim = (64, 244, 255)

    flutter = math.sin(2.0 * math.pi * t) * 7.5
    bob = math.sin(2.0 * math.pi * t * 2.0) * 2.0
    bx, by = ox, oy + bob

    # ---- Long trailing sash & robe tail ribbons (far left) ----
    ribbon_pts = [
        (bx + 114, by + 160),
        (bx + 68, by + 148 + flutter * 0.7),
        (bx + 18, by + 158 - flutter * 0.8),
        (bx + 32, by + 172 - flutter * 0.4),
        (bx + 76, by + 164 + flutter * 0.5),
        (bx + 118, by + 174),
    ]
    dr.polygon(ribbon_pts, fill=C(robe_dark))
    dr.line(ribbon_pts[:3], fill=C(gold), width=3)
    dr.line(ribbon_pts[3:5], fill=C(rim, 220), width=2)

    # ---- Back/left leg stretched dynamically back-left ----
    back_leg = [
        (bx + 124, by + 172),
        (bx + 142, by + 188),
        (bx + 98, by + 226),
        (bx + 68, by + 236),
        (bx + 54, by + 222),
        (bx + 86, by + 194),
    ]
    dr.polygon(back_leg, fill=C(robe_dark))
    dr.line((bx + 128, by + 182, bx + 68, by + 228), fill=C(robe_mid), width=4)
    dr.line((bx + 124, by + 172, bx + 54, by + 222), fill=C(rim, 255), width=3)
    # Back ankle & brown sandal
    dr.ellipse((bx + 44, by + 220, bx + 68, by + 238), fill=C(skin_sh))
    dr.polygon([(bx + 38, by + 234), (bx + 70, by + 236), (bx + 66, by + 243), (bx + 36, by + 241)], fill=C(sandal))
    dr.line((bx + 44, by + 228, bx + 58, by + 236), fill=C(gold, 190), width=2)

    # ---- Billowing ONE-SLEEVE (back/left kimono sleeve with bold gold cuff!) ----
    sleeve = [
        (bx + 132, by + 114),
        (bx + 98, by + 128 + flutter * 0.4),
        (bx + 56, by + 130 + flutter * 0.9),
        (bx + 62, by + 174 + flutter * 0.7),
        (bx + 106, by + 170),
        (bx + 134, by + 142),
    ]
    dr.polygon(sleeve, fill=C(robe_dark))
    dr.line((bx + 132, by + 114, bx + 56, by + 130 + flutter * 0.9), fill=C(rim, 255), width=3)
    dr.line((bx + 56, by + 130 + flutter * 0.9, bx + 62, by + 174 + flutter * 0.7), fill=C(gold), width=6)
    dr.line((bx + 62, by + 174 + flutter * 0.7, bx + 106, by + 170), fill=C(robe_mid), width=3)

    # ---- Smooth bent athletic FRONT leg (hakama curves forward smoothly) ----
    front_leg = [
        (bx + 134, by + 162),
        (bx + 178, by + 164),
        (bx + 194, by + 178),
        (bx + 196, by + 196),
        (bx + 176, by + 232),
        (bx + 146, by + 230),
        (bx + 158, by + 194),
        (bx + 122, by + 184),
    ]
    dr.polygon(front_leg, fill=C(robe_mid))
    dr.polygon([
        (bx + 132, by + 174),
        (bx + 168, by + 186),
        (bx + 148, by + 230),
        (bx + 162, by + 230),
        (bx + 178, by + 190),
        (bx + 142, by + 168),
    ], fill=C(robe_dark))
    dr.line((bx + 134, by + 162, bx + 194, by + 178), fill=C(rim, 255), width=3)
    dr.line((bx + 196, by + 192, bx + 176, by + 232), fill=C(rim, 240), width=3)
    # Front foot & brown sandal
    dr.ellipse((bx + 152, by + 226, bx + 184, by + 240), fill=C(skin))
    dr.polygon([(bx + 148, by + 237), (bx + 188, by + 237), (bx + 186, by + 244), (bx + 148, by + 243)], fill=C(sandal))
    dr.line((bx + 162, by + 229, bx + 175, by + 238), fill=C(gold, 210), width=2)

    # ---- Torso: black one-sleeved kimono leaning forward ~38 deg ----
    torso = [
        (bx + 132, by + 108),
        (bx + 178, by + 112),
        (bx + 168, by + 162),
        (bx + 140, by + 174),
        (bx + 112, by + 162),
    ]
    dr.polygon(torso, fill=C(robe_dark))
    dr.polygon([(bx + 140, by + 116), (bx + 172, by + 116), (bx + 162, by + 156), (bx + 138, by + 160)], fill=C(robe_mid))
    # BOLD overlapping GOLD lapel V-trim & obi sash!
    dr.line((bx + 168, by + 110, bx + 144, by + 148), fill=C(gold), width=7)
    dr.line((bx + 144, by + 148, bx + 166, by + 158), fill=C(gold_hi), width=5)
    dr.polygon([(bx + 114, by + 154), (bx + 168, by + 158), (bx + 162, by + 174), (bx + 108, by + 168)], fill=C((18, 16, 28)))
    dr.line((bx + 114, by + 156, bx + 168, by + 160), fill=C(gold), width=4)
    dr.line((bx + 110, by + 168, bx + 162, by + 174), fill=C(gold), width=3)
    dr.line((bx + 112, by + 162, bx + 132, by + 108), fill=C(rim, 255), width=3)
    dr.line((bx + 132, by + 108, bx + 178, by + 112), fill=C(rim, 255), width=3)

    # Exposed warm apricot neck/chest inside kimono V
    dr.polygon([(bx + 160, by + 94), (bx + 178, by + 110), (bx + 156, by + 128), (bx + 150, by + 106)], fill=C(skin))

    # ---- Head in sharp intense profile facing RIGHT ----
    hcx, hcy = bx + 180, by + 88
    dr.ellipse((hcx - 17, head_top := hcy - 18, hcx + 17, hcy + 19), fill=C(skin))
    # Crisp angular nose & jawline
    dr.polygon([
        (hcx + 8, hcy - 6),
        (hcx + 23, hcy + 1),
        (hcx + 18, hcy + 13),
        (hcx + 4, hcy + 18),
    ], fill=C(skin))
    dr.line((hcx + 18, hcy + 12, hcx + 4, hcy + 17), fill=C(skin_sh), width=2)
    # Focused eye + cyan Chronos glint
    dr.rectangle((hcx + 8, hcy - 3, hcx + 16, hcy + 2), fill=C((12, 14, 24)))
    dr.ellipse((hcx + 10, hcy - 3, hcx + 15, hcy + 2), fill=C((120, 250, 255)))

    # Black swept hair + spiky bangs + crisp cyan rim!
    hair_main = [
        (hcx - 22, hcy - 6),
        (hcx - 14, head_top - 4),
        (hcx + 12, head_top - 4),
        (hcx + 24, hcy - 6),
        (hcx + 8, hcy - 7),
        (hcx - 2, hcy + 8),
        (hcx - 18, hcy + 10),
    ]
    dr.polygon(hair_main, fill=C(hair_dark))
    dr.line((hcx - 14, head_top - 4, hcx + 14, head_top - 4), fill=C(rim, 255), width=3)
    dr.line((hcx - 22, hcy - 6, hcx - 14, head_top - 4), fill=C(hair_hi), width=3)

    # ---- UNMISTAKABLE YELLOW HAIRBAND! ----
    band_x, band_y = hcx - 20, hcy - 8
    dr.ellipse((band_x - 8, band_y - 9, band_x + 8, band_y + 9), fill=C((255, 226, 48)))
    dr.ellipse((band_x - 5, band_y - 6, band_x + 5, band_y + 6), fill=C((255, 252, 178)))

    # ---- BIG DYNAMIC FLOWING PONYTAIL streaming left! ----
    tail_pts = [
        (band_x - 5, band_y - 7),
        (band_x - 42, band_y - 22 + flutter * 0.6),
        (band_x - 88, band_y - 12 - flutter * 0.7),
        (band_x - 110, band_y + 8 - flutter * 0.9),
        (band_x - 76, band_y + 12 - flutter * 0.4),
        (band_x - 36, band_y + 8 + flutter * 0.5),
        (band_x - 4, band_y + 8),
    ]
    dr.polygon(tail_pts, fill=C(hair_dark))
    dr.line(tail_pts[:4], fill=C(rim, 255), width=3)
    dr.line((band_x - 10, band_y, band_x - 78, band_y - 4 - flutter * 0.5), fill=C(hair_hi), width=3)
    dr.line(tail_pts[3:6], fill=C((64, 108, 158)), width=2)

    # ---- Exposed muscular RIGHT sword arm (bare apricot skin!) ----
    sh_x, sh_y = bx + 170, by + 118
    if swing_phase < -0.1:
        el_x, el_y = sh_x + 16, sh_y + 24
        ha_x, ha_y = sh_x + 42, sh_y + 14
        tip_x, tip_y = ha_x + 58, ha_y - 46
    elif swing_phase > 0.1:
        el_x, el_y = sh_x + 34, sh_y - 12
        ha_x, ha_y = sh_x + 64, sh_y - 26
        tip_x, tip_y = ha_x + 70, ha_y - 14
    else:
        el_x, el_y = sh_x + 28, sh_y + 14
        ha_x, ha_y = sh_x + 58, sh_y + 6
        tip_x, tip_y = ha_x + 70, ha_y - 24

    dr.line((sh_x, sh_y, el_x, el_y), fill=C(skin), width=14)
    dr.line((el_x, el_y, ha_x, ha_y), fill=C(skin), width=12)
    dr.line((sh_x, sh_y - 6, el_x, el_y - 6), fill=C(rim, 240), width=2)
    dr.line((el_x, el_y - 5, ha_x, ha_y - 5), fill=C(rim, 240), width=2)
    dr.ellipse((ha_x - 6, ha_y - 6, ha_x + 6, ha_y + 6), fill=C(skin))

    # Katana hilt, gold tsuba & gleaming curved blade
    dx, dy = tip_x - ha_x, tip_y - ha_y
    L = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    dr.line((ha_x - ux * 18, ha_y - uy * 18, ha_x + ux * 6, ha_y + uy * 6), fill=C((22, 18, 32)), width=6)
    dr.line((ha_x - ux * 14, ha_y - uy * 14, ha_x - ux * 8, ha_y - uy * 8), fill=C(PAL["crimson"]), width=3)
    dr.line(
        (ha_x + ux * 6 - nx * 9, ha_y + uy * 6 - ny * 9, ha_x + ux * 6 + nx * 9, ha_y + uy * 6 + ny * 9),
        fill=C(gold), width=5,
    )
    dr.line((ha_x + ux * 7, ha_y + uy * 7, tip_x, tip_y), fill=C(PAL["silver"]), width=5)
    dr.line((ha_x + ux * 7 + nx * 1.5, ha_y + uy * 7 + ny * 1.5, tip_x, tip_y), fill=C(PAL["white"]), width=3)


def _draw_bullet_rgba(
    dr: ImageDraw.ImageDraw,
    x: float,
    y: float,
    dir_x: float = -1.0,
    scale: float = 1.0,
    deflected: bool = False,
    split_gap: float = 0.0,
) -> None:
    """Sleek horizontal supersonic metallic bullet with curved cyan sonic shockwave arcs."""
    s = scale
    if deflected:
        tip_col = PAL["white"]
        body_col = PAL["hot_pink"]
        ring_col = PAL["crimson"]
    else:
        tip_col = (255, 224, 96)
        body_col = (224, 158, 62)
        ring_col = PAL["cyan"]

    # Clean thin crescent shockwave arcs trailing nose (not muddy blobs!)
    for k, rx, ry, a in ((0, 7, 13, 240), (1, 12, 20, 150)):
        cx = x - dir_x * (6 + k * 9) * s
        start_a, end_a = (115, 245) if dir_x < 0 else (-65, 65)
        dr.arc((cx - rx * s, y - ry * s, cx + rx * s, y + ry * s), start=start_a, end=end_a, fill=(*ring_col, a), width=2)

    if split_gap > 0.1:
        for sgn in (-1, 1):
            gy = y + sgn * split_gap
            pts = [
                (x + dir_x * 18 * s, gy),
                (x - dir_x * 10 * s, gy + sgn * 3.5 * s),
                (x - dir_x * 14 * s, gy),
            ]
            dr.polygon(pts, fill=(*body_col, 255))
            dr.line((x - dir_x * 12 * s, gy, x + dir_x * 18 * s, gy), fill=(255, 255, 255, 255), width=2)
    else:
        nose = (x + dir_x * 19 * s, y)
        b_top = (x + dir_x * 5 * s, y - 3.8 * s)
        b_bot = (x + dir_x * 5 * s, y + 3.8 * s)
        tail_t = (x - dir_x * 14 * s, y - 3.8 * s)
        tail_b = (x - dir_x * 14 * s, y + 3.8 * s)
        dr.polygon([nose, b_top, tail_t, tail_b, b_bot], fill=(*body_col, 255))
        dr.line((tail_t[0] + dir_x * 2, y - 1.5 * s, nose[0] - dir_x * 3, y - 0.8 * s), fill=(255, 255, 244, 255), width=2)
        dr.polygon([nose, b_top, (x + dir_x * 5 * s, y)], fill=(*tip_col, 255))


def build_02_chronos_bullet_time() -> dict:
    n_frames = 30
    frames: list[Image.Image] = []
    ascii_key: E.AsciiCanvas | None = None
    durs: list[int] = []

    bullets = [
        (264, 130, 16.0, 1.15),  # Hero bullet right in strike arc!
        (316, 86, 13.0, 0.92),
        (346, 166, 15.0, 0.96),
        (376, 118, 12.0, 0.88),
        (394, 206, 14.0, 0.86),
        (306, 218, 11.0, 0.88),
    ]
    slash_rng = random.Random(202)
    sparks = [
        (slash_rng.uniform(-2.0, 3.8), slash_rng.uniform(-2.2, 2.2), slash_rng.choice((PAL["white"], PAL["cyan"], PAL["crimson"], PAL["gold"])), slash_rng.choice(("*", "+", ".", "'")))
        for _ in range(28)
    ]

    for fi in range(n_frames):
        t = fi / float(n_frames)
        cv = new_canvas((4, 16, 30))
        for y in range(ROWS):
            u = y / float(ROWS - 1)
            cv.bg[y, :] = E.lerp_rgb((5, 16, 32), (10, 30, 50), math.sin(u * math.pi) ** 0.7)

        # Clean hallway backdrop: pillars kept far from Zero's torso, NO ceiling bars near CHRONOS gauge!
        bg_img, bg_dr = new_rgba()
        for px in (22, 344, 386):
            bg_dr.rectangle((px, 46, px + 20, 244), fill=(9, 24, 44, 190))
            bg_dr.line((px, 46, px, 244), fill=(26, 122, 170, 125), width=1)
        bg_dr.rectangle((0, 244, W_PX, H_PX), fill=(5, 16, 30, 245))
        bg_dr.line((0, 244, W_PX, 244), fill=(0, 218, 255, 200), width=2)
        for gx in range(-60, W_PX + 80, 52):
            bg_dr.line((208 + (gx - 208) * 0.45, 244, gx, H_PX), fill=(18, 98, 142, 115), width=1)
        cv.composite_raster_ascii(bg_img, ramp=E.RAMP_SIMPLE, edge_chars=False, glow_thresh=0.62, glow_scale=0.32, bg_mix=0.22)

        # Almost-frozen Chronos rain droplets
        add_loop_rain(cv, fi, n_frames, count=42, color=PAL["chronos"], wind=0.28, slow_frac=0.18, ch=".", seed=88, glow=0.20, clip_rect=(0, 4, COLS - 1, ROWS - 3))
        add_loop_rain(cv, fi, n_frames, count=14, color=PAL["white"], wind=0.28, slow_frac=0.14, ch="'", seed=91, glow=0.24, clip_rect=(0, 4, COLS - 1, ROWS - 3))

        # Dashed bullet trajectory lines
        for idx, (bx0, by0, spd, sc) in enumerate(bullets):
            if idx == 0 and fi >= 14:
                continue
            bx_c = int(bx0 / 4.0)
            by_c = int(by0 / (4.0 * ASP))
            for tx in range(max(44, bx_c - 22), bx_c - 4, 2):
                if (tx + (fi // 3)) % 3 != 0:
                    col = PAL["cyan"] if idx == 0 else PAL["cyan_dim"]
                    cv.set_cell(tx, by_c, "-", col, glow=0.28 if idx == 0 else 0.12)

        img, dr = new_rgba()
        if fi < 11:
            z_off_x = math.sin(2.0 * math.pi * (fi / 30.0)) * 5.0
            sw = 0.0
        elif fi in (11, 12):
            z_off_x = -4.0
            sw = -1.0
        elif 13 <= fi <= 21:
            z_off_x = 11.0 if fi in (14, 15) else 8.0
            sw = 1.0
        else:
            u = (fi - 21) / 8.0
            z_off_x = E.lerp(8.0, 0.0, u)
            sw = 0.0

        # Fainter cyan afterimage trail + crisp hero Subject Zero
        _draw_zero_dash_rgba(dr, -10.0 + z_off_x - 24, -4.0, t - 0.08, sw, ghost=True)
        _draw_zero_dash_rgba(dr, -10.0 + z_off_x - 10, -5.0, t - 0.04, sw, ghost=True)
        _draw_zero_dash_rgba(dr, -10.0 + z_off_x, -6.0, t, sw, ghost=False)

        hit_x, hit_y = 254.0, 130.0
        for idx, (bx0, by0, spd, sc) in enumerate(bullets):
            if idx == 0:
                if fi < 14:
                    bx = bx0 - (fi / 14.0) * 14.0
                    _draw_bullet_rgba(dr, bx, by0, dir_x=-1.0, scale=sc, deflected=False)
                elif fi in (14, 15):
                    _draw_bullet_rgba(dr, hit_x, hit_y, dir_x=-1.0, scale=sc * 1.1, deflected=True, split_gap=4.5 if fi == 14 else 7.5)
                elif fi <= 24:
                    u = (fi - 15) / 9.0
                    bx = E.lerp(hit_x + 12, W_PX + 28, u ** 0.92)
                    dr.line((hit_x, hit_y, bx - 10, hit_y), fill=(255, 64, 110, int(230 * (1.0 - 0.5 * u))), width=4)
                    dr.line((hit_x, hit_y, bx - 6, hit_y), fill=(255, 255, 255, int(240 * (1.0 - 0.55 * u))), width=2)
                    _draw_bullet_rgba(dr, bx, hit_y, dir_x=1.0, scale=sc, deflected=True)
                else:
                    u = (fi - 25) / 4.0
                    bx = E.lerp(288.0, bx0, u)
                    _draw_bullet_rgba(dr, bx, by0, dir_x=-1.0, scale=sc, deflected=False)
            else:
                drift = math.sin(2.0 * math.pi * t + idx) * spd * 0.42
                _draw_bullet_rgba(dr, bx0 + drift, by0, dir_x=-1.0, scale=sc, deflected=False)

        cv.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.17,
            lum_floor=0.05,
            glow_thresh=0.52,
            glow_scale=0.68,
            bg_mix=0.35,
        )

        # Focused tight glow on Zero's yellow hairband (keeps apricot face clean!) & cyan rim aura
        cv.add_glow_radial(36 + int(z_off_x / 4), 10, 3.6, PAL["gold"], strength=0.34)
        cv.add_glow_radial(42 + int(z_off_x / 4), 14, 18.0, PAL["chronos"], strength=0.24, tint_bg=0.05)

        is_hitstop = fi in (14, 15)
        if 13 <= fi <= 20:
            p0, p1, p2 = (55.0, 26.0), (70.0, 17.2), (58.0, 7.0)
            if fi == 13:
                prog, tail, mw = 0.58, 0.0, 2.0
            elif fi == 14:
                prog, tail, mw = 1.0, 0.0, 2.6
            elif fi == 15:
                prog, tail, mw = 1.0, 0.08, 2.3
            else:
                u = (fi - 15) / 5.0
                prog, tail, mw = 1.0, 0.16 + 0.78 * u, max(0.5, 2.0 * (1.0 - 0.7 * u))
            cv.add_glow_segment(63, 22, 63, 11, radius=7.5 if is_hitstop else 5.0, color=PAL["crimson"], strength=0.84 if is_hitstop else 0.52, tint_bg=0.20)
            cv.draw_bezier_slash(
                p0, p1, p2,
                color_outer=PAL["crimson"],
                color_core=PAL["white"],
                max_width=mw,
                progress=prog,
                tail=tail,
                glow=0.95 if is_hitstop else 0.78,
            )

        if 14 <= fi <= 23:
            age = fi - 14
            fade = max(0.0, 1.0 - age / 9.5)
            for vx, vy, col, ch in sparks:
                px = 64.0 + vx * age * 0.95
                py = 17.5 + vy * age * 0.55
                if 2 <= px < COLS - 2 and 3 <= py < ROWS - 2:
                    cv.set_cell(int(px), int(py), ch, E.scale_rgb(col, fade), glow=0.80 * fade)

        # Clean top-center CHRONOS time-dilation gauge
        dial = "|/-\\"[(fi // 2) % 4]
        gauge_len = 22
        if fi < 14:
            fill = int(round(gauge_len * (1.0 - 0.45 * (fi / 13.0))))
        elif fi <= 16:
            fill = int(round(gauge_len * 0.52))
        else:
            fill = int(round(gauge_len * (0.52 + 0.48 * ((fi - 16) / 13.0))))
        bar = "|" * fill + "." * (gauge_len - fill)
        gauge_col = PAL["cyan"] if not is_hitstop else PAL["white"]
        cv.put_text_center(2, f"({dial})  CHRONOS  [{bar}]", gauge_col, bg=(6, 18, 34), glow=0.52)

        if fi == 14:
            shift_canvas_region(cv, 1, -1)
        elif fi == 15:
            shift_canvas_region(cv, -1, 0)

        cv.add_vhs_hud(fi, mode="PAUSE" if fi < 13 else "PLAY", tape_label="CHRONOS // DILATION 0.2X", accent=PAL["cyan_soft"], rec_color=PAL["cyan"])

        if fi == 14:
            ascii_key = cv.copy()

        wash = 0.10 + 0.04 * math.sin(2.0 * math.pi * t)
        if is_hitstop:
            wash = 0.18
        frames.append(
            E.render_canvas(
                cv,
                font_size=FONT_SIZE,
                scanlines=0.14,
                bloom_strength=0.68 if not is_hitstop else 0.82,
                chromatic=3 if is_hitstop else 1,
                vignette=0.28,
                frame_seed=fi,
                tint_rgb=(20, 180, 255) if not is_hitstop else (180, 235, 255),
                tint_alpha=wash,
            )
        )

        if fi < 11:
            durs.append(88)
        elif fi < 13:
            durs.append(60)
        elif fi == 13:
            durs.append(55)
        elif fi == 14:
            durs.append(145)
        elif fi == 15:
            durs.append(110)
        elif fi < 23:
            durs.append(72)
        else:
            durs.append(100)

    assert ascii_key is not None
    return E.export_piece(
        ROOT,
        "02_chronos_bullet_time",
        "Chronos — Bullet Time",
        CATEGORY,
        "Subject Zero lunging in slow-motion cyan Chronos dilation, slicing and deflecting a supersonic bullet mid-air with trailing afterimages.",
        frames,
        ascii_key,
        durations_ms=durs,
        colors=128,
        tags=("chronos", "zero", "bullet-time", "deflect", "slow-motion"),
    )


# ===========================================================================
# PIECE 3: 03_vhs_rewind — VHS Rewind — No, That Won't Work
# ===========================================================================
def _draw_carnage_rgba(unspool: float) -> Image.Image:
    """
    Crisp high-contrast red-tinted carnage vignette:
      - Unmistakable recoiling/fallen gunman silhouette in trenchcoat with red/white rim
      - Ejected spinning pistol flying right
      - Asymmetric crimson katana cut lines + flying blood droplets + glass shards
    """
    img, dr = new_rgba()
    rev = 1.0 - E.clamp01(unspool)

    # Diagonal hallway shadow pillars
    for x in (40, 158, 286, 378):
        dr.polygon([(x, 0), (x + 26, 0), (x + 6, H_PX), (x - 20, H_PX)], fill=(44, 8, 16, 170))

    # Blood spray streaks shooting right-to-left & outward from center chest cut
    rng = random.Random(303)
    cx, cy = 196, 146
    for _ in range(26):
        ang = rng.uniform(-math.pi, math.pi)
        dist_max = rng.uniform(50, 190)
        r0 = dist_max * 0.30 * rev
        r1 = dist_max * rev
        col = rng.choice((PAL["crimson"], PAL["blood"], PAL["red_neon"]))
        if r1 > r0 + 4:
            dr.line(
                (cx + math.cos(ang) * r0, cy + math.sin(ang) * r0 * 0.70,
                 cx + math.cos(ang) * r1, cy + math.sin(ang) * r1 * 0.70),
                fill=(*col, int(235 * (0.35 + 0.65 * rev))),
                width=rng.randint(2, 4),
            )

    # ---- UNMISTAKABLE RECOILING / FALLING GUNMAN SILHOUETTE ----
    tilt = 0.55 * rev
    # Back legs bent & buckling under slash
    dr.polygon([
        (cx - 8, cy + 28), (cx + 12, cy + 26),
        (cx - 12, cy + 88), (cx - 48, cy + 114),
        (cx - 60, cy + 104), (cx - 28, cy + 78),
    ], fill=(16, 8, 18, 255), outline=(255, 68, 96, 255))
    dr.polygon([
        (cx + 14, cy + 24), (cx + 34, cy + 22),
        (cx + 58, cy + 82), (cx + 84, cy + 114),
        (cx + 68, cy + 122), (cx + 42, cy + 86),
    ], fill=(16, 8, 18, 255), outline=(255, 68, 96, 255))
    # Flared dark trenchcoat torso tilted sharply backward!
    torso = [
        (cx - 24 + tilt * 12, cy - 38 + tilt * 8),
        (cx + 30 + tilt * 16, cy - 46 + tilt * 10),
        (cx + 44 + tilt * 10, cy + 30 + tilt * 12),
        (cx - 26 + tilt * 6, cy + 38 + tilt * 10),
    ]
    dr.polygon(torso, fill=(14, 6, 16, 255), outline=(255, 76, 108, 255))
    dr.line((torso[0], torso[1]), fill=(255, 224, 232, 255), width=3)  # bright shoulder rim!
    dr.line((torso[0], torso[3]), fill=(255, 76, 108, 240), width=3)
    # Outstretched recoiling arms
    dr.line((cx - 18, cy - 28, cx - 78 * (0.6 + 0.4 * rev), cy - 52 * rev + 6), fill=(18, 8, 18, 255), width=16)
    dr.line((cx - 18, cy - 35, cx - 78 * (0.6 + 0.4 * rev), cy - 58 * rev + 6), fill=(255, 118, 148, 240), width=3)
    dr.line((cx + 28, cy - 32, cx + 86 * (0.6 + 0.4 * rev), cy - 10 * rev - 12), fill=(18, 8, 18, 255), width=15)
    dr.line((cx + 28, cy - 39, cx + 86 * (0.6 + 0.4 * rev), cy - 17 * rev - 12), fill=(255, 198, 212, 245), width=3)
    # Sharp head silhouette with bright rim + startled glasses/visor bar
    hx, hy = cx + tilt * 18, cy - 68 + tilt * 12
    dr.ellipse((hx - 20, hy - 20, hx + 20, hy + 20), fill=(16, 8, 18, 255), outline=(255, 182, 198, 255), width=3)
    dr.line((hx - 10, hy - 4, hx + 12, hy - 2), fill=(255, 240, 244, 235), width=3)

    # Spinning ejected pistol flying off to the right!
    gx = cx + 98 + 56 * rev
    gy = cy - 42 - 22 * rev
    dr.polygon([
        (gx - 14, gy - 5), (gx + 16, gy - 3), (gx + 14, gy + 5),
        (gx - 2, gy + 4), (gx - 6, gy + 16), (gx - 14, gy + 14),
    ], fill=(116, 128, 158, 255), outline=(255, 240, 248, 255), width=2)

    # Shattered triangular glass shards spinning outward
    for _ in range(18):
        ang = rng.uniform(0, 2.0 * math.pi)
        dist = rng.uniform(44, 185) * (0.25 + 0.75 * rev)
        sx = cx + math.cos(ang) * dist
        sy = cy + math.sin(ang) * dist * 0.72
        sz = rng.uniform(6, 14)
        spin = ang + unspool * 4.5
        p1 = (sx + math.cos(spin) * sz, sy + math.sin(spin) * sz)
        p2 = (sx + math.cos(spin + 2.1) * sz * 0.65, sy + math.sin(spin + 2.1) * sz * 0.65)
        p3 = (sx + math.cos(spin + 4.3) * sz * 0.85, sy + math.sin(spin + 4.3) * sz * 0.85)
        dr.polygon([p1, p2, p3], fill=(224, 240, 255, int(205 * (0.4 + 0.6 * rev))), outline=(255, 86, 122, 235))

    # Asymmetric crisp katana slash scar across torso + thin secondary flick!
    slashes = [
        ((32, 224), (376, 48), 5),
        ((72, 108), (334, 146), 3),
    ]
    for p0, p1, w in slashes:
        mid_x, mid_y = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
        a0 = (E.lerp(mid_x, p0[0], rev), E.lerp(mid_y, p0[1], rev))
        a1 = (E.lerp(mid_x, p1[0], rev), E.lerp(mid_y, p1[1], rev))
        if rev > 0.08:
            dr.line((a0, a1), fill=(255, 36, 72, 245), width=w + 3)
            dr.line((a0, a1), fill=(255, 252, 255, 255), width=max(1, w - 2))

    return img


def build_03_vhs_rewind() -> dict:
    n_frames = 32
    frames: list[Image.Image] = []
    ascii_key: E.AsciiCanvas | None = None
    durs: list[int] = []

    for fi in range(n_frames):
        rng = random.Random(fi * 733 + 17)

        if fi <= 4:
            cv = new_canvas((26, 4, 10))
            cv.fill_gradient_v((38, 6, 14), (16, 2, 8))
            carn = _draw_carnage_rgba(unspool=0.0)
            cv.composite_raster_ascii(carn, ramp=E.RAMP_SIMPLE, edge_chars=True, edge_thresh=0.17, glow_thresh=0.46, glow_scale=0.68, bg_mix=0.35)
            if fi in (0, 2):
                cv.add_glow_segment(10, 28, 92, 7, radius=4.8, color=PAL["crimson"], strength=0.58, tint_bg=0.16)
            hud_mode = "PAUSE"
            stamp = "SP 00:42:18"
            chrom = 2 if fi < 3 else 4
            tear = 0.08 if fi < 3 else 0.45
            tint = (255, 24, 52)
            t_alpha = 0.12 if fi % 2 == 0 else 0.06

        elif fi <= 14:
            u = (fi - 5) / 9.0
            cv = new_canvas((14, 6, 22))
            cv.fill_gradient_v((26, 6, 28), (10, 4, 18))
            carn = _draw_carnage_rgba(unspool=u * 0.90)
            cv.composite_raster_ascii(carn, ramp=E.RAMP_SIMPLE, edge_chars=True, edge_thresh=0.17, glow_thresh=0.46, glow_scale=0.62, bg_mix=0.32)

            # Crisp VCR horizontal tracking snow bands (clean LZW compression!)
            for _ in range(3):
                sy = (rng.randint(3, ROWS - 5) - fi * 3) % (ROWS - 6) + 3
                for x in range(0, COLS):
                    if rng.random() < 0.68:
                        ch = rng.choice(("-", "=", "~", "#", ":", "."))
                        c = rng.choice((PAL["white"], PAL["cyan_soft"], PAL["magenta"], PAL["steel_light"]))
                        cv.set_cell(x, sy, ch, c, glow=0.40 if ch == "#" else 0.18)

            arr_x = 12 - (fi % 4)
            cv.put_text(arr_x, 18, "<<<", PAL["white"], glow=0.85)
            cv.put_text(COLS - arr_x - 3, 18, "<<<", PAL["white"], glow=0.85)

            hud_mode = "REW"
            sec = max(0, 42 - int(u * 42))
            sub = (99 - (fi * 23)) % 99
            stamp = f"SP 00:{sec:02d}:{sub:02d}"
            chrom = rng.choice((3, 4))
            tear = E.lerp(0.45, 0.72, (fi % 3) / 2.0)
            tint = (200, 36, 98) if fi % 2 == 0 else (64, 180, 255)
            t_alpha = 0.06

        elif fi <= 20:
            cv = new_canvas((14, 4, 12))
            cv.fill_gradient_v((28, 4, 14), (10, 2, 8))
            cv.fill_rect(0, 9, COLS - 1, 26, ch=" ", bg=(12, 2, 8))
            for x in range(0, COLS):
                cv.set_cell(x, 9, "=" if x % 2 == 0 else "-", PAL["crimson"], glow=0.42)
                cv.set_cell(x, 26, "=" if x % 2 == 0 else "-", PAL["crimson"], glow=0.42)
            jitter = rng.choice((-1, 0, 1)) if fi in (15, 19) else 0
            fg_top = PAL["white"] if fi == 15 else PAL["red_neon"]
            fg_bot = PAL["crimson"] if fi != 18 else PAL["white"]
            cv.draw_big_text(
                "NO... THAT",
                cx=52 + jitter,
                y0=11,
                fill_ch="#",
                fg=fg_top,
                fg_bottom=PAL["crimson"],
                shadow_fg=(92, 6, 22),
                glow=0.72,
                scale_x=1,
                scale_y=1,
                spacing=1,
                edge_ch="/",
            )
            cv.draw_big_text(
                "WON'T WORK",
                cx=52 - jitter,
                y0=19,
                fill_ch="#",
                fg=PAL["white"] if fi in (16, 17) else PAL["red_neon"],
                fg_bottom=fg_bot,
                shadow_fg=(92, 6, 22),
                glow=0.72,
                scale_x=1,
                scale_y=1,
                spacing=1,
                edge_ch="\\",
            )
            if fi in (15, 18, 20):
                sy = rng.choice((13, 16, 21))
                for x in range(8, COLS - 8):
                    if rng.random() < 0.28:
                        cv.set_cell(x, sy, rng.choice(("-", "=", "/")), PAL["white"], glow=0.58)
            cv.add_glow_radial(52, 18, 34, PAL["crimson"], strength=0.20, tint_bg=0.05)
            hud_mode = "REW"
            stamp = f"SP 00:00:{max(1, 20 - fi):02d}"
            chrom = 3 if fi in (15, 19, 20) else 2
            tear = 0.35 if fi in (15, 19) else 0.14
            tint = (255, 24, 52)
            t_alpha = 0.08 if fi == 15 else 0.03

        elif fi <= 23:
            # Clean horizontal glitch burst bars (sharper aesthetic & way smaller GIF!)
            cv = new_canvas((10, 6, 18))
            for y in range(4, ROWS - 4, 2):
                band_col = rng.choice(((42, 8, 26), (10, 28, 42), (16, 6, 22)))
                cv.bg[y, :] = band_col
                if rng.random() < 0.55:
                    ch = rng.choice(("=", "-", "/", "~"))
                    fg = rng.choice((PAL["white"], PAL["magenta"], PAL["cyan"], PAL["gold"]))
                    x0 = rng.randint(4, 28)
                    x1 = rng.randint(72, COLS - 4)
                    cv.put_text(x0, y, ch * (x1 - x0), fg, glow=0.40)
            cv.draw_big_text(
                "NO /? THAT" if fi == 21 else ("Y3S?! --" if fi == 22 else "/////////"),
                cx=52 + rng.randint(-3, 3),
                y0=15,
                fill_ch="%",
                fg=PAL["white"],
                fg_bottom=PAL["magenta"] if fi == 21 else PAL["cyan"],
                glow=0.82,
                scale_x=1,
                scale_y=1,
                spacing=1,
            )
            hud_mode = "REW"
            stamp = "SP --:--:--"
            chrom = 5
            tear = 0.72
            tint = PAL["white"] if fi == 23 else PAL["magenta"]
            t_alpha = 0.18 if fi == 23 else 0.08

        elif fi <= 30:
            cv = new_canvas((8, 6, 16))
            cv.fill_gradient_v((10, 8, 22), (6, 4, 14))
            cv.draw_box(10, 8, 93, 27, fg=PAL["amber"], glow=0.35, h_ch="-", v_ch="|", c_ch="+")
            cv.add_glow_radial(52, 18, 34, PAL["gold"], strength=0.18 if fi > 24 else 0.34, tint_bg=0.05)

            cv.draw_big_text(
                "YES, THAT",
                cx=52,
                y0=11,
                fill_ch="#",
                fg=PAL["white"],
                fg_bottom=PAL["gold"],
                shadow_fg=(108, 72, 16),
                glow=0.66,
                scale_x=1,
                scale_y=1,
                spacing=1,
                edge_ch=".",
            )
            cv.draw_big_text(
                "SHOULD WORK.",
                cx=52,
                y0=19,
                fill_ch="#",
                fg=PAL["warm_white"],
                fg_bottom=PAL["amber"],
                shadow_fg=(108, 72, 16),
                glow=0.66,
                scale_x=1,
                scale_y=1,
                spacing=1,
                edge_ch=".",
            )

            if 24 <= fi <= 29:
                sx, sy = 86, 11
                age = fi - 24
                if age in (0, 1):
                    cv.add_glow_radial(sx, sy, 9.0, PAL["gold"], strength=0.88)
                    cv.set_cell(sx, sy, "*", PAL["white"], glow=1.0)
                    for d in (1, 2, 3):
                        cv.set_cell(sx - d, sy, "-", PAL["warm_white"], glow=0.78)
                        cv.set_cell(sx + d, sy, "-", PAL["warm_white"], glow=0.78)
                    for d in (1, 2):
                        cv.set_cell(sx, sy - d, "|", PAL["warm_white"], glow=0.78)
                        cv.set_cell(sx, sy + d, "|", PAL["warm_white"], glow=0.78)
                    if age == 1:
                        for dx, dy, ch in ((-1, -1, "\\"), (1, 1, "\\"), (1, -1, "/"), (-1, 1, "/")):
                            cv.set_cell(sx + dx, sy + dy, ch, PAL["gold"], glow=0.68)
                else:
                    fade = max(0.2, 1.0 - (age - 1) / 4.5)
                    cv.set_cell(sx, sy, "+" if age < 4 else ".", E.scale_rgb(PAL["gold"], fade), glow=0.52 * fade)

            hud_mode = "PLAY"
            stamp = "SP 00:00:00"
            chrom = 0
            tear = 0.0
            tint = (255, 214, 96) if fi == 24 else None
            t_alpha = 0.14 if fi == 24 else 0.0

        else:
            cv = new_canvas((24, 4, 10))
            carn = _draw_carnage_rgba(unspool=0.05)
            cv.composite_raster_ascii(carn, ramp=E.RAMP_SIMPLE, edge_chars=True, edge_thresh=0.17, glow_thresh=0.48, glow_scale=0.62, bg_mix=0.30)
            cv.put_text(0, 18, "===---===---===---===---===---===---===---===---===---===---===---===---===---===---===---===---===---==", PAL["white"], glow=0.5)
            hud_mode = "STOP"
            stamp = "SP 00:42:18"
            chrom = 4
            tear = 0.52
            tint = PAL["crimson"]
            t_alpha = 0.14

        hud_col = PAL["gold"] if 24 <= fi <= 30 else (PAL["red_neon"] if fi <= 4 else PAL["white"])
        cv.add_vhs_hud(fi, mode=hud_mode, tape_label="TAPE 04 // CHRONOS REPLAY", accent=hud_col, rec_color=PAL["crimson"])
        cv.fill_rect(COLS - 18, ROWS - 2, COLS - 3, ROWS - 2, ch=" ", bg=(10, 6, 18))
        cv.put_text(COLS - len(stamp) - 5, ROWS - 2, f" {stamp} ", E.scale_rgb(hud_col, 0.9), bg=(10, 6, 18), glow=0.30)

        if fi == 16:
            ascii_key = cv.copy()

        # NO random per-pixel film grain (keeps GIF crisp & way under 2.5MB!)
        frames.append(
            E.render_canvas(
                cv,
                font_size=FONT_SIZE,
                scanlines=0.14,
                bloom_strength=0.68,
                chromatic=chrom,
                vignette=0.28,
                vhs_tear=tear,
                grain=0.0,
                frame_seed=fi,
                tint_rgb=tint,
                tint_alpha=t_alpha,
            )
        )

        if fi == 0:
            durs.append(130)
        elif fi in (1, 2):
            durs.append(95)
        elif fi in (3, 4):
            durs.append(85)
        elif fi <= 14:
            durs.append(75)
        elif fi == 15:
            durs.append(125)
        elif fi == 16:
            durs.append(110)
        elif fi == 17:
            durs.append(100)
        elif fi <= 20:
            durs.append(95)
        elif fi <= 23:
            durs.append(65)
        elif fi == 24:
            durs.append(130)
        elif fi == 25:
            durs.append(120)
        elif fi == 26:
            durs.append(115)
        elif fi == 27:
            durs.append(110)
        elif fi == 28:
            durs.append(100)
        elif fi == 29:
            durs.append(80)
        elif fi == 30:
            durs.append(50)
        else:
            durs.append(45)

    assert ascii_key is not None
    return E.export_piece(
        ROOT,
        "03_vhs_rewind",
        "VHS Rewind — No, That Won't Work",
        CATEGORY,
        "Authentic VCR tape rewind tearing backward through a carnage frame with tracking static, flashing 'NO... THAT WON'T WORK' before snapping cleanly to gold 'YES, THAT SHOULD WORK.'.",
        frames,
        ascii_key,
        durations_ms=durs,
        colors=128,
        tags=("vhs", "rewind", "glitch", "chronos", "quote"),
    )


# ===========================================================================
# PIECE 4: 04_zero_apartment_rain — Third District Apartment
# ===========================================================================
def _draw_apartment_rgba(fi: int, n_frames: int) -> Image.Image:
    """
    Zero's quiet, cozy, lonely Third District apartment:
      - Large rain-streaked window showing glowing New Mecca skyline
      - Crisp amber desk lamp casting a SOFT golden light cone (never washing out props!)
      - Clearly readable porcelain teacup & saucer resting on dark desk wood
      - Flickering cyan CRT TV + VCR stack + distinct VHS tape resting beside it
      - LARGER rim-lit Subject Zero silhouette sitting by the window looking left
      - Gleaming katana leaning against the right wall + folded black-gold robe edge
    """
    img, dr = new_rgba()
    t = fi / float(n_frames)
    crt_flick = 0.86 + 0.14 * math.sin(2.0 * math.pi * t * 3.0) * math.cos(2.0 * math.pi * t * 5.0)
    lamp_warm = 0.94 + 0.06 * math.sin(2.0 * math.pi * t * 2.0)

    # Interior dark sanctuary walls
    dr.rectangle((0, 0, W_PX, H_PX), fill=(16, 14, 28, 255))

    # ---- WINDOW OPENING: x=16..244, y=24..186 ----
    wx0, wy0, wx1, wy1 = 16, 24, 244, 186
    for y in range(wy0, wy1):
        u = (y - wy0) / float(wy1 - wy0)
        sky_c = E.lerp_rgb((10, 8, 28), (46, 14, 62), u ** 1.15)
        dr.line((wx0, y, wx1, y), fill=(*sky_c, 255))

    bg_towers = [
        (20, 40, 88, (22, 16, 44), PAL["cyan"], 0.10),
        (56, 32, 108, (28, 14, 48), PAL["magenta"], 0.45),
        (86, 42, 60, (16, 14, 38), PAL["hot_pink"], 0.72),
        (126, 32, 98, (24, 18, 46), PAL["cyan"], 0.25),
        (156, 44, 68, (18, 12, 40), PAL["magenta"], 0.85),
        (198, 44, 82, (22, 16, 42), PAL["gold"], 0.55),
    ]
    for tx, tw, ty, body_c, win_c, bph in bg_towers:
        dr.rectangle((tx, ty, min(wx1, tx + tw), wy1), fill=(*body_c, 255))
        dr.line((tx, ty, min(wx1, tx + tw), ty), fill=(*E.scale_rgb(win_c, 0.65), 255), width=1)
        ax = tx + tw // 2
        dr.line((ax, max(wy0 + 4, ty - 14), ax, ty), fill=(130, 144, 180, 220), width=1)
        if math.sin(2.0 * math.pi * (t + bph)) > 0.25:
            dr.ellipse((ax - 3, max(wy0 + 2, ty - 16), ax + 3, max(wy0 + 8, ty - 10)), fill=(255, 48, 72, 255))
        wrng = random.Random(tx * 17 + ty)
        for wy in range(ty + 6, wy1 - 6, 8):
            for wx in range(tx + 4, min(wx1 - 4, tx + tw - 4), 7):
                if wrng.random() < 0.48:
                    wc = win_c if wrng.random() < 0.7 else (PAL["amber"] if wrng.random() < 0.4 else PAL["cyan_soft"])
                    dr.rectangle((wx, wy, wx + 3, wy + 3), fill=(*E.scale_rgb(wc, wrng.uniform(0.60, 1.0)), 255))

    # Glowing vertical neon signs outside window
    dr.rectangle((96, 78, 104, 134), fill=(255, 42, 148, 255))
    dr.rectangle((98, 82, 102, 130), fill=(255, 228, 245, 255))
    dr.rectangle((176, 84, 184, 138), fill=(0, 230, 255, 255))
    dr.rectangle((178, 88, 182, 134), fill=(230, 252, 255, 255))

    # Window steel frame + center mullion + neon glass edge reflections
    dr.rectangle((wx0 - 6, wy0 - 6, wx1 + 6, wy1 + 6), outline=(66, 74, 106, 255), width=6)
    dr.line((130, wy0, 130, wy1), fill=(52, 58, 88, 255), width=5)
    dr.line((wx0, 106, wx1, 106), fill=(52, 58, 88, 255), width=4)
    dr.line((wx1 - 2, wy0, wx1 - 2, wy1), fill=(0, 224, 255, 195), width=2)
    dr.line((wx0 + 2, wy0, wx0 + 2, wy1), fill=(255, 68, 168, 175), width=2)
    dr.rectangle((wx0 - 10, wy1 + 2, wx1 + 10, wy1 + 12), fill=(58, 50, 78, 255))
    dr.line((wx0 - 10, wy1 + 2, wx1 + 10, wy1 + 2), fill=(156, 168, 208, 235), width=2)

    # ---- LARGER, RIM-LIT SUBJECT ZERO (sitting calmly right of window, facing LEFT) ----
    # Low stool
    dr.rectangle((268, 208, 344, 224), fill=(36, 30, 48, 255))
    dr.line((268, 208, 344, 208), fill=(116, 126, 164, 220), width=2)
    dr.rectangle((276, 224, 286, 260), fill=(26, 22, 36, 255))
    dr.rectangle((326, 224, 336, 260), fill=(26, 22, 36, 255))

    # Seated hakama legs angled left toward window/CRT
    dr.polygon([(276, 184), (332, 186), (324, 214), (254, 216), (246, 256), (266, 256), (274, 216)], fill=(28, 26, 44, 255))
    dr.line((254, 216, 246, 256), fill=(102, 230, 255, 255), width=3)  # bright CRT rim!
    dr.line((276, 184, 324, 186), fill=(62, 68, 98, 220), width=2)

    # Larger quiet torso in BLACK kimono with BOLD GOLD lapel/obi trim!
    dr.polygon([(282, 118), (328, 124), (336, 194), (268, 196), (262, 146)], fill=(28, 26, 46, 255))
    dr.line((282, 118, 262, 146), fill=(138, 234, 255, 255), width=3)  # backlit city/CRT edge
    dr.line((328, 124, 336, 194), fill=(92, 108, 152, 210), width=2)
    dr.line((280, 120, 272, 174), fill=(*PAL["gold"], 255), width=5)   # bold gold collar lapel
    dr.line((268, 184, 332, 186), fill=(*PAL["gold"], 245), width=4)   # bold gold obi sash
    # Resting forearm on knee
    dr.polygon([(270, 146), (300, 154), (288, 180), (252, 186), (248, 176)], fill=(40, 36, 58, 255))
    dr.line((270, 146, 248, 176), fill=(116, 226, 255, 220), width=2)
    dr.ellipse((242, 174, 258, 186), fill=(*PAL["skin"], 255))

    # Larger crisp profile head facing LEFT
    hcx, hcy = 290, 92
    dr.ellipse((hcx - 20, hcy - 22, hcx + 20, hcy + 22), fill=(*PAL["skin_shade"], 255))
    dr.polygon([(hcx - 18, hcy - 6), (hcx - 27, hcy + 4), (hcx - 18, hcy + 14), (hcx - 8, hcy + 20)], fill=(*PAL["skin"], 255))
    # Bright cyan-pink neon window rim-lighting tracing forehead, nose, chin!
    dr.line((hcx - 18, hcy - 14, hcx - 27, hcy + 4), fill=(168, 240, 255, 255), width=3)
    dr.line((hcx - 27, hcy + 4, hcx - 18, hcy + 14), fill=(255, 168, 218, 235), width=2)
    dr.rectangle((hcx - 14, hcy - 4, hcx - 8, hcy + 1), fill=(14, 12, 24, 255))
    # Long dark hair + crown magenta backlight rim!
    dr.polygon([
        (hcx - 18, hcy - 16), (hcx + 4, hcy - 26),
        (hcx + 22, hcy - 14), (hcx + 24, hcy + 14),
        (hcx + 6, hcy + 14), (hcx - 4, hcy - 10),
    ], fill=(18, 16, 30, 255))
    dr.line((hcx - 18, hcy - 16, hcx + 4, hcy - 26), fill=(255, 132, 206, 245), width=3)
    dr.line((hcx + 4, hcy - 26, hcx + 22, hcy - 14), fill=(116, 218, 255, 210), width=2)
    # Bright unmistakable YELLOW hairband!
    dr.ellipse((hcx + 16, hcy - 12, hcx + 30, hcy + 2), fill=(255, 226, 52, 255))
    dr.ellipse((hcx + 19, hcy - 9, hcx + 27, hcy - 1), fill=(255, 250, 178, 255))
    # Resting ponytail flowing down back
    dr.polygon([(hcx + 24, hcy - 2), (hcx + 38, hcy + 18), (hcx + 36, hcy + 56), (hcx + 24, hcy + 50), (hcx + 20, hcy + 14)], fill=(20, 18, 34, 255))
    dr.line((hcx + 30, hcy + 6, hcx + 38, hcy + 52), fill=(108, 146, 198, 240), width=2)

    # ---- GLEAMING KATANA LEANING AGAINST RIGHT WALL + FOLDED BLACK-GOLD ROBE ----
    dr.line((356, 246, 378, 120), fill=(24, 22, 38, 255), width=9)
    dr.line((357, 246, 379, 120), fill=(160, 224, 255, 255), width=3)  # sharp cool moonlight gleam!
    dr.line((368, 118, 390, 122), fill=(*PAL["gold"], 255), width=6)   # bold gold tsuba guard!
    dr.line((379, 120, 388, 82), fill=(36, 24, 42, 255), width=7)
    for k in range(5):
        hy = 114 - k * 7
        hx = 380 + k * 1.6
        dr.line((hx - 3, hy, hx + 3, hy - 2), fill=(*PAL["crimson"], 255), width=2)

    # Folded black-gold robe edge draped beside wall
    dr.polygon([(340, 222), (414, 214), (416, 278), (332, 278)], fill=(30, 26, 46, 255))
    dr.line((340, 222, 414, 214), fill=(*PAL["gold"], 255), width=5)
    dr.line((336, 242, 416, 236), fill=(72, 68, 98, 230), width=3)
    dr.line((340, 222, 332, 278), fill=(*PAL["gold"], 230), width=3)

    # ---- FOREGROUND WOODEN DESK ----
    desk_y = 212
    dr.rectangle((0, desk_y, 252, H_PX), fill=(48, 28, 22, 255))
    dr.rectangle((0, desk_y, 252, desk_y + 10), fill=(94, 58, 40, 255))
    dr.line((0, desk_y, 252, desk_y), fill=(154, 108, 82, 210), width=2)
    # Soft warm pool under lamp + cool cyan pool under CRT
    dr.ellipse((8, desk_y + 2, 98, desk_y + 26), fill=(*E.scale_rgb(PAL["amber"], 0.62 * lamp_warm), 140))
    dr.ellipse((152, desk_y + 2, 244, desk_y + 24), fill=(*E.scale_rgb(PAL["cyan"], 0.30 * crt_flick), 115))
    for gy in (desk_y + 26, desk_y + 46, desk_y + 64):
        dr.line((0, gy, 250, gy), fill=(32, 18, 12, 220), width=2)

    # ---- CRISP WARM AMBER DESK LAMP (left foreground, SOFT non-muddy cone!) ----
    dr.ellipse((24, 216, 66, 228), fill=(52, 42, 48, 255), outline=(146, 122, 110, 210))
    dr.line((40, 218, 30, 162), fill=(104, 88, 92, 255), width=5)
    dr.line((30, 162, 58, 138), fill=(116, 98, 100, 255), width=5)
    dr.polygon([(46, 132), (76, 130), (88, 154), (42, 158)], fill=(68, 54, 56, 255), outline=(255, 206, 120, 255), width=2)
    dr.ellipse((56, 148, 76, 160), fill=(*E.scale_rgb(PAL["warm_white"], lamp_warm), 255))
    # Subtle soft light cone (alpha 24 so teacup stays crisp & high-contrast!)
    dr.polygon([(46, 158), (86, 154), (112, 214), (18, 214)], fill=(255, 178, 66, int(28 * lamp_warm)))

    # ---- CLEARLY READABLE PORCELAIN TEACUP & SAUCER ----
    dr.ellipse((88, 220, 122, 229), fill=(216, 196, 172, 255))  # bright saucer
    dr.rectangle((94, 202, 116, 223), fill=(242, 232, 216, 255))  # porcelain cup
    dr.line((94, 202, 94, 223), fill=(255, 248, 236, 255), width=2)
    dr.arc((112, 205, 125, 219), start=-90, end=90, fill=(242, 232, 216, 255), width=3)  # handle
    dr.ellipse((94, 199, 116, 206), fill=(124, 66, 30, 255))  # dark tea rim

    # ---- DISTINCT VHS TAPE resting on desk ----
    dr.polygon([(126, 224), (156, 224), (160, 236), (122, 236)], fill=(30, 28, 46, 255), outline=(146, 160, 194, 255))
    dr.line((127, 228, 155, 228), fill=(*PAL["red_neon"], 255), width=2)
    dr.ellipse((130, 230, 136, 235), fill=(238, 244, 255, 255))
    dr.ellipse((146, 230, 152, 235), fill=(238, 244, 255, 255))

    # ---- FLICKERING CYAN CRT TV + VCR STACK ----
    dr.rectangle((162, 206, 232, 224), fill=(36, 38, 56, 255), outline=(108, 124, 158, 255), width=2)
    dr.rectangle((168, 212, 202, 217), fill=(12, 14, 24, 255))
    dr.ellipse((210, 213, 216, 219), fill=(255, 42, 68, 255) if (fi // 6) % 2 == 0 else (90, 18, 26, 255))
    dr.ellipse((220, 213, 226, 219), fill=(48, 255, 138, 255))
    dr.rectangle((166, 158, 228, 206), fill=(52, 56, 78, 255), outline=(124, 142, 178, 255), width=2)
    scr_c = E.scale_rgb((52, 224, 255), crt_flick)
    dr.rounded_rectangle((172, 164, 218, 198), radius=4, fill=(*scr_c, 255))
    band_y = 166 + int((t * 32.0 * 2.0) % 30)
    dr.line((173, band_y, 217, band_y), fill=(14, 96, 132, 190), width=3)
    dr.line((174, 168, 198, 168), fill=(230, 252, 255, 220), width=2)
    dr.ellipse((220, 168, 225, 173), fill=(148, 158, 186, 255))
    dr.ellipse((220, 178, 225, 183), fill=(148, 158, 186, 255))

    return img


def build_04_zero_apartment_rain() -> dict:
    n_frames = 32
    frames: list[Image.Image] = []
    ascii_key: E.AsciiCanvas | None = None
    durs = [100] * n_frames

    for fi in range(n_frames):
        t = fi / float(n_frames)
        cv = new_canvas((14, 12, 24))

        apt_img = _draw_apartment_rgba(fi, n_frames)
        cv.composite_raster_ascii(
            apt_img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.17,
            lum_floor=0.04,
            glow_thresh=0.56,
            glow_scale=0.52,
            bg_mix=0.34,
        )

        # Slanted neon rain clipped INSIDE window panes!
        add_loop_rain(
            cv, fi, n_frames,
            count=38,
            color=PAL["cyan_soft"],
            wind=0.35,
            cycles_y=2,
            ch="/",
            seed=409,
            glow=0.18,
            clip_rect=(5, 4, 59, 23),
        )
        add_loop_rain(
            cv, fi, n_frames,
            count=10,
            color=PAL["pink_soft"],
            wind=0.35,
            cycles_y=2,
            ch="/",
            seed=419,
            glow=0.16,
            clip_rect=(5, 4, 59, 23),
        )

        lamp_warm = 0.94 + 0.06 * math.sin(2.0 * math.pi * t * 2.0)
        crt_flick = 0.86 + 0.14 * math.sin(2.0 * math.pi * t * 3.0) * math.cos(2.0 * math.pi * t * 5.0)
        # Soft amber glow focused around lamp bulb (not swamping teacup!)
        cv.add_glow_radial(16, 20, 10.5, PAL["amber"], strength=0.38 * lamp_warm, tint_bg=0.10)
        cv.add_glow_radial(48, 24, 11.0, PAL["cyan"], strength=0.40 * crt_flick, tint_bg=0.12)
        cv.add_glow_radial(25, 14, 8.5, PAL["magenta"], strength=0.28, tint_bg=0.08)
        cv.add_glow_radial(45, 15, 8.5, PAL["cyan"], strength=0.28, tint_bg=0.08)
        cv.add_glow_radial(78, 12, 5.0, PAL["gold"], strength=0.44)  # Zero's yellow hairband glow!

        # Crisp rising wispy ASCII steam curls from the teacup!
        cup_cx, cup_base_y = 26, 26
        for strand in range(3):
            for step in range(8):
                u = ((step / 8.0) + t * 2.0 + strand * 0.33) % 1.0
                sy = int(round(cup_base_y - u * 8.0))
                sway = math.sin(2.0 * math.pi * (u * 1.4 + t) + strand * 2.1) * 1.3
                sx = int(round(cup_cx + (strand - 1) * 1.4 + sway))
                if 17 <= sy <= 25 and 0 <= sx < COLS:
                    alpha = math.sin(u * math.pi)
                    if alpha > 0.28:
                        ch = "~" if alpha > 0.62 else ("(" if sway < 0 else ")")
                        if u > 0.80:
                            ch = "."
                        cv.set_cell(sx, sy, ch, E.scale_rgb(PAL["warm_white"], 0.72 + 0.28 * alpha), glow=0.48 * alpha)

        # Mini CRT readout
        if (fi // 5) % 2 == 0:
            cv.put_text(44, 23, "NO SIG", PAL["white"], bg=(36, 168, 210), glow=0.42)
        else:
            cv.put_text(44, 23, "03:14 ", PAL["white"], bg=(28, 150, 195), glow=0.42)

        cv.add_vhs_hud(fi, mode="PLAY", tape_label="THIRD DISTRICT // 03:14 AM", accent=PAL["cyan_soft"], rec_color=PAL["amber"])
        st = f"AM 03:14:{(fi * 2) % 60:02d}"
        cv.fill_rect(COLS - 18, ROWS - 2, COLS - 3, ROWS - 2, ch=" ", bg=(10, 6, 18))
        cv.put_text(COLS - len(st) - 5, ROWS - 2, f" {st} ", E.scale_rgb(PAL["cyan_soft"], 0.72), bg=(10, 6, 18), glow=0.18)

        if fi == 12:
            ascii_key = cv.copy()

        frames.append(
            E.render_canvas(
                cv,
                font_size=FONT_SIZE,
                scanlines=0.14,
                bloom_strength=0.62,
                chromatic=0,
                vignette=0.32,
                frame_seed=fi,
                tint_rgb=(255, 196, 148),
                tint_alpha=0.025,
            )
        )

    assert ascii_key is not None
    return E.export_piece(
        ROOT,
        "04_zero_apartment_rain",
        "Third District Apartment",
        CATEGORY,
        "Zero's quiet rain-swept apartment overlooking glowing New Mecca towers, with warm amber desk lamp, steaming teacup, flickering CRT/VCR stack, VHS tape, and resting katana.",
        frames,
        ascii_key,
        durations_ms=durs,
        colors=96,
        tags=("apartment", "rain", "cozy", "crt", "new-mecca", "atmosphere"),
    )


# ===========================================================================
# QA Contact Sheet Builder (4 rows x 3 keyframes)
# ===========================================================================
def build_qa_sheet(piece_ids: list[str], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 416, 285
    pad = 12
    hdr = 22
    sheet_w = 3 * tw + 4 * pad
    sheet_h = len(piece_ids) * (th + hdr) + (len(piece_ids) + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (10, 8, 18))
    dr = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    pick_map = {
        "01_title_screen": (4, 17, 22),
        "02_chronos_bullet_time": (4, 14, 19),
        "03_vhs_rewind": (1, 10, 16),
        "04_zero_apartment_rain": (0, 12, 24),
    }

    for row, pid in enumerate(piece_ids):
        gif_path = os.path.join(ROOT, "gifs", f"{pid}.gif")
        im = Image.open(gif_path)
        idxs = pick_map.get(pid, (0, im.n_frames // 2, im.n_frames - 4))
        y0 = pad + row * (th + hdr + pad)
        for col, fi in enumerate(idxs):
            fi = min(fi, im.n_frames - 1)
            im.seek(fi)
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x0 = pad + col * (tw + pad)
            dr.text((x0, y0 + 2), f"{pid}  [frame {fi}/{im.n_frames - 1}]", fill=(180, 230, 255), font=font)
            sheet.paste(thumb, (x0, y0 + hdr))
            dr.rectangle((x0 - 1, y0 + hdr - 1, x0 + tw, y0 + hdr + th), outline=(72, 84, 120), width=1)

    sheet.save(out_path)
    print(f"QA sheet saved: {out_path} ({sheet_w}x{sheet_h})")


def main() -> None:
    print(f"Generating Pack 01 (cols={COLS}, rows={ROWS}, font={FONT_SIZE}, asp={ASP:.3f}, rgba={W_PX}x{H_PX})...")
    builders = [
        build_01_title_screen,
        build_02_chronos_bullet_time,
        build_03_vhs_rewind,
        build_04_zero_apartment_rain,
    ]
    results = []
    for fn in builders:
        meta = fn()
        results.append(meta)
        print(
            f"  [OK] {meta['id']:24s} | {meta['frames']:2d}f | {meta['duration_total_ms']:4d}ms | "
            f"{meta['width']}x{meta['height']} | {meta['size_kb']:6.1f} KB"
        )

    qa_path = os.path.join(ROOT, "_qa", "pack_01.png")
    build_qa_sheet([m["id"] for m in results], qa_path)

    im3 = Image.open(os.path.join(ROOT, "gifs", "03_vhs_rewind.gif"))
    im3.seek(25)
    im3.convert("RGB").save(os.path.join(ROOT, "_qa", "pack_01_vhs_yes.png"))
    print("Extra keyframe saved: pack_01_vhs_yes.png")


if __name__ == "__main__":
    main()
