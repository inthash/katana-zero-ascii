"""
Katana ZERO ASCII CRT GIF Pack 03 — Bosses & Foes
--------------------------------------------------
Pieces:
  09_v_limo_chase        V — Limo & Purple Tracksuit
  10_headhunter_laser    Headhunter — Bunker Showdown
  11_mr_kissyface_axe    Mr. Kissyface — Mansion Execution
  12_snow_petals         Snow — Sakura Teleport
"""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

ROOT = r"d:\New\katana_zero_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E  # noqa: E402

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))
CATEGORY = "Bosses & Foes"
QA_PATH = os.path.join(ROOT, "_qa", "pack_03.png")


# ---------------------------------------------------------------------------
# Shared geometry & visual helpers
# ---------------------------------------------------------------------------
def _quad_pts(p0, p1, p2, n: int = 20) -> list[tuple[float, float]]:
    pts = []
    for i in range(n + 1):
        t = i / n
        omt = 1.0 - t
        pts.append((
            omt * omt * p0[0] + 2 * omt * t * p1[0] + t * t * p2[0],
            omt * omt * p0[1] + 2 * omt * t * p1[1] + t * t * p2[1],
        ))
    return pts


def _cubic_pts(p0, p1, p2, p3, n: int = 20) -> list[tuple[float, float]]:
    pts = []
    for i in range(n + 1):
        t = i / n
        omt = 1.0 - t
        pts.append((
            omt**3 * p0[0] + 3 * omt**2 * t * p1[0] + 3 * omt * t**2 * p2[0] + t**3 * p3[0],
            omt**3 * p0[1] + 3 * omt**2 * t * p1[1] + 3 * omt * t**2 * p2[1] + t**3 * p3[1],
        ))
    return pts


def _thick_line(
    dr: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    fill,
    width: int = 4,
    cap: bool = True,
) -> None:
    dr.line([p0, p1], fill=fill, width=max(1, int(width)))
    if cap and width >= 3:
        r = width * 0.48
        dr.ellipse([p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r], fill=fill)
        dr.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=fill)


def _thick_curve(
    dr: ImageDraw.ImageDraw,
    pts: Sequence[tuple[float, float]],
    fill,
    width: int = 4,
) -> None:
    for i in range(len(pts) - 1):
        _thick_line(dr, pts[i], pts[i + 1], fill, width=width, cap=True)


def _thick_poly(
    dr: ImageDraw.ImageDraw,
    pts: Sequence[tuple[float, float]],
    fill,
    outline=None,
    outline_w: int = 3,
) -> None:
    dr.polygon(list(pts), fill=fill)
    if outline is not None and len(pts) >= 2:
        closed = list(pts) + [pts[0]]
        dr.line(closed, fill=outline, width=outline_w, joint="curve")


def _new_rgba() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _rgba(rgb: tuple[int, int, int], a: int = 255) -> tuple[int, int, int, int]:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(a))


def _shake_canvas(canvas: E.AsciiCanvas, dx: int, dy: int, fill_bg: tuple[int, int, int]) -> None:
    if dx == 0 and dy == 0:
        return
    canvas.chars = np.roll(canvas.chars, (dy, dx), axis=(0, 1))
    canvas.fg = np.roll(canvas.fg, (dy, dx), axis=(0, 1))
    canvas.bg = np.roll(canvas.bg, (dy, dx), axis=(0, 1))
    canvas.glow = np.roll(canvas.glow, (dy, dx), axis=(0, 1))
    if dy > 0:
        canvas.chars[:dy, :] = 32
        canvas.bg[:dy, :] = fill_bg
        canvas.glow[:dy, :] = 0.0
    elif dy < 0:
        canvas.chars[dy:, :] = 32
        canvas.bg[dy:, :] = fill_bg
        canvas.glow[dy:, :] = 0.0
    if dx > 0:
        canvas.chars[:, :dx] = 32
        canvas.bg[:, :dx] = fill_bg
        canvas.glow[:, :dx] = 0.0
    elif dx < 0:
        canvas.chars[:, dx:] = 32
        canvas.bg[:, dx:] = fill_bg
        canvas.glow[:, dx:] = 0.0


def _draw_starburst(
    canvas: E.AsciiCanvas,
    cx: float,
    cy: float,
    radius_x: float,
    color_outer: tuple[int, int, int],
    color_core: tuple[int, int, int] = (255, 255, 255),
    diag: bool = True,
    glow: float = 0.9,
) -> None:
    """Crisp 4- or 8-point Katana ZERO glint starburst in cell coordinates."""
    rx = int(round(radius_x))
    ry = max(1, int(round(radius_x / ASP)))
    icx, icy = int(round(cx)), int(round(cy))
    for i in range(-rx, rx + 1):
        t = max(0.0, 1.0 - abs(i) / max(1.0, radius_x))
        col = E.lerp_rgb(color_outer, color_core, t ** 1.1)
        ch = "*" if t > 0.72 else ("=" if t > 0.35 else "-")
        canvas.set_cell(icx + i, icy, ch, col, glow=glow * t)
    for j in range(-ry, ry + 1):
        t = max(0.0, 1.0 - abs(j) / max(1.0, float(ry)))
        col = E.lerp_rgb(color_outer, color_core, t ** 1.1)
        ch = "*" if t > 0.72 else "|"
        canvas.set_cell(icx, icy + j, ch, col, glow=glow * t)
    if diag:
        dr = max(1, int(round(radius_x * 0.45 / ASP)))
        for k in range(1, dr + 1):
            t = max(0.0, 1.0 - k / (dr + 0.6))
            col = E.lerp_rgb(color_outer, color_core, t * 0.75)
            kx = int(round(k * ASP * 0.75))
            canvas.set_cell(icx + kx, icy - k, "/", col, glow=glow * 0.6 * t)
            canvas.set_cell(icx - kx, icy + k, "/", col, glow=glow * 0.6 * t)
            canvas.set_cell(icx - kx, icy - k, "\\", col, glow=glow * 0.6 * t)
            canvas.set_cell(icx + kx, icy + k, "\\", col, glow=glow * 0.6 * t)
    canvas.set_cell(icx, icy, "@", color_core, glow=min(1.0, glow * 1.15))
    canvas.add_glow_radial(cx, cy, radius_x * 1.25, color_outer, strength=glow * 0.62, tint_bg=0.14)


def _make_qa_strip(pieces_strips: list[tuple[str, list[Image.Image]]], out_path: str) -> None:
    """Build a crisp 4x3 contact sheet PNG (3 keyframes per piece)."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 480, int(round(480 * (ROWS * ASP / COLS)))
    pad = 12
    label_h = 24
    rows = len(pieces_strips)
    cols = 3
    sheet_w = cols * tw + (cols + 1) * pad
    sheet_h = rows * (th + label_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 6, 16))
    dr = ImageDraw.Draw(sheet)
    for r, (label, imgs) in enumerate(pieces_strips):
        y0 = pad + r * (th + label_h + pad)
        dr.text((pad + 4, y0 + 4), label, fill=(255, 210, 240))
        for c, im in enumerate(imgs[:3]):
            x0 = pad + c * (tw + pad)
            thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (x0, y0 + label_h))
            dr.rectangle([x0 - 1, y0 + label_h - 1, x0 + tw, y0 + label_h + th], outline=(88, 60, 128), width=1)
    sheet.save(out_path)


# ---------------------------------------------------------------------------
# PIECE 1: 09_v_limo_chase — V — Limo & Purple Tracksuit
# ---------------------------------------------------------------------------
def build_v_limo_chase() -> dict:
    piece_id = "09_v_limo_chase"
    title = "V — Limo & Purple Tracksuit"
    desc = (
        "Flamboyant gangster V leans out of his roaring armored limousine at night, "
        "purple pompadour gleaming under passing cyan/magenta highway lights while unleashing "
        "rapid amber SMG bursts."
    )
    n_frames = 30

    fire_power = [
        0.0, 0.0, 0.0, 0.0, 0.0,           # 0..4 cruise & aim anticipation
        1.0, 0.72, 0.35,                   # 5..7 burst 1
        0.0, 0.0,                          # 8..9 breath
        1.0, 0.85, 0.42,                   # 10..12 burst 2
        0.08, 0.0, 0.0,                    # 13..15 overpass flash
        1.0, 1.15, 0.90, 0.42,             # 16..19 intense burst 3 (peak at 17!)
        0.10, 0.0, 0.0, 0.0,               # 20..23 cocky recoil settle
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0,      # 24..29 cruise back to 0
    ]
    durs = [
        90, 88, 86, 86, 92,                # 0..4
        54, 58, 70,                        # 5..7
        78, 80,                            # 8..9
        50, 56, 70,                        # 10..12
        76, 84, 88,                        # 13..15
        48, 62, 52, 74,                    # 16..19
        80, 90, 92, 92,                    # 20..23
        92, 92, 92, 92, 92, 92,            # 24..29
    ]

    rng = random.Random(109)
    skyline = []
    sx = 0
    while sx < COLS * 2:
        bw = rng.randint(6, 12)
        bh = rng.randint(4, 10)
        col = rng.choice([(24, 18, 44), (30, 20, 54), (20, 26, 48)])
        rim = rng.choice([E.PAL["magenta"], E.PAL["cyan"], E.PAL["purple"]])
        skyline.append((sx, bw, bh, col, rim))
        sx += bw + rng.randint(0, 2)

    streaks = []
    for i in range(20):
        sy = rng.randint(15, 34)
        length = rng.randint(8, 22)
        speed_mult = rng.choice([1, 2])
        x0 = rng.uniform(0, COLS)
        col = rng.choice([E.PAL["magenta"], E.PAL["cyan"], E.PAL["gold"], E.PAL["hot_pink"]])
        bright = rng.uniform(0.50, 0.90)
        streaks.append((x0, sy, length, speed_mult, col, bright))

    fire_frames = [5, 6, 10, 11, 16, 17, 18]
    casings = []
    for ff in fire_frames:
        c_rng = random.Random(500 + ff)
        casings.append((
            ff,
            c_rng.uniform(43.5, 46.5),
            c_rng.uniform(16.0, 18.0),
            c_rng.uniform(2.0, 3.8),
            c_rng.uniform(-2.6, -1.6),
        ))

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    qa_frames: list[Image.Image] = []

    for fi in range(n_frames):
        t_loop = fi / n_frames
        fp = fire_power[fi]
        is_firing = fp > 0.65

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(8, 5, 18), aspect=ASP)
        canvas.fill_gradient_v((8, 5, 22), (30, 10, 44), 0, 19)
        canvas.fill_gradient_v((20, 10, 32), (10, 8, 20), 19, 27)
        canvas.fill_gradient_v((16, 12, 26), (8, 5, 16), 27, ROWS)
        canvas.add_glow_segment(0, 18, COLS - 1, 18, 6.0, (170, 28, 115), strength=0.32, tint_bg=0.20)
        canvas.add_stars(fi, count=28, color=(190, 190, 255), max_y=11, seed=9)

        # Scrolling distant skyline silhouette (kept low so V's silhouette & gun dominate dark sky!)
        scroll_sky = int(round(t_loop * COLS))
        for bx, bw, bh, bcol, brim in skyline:
            for wrap_off in (0, -COLS, -2 * COLS):
                x0 = (bx - scroll_sky) % (COLS * 2) + wrap_off
                if x0 + bw < 0 or x0 >= COLS:
                    continue
                y0 = 20 - bh
                for y in range(max(0, y0), 20):
                    for x in range(max(0, x0), min(COLS, x0 + bw)):
                        if y == y0:
                            canvas.set_cell(x, y, "=", brim, glow=0.18)
                        elif (x - x0) in (1, bw - 2) and (y + bx) % 2 == 0 and y > y0 + 1:
                            canvas.set_cell(x, y, ":", E.scale_rgb(brim, 0.50))
                        else:
                            canvas.blend_bg(x, y, bcol, 0.55)

        # Sweeping highway streetlamp light shaft
        lamp_phase = (t_loop * 3.0) % 1.0
        lamp_x = COLS * (1.12 - 1.25 * lamp_phase)
        lamp_col = E.PAL["gold"] if int(t_loop * 3) % 2 == 0 else E.PAL["cyan"]
        if -10 <= lamp_x <= COLS + 10:
            canvas.add_glow_segment(lamp_x + 3, 2, lamp_x - 7, 26, 6.5, lamp_col, strength=0.26, tint_bg=0.14)
            canvas.draw_line(lamp_x + 2, 0, lamp_x + 2, 12, E.scale_rgb(lamp_col, 0.72), ch="|", glow=0.35)

        # Roaring highway neon streaks
        for sx0, sy, slen, smult, scol, sbright in streaks:
            head_x = (sx0 + t_loop * COLS * smult) % (COLS + slen) - slen * 0.5
            ch = "=" if sbright > 0.72 else "-"
            for k in range(slen):
                xx = int(round(head_x - k))
                if 0 <= xx < COLS:
                    fade = (1.0 - k / slen) ** 1.15
                    canvas.set_cell(xx, sy, ch if fade > 0.45 else ".", E.scale_rgb(scol, sbright * fade), glow=0.18 * fade)

        # Glowing dashed highway lane markers at very bottom
        road_scroll = int(round(t_loop * COLS * 2))
        for rx in range(0, COLS):
            if ((rx - road_scroll) % 18) < 8:
                canvas.set_cell(rx, 35, "=", (255, 198, 72), glow=0.25)

        # --- Raster Layer: Sleek Armored Limousine + Sculpted Iconic V ---
        img, dr = _new_rgba()
        bob_y = math.sin(t_loop * math.tau * 6) * 2.0
        recoil_x = fp * 10.0
        recoil_y = -fp * 3.0
        head_tilt = -2.5 * fp + math.sin(t_loop * math.tau * 2) * 1.2
        flash_light = min(1.0, fp * 0.92)

        # Armored Limousine — low sleek silhouette across lower frame (y=194..258)
        limo_y = 194 + bob_y * 0.65
        dr.polygon(
            [(4, limo_y + 56), (402, limo_y + 56), (392, limo_y + 68), (12, limo_y + 68)],
            fill=_rgba((255, 42, 168), 95),
        )
        hull_pts = [
            (2, limo_y + 20),
            (18, limo_y + 8),
            (116, limo_y - 2),
            (158, limo_y - 20),
            (382, limo_y - 20),
            (408, limo_y + 10),
            (408, limo_y + 48),
            (6, limo_y + 48),
        ]
        dr.polygon(hull_pts, fill=_rgba((28, 22, 48)))
        # Crisp sleek cyan upper roof/hood rim & magenta waist neon stripe (NO boxy full box!)
        _thick_line(dr, (18, limo_y + 8), (116, limo_y - 2), _rgba((136, 232, 255)), width=4)
        _thick_line(dr, (116, limo_y - 2), (158, limo_y - 20), _rgba((165, 240, 255)), width=4)
        _thick_line(dr, (158, limo_y - 20), (382, limo_y - 20), _rgba((255, 92, 206)), width=4)
        _thick_line(dr, (12, limo_y + 32), (402, limo_y + 32), _rgba((255, 58, 172)), width=5)
        # Tinted armored windshield & reflection glint
        dr.polygon([(126, limo_y - 2), (160, limo_y - 14), (216, limo_y - 14), (216, limo_y + 6)], fill=_rgba((28, 86, 128)))
        _thick_line(dr, (148, limo_y + 0), (170, limo_y - 12), _rgba((175, 248, 255)), width=4)
        # Headlight nose glow (left) + crimson taillight bar (right)
        dr.polygon([(2, limo_y + 20), (24, limo_y + 16), (24, limo_y + 28), (2, limo_y + 30)], fill=_rgba((240, 252, 255)))
        dr.rectangle([388, limo_y + 12, 408, limo_y + 26], fill=_rgba((255, 42, 78)))
        # Spinning armored wheels
        sp_ang = t_loop * math.tau * 5
        for wx_c in (84, 348):
            dr.ellipse([wx_c - 30, limo_y + 22, wx_c + 30, limo_y + 66], fill=_rgba((18, 14, 30)), outline=_rgba((128, 198, 255)), width=4)
            dr.ellipse([wx_c - 15, limo_y + 32, wx_c + 15, limo_y + 56], fill=_rgba((56, 46, 84)))
            for k in range(3):
                a = sp_ang + k * (math.tau / 3)
                _thick_line(dr, (wx_c - math.cos(a) * 14, limo_y + 44 - math.sin(a) * 10), (wx_c + math.cos(a) * 14, limo_y + 44 + math.sin(a) * 10), _rgba((225, 244, 255)), width=3)

        # --- V — Sculpted Iconic Upper-Body Gangster Portrait (center-right) ---
        vx = 286 + recoil_x * 0.55
        vy = 114 + bob_y + recoil_y * 0.45

        suit_dark = (62, 20, 106)
        suit_mid = (138, 44, 208)
        suit_hi = (206, 98, 255)
        suit_rim = E.lerp_rgb((232, 134, 255), (255, 224, 138), flash_light * 0.65)
        stripe_col = E.lerp_rgb((248, 248, 255), (255, 246, 202), flash_light * 0.45)

        # Tapered athletic purple tracksuit torso leaning heroically forward-left
        torso_pts = [
            (vx - 54, vy + 24),   # front shoulder
            (vx - 18, vy + 8),    # front collar base
            (vx + 28, vy + 10),   # back collar base
            (vx + 72, vy + 30),   # broad rounded back shoulder
            (vx + 82, vy + 78),   # upper back arm bulge
            (vx + 68, vy + 114),  # hip right (clean taper into limo!)
            (vx - 46, vy + 114),  # waist left
            (vx - 58, vy + 60),   # chest forward lean
        ]
        dr.polygon(torso_pts, fill=_rgba(suit_mid))
        # Right shadow half of jacket for crisp 3D volume
        dr.polygon([(vx + 16, vy + 14), (vx + 72, vy + 32), (vx + 80, vy + 80), (vx + 66, vy + 114), (vx + 8, vy + 114)], fill=_rgba(suit_dark))
        # Directional outer rim light (golden flash left side, violet rim right side!)
        _thick_line(dr, (vx - 54, vy + 24), (vx - 58, vy + 60), _rgba(suit_rim), width=5)
        _thick_line(dr, (vx + 28, vy + 10), (vx + 72, vy + 30), _rgba(suit_hi), width=4)
        # High popped tracksuit collar
        dr.polygon([(vx - 30, vy + 18), (vx - 26, vy - 10), (vx + 30, vy - 14), (vx + 38, vy + 14), (vx + 10, vy + 24), (vx - 20, vy + 24)], fill=_rgba(suit_hi))
        # Open V-neck dark undershirt + gold chain glint
        dr.polygon([(vx - 22, vy + 6), (vx + 4, vy + 6), (vx - 10, vy + 42)], fill=_rgba((38, 22, 54)))
        dr.arc([vx - 20, vy + 8, vx + 2, vy + 34], start=15, end=165, fill=_rgba((255, 212, 72)), width=4)
        # Signature CRISP WHITE RACING STRIPES!
        _thick_line(dr, (vx + 30, vy + 14), (vx + 74, vy + 64), _rgba(stripe_col), width=6)
        _thick_line(dr, (vx + 44, vy + 16), (vx + 82, vy + 58), _rgba(stripe_col), width=5)
        _thick_line(dr, (vx - 12, vy + 34), (vx - 14, vy + 112), _rgba(stripe_col), width=6)

        # Neck & Head
        hx = vx - 8 + recoil_x * 0.25
        hy = vy - 32 + head_tilt * 0.8
        dr.polygon([(hx - 14, hy + 18), (hx + 18, hy + 14), (hx + 22, hy + 46), (hx - 14, hy + 44)], fill=_rgba((186, 130, 104)))
        # Angular cocky face facing 3/4 left
        skin_lit = E.lerp_rgb((242, 186, 152), (255, 232, 186), flash_light * 0.55)
        face_pts = [
            (hx - 32, hy - 22),
            (hx + 20, hy - 22),
            (hx + 24, hy + 8),
            (hx + 6, hy + 30),
            (hx - 20, hy + 30),
            (hx - 36, hy + 8),
        ]
        dr.polygon(face_pts, fill=_rgba(skin_lit))
        # Subtle shadow on far right jaw
        dr.polygon([(hx + 8, hy - 14), (hx + 22, hy - 14), (hx + 23, hy + 8), (hx + 6, hy + 28)], fill=_rgba((172, 114, 90)))
        # Ear
        dr.ellipse([hx + 16, hy - 8, hx + 28, hy + 12], fill=_rgba((214, 154, 124)))

        # Wide menacing grin with super crisp bright white teeth!
        dr.polygon([(hx - 32, hy + 9), (hx + 8, hy + 5), (hx + 10, hy + 24), (hx - 24, hy + 26)], fill=_rgba((20, 6, 18)))
        dr.polygon([(hx - 29, hy + 11), (hx + 6, hy + 8), (hx + 6, hy + 19), (hx - 23, hy + 22)], fill=_rgba((255, 255, 255)))
        _thick_line(dr, (hx - 26, hy + 16), (hx + 5, hy + 14), _rgba((180, 165, 196)), width=2)

        # Jet-black sleek SUNGLASSES catching neon cyan/magenta diagonal slashes!
        shades_pts = [
            (hx - 38, hy - 14),
            (hx + 18, hy - 16),
            (hx + 16, hy + 4),
            (hx - 4, hy + 4),
            (hx - 10, hy - 2),
            (hx - 18, hy + 5),
            (hx - 37, hy + 3),
        ]
        dr.polygon(shades_pts, fill=_rgba((16, 12, 26)))
        _thick_line(dr, (hx - 38, hy - 14), (hx + 18, hy - 16), _rgba((225, 238, 255)), width=3)
        glint_u = (t_loop * 3.0) % 1.0
        gx_s = hx - 34 + glint_u * 42
        g_col = (0, 248, 255) if (int(t_loop * 3) % 2 == 0) else (255, 82, 218)
        if flash_light > 0.4:
            g_col = (255, 228, 120)
        _thick_line(dr, (gx_s, hy - 13), (gx_s - 8, hy + 3), _rgba(g_col), width=6)
        _thick_line(dr, (gx_s + 9, hy - 13), (gx_s + 1, hy + 2), _rgba((255, 255, 255)), width=3)

        # --- MASSIVE SCULPTED CURVED PURPLE POMPADOUR (iconic swoop!) ---
        # Smooth rounded crest sweeping proudly forward-left & up!
        pomp_top = _cubic_pts(
            (hx - 62, hy - 28),   # bold overhanging nose crest
            (hx - 74, hy - 66),   # sweeping pompadour curve
            (hx - 6, hy - 78),    # tall rounded crown peak!
            (hx + 46, hy - 34),   # swept slick back
            n=18,
        )
        pomp_poly = pomp_top + [
            (hx + 34, hy + 2),
            (hx + 22, hy + 4),
            (hx + 16, hy - 16),
            (hx - 24, hy - 16),
            (hx - 48, hy - 20),
        ]
        dr.polygon(pomp_poly, fill=_rgba((124, 34, 194)))
        # Inner swept sheen curves (violet -> hot pink -> white edge glint!)
        _thick_curve(dr, _quad_pts((hx - 54, hy - 44), (hx - 14, hy - 68), (hx + 30, hy - 42), 12), _rgba((224, 112, 255)), width=6)
        _thick_curve(dr, _quad_pts((hx - 44, hy - 32), (hx - 8, hy - 48), (hx + 26, hy - 30), 10), _rgba((168, 62, 238)), width=5)
        _thick_curve(dr, _quad_pts((hx - 56, hy - 34), (hx - 50, hy - 56), (hx - 16, hy - 66), 10), _rgba((255, 210, 255) if flash_light < 0.35 else (255, 224, 138)), width=4)

        # --- Extended Aiming Arm + SMG (RAISED CLEANLY AGAINST DARK SKY!) ---
        ax0, ay0 = vx - 46, vy + 36
        gx, gy = 178 + recoil_x * 1.1, 130 + bob_y + recoil_y * 1.0  # cleanly elevated!
        _thick_line(dr, (ax0, ay0), (gx + 14, gy + 8), _rgba(suit_mid), width=28)
        _thick_line(dr, (ax0 - 2, ay0 - 11), (gx + 12, gy - 2), _rgba(suit_rim), width=4)
        _thick_line(dr, (ax0, ay0 - 3), (gx + 12, gy + 6), _rgba(stripe_col), width=6)
        _thick_line(dr, (gx + 10, gy - 6), (gx + 14, gy + 20), _rgba(stripe_col), width=6)
        dr.ellipse([gx - 11, gy - 6, gx + 14, gy + 20], fill=_rgba(skin_lit))

        # Sleek metallic SMG/Pistol cleanly silhouetted above limo hood!
        muzzle_x, muzzle_y = gx - 58, gy - 10
        gun_pts = [
            (muzzle_x, muzzle_y - 7),
            (gx + 10, muzzle_y - 7),
            (gx + 12, muzzle_y + 10),
            (gx - 2, muzzle_y + 10),
            (gx - 6, muzzle_y + 26),
            (gx - 16, muzzle_y + 24),
            (gx - 18, muzzle_y + 10),
            (gx - 34, muzzle_y + 10),
            (gx - 36, muzzle_y + 24),
            (gx - 42, muzzle_y + 23),
            (gx - 40, muzzle_y + 9),
            (muzzle_x, muzzle_y + 8),
        ]
        dr.polygon(gun_pts, fill=_rgba((92, 106, 138)))
        _thick_line(dr, (muzzle_x, muzzle_y - 6), (gx + 10, muzzle_y - 6), _rgba(E.lerp_rgb((225, 238, 255), (255, 232, 140), flash_light)), width=5)

        # Composite with clean edge_thresh=0.38 so sculpted interior stays silky ASCII!
        canvas.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.38,
            lum_floor=0.05,
            glow_thresh=0.58,
            glow_scale=0.68,
            bg_mix=0.36,
        )

        # --- ASCII FX: Blazing Muzzle Flash, Tracers, Casings ---
        m_cell_x = muzzle_x * COLS / W_PX
        m_cell_y = muzzle_y * ROWS / H_PX

        if flash_light > 0.2:
            canvas.add_glow_radial(m_cell_x, m_cell_y, 23.0 * flash_light, E.PAL["amber"], strength=0.88 * flash_light, tint_bg=0.26)
            canvas.add_glow_radial(64, 14, 16.0, (255, 175, 72), strength=0.34 * flash_light, tint_bg=0.14)

        if fp > 0.3:
            rad = 4.2 + 7.2 * fp
            _draw_starburst(canvas, m_cell_x - 2.0, m_cell_y, rad, E.PAL["amber"], E.PAL["white"], diag=True, glow=0.95 * fp)
            for dy_s in (-2.0, -0.8, 0.8, 2.0):
                ex = m_cell_x - (5.0 + 7.0 * fp * (1.0 - abs(dy_s) * 0.25))
                ey = m_cell_y + dy_s * fp
                canvas.draw_line(m_cell_x - 1, m_cell_y, ex, ey, E.PAL["gold"], ch="=" if abs(dy_s) < 1.2 else ("/" if dy_s < 0 else "\\"), glow=0.85, c_end=E.PAL["orange"])
            for bi in range(2 if fp > 0.8 else 1):
                tx0 = max(1, m_cell_x - 8 - bi * 14 - (fi % 2) * 5)
                tx1 = max(0, tx0 - 16)
                ty = m_cell_y + (bi * 1.4 - 0.7 if fi % 2 == 0 else -bi * 1.2 + 0.5)
                canvas.draw_line(tx0, ty, tx1, ty, E.PAL["white"], ch="=", glow=0.95, c_end=E.PAL["amber"])
                canvas.add_glow_segment(tx0, ty, tx1, ty, 3.0, E.PAL["gold"], strength=0.55, tint_bg=0.12)
        elif fp > 0.05:
            canvas.set_cell(int(m_cell_x - 2), int(m_cell_y - 1), "~", (190, 195, 220), glow=0.2)

        if fi in (6, 7, 11, 12, 17, 18, 19):
            span = (fi % 3) * 10
            bx1 = max(0, int(m_cell_x - 14 - span))
            bx0 = max(0, bx1 - 12)
            by = int(m_cell_y + ((fi % 2) * 2 - 1) * 0.7)
            canvas.draw_line(bx0, by, bx1, by, E.PAL["gold"], ch="-", glow=0.85, c_end=E.PAL["white"])

        for ff, cx0, cy0, cvx, cvy in casings:
            dt = fi - ff
            if 0 <= dt <= 9:
                scx = cx0 + cvx * dt
                scy = cy0 + cvy * dt + 0.42 * dt * dt
                if 0 <= scx < COLS and 0 <= scy < ROWS:
                    canvas.set_cell(int(scx), int(scy), ["'", "`", "-", "|"][dt % 4], E.PAL["white"] if dt < 2 else E.PAL["gold"], glow=0.72 if dt < 4 else 0.42)

        chrom = 0
        if is_firing:
            rng_s = random.Random(fi * 77 + 3)
            dx = rng_s.choice([-1, 1]) if fi in (5, 10, 16, 17) else 0
            dy = -1 if fi == 17 else 0
            chrom = 2 if fi in (5, 10, 16, 17) else 1
            _shake_canvas(canvas, dx, dy, (8, 5, 18))

        canvas.add_vhs_hud(
            fi,
            mode="PLAY",
            tape_label="BOSS // V",
            accent=E.PAL["hot_pink"] if not is_firing else E.PAL["gold"],
            rec_color=E.PAL["crimson"],
        )
        if fi in (16, 17, 18):
            canvas.put_text(6, 5, "BLAM!!", E.PAL["gold"], glow=0.78)

        im = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.14,
            bloom_strength=0.68,
            bloom_radius=8.5,
            chromatic=chrom,
            vignette=0.30,
            vhs_tear=0.20 if fi == 17 else 0.0,
            frame_seed=fi,
        )
        frames.append(im)
        if fi == 17:
            keyframe_canvas = canvas.copy()
        if fi in (1, 11, 17):
            qa_frames.append(im)

    assert keyframe_canvas is not None
    meta = E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=152,
        tags=["v", "boss", "limo", "tracksuit", "pompadour", "highway", "smg", "neon"],
    )
    return {"meta": meta, "qa": (f"09_v_limo_chase  (f=1, 11, 17 | {len(frames)}fr)", qa_frames)}


# ---------------------------------------------------------------------------
# PIECE 2: 10_headhunter_laser — Headhunter — Bunker Showdown
# ---------------------------------------------------------------------------
def _draw_headhunter_rifle_pose(
    dr: ImageDraw.ImageDraw,
    px: float,
    py: float,
    aim_deg: float,
    recoil: float = 0.0,
    ponytail_wave: float = 0.0,
    visor_glow_col: tuple[int, int, int] = (255, 78, 220),
    visor_core_col: tuple[int, int, int] = (255, 225, 128),
) -> tuple[float, float]:
    """Agile sleek female NULL soldier perched high-right aiming sniper rifle left."""
    olive_dark = (40, 52, 46)
    olive_mid = (78, 98, 84)
    olive_hi = (146, 178, 152)
    armor_rim = (210, 146, 255)
    hair_brown = (138, 76, 46)
    hair_hi = (206, 128, 78)

    bx = px + recoil * 10.0
    by = py

    # Agile tapered athletic crouching legs (no blocky rectangles!)
    # Back leg extended slightly backward-right
    _thick_line(dr, (bx + 8, by + 28), (bx + 32, by + 56), _rgba(olive_dark), width=16)
    _thick_line(dr, (bx + 32, by + 56), (bx + 40, by + 84), _rgba(olive_mid), width=12)
    # Front leg bent sharply kneeling forward
    _thick_line(dr, (bx - 2, by + 28), (bx - 26, by + 54), _rgba(olive_mid), width=17)
    _thick_line(dr, (bx - 26, by + 54), (bx - 16, by + 84), _rgba(olive_hi), width=13)
    # Sleek combat boots planted on catwalk
    dr.polygon([(bx - 34, by + 80), (bx - 8, by + 80), (bx - 6, by + 90), (bx - 38, by + 90)], fill=_rgba((46, 50, 66)))
    dr.polygon([(bx + 26, by + 80), (bx + 54, by + 80), (bx + 56, by + 90), (bx + 24, by + 90)], fill=_rgba((46, 50, 66)))

    # Flowing curved long brown PONYTAIL streaming behind head!
    pt_pts = _cubic_pts(
        (bx + 12, by - 32),
        (bx + 48, by - 40 + ponytail_wave * 8),
        (bx + 76, by - 22 + ponytail_wave * 14),
        (bx + 96, by - 6 + ponytail_wave * 18),
        n=14,
    )
    for i in range(len(pt_pts) - 1):
        w = max(4, int(19 * (1.0 - i / len(pt_pts)) + 4))
        _thick_line(dr, pt_pts[i], pt_pts[i + 1], _rgba(hair_brown), width=w)
    for i in range(len(pt_pts) - 4):
        _thick_line(dr, (pt_pts[i][0], pt_pts[i][1] - 3), (pt_pts[i + 1][0], pt_pts[i + 1][1] - 3), _rgba(hair_hi), width=max(2, 6 - i // 3))

    # Slim athletic tapered torso leaning forward in sniper aim!
    torso_pts = [
        (bx - 16, by - 12),   # front shoulder
        (bx + 14, by - 10),   # back shoulder
        (bx + 18, by + 16),   # slim tapered waist back
        (bx + 14, by + 32),   # hip back
        (bx - 8, by + 32),    # hip front
        (bx - 12, by + 14),   # slim waist front
    ]
    dr.polygon(torso_pts, fill=_rgba(olive_mid))
    # Tactical olive vest strap & utility belt
    dr.polygon([(bx - 13, by - 4), (bx + 12, by - 4), (bx + 14, by + 18), (bx - 10, by + 18)], fill=_rgba(olive_dark))
    _thick_line(dr, (bx - 11, by + 20), (bx + 16, by + 20), _rgba((182, 146, 98)), width=5)
    # Crisp purple/magenta neon rim light on front chest facing barrel glow
    _thick_line(dr, (bx - 16, by - 12), (bx - 10, by + 26), _rgba(armor_rim), width=4)

    # Rounded futuristic Dead Space-inspired full-face VISOR HELMET
    hx, hy = bx - 4, by - 32
    dr.ellipse([hx - 20, hy - 18, hx + 18, hy + 18], fill=_rgba((56, 52, 78)))
    # Crisp rim highlight
    dr.arc([hx - 20, hy - 18, hx + 18, hy + 18], start=120, end=270, fill=_rgba((218, 198, 240)), width=4)
    # Bright glowing futuristic visor slit!
    dr.polygon([(hx - 22, hy - 4), (hx + 2, hy - 6), (hx + 2, hy + 6), (hx - 20, hy + 6)], fill=_rgba(visor_glow_col))
    _thick_line(dr, (hx - 19, hy + 0), (hx - 1, hy + 0), _rgba(visor_core_col), width=4)

    # Iconic tilted curved NULL MILITARY BERET!
    beret_pts = _cubic_pts((hx - 22, hy - 14), (hx - 18, hy - 34), (hx + 22, hy - 34), (hx + 28, hy - 16), n=12)
    dr.polygon(beret_pts + [(hx + 10, hy - 10), (hx - 16, hy - 10)], fill=_rgba((76, 102, 78)))
    _thick_curve(dr, beret_pts, _rgba((188, 224, 184)), width=3)
    dr.ellipse([hx - 14, hy - 26, hx - 6, hy - 18], fill=_rgba((255, 212, 86)))

    # Long sleek futuristic sniper railgun
    rx0, ry0 = bx - 8, by - 2
    rad = math.radians(aim_deg)
    dx_r = -math.cos(rad)
    dy_r = math.sin(rad)
    nx_r = -dy_r
    ny_r = dx_r

    gx_fore = rx0 + dx_r * 52
    gy_fore = ry0 + dy_r * 52
    _thick_line(dr, (bx - 6, by - 2), (gx_fore, gy_fore + 3), _rgba(olive_dark), width=9)
    stock_end = (rx0 - dx_r * 26, ry0 - dy_r * 26)
    muzzle = (rx0 + dx_r * 118, ry0 + dy_r * 118)
    _thick_line(dr, stock_end, (rx0 + dx_r * 34, ry0 + dy_r * 34), _rgba((72, 78, 102)), width=12)
    _thick_line(dr, (rx0 + dx_r * 24, ry0 + dy_r * 24), muzzle, _rgba((178, 192, 224)), width=8)
    _thick_line(
        dr,
        (rx0 + dx_r * 24 + nx_r * 3, ry0 + dy_r * 24 + ny_r * 3),
        (muzzle[0] + nx_r * 2, muzzle[1] + ny_r * 2),
        _rgba(visor_glow_col),
        width=4,
    )
    sc0 = (rx0 + dx_r * 6 + nx_r * 10, ry0 + dy_r * 6 + ny_r * 10)
    sc1 = (rx0 + dx_r * 38 + nx_r * 10, ry0 + dy_r * 38 + ny_r * 10)
    _thick_line(dr, sc0, sc1, _rgba((108, 122, 156)), width=8)
    dr.ellipse([sc1[0] - 4, sc1[1] - 4, sc1[0] + 4, sc1[1] + 4], fill=_rgba((255, 62, 92)))
    _thick_line(dr, (bx + 8, by - 2), (rx0 + dx_r * 14, ry0 + dy_r * 14 + 3), _rgba(olive_hi), width=10)
    return muzzle


def _draw_headhunter_dash_pose(
    dr: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    slash_u: float,
    alpha: int = 255,
    tint_override: tuple[int, int, int] | None = None,
) -> None:
    def c(rgb):
        return _rgba(tint_override if tint_override else rgb, alpha)

    olive_dark = (40, 52, 46)
    olive_mid = (84, 104, 90)
    olive_hi = (158, 192, 162)
    bx, by = cx, cy
    # Sleek agile lunging legs trailing right
    _thick_line(dr, (bx + 10, by + 18), (bx + 54, by + 40), c(olive_dark), width=16)
    _thick_line(dr, (bx + 54, by + 40), (bx + 82, by + 26), c(olive_mid), width=12)
    _thick_line(dr, (bx + 2, by + 20), (bx + 36, by + 56), c(olive_mid), width=16)
    _thick_line(dr, (bx + 36, by + 56), (bx + 58, by + 72), c(olive_hi), width=12)
    # Slim diving torso
    dr.polygon([(bx - 16, by - 14), (bx + 14, by - 6), (bx + 16, by + 24), (bx - 10, by + 20)], fill=c(olive_mid))
    _thick_line(dr, (bx - 16, by - 14), (bx - 10, by + 20), c((222, 134, 255)), width=4)
    # Whipping brown ponytail trailing back cleanly!
    pt = _quad_pts((bx + 6, by - 28), (bx + 48, by - 46), (bx + 90, by - 30), 10)
    for i in range(len(pt) - 1):
        _thick_line(dr, pt[i], pt[i + 1], c((160, 92, 56)), width=max(4, 16 - i))
    # Rounded head + glowing Dead Space visor + curved beret
    hx, hy = bx - 12, by - 30
    dr.ellipse([hx - 18, hy - 16, hx + 18, hy + 16], fill=c((58, 52, 82)))
    dr.polygon([(hx - 20, hy - 3), (hx - 1, hy - 5), (hx - 1, hy + 6), (hx - 18, hy + 6)], fill=c((255, 62, 188)))
    _thick_line(dr, (hx - 17, hy + 1), (hx - 3, hy + 1), c((255, 240, 170)), width=3)
    dr.polygon([(hx - 18, hy - 13), (hx + 0, hy - 28), (hx + 24, hy - 20), (hx + 14, hy - 10)], fill=c((78, 102, 82)))
    # Extended arm swinging gleaming plasma dagger forward-left
    ang = math.radians(155 - slash_u * 65)
    hx_hand = bx - 18 + math.cos(ang) * 32
    hy_hand = by + 4 + math.sin(ang) * 26
    _thick_line(dr, (bx - 12, by - 4), (hx_hand, hy_hand), c(olive_hi), width=11)
    tip = (hx_hand + math.cos(ang - 0.15) * 48, hy_hand + math.sin(ang - 0.15) * 36)
    _thick_line(dr, (hx_hand, hy_hand), tip, c((255, 92, 210)), width=9)
    _thick_line(dr, (hx_hand, hy_hand), tip, c((255, 245, 255)), width=3)


def build_headhunter_laser() -> dict:
    piece_id = "10_headhunter_laser"
    title = "Headhunter — Bunker Showdown"
    desc = (
        "NULL soldier Headhunter perches inside a concrete bunker, sweeping her crimson targeting "
        "laser before unleashing a blinding magenta rail beam and darting in with a glowing dagger slash."
    )
    n_frames = 32
    durs = [
        88, 86, 84, 84, 86,
        76, 74, 72, 72, 72, 72, 72, 74,
        68, 68, 86, 130,
        118, 92, 78, 72,
        52, 52, 58, 118, 72,
        68, 68, 74, 82, 86, 88,
    ]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    qa_frames: list[Image.Image] = []

    for fi in range(n_frames):
        t_loop = fi / n_frames
        canvas = E.AsciiCanvas(COLS, ROWS, bg=(10, 12, 22), aspect=ASP)

        # Concrete bunker backdrop & steel girders
        canvas.fill_gradient_v((10, 12, 24), (20, 20, 32), 0, 31)
        canvas.fill_gradient_v((18, 16, 26), (10, 10, 18), 31, ROWS)
        for wy in (7, 15, 23, 30):
            for x in range(COLS):
                canvas.set_cell(x, wy, "-", (40, 44, 60))
        for wx in (14, 34, 54, 74, 92):
            for y in range(2, 31):
                canvas.set_cell(wx, y, "|", (36, 40, 54))
        for gx in range(0, COLS, 18):
            canvas.draw_line(gx, 1, gx + 9, 6, (54, 62, 84), ch="\\")
            canvas.draw_line(gx + 9, 6, gx + 18, 1, (54, 62, 84), ch="/")
        for x in range(COLS):
            canvas.set_cell(x, 6, "=", (86, 98, 126))
            canvas.set_cell(x, 31, "=", (98, 102, 122))
        for x in range(COLS):
            stripe = ((x // 3) % 2) == 0
            canvas.set_cell(x, 32, "/" if stripe else " ", (208, 158, 38) if stripe else (24, 24, 36), bg=(28, 24, 22) if stripe else (14, 14, 22), glow=0.10 if stripe else 0.0)
        # Right elevated steel catwalk perch
        for x in range(60, COLS):
            canvas.set_cell(x, 22, "=", (132, 146, 182), bg=(34, 38, 56), glow=0.14)
            canvas.set_cell(x, 23, "#", (64, 72, 96), bg=(22, 26, 40))
            if x % 8 == 0:
                canvas.draw_line(x, 24, x - 3, 30, (60, 68, 90), ch="/")
                canvas.draw_line(x + 1, 24, x + 4, 30, (52, 60, 80), ch="\\")
        for y in range(6, 31):
            canvas.set_cell(4, y, "|", (70, 78, 102), bg=(24, 26, 38))
            canvas.set_cell(98, y, "|", (70, 78, 102), bg=(24, 26, 38))

        beacon_p = 0.5 + 0.5 * math.sin(fi * 0.55)
        b_col = E.lerp_rgb((150, 24, 42), E.PAL["red_neon"], beacon_p)
        b_col2 = E.lerp_rgb((150, 62, 18), E.PAL["amber"], 1.0 - beacon_p)
        for bx_b, bc in ((22, b_col), (52, b_col2)):
            canvas.set_cell(bx_b, 5, "O", E.PAL["white"] if bc[0] > 235 else bc, glow=0.82)
            canvas.add_glow_radial(bx_b, 5, 11.0, bc, strength=0.42 * (0.5 + 0.5 * beacon_p), tint_bg=0.14)

        img, dr = _new_rgba()
        aim_deg = 2.0
        recoil = 0.0
        pony_w = math.sin(t_loop * math.tau * 2.0) * 0.7
        visor_glow = (255, 78, 220)
        visor_core = (255, 225, 128)
        laser_active = False
        lock_ring = 0.0
        beam_power = 0.0
        slash_active = False
        chrom = 0
        dx_sh = dy_sh = 0

        if fi <= 4:
            aim_deg = 4.0 + math.sin(fi * 0.7) * 1.5
            muzzle_px = _draw_headhunter_rifle_pose(dr, 318, 128 + math.sin(fi * 0.8) * 1.8, aim_deg, ponytail_wave=pony_w)
        elif fi <= 12:
            u = (fi - 5) / 7.0
            aim_deg = E.lerp(-12.0, 24.0, 0.5 - 0.5 * math.cos(u * math.pi))
            laser_active = True
            muzzle_px = _draw_headhunter_rifle_pose(dr, 318, 128, aim_deg, ponytail_wave=pony_w)
        elif fi <= 16:
            u = (fi - 13) / 3.0
            aim_deg = E.lerp(18.0, 0.5, u)
            laser_active = True
            lock_ring = 0.4 + 0.6 * u
            visor_glow = E.lerp_rgb((255, 78, 220), (255, 220, 92), u)
            visor_core = (255, 255, 255)
            muzzle_px = _draw_headhunter_rifle_pose(dr, 318, 128, aim_deg, ponytail_wave=pony_w * 0.4)
        elif fi <= 20:
            beam_power = [1.25, 1.0, 0.58, 0.25][fi - 17]
            recoil = [1.3, 0.9, 0.45, 0.15][fi - 17]
            aim_deg = -1.5 * recoil
            visor_glow = (255, 92, 230)
            visor_core = (255, 255, 255)
            muzzle_px = _draw_headhunter_rifle_pose(dr, 320, 128, aim_deg, recoil=recoil, ponytail_wave=1.2)
            chrom = 3 if fi == 17 else (2 if fi == 18 else 1)
            dx_sh = -1 if fi == 17 else (1 if fi == 18 else 0)
            dy_sh = 1 if fi == 17 else 0
        elif fi <= 25:
            slash_active = True
            u = (fi - 21) / 4.0
            hx_d = E.lerp(292, 168, min(1.0, u * 1.15))
            hy_d = E.lerp(122, 178, math.sin(min(1.0, u) * math.pi * 0.65))
            for g in (2, 1):
                gu = max(0.0, u - g * 0.14)
                gx_g = E.lerp(292, 168, min(1.0, gu * 1.15))
                gy_g = E.lerp(122, 178, math.sin(min(1.0, gu) * math.pi * 0.65))
                _draw_headhunter_dash_pose(dr, gx_g, gy_g, gu, alpha=88 - g * 26, tint_override=(188, 56, 255) if g == 1 else (70, 210, 255))
            _draw_headhunter_dash_pose(dr, hx_d, hy_d, u, alpha=255)
            muzzle_px = (hx_d - 42, hy_d + 6)
            if fi == 24:
                chrom = 2
                dx_sh = -1
        else:
            u = (fi - 26) / 5.0
            ease = 1.0 - (1.0 - u) ** 2.2
            hx_b = E.lerp(178, 318, ease)
            hy_b = E.lerp(174, 128, ease) - math.sin(u * math.pi) * 44
            if u < 0.85:
                _draw_headhunter_dash_pose(dr, E.lerp(178, 318, max(0.0, ease - 0.16)), E.lerp(174, 128, max(0.0, ease - 0.16)) - math.sin(max(0.0, u - 0.16) * math.pi) * 44, 0.2, alpha=68, tint_override=(168, 62, 255))
            muzzle_px = _draw_headhunter_rifle_pose(dr, hx_b, hy_b, E.lerp(18.0, 4.0, ease), ponytail_wave=-0.9 if u < 0.85 else pony_w)

        canvas.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.38,
            lum_floor=0.05,
            glow_thresh=0.56,
            glow_scale=0.70,
            bg_mix=0.36,
        )

        mx = muzzle_px[0] * COLS / W_PX
        my = muzzle_px[1] * ROWS / H_PX

        if laser_active:
            rad = math.radians(aim_deg)
            dx_l = -math.cos(rad)
            dy_l = math.sin(rad) / ASP
            t_x = (5.0 - mx) / dx_l if dx_l < -1e-4 else 999.0
            t_y = (31.0 - my) / dy_l if dy_l > 1e-4 else 999.0
            t_hit = max(1.0, min(t_x, t_y))
            tx = mx + dx_l * t_hit
            ty = my + dy_l * t_hit
            canvas.add_glow_segment(mx, my, tx, ty, 2.5 + lock_ring * 1.4, E.PAL["red_neon"], strength=0.68 + 0.25 * lock_ring, tint_bg=0.14)
            canvas.draw_line(mx, my, tx, ty, E.PAL["red_neon"] if lock_ring < 0.7 else E.PAL["white"], ch="-" if abs(dy_l) < 0.2 else "/", glow=0.92, c_end=E.PAL["magenta"])
            _draw_starburst(canvas, tx, ty, 2.2 + lock_ring * 2.8, E.PAL["red_neon"], E.PAL["white"], diag=lock_ring > 0.5, glow=0.85)
            if lock_ring > 0.3:
                rc = E.PAL["white"] if fi == 16 else E.PAL["magenta"]
                r_box = 4 - int(lock_ring * 1.5)
                canvas.put_text(int(tx - r_box), int(ty - 1), "[   ]", rc, glow=0.75, transparent_space=True)
                canvas.put_text(int(tx - 2), int(ty - 3), "LOCK", E.PAL["amber"] if fi % 2 == 0 else E.PAL["white"], glow=0.7)
                _draw_starburst(canvas, mx, my, 2.8 + lock_ring * 3.8, E.PAL["magenta"], E.PAL["white"], diag=True, glow=0.95)

        if beam_power > 0.0:
            by_beam = my
            bw_half = beam_power * 3.2
            canvas.add_glow_segment(0, by_beam, mx + 1, by_beam, 11.0 * beam_power, E.PAL["magenta"], strength=0.95 * min(1.0, beam_power), tint_bg=0.38)
            canvas.add_glow_segment(0, by_beam, mx + 1, by_beam, 5.5 * beam_power, E.PAL["hot_pink"], strength=0.9, tint_bg=0.34)
            for x in range(0, min(COLS, int(mx) + 2)):
                for oy in range(-int(math.ceil(bw_half / ASP)) - 1, int(math.ceil(bw_half / ASP)) + 2):
                    d = abs(oy * ASP)
                    if d <= bw_half:
                        core = 1.0 - d / max(0.1, bw_half)
                        ch = "#" if core > 0.58 else ("=" if core > 0.28 else "-")
                        col = E.lerp_rgb(E.PAL["magenta"], E.PAL["white"], core ** 1.05)
                        canvas.set_cell(x, int(round(by_beam)) + oy, ch, col, glow=0.95 * core)
            if beam_power > 0.4:
                rng_b = random.Random(fi * 31)
                for _ in range(16):
                    ex = rng_b.randint(2, max(3, int(mx)))
                    ey = int(round(by_beam)) + rng_b.choice([-3, -2, 2, 3])
                    canvas.set_cell(ex, ey, rng_b.choice(["~", "^", "*", "v"]), E.PAL["cyan"] if rng_b.random() < 0.35 else E.PAL["pink_soft"], glow=0.8)
                _draw_starburst(canvas, mx - 1, my, 8.5 * beam_power, E.PAL["magenta"], E.PAL["white"], diag=True, glow=1.0)
                _draw_starburst(canvas, 5, my, 7.5 * beam_power, E.PAL["amber"], E.PAL["white"], diag=True, glow=0.95)
                for si in range(15):
                    ang_s = rng_b.uniform(-1.05, 1.05)
                    sp_d = rng_b.uniform(3.0, 22.0) * beam_power
                    canvas.set_cell(int(5 + math.cos(ang_s) * sp_d), int(my + math.sin(ang_s) * sp_d / ASP), rng_b.choice(["*", "+", "'", "."]), E.PAL["white"] if si < 5 else E.PAL["gold"], glow=0.85)

        if slash_active:
            u = (fi - 21) / 4.0
            canvas.add_glow_segment(22, 12, 48, 29, 7.5, E.PAL["magenta"], strength=0.62, tint_bg=0.22)
            canvas.draw_bezier_slash(
                (54, 10), (22, 18), (44, 31),
                color_outer=E.PAL["crimson"] if fi % 2 == 0 else E.PAL["purple"],
                color_core=(255, 232, 255),
                max_width=2.8,
                progress=min(1.0, u * 1.25),
                tail=max(0.0, u * 0.65 - 0.15),
                glow=0.95,
            )
            if fi in (23, 24):
                _draw_starburst(canvas, 28, 21, 7.2, E.PAL["crimson"], E.PAL["white"], diag=True, glow=0.95)
                # Subtle organic diagonal dash wind streaks trailing off boots/ponytail!
                for sx_w, sy_w, ex_w, ey_w in ((62, 11, 78, 8), (66, 23, 84, 19), (58, 28, 74, 26)):
                    canvas.draw_line(sx_w, sy_w, ex_w, ey_w, E.PAL["violet"], ch="/", glow=0.38, c_end=(70, 38, 100))

        if dx_sh != 0 or dy_sh != 0:
            _shake_canvas(canvas, dx_sh, dy_sh, (10, 12, 22))

        canvas.add_vhs_hud(
            fi,
            mode="PLAY",
            tape_label="BOSS // HEADHUNTER",
            accent=E.PAL["magenta"] if beam_power < 0.5 else E.PAL["white"],
            rec_color=E.PAL["red_neon"],
        )

        im = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.14,
            bloom_strength=0.72,
            bloom_radius=9.0,
            chromatic=chrom,
            vignette=0.30,
            vhs_tear=0.25 if fi == 17 else 0.0,
            frame_seed=fi,
        )
        frames.append(im)
        if fi == 17:
            keyframe_canvas = canvas.copy()
        if fi in (15, 17, 24):
            qa_frames.append(im)

    assert keyframe_canvas is not None
    meta = E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=168,
        tags=["headhunter", "boss", "null", "bunker", "laser", "sniper", "dagger", "visor"],
    )
    return {"meta": meta, "qa": (f"10_headhunter_laser  (f=15, 17, 24 | {len(frames)}fr)", qa_frames)}


# ---------------------------------------------------------------------------
# PIECE 3: 11_mr_kissyface_axe — Mr. Kissyface — Mansion Execution
# ---------------------------------------------------------------------------
def _draw_kissyface(
    dr: ImageDraw.ImageDraw,
    cx: float,
    foot_y: float,
    axe_angle_deg: float,
    heave: float = 0.0,
    hunch: float = 0.0,
    spotlight_boost: float = 0.0,
    axe_embedded: bool = False,
) -> tuple[float, float]:
    """Sculpted towering muscular Mr. Kissyface with curved purple executioner hood & colossal axe."""
    hood_dark = (58, 18, 98)
    hood_mid = (132, 42, 204)
    hood_hi = E.lerp_rgb((216, 122, 255), (255, 242, 204), 0.35 + spotlight_boost * 0.45)
    skin_d = (122, 74, 58)
    skin_m = (188, 128, 100)
    skin_h = E.lerp_rgb((232, 178, 144), (255, 232, 188), spotlight_boost * 0.4)
    strap_c = (56, 40, 52)
    strap_hi = (206, 188, 158)

    by = foot_y - 98 + heave * 3.0 + hunch * 16.0
    bx = cx

    # Muscular planted executioner stance legs (angled powerful calves!)
    _thick_line(dr, (bx - 22, by + 32), (bx - 38, foot_y - 10), _rgba((48, 38, 66)), width=28)
    _thick_line(dr, (bx + 22, by + 32), (bx + 38, foot_y - 10), _rgba((48, 38, 66)), width=28)
    _thick_line(dr, (bx - 35, by + 36), (bx - 49, foot_y - 14), _rgba((92, 218, 250)), width=4)
    _thick_line(dr, (bx + 35, by + 36), (bx + 49, foot_y - 14), _rgba((224, 188, 130)), width=4)
    dr.polygon([(bx - 56, foot_y - 12), (bx - 22, foot_y - 12), (bx - 18, foot_y + 2), (bx - 60, foot_y + 2)], fill=_rgba((38, 30, 52)))
    dr.polygon([(bx + 22, foot_y - 12), (bx + 56, foot_y - 12), (bx + 60, foot_y + 2), (bx + 18, foot_y + 2)], fill=_rgba((38, 30, 52)))

    # Massive V-tapered muscular torso & broad rounded deltoids!
    torso_pts = [
        (bx - 68, by - 22),
        (bx - 24, by - 46),
        (bx + 24, by - 46),
        (bx + 68, by - 22),
        (bx + 48, by + 34),
        (bx - 48, by + 34),
    ]
    dr.polygon(torso_pts, fill=_rgba(skin_m))
    # Left rib cyan rim & right gold spotlight rim
    _thick_line(dr, (bx - 66, by - 18), (bx - 48, by + 30), _rgba((98, 224, 248)), width=5)
    _thick_line(dr, (bx + 66, by - 18), (bx + 48, by + 30), _rgba(skin_h), width=5)
    # Dark heavy executioner leather belt + gold buckle + X-harness straps
    _thick_line(dr, (bx - 48, by + 26), (bx + 48, by + 26), _rgba(strap_c), width=13)
    dr.rectangle([bx - 10, by + 19, bx + 10, by + 33], fill=_rgba((230, 202, 118)))
    _thick_line(dr, (bx - 46, by - 28), (bx + 36, by + 22), _rgba(strap_c), width=10)
    _thick_line(dr, (bx + 46, by - 28), (bx - 36, by + 22), _rgba(strap_c), width=10)
    _thick_line(dr, (bx - 44, by - 28), (bx + 34, by + 22), _rgba(strap_hi), width=2)
    _thick_line(dr, (bx + 44, by - 28), (bx - 34, by + 22), _rgba(strap_hi), width=2)
    # Heavy rounded shoulder pauldrons
    dr.ellipse([bx - 76, by - 36, bx - 34, by - 2], fill=_rgba((76, 44, 98)))
    dr.arc([bx - 76, by - 36, bx - 34, by - 2], start=130, end=270, fill=_rgba((136, 232, 255)), width=4)
    dr.ellipse([bx + 34, by - 36, bx + 76, by - 2], fill=_rgba((92, 50, 116)))
    dr.arc([bx + 34, by - 36, bx + 76, by - 2], start=270, end=45, fill=_rgba(hood_hi), width=4)

    # Sculpted curved PURPLE EXECUTIONER HOOD (menacing cowl draping smoothly!)
    hx, hy = bx, by - 56 + hunch * 5.0
    left_curve = _cubic_pts((hx - 2, hy - 54), (hx - 22, hy - 42), (hx - 32, hy - 14), (hx - 48, hy + 20), n=12)
    right_curve = _cubic_pts((hx + 48, hy + 20), (hx + 32, hy - 14), (hx + 22, hy - 42), (hx - 2, hy - 54), n=12)
    hood_poly = left_curve + [(hx, hy + 30)] + right_curve[:-1]
    dr.polygon(hood_poly, fill=_rgba(hood_mid))
    # Left shadow half of cowl
    dr.polygon(left_curve + [(hx - 2, hy + 28)], fill=_rgba(hood_dark))
    # Clean directional rims (cyan window left, gold spotlight right!)
    _thick_curve(dr, left_curve, _rgba((138, 236, 255)), width=4)
    _thick_curve(dr, right_curve, _rgba((255, 240, 196)), width=4)
    # Terrifying DARK HOLLOW EYE HOLES with faint crimson pinpoint glints!
    dr.polygon([(hx - 23, hy - 16), (hx - 6, hy - 10), (hx - 8, hy + 2), (hx - 24, hy - 2)], fill=_rgba((12, 4, 20)))
    dr.polygon([(hx + 23, hy - 16), (hx + 6, hy - 10), (hx + 8, hy + 2), (hx + 24, hy - 2)], fill=_rgba((12, 4, 20)))
    dr.ellipse([hx - 17, hy - 11, hx - 11, hy - 5], fill=_rgba((255, 58, 86)))
    dr.ellipse([hx + 11, hy - 11, hx + 17, hy - 5], fill=_rgba((255, 58, 86)))

    # --- COLOSSAL BATTLE-AXE & ARMS ---
    rad = math.radians(axe_angle_deg)
    dx_a = math.cos(rad)
    dy_a = math.sin(rad)

    piv_x = bx - 8 + dx_a * 6
    piv_y = by + 2 + hunch * 10
    if axe_embedded:
        hand_x, hand_y = bx - 28, by + 20
        head_x, head_y = bx - 90, foot_y - 26
        shaft_tail = (bx + 20, by - 44)
    else:
        hand_x, hand_y = piv_x + dx_a * 16, piv_y + dy_a * 16
        head_x = piv_x + dx_a * 96
        head_y = max(56.0, piv_y + dy_a * 96)  # NEVER clip top of frame!
        shaft_tail = (piv_x - dx_a * 40, piv_y - dy_a * 40)

    sdx, sdy = head_x - shaft_tail[0], head_y - shaft_tail[1]
    slen = max(1.0, math.hypot(sdx, sdy))
    ux, uy = sdx / slen, sdy / slen
    vx_p, vy_p = -uy, ux

    # Thick brute arms gripping haft
    _thick_line(dr, (bx - 56, by - 16), (hand_x - ux * 16, hand_y - uy * 16), _rgba(skin_d), width=22)
    _thick_line(dr, (bx + 56, by - 16), (hand_x + ux * 14, hand_y + uy * 14), _rgba(skin_m), width=22)
    _thick_line(dr, (bx + 54, by - 22), (hand_x + ux * 12, hand_y + uy * 14 - 7), _rgba(skin_h), width=4)

    # Heavy haft
    _thick_line(dr, shaft_tail, (head_x + ux * 14, head_y + uy * 14), _rgba((102, 74, 60)), width=10)
    dr.ellipse([shaft_tail[0] - 7, shaft_tail[1] - 7, shaft_tail[0] + 7, shaft_tail[1] + 7], fill=_rgba((200, 212, 232)))
    for off in (-14, 14):
        dr.ellipse([hand_x + ux * off - 10, hand_y + uy * off - 10, hand_x + ux * off + 10, hand_y + uy * off + 10], fill=_rgba((96, 48, 66)))

    # Colossal double-crescent executioner axe head with fresh crimson edge!
    for side in (1.0, -0.78):
        sx_w = vx_p * side
        sy_w = vy_p * side
        blade_pts = [
            (head_x - ux * 14, head_y - uy * 14),
            (head_x - ux * 36 + sx_w * 46, head_y - uy * 36 + sy_w * 46),
            (head_x + ux * 4 + sx_w * 56, head_y + uy * 4 + sy_w * 56),
            (head_x + ux * 34 + sx_w * 40, head_y + uy * 34 + sy_w * 40),
            (head_x + ux * 14, head_y + uy * 14),
        ]
        dr.polygon(blade_pts, fill=_rgba((152, 168, 198)))
        dr.line(blade_pts[1:4], fill=_rgba((250, 252, 255)), width=5, joint="curve")
        blood_pts = [
            (head_x - ux * 26 + sx_w * 36, head_y - uy * 26 + sy_w * 36),
            (head_x - ux * 32 + sx_w * 46, head_y - uy * 32 + sy_w * 46),
            (head_x + ux * 4 + sx_w * 53, head_y + uy * 4 + sy_w * 53),
            (head_x + ux * 22 + sx_w * 40, head_y + uy * 22 + sy_w * 40),
            (head_x + ux * 6 + sx_w * 34, head_y + uy * 6 + sy_w * 34),
        ]
        dr.polygon(blood_pts, fill=_rgba((228, 18, 52)))

    dr.ellipse([head_x - 11, head_y - 11, head_x + 11, head_y + 11], fill=_rgba((208, 218, 240)))
    return (head_x + vx_p * 52, head_y + vy_p * 52)


def build_mr_kissyface_axe() -> dict:
    piece_id = "11_mr_kissyface_axe"
    title = "Mr. Kissyface — Mansion Execution"
    desc = (
        "Towering executioner Mr. Kissyface beneath a moonlit gothic mansion window and harsh gold "
        "spotlight, raising his colossal blood-stained battle-axe before slamming it thunderously into stone."
    )
    n_frames = 32
    durs = [
        84, 84, 84, 84, 84, 82, 82,            # 0..6 heavy breathing
        80, 78, 76, 80, 92, 118, 128,          # 7..13 slow intimidating wind-up + glint!
        46, 50,                                # 14..15 blazing overhead cleave drop!
        148, 90, 78, 72,                       # 16..19 THUNDEROUS IMPACT HIT-STOP!
        78, 80, 80, 80, 80, 80, 80,            # 20..26 heavy drag axe back up
        82, 82, 84, 84, 84,                    # 27..31 settle back
    ]

    rng = random.Random(311)
    dust = [(rng.uniform(34, 70), rng.uniform(2, 30), rng.uniform(0, 6.28), rng.uniform(0.5, 1.0)) for _ in range(22)]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    qa_frames: list[Image.Image] = []

    for fi in range(n_frames):
        t_loop = fi / n_frames
        canvas = E.AsciiCanvas(COLS, ROWS, bg=(10, 6, 18), aspect=ASP)

        # Lavish Dark Mansion room
        canvas.fill_gradient_v((10, 6, 20), (20, 12, 30), 0, 29)
        canvas.fill_gradient_v((18, 14, 28), (8, 6, 14), 29, ROWS)
        for x in (4, 5, 6, 7, 96, 97, 98, 99):
            for y in range(2, 29):
                canvas.set_cell(x, y, "|" if x % 2 == 0 else ":", (52, 18, 36) if x in (5, 6, 97, 98) else (34, 12, 26))
        for sx_s in (13, 90):
            flk = 0.7 + 0.3 * math.sin(fi * 0.8 + sx_s)
            canvas.set_cell(sx_s, 12, "*", E.PAL["gold"], glow=0.78 * flk)
            canvas.set_cell(sx_s, 13, "Y", (120, 96, 72))
            canvas.add_glow_radial(sx_s, 12, 8.0, E.PAL["amber"], strength=0.32 * flk, tint_bg=0.14)

        # Arched Gothic Window with cyan moonlight pouring in!
        wx_c, wy_arch, w_half = 34.0, 10.0, 14.0
        for y in range(2, 27):
            for x in range(int(wx_c - w_half), int(wx_c + w_half) + 1):
                in_win = (y >= wy_arch) or (((x - wx_c) / w_half) ** 2 + ((wy_arch - y) / 8.0) ** 2 <= 1.0)
                if in_win:
                    is_bar = (x in (20, 34, 48)) or (y in (10, 18, 26))
                    if is_bar:
                        canvas.set_cell(x, y, "#" if y in (10, 26) else "|", (52, 68, 92), bg=(18, 28, 46))
                    else:
                        grad = 1.0 - (y - 2) / 30.0
                        canvas.blend_bg(x, y, E.lerp_rgb((18, 56, 86), (92, 212, 245), grad * 0.76), 0.54)
        canvas.add_glow_segment(34, 12, 26, 34, 14.0, E.PAL["cyan_soft"], strength=0.24, tint_bg=0.16)

        # Stone checkerboard floor
        for y in range(29, ROWS):
            for x in range(COLS):
                tile = ((x // 8) + (y // 2)) % 2 == 0
                canvas.blend_bg(x, y, (28, 26, 44) if tile else (16, 14, 26), 0.85)
                if y == 29:
                    canvas.set_cell(x, y, "=", (86, 88, 118))

        # Single harsh overhead gold-white SPOTLIGHT CONE!
        flash_impact = 1.0 if fi == 16 else (0.62 if fi == 17 else (0.32 if fi == 18 else 0.0))
        sp_col = E.PAL["warm_white"] if flash_impact > 0.2 else E.PAL["gold"]
        for y in range(1, 35):
            half_w = 4.0 + y * 0.54
            for x in range(max(0, int(52 - half_w)), min(COLS, int(52 + half_w) + 1)):
                dist_norm = abs(x - 52) / half_w
                w_cone = (1.0 - dist_norm ** 1.7) * (0.18 + 0.14 * (1.0 - y / 38.0) + 0.18 * flash_impact)
                canvas.blend_bg(x, y, sp_col, min(0.52, w_cone))
        canvas.fill_rect(47, 0, 57, 1, "#", E.PAL["white"], bg=(90, 72, 34), glow=0.78)
        canvas.add_glow_radial(52, 2, 10.5, E.PAL["warm_white"], strength=0.62, tint_bg=0.20)
        canvas.add_glow_radial(52, 32, 17.0 + flash_impact * 10.0, sp_col, strength=0.32 + flash_impact * 0.42, tint_bg=0.18)

        img, dr = _new_rgba()
        axe_ang = 152.0
        heave = 0.0
        hunch = 0.0
        embedded = False
        slash_arc = False
        chrom = 0
        dx_sh = dy_sh = 0

        if fi <= 6:
            heave = math.sin(fi * math.tau / 6.0)
            axe_ang = 152.0 + heave * 3.5
        elif fi <= 13:
            # High dramatic overhead wind-up leaning slightly RIGHT so colossal axe gleams unclipped!
            u = (fi - 7) / 6.0
            ease = 0.5 - 0.5 * math.cos(u * math.pi)
            axe_ang = E.lerp(152.0, -46.0, ease)
            heave = -ease * 0.7
            hunch = -ease * 0.2
        elif fi <= 15:
            u = (fi - 13) / 3.0
            axe_ang = E.lerp(-46.0, 148.0, u * u)
            hunch = u * 0.55
            slash_arc = True
        elif fi <= 19:
            embedded = True
            hunch = 0.80 if fi <= 17 else 0.68
            chrom = 3 if fi == 16 else (2 if fi == 17 else 1)
            dx_sh = 2 if fi == 16 else (-1 if fi == 17 else 0)
            dy_sh = 1 if fi == 16 else 0
        elif fi <= 26:
            u = (fi - 20) / 6.0
            ease = 0.5 - 0.5 * math.cos(u * math.pi)
            embedded = u < 0.28
            hunch = E.lerp(0.68, 0.0, ease)
            axe_ang = E.lerp(158.0, 152.0, ease)
        else:
            u = (fi - 27) / 4.0
            heave = math.sin(u * math.pi * 2) * 0.5
            axe_ang = 152.0 + heave * 2.5

        tip_px = _draw_kissyface(
            dr,
            cx=216,
            foot_y=254,
            axe_angle_deg=axe_ang,
            heave=heave,
            hunch=hunch,
            spotlight_boost=flash_impact,
            axe_embedded=embedded,
        )

        canvas.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.38,
            lum_floor=0.05,
            glow_thresh=0.58,
            glow_scale=0.66,
            bg_mix=0.36,
        )

        for mx0, my0, mph, mb in dust:
            dx_m = mx0 + math.sin(t_loop * math.tau + mph) * 2.0
            dy_m = (my0 + t_loop * 14.0) % 28 + 2
            if canvas.chars[int(dy_m), int(dx_m)] == 32:
                canvas.set_cell(int(dx_m), int(dy_m), "." if mb < 0.8 else "*", E.scale_rgb(E.PAL["warm_white"], 0.42 * mb), glow=0.16)

        tip_cx = max(2, min(COLS - 3, tip_px[0] * COLS / W_PX))
        tip_cy = max(3, min(ROWS - 3, tip_px[1] * ROWS / H_PX))
        if fi in (12, 13):
            _draw_starburst(canvas, tip_cx, tip_cy, 5.5 if fi == 13 else 3.8, E.PAL["cyan"] if fi == 12 else E.PAL["gold"], E.PAL["white"], diag=True, glow=0.95)
        if fi <= 7:
            canvas.set_cell(33, int(23 + (fi * 1.4) % 9), "|", E.PAL["blood"], glow=0.45)

        if slash_arc:
            canvas.draw_bezier_slash(
                (70, 5), (26, 12), (31, 32),
                color_outer=E.PAL["crimson"] if fi == 15 else E.PAL["amber"],
                color_core=E.PAL["white"],
                max_width=3.2 if fi == 15 else 2.2,
                progress=1.0 if fi == 15 else 0.72,
                tail=0.15 if fi == 15 else 0.0,
                glow=0.95,
            )

        ix, iy = 32, 31
        if 16 <= fi <= 22:
            dt = fi - 16
            if dt <= 4:
                sw_r = 4 + dt * 11
                canvas.add_glow_radial(ix, iy, sw_r * 1.1, E.PAL["warm_white"] if dt == 0 else E.PAL["amber"], strength=max(0.18, 0.90 - dt * 0.2), tint_bg=0.30 - dt * 0.06)
                for side in (-1, 1):
                    wx_e = ix + side * sw_r
                    if 0 <= wx_e < COLS:
                        canvas.put_text(wx_e - 2, iy - 1, "###" if dt < 2 else "==", E.PAL["white"] if dt == 0 else E.PAL["amber"], glow=0.88)
                        canvas.put_text(wx_e - 1, iy, "===" if dt < 2 else "--", E.PAL["gold"], glow=0.68)
            if fi == 16:
                _draw_starburst(canvas, ix, iy, 11.5, E.PAL["amber"], E.PAL["white"], diag=True, glow=1.0)
                canvas.put_text(10, 9, "CRACK!", E.PAL["white"], glow=0.92)
            rng_i = random.Random(880 + dt)
            for si in range(24 if dt < 2 else 14):
                ang_s = rng_i.uniform(-math.pi * 0.92, -math.pi * 0.08)
                spd = rng_i.uniform(4.0, 12.0) * (1.0 + dt * 1.1)
                sx_e = int(ix + math.cos(ang_s) * spd)
                sy_e = int(iy + math.sin(ang_s) * spd / ASP + dt * dt * 0.45)
                if 0 <= sx_e < COLS and 0 <= sy_e < ROWS - 2:
                    is_blood = (si % 3 == 0)
                    canvas.set_cell(sx_e, sy_e, rng_i.choice(["*", "'", "+", "."]), E.PAL["crimson"] if is_blood else (E.PAL["white"] if dt == 0 else E.PAL["gold"]), glow=0.82 if not is_blood else 0.52)
            for side in (-1, 1):
                for dc in range(3 + dt):
                    dx_c = int(ix + side * (3 + dc * 3 + dt * 2.5))
                    dy_c = iy - rng_i.randint(0, 2 + (1 if dt < 3 else 0))
                    if 0 <= dx_c < COLS and 0 <= dy_c < ROWS - 2:
                        canvas.set_cell(dx_c, dy_c, "@" if dt < 2 else (":" if dc % 2 else "."), E.lerp_rgb((210, 198, 178), (92, 86, 108), dt / 6.5), glow=0.22)

        if 22 <= fi <= 25:
            sx_d = int(E.lerp(32, 28, (fi - 22) / 3.0))
            canvas.set_cell(sx_d, 31, "*", E.PAL["gold"], glow=0.72)

        if dx_sh != 0 or dy_sh != 0:
            _shake_canvas(canvas, dx_sh, dy_sh, (10, 6, 18))

        canvas.add_vhs_hud(
            fi,
            mode="PLAY",
            tape_label="BOSS // MR. KISSYFACE",
            accent=E.PAL["violet"] if fi != 16 else E.PAL["white"],
            rec_color=E.PAL["crimson"],
        )

        im = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.14,
            bloom_strength=0.70,
            bloom_radius=9.0,
            chromatic=chrom,
            vignette=0.32,
            vhs_tear=0.26 if fi == 16 else 0.0,
            frame_seed=fi,
        )
        frames.append(im)
        if fi == 16:
            keyframe_canvas = canvas.copy()
        if fi in (13, 16, 22):
            qa_frames.append(im)

    assert keyframe_canvas is not None
    meta = E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=136,
        tags=["mr_kissyface", "boss", "executioner", "mansion", "axe", "purple_hood", "spotlight"],
    )
    return {"meta": meta, "qa": (f"11_mr_kissyface_axe  (f=13, 16, 22 | {len(frames)}fr)", qa_frames)}


# ---------------------------------------------------------------------------
# PIECE 4: 12_snow_petals — Snow — Sakura Teleport
# ---------------------------------------------------------------------------
def _draw_snow_kimono(
    cx: float,
    foot_y: float,
    facing: int = 1,
    sway: float = 0.0,
    pose: str = "calm",
) -> tuple[Image.Image, tuple[float, float], tuple[float, float]]:
    """Refined sharp silhouette of Snow in flowing rose-pink kimono + crimson obi + slender katana."""
    img, dr = _new_rgba()
    f = float(facing)
    by = foot_y - 98

    rose_dark = (158, 36, 94)
    rose_mid = (244, 92, 156)
    rose_hi = (255, 196, 228)
    obi_dark = (96, 8, 34)
    obi_mid = (206, 20, 58)
    obi_rim = (255, 102, 138)
    hair_dark = (36, 22, 52)
    hair_hi = (146, 106, 182)
    skin_c = (248, 214, 200)

    sw = sway * 7.5
    # Flowing kimono lower skirt
    skirt_pts = [
        (cx - f * 24, by - 4),
        (cx + f * 20, by - 4),
        (cx + f * 44 + sw, foot_y - 6),
        (cx + f * 22 + sw, foot_y),
        (cx - f * 18 + sw * 0.6, foot_y - 8),
        (cx - f * 48 + sw * 1.1, foot_y),
    ]
    dr.polygon(skirt_pts, fill=_rgba(rose_mid))
    dr.polygon([(cx - f * 22, by + 2), (cx - f * 4, by + 6), (cx - f * 20 + sw * 0.8, foot_y - 6), (cx - f * 46 + sw, foot_y - 2)], fill=_rgba(rose_dark))
    _thick_line(dr, (cx + f * 20, by - 2), (cx + f * 44 + sw, foot_y - 6), _rgba(rose_hi), width=4)
    _thick_line(dr, (cx - f * 44 + sw, foot_y - 4), (cx + f * 42 + sw, foot_y - 6), _rgba((255, 226, 242)), width=4)

    # Upper kimono bodice
    dr.polygon([(cx - f * 24, by - 46), (cx + f * 20, by - 46), (cx + f * 22, by + 2), (cx - f * 26, by + 2)], fill=_rgba(rose_mid))
    _thick_line(dr, (cx - f * 10, by - 48), (cx + f * 8, by - 14), _rgba((255, 238, 246)), width=5)

    # Wide flowing kimono sleeve
    if pose == "calm":
        sleeve_pts = [(cx - f * 24, by - 42), (cx + f * 14, by - 36), (cx + f * 6 + sw * 0.7, by + 18), (cx - f * 38 + sw * 1.1, by + 14)]
    else:
        sleeve_pts = [(cx - f * 18, by - 44), (cx + f * 34, by - 48), (cx + f * 26 + sw * 0.7, by + 10), (cx - f * 34 + sw * 1.1, by + 6)]
    dr.polygon(sleeve_pts, fill=_rgba(rose_mid))
    dr.polygon([sleeve_pts[0], sleeve_pts[3], ((sleeve_pts[0][0] + sleeve_pts[1][0]) * 0.5, (sleeve_pts[2][1] + sleeve_pts[3][1]) * 0.5)], fill=_rgba(rose_dark))
    _thick_line(dr, sleeve_pts[1], sleeve_pts[2], _rgba((255, 212, 236)), width=4)

    # Signature DARK CRIMSON OBI SASH & fluttering back ribbon!
    dr.polygon([(cx - f * 26, by - 14), (cx + f * 22, by - 14), (cx + f * 22, by + 8), (cx - f * 26, by + 8)], fill=_rgba(obi_mid))
    _thick_line(dr, (cx - f * 24, by - 3), (cx + f * 20, by - 3), _rgba(obi_dark), width=5)
    rib = _quad_pts((cx - f * 24, by - 4), (cx - f * 50, by + 6 + sw), (cx - f * 64, by + 34 + sw * 1.2), 10)
    for i in range(len(rib) - 1):
        _thick_line(dr, rib[i], rib[i + 1], _rgba(obi_mid), width=max(4, 14 - i))
    _thick_curve(dr, rib[:5], _rgba(obi_rim), width=2)

    # Head — graceful sharp profile + dark tied hair + sakura pin!
    hx, hy = cx + f * 2, by - 68
    dr.ellipse([hx - f * 28 - 12, hy - 14, hx - f * 28 + 12, hy + 10], fill=_rgba(hair_dark))
    _thick_line(dr, (hx - f * 26, hy - 6), (hx - f * 50, hy + 6 + sw * 0.8), _rgba(obi_rim), width=5)
    dr.polygon([(hx - f * 12, hy - 14), (hx + f * 16, hy - 12), (hx + f * 18, hy + 6), (hx + f * 6, hy + 18), (hx - f * 14, hy + 16)], fill=_rgba(skin_c))
    _thick_line(dr, (hx + f * 5, hy - 2), (hx + f * 14, hy - 3), _rgba((32, 16, 36)), width=4)
    dr.polygon([(hx - f * 20, hy - 10), (hx - f * 16, hy - 26), (hx + f * 10, hy - 26), (hx + f * 20, hy - 10), (hx + f * 12, hy - 6), (hx - f * 2, hy - 10), (hx - f * 8, hy + 10), (hx - f * 18, hy + 6)], fill=_rgba(hair_dark))
    _thick_line(dr, (hx - f * 16, hy - 24), (hx + f * 10, hy - 24), _rgba(hair_hi), width=3)
    dr.ellipse([hx - f * 14 - 5, hy - 19, hx - f * 14 + 5, hy - 9], fill=_rgba((255, 178, 222)))

    # Slender gleaming KATANA angled cleanly below moon line across dark sky!
    if pose == "calm":
        hilt = (cx + f * 12, by - 4)
        tip = (cx + f * 96, by - 26)
    else:
        hilt = (cx + f * 26, by - 28)
        tip = (cx + f * 112, by + 6)
    dr.ellipse([hilt[0] - 6, hilt[1] - 6, hilt[0] + 6, hilt[1] + 6], fill=_rgba(skin_c))
    ux, uy = tip[0] - hilt[0], tip[1] - hilt[1]
    ulen = max(1.0, math.hypot(ux, uy))
    ux, uy = ux / ulen, uy / ulen
    px_n, py_n = -uy, ux
    _thick_line(dr, (hilt[0] - ux * 20, hilt[1] - uy * 20), hilt, _rgba((72, 24, 52)), width=6)
    _thick_line(dr, (hilt[0] - px_n * 8, hilt[1] - py_n * 8), (hilt[0] + px_n * 8, hilt[1] + py_n * 8), _rgba((255, 206, 118)), width=5)
    _thick_line(dr, hilt, tip, _rgba((214, 232, 255)), width=6)
    _thick_line(dr, hilt, tip, _rgba((255, 255, 255)), width=3)

    return img, hilt, tip


def _composite_eroded_snow(
    canvas: E.AsciiCanvas,
    snow_img: Image.Image,
    dissolve_amount: float,
    seed: int,
    pink_tint: float = 0.0,
) -> list[tuple[int, int]]:
    rgba = snow_img.convert("RGBA").resize((COLS, ROWS), Image.Resampling.BILINEAR)
    arr = np.asarray(rgba, dtype=np.float32) / 255.0
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3]
    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]

    rng_np = np.random.default_rng(seed)
    noise = rng_np.random((ROWS, COLS)).astype(np.float32)
    yy, xx = np.mgrid[0:ROWS, 0:COLS].astype(np.float32)
    thresh = np.clip(0.32 * noise + 0.68 * (1.0 - yy / ROWS), 0.0, 1.0)
    dissolved_pts: list[tuple[int, int]] = []

    padded = np.pad(lum * alpha, 1, mode="edge")
    gx = (padded[:-2, 2:] + 2 * padded[1:-1, 2:] + padded[2:, 2:]) - (padded[:-2, :-2] + 2 * padded[1:-1, :-2] + padded[2:, :-2])
    gy = (padded[2:, :-2] + 2 * padded[2:, 1:-1] + padded[2:, 2:]) - (padded[:-2, :-2] + 2 * padded[:-2, 1:-1] + padded[:-2, 2:])
    gmag = np.sqrt(gx * gx + gy * gy)

    ramp = E.RAMP_SIMPLE
    r_len = len(ramp) - 1
    for y in range(ROWS):
        for x in range(COLS):
            a = float(alpha[y, x])
            if a < 0.14:
                continue
            lv = float(lum[y, x])
            if lv < 0.05:
                continue
            if dissolve_amount > 0.0:
                if thresh[y, x] < dissolve_amount:
                    if thresh[y, x] > dissolve_amount - 0.34:
                        dissolved_pts.append((x, y))
                    continue
            fg_c = (
                int(min(255, rgb[y, x, 0] * 255.0)),
                int(min(255, rgb[y, x, 1] * 255.0)),
                int(min(255, rgb[y, x, 2] * 255.0)),
            )
            if pink_tint > 0.0:
                fg_c = E.lerp_rgb(fg_c, (255, 198, 232), pink_tint)
            canvas.blend_bg(x, y, fg_c, 0.34 * a)
            ch = None
            if float(gmag[y, x]) > 0.38:
                ang = math.degrees(math.atan2(float(gx[y, x]) * ASP, -float(gy[y, x]))) % 180.0
                ch = "-" if (ang < 22.5 or ang >= 157.5) else ("\\" if ang < 67.5 else ("|" if ang < 112.5 else "/"))
            if ch is None:
                ch = ramp[max(1, min(r_len, int(round(lv * r_len))))]
            gl = max(0.0, (lv - 0.56) / 0.44) * 0.65 * a + pink_tint * 0.32
            canvas.set_cell(x, y, ch, fg_c, glow=gl)
    return dissolved_pts


def build_snow_petals() -> dict:
    piece_id = "12_snow_petals"
    title = "Snow — Sakura Teleport"
    desc = (
        "Mysterious assassin Snow stands poised beneath a glowing twilight moon and torii arch, "
        "dissolves into a swirling vortex of pink sakura petals, whips across the courtyard, "
        "and materializes on the right with a razor-sharp sword glint."
    )
    n_frames = 32
    durs = [
        98, 96, 94, 92, 90,
        78, 76, 74, 72, 70,
        62, 58, 56, 58, 62,
        72, 74, 78, 86,
        96, 128, 148, 110, 98, 96,
        72, 66, 62,
        60, 58, 64, 78,
    ]

    rng_p = random.Random(1204)
    ambient_petals = [
        (
            rng_p.uniform(0, COLS),
            rng_p.uniform(0, ROWS),
            rng_p.choice([1, 2]),
            rng_p.choice([1, 1, 2]),
            rng_p.uniform(0, math.tau),
            rng_p.choice(["*", ",", ".", "'"]),
            rng_p.choice([E.PAL["petal"], E.PAL["pink_soft"], E.PAL["hot_pink"], (255, 224, 240)]),
        )
        for _ in range(58)
    ]

    rng_v = random.Random(7712)
    vortex_seeds = [
        (rng_v.uniform(0, 1.0), rng_v.uniform(-4.5, 4.5), rng_v.uniform(-5.5, 5.5), rng_v.uniform(0, math.tau), rng_v.choice(["*", ",", ".", "'", "+"]), rng_v.random())
        for _ in range(130)
    ]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    qa_frames: list[Image.Image] = []

    for fi in range(n_frames):
        t_loop = fi / n_frames
        canvas = E.AsciiCanvas(COLS, ROWS, bg=(10, 6, 22), aspect=ASP)

        # Deep twilight plum-and-navy garden sky
        canvas.fill_gradient_v((8, 8, 28), (36, 12, 46), 0, 22)
        canvas.fill_gradient_v((36, 12, 46), (18, 8, 30), 22, 30)
        canvas.fill_gradient_v((16, 10, 26), (8, 6, 18), 30, ROWS)
        canvas.add_stars(fi, count=30, color=(215, 200, 255), max_y=18, seed=12)

        # Softer poetic pale lavender-rose FULL MOON framed cleanly HIGHER inside the torii!
        canvas.add_glow_radial(52, 11, 22.0, (228, 138, 198), strength=0.38, tint_bg=0.20)
        canvas.add_glow_radial(52, 11, 11.5, (242, 212, 232), strength=0.45, tint_bg=0.28)
        canvas.draw_circle(52, 11, 9.6, (218, 178, 208), ch=":", fill=True, glow=0.18, bg_tint=(162, 112, 152), bg_alpha=0.52)
        canvas.draw_circle(52, 11, 7.2, (242, 222, 236), ch=".", fill=True, glow=0.24, bg_tint=(205, 168, 194), bg_alpha=0.48)

        # Narrowed elegant TORII gate framing the moon cleanly between x=39..65
        # so Snow stands COMPLETELY UNOBSTRUCTED on left (x~20) and right (x~84)!
        for x in range(31, 74):
            u = (x - 52.0) / 21.0
            curve_y = int(round(5.0 - 1.4 * (u * u)))
            canvas.set_cell(x, curve_y, "=", (152, 42, 76) if abs(u) > 0.85 else (112, 28, 56), bg=(34, 10, 24), glow=0.16)
            canvas.set_cell(x, curve_y + 1, "#", (52, 16, 32), bg=(22, 8, 20))
        for x in range(35, 70):
            canvas.set_cell(x, 8, "=", (86, 24, 48), bg=(28, 10, 24))
        for y in range(6, 31):
            for px_t in (39, 40, 64, 65):
                rim = (198, 116, 154) if px_t in (40, 64) else (64, 18, 38)
                canvas.set_cell(px_t, y, "|", rim, bg=(26, 8, 22), glow=0.12 if px_t in (40, 64) else 0.0)
        canvas.fill_rect(50, 5, 54, 7, "|", (180, 120, 152), bg=(26, 10, 22))
        canvas.set_cell(52, 6, "*", (255, 198, 222), glow=0.28)

        # Overhanging sakura branches corners
        canvas.draw_line(0, 4, 18, 10, (44, 18, 38), ch="\\", thickness=2)
        canvas.draw_line(103, 5, 86, 11, (44, 18, 38), ch="/", thickness=2)
        for bx_b, by_b in ((4, 5), (9, 7), (14, 9), (17, 11), (98, 6), (93, 8), (88, 10), (86, 12)):
            canvas.set_cell(bx_b, by_b, "*", E.PAL["petal"], glow=0.38)
            canvas.set_cell(bx_b + 1, by_b - 1, ",", E.PAL["pink_soft"], glow=0.22)

        # Courtyard stone edge + moonlit pond ripples
        for x in range(COLS):
            canvas.set_cell(x, 30, "-", (118, 62, 108))
            if 38 <= x <= 66:
                sh = math.sin(x * 0.4 + fi * 0.45)
                if sh > 0.25:
                    canvas.set_cell(x, 32 + (x % 4), "~" if sh > 0.6 else "-", E.PAL["pink_soft"], glow=0.22)
        for sx_st in (16, 24, 80, 88):
            canvas.fill_rect(sx_st - 4, 31, sx_st + 4, 31, "=", (92, 72, 112), bg=(32, 22, 46))

        # Snow teleport choreography (unobstructed left cx=88, right cx=328!)
        sway = math.sin(t_loop * math.tau * 2.0) * 0.8
        vortex_cx = None
        vortex_spread = 0.0
        vortex_active = False
        glint_u = -1.0
        hilt_cell = (78.0, 21.0)
        tip_cell = (92.0, 21.0)

        if fi <= 4:
            snow_img, hilt_px, tip_px = _draw_snow_kimono(cx=88, foot_y=236, facing=1, sway=sway, pose="calm")
            _composite_eroded_snow(canvas, snow_img, dissolve_amount=0.0, seed=1)
        elif fi <= 9:
            u = (fi - 5) / 4.5
            snow_img, hilt_px, tip_px = _draw_snow_kimono(cx=88, foot_y=236, facing=1, sway=sway + u, pose="calm")
            d_pts = _composite_eroded_snow(canvas, snow_img, dissolve_amount=u * 1.08, seed=42, pink_tint=u * 0.72)
            vortex_active = True
            vortex_cx = E.lerp(22.0, 28.0, u)
            vortex_spread = 7.0 + u * 9.0
            for dx_p, dy_p in d_pts[::2]:
                canvas.set_cell(dx_p, dy_p, "*", E.PAL["pink_soft"], glow=0.82)
        elif fi <= 14:
            u = (fi - 10) / 4.0
            vortex_active = True
            vortex_cx = E.lerp(26.0, 82.0, 0.5 - 0.5 * math.cos(u * math.pi))
            vortex_spread = 16.0 - 4.0 * abs(u - 0.5)
        elif fi <= 18:
            u = (fi - 15) / 3.0
            snow_img, hilt_px, tip_px = _draw_snow_kimono(cx=328, foot_y=236, facing=-1, sway=sway * 0.6, pose="guard")
            _composite_eroded_snow(canvas, snow_img, dissolve_amount=(1.0 - u) * 0.92, seed=99, pink_tint=(1.0 - u) * 0.68)
            vortex_active = u < 0.85
            vortex_cx = E.lerp(76.0, 82.0, u)
            vortex_spread = 12.0 * (1.0 - u * 0.75)
            hilt_cell = (hilt_px[0] * COLS / W_PX, hilt_px[1] * ROWS / H_PX)
            tip_cell = (tip_px[0] * COLS / W_PX, tip_px[1] * ROWS / H_PX)
        elif fi <= 24:
            snow_img, hilt_px, tip_px = _draw_snow_kimono(cx=328, foot_y=236, facing=-1, sway=sway * 0.5, pose="guard")
            _composite_eroded_snow(canvas, snow_img, dissolve_amount=0.0, seed=1)
            hilt_cell = (hilt_px[0] * COLS / W_PX, hilt_px[1] * ROWS / H_PX)
            tip_cell = (tip_px[0] * COLS / W_PX, tip_px[1] * ROWS / H_PX)
            glint_u = (fi - 19) / 5.0
        elif fi <= 27:
            u = (fi - 25) / 2.2
            snow_img, hilt_px, tip_px = _draw_snow_kimono(cx=328, foot_y=236, facing=-1, sway=sway, pose="guard")
            _composite_eroded_snow(canvas, snow_img, dissolve_amount=u * 1.1, seed=140, pink_tint=u * 0.75)
            vortex_active = True
            vortex_cx = E.lerp(82.0, 72.0, u)
            vortex_spread = 9.0 + u * 8.0
        else:
            u = (fi - 28) / 3.0
            vortex_active = True
            vortex_cx = E.lerp(70.0, 22.0, 0.5 - 0.5 * math.cos(u * math.pi))
            vortex_spread = 15.0 * (1.0 - 0.4 * u)
            if u > 0.65:
                snow_img, hilt_px, tip_px = _draw_snow_kimono(cx=88, foot_y=236, facing=1, sway=sway, pose="calm")
                _composite_eroded_snow(canvas, snow_img, dissolve_amount=(1.0 - (u - 0.65) / 0.35) * 0.75, seed=210, pink_tint=0.45)

        if vortex_active and vortex_cx is not None:
            canvas.add_glow_radial(vortex_cx, 20.0, vortex_spread * 1.35, E.PAL["hot_pink"], strength=0.60, tint_bg=0.22)
            if 10 <= fi <= 14 or 28 <= fi <= 30:
                tx_trail = vortex_cx - 24 if fi <= 14 else vortex_cx + 24
                canvas.add_glow_segment(tx_trail, 20, vortex_cx, 20, 6.2, E.PAL["hot_pink"], strength=0.52, tint_bg=0.18)
                canvas.draw_bezier_slash(
                    (tx_trail, 22), ((tx_trail + vortex_cx) * 0.5, 14 if fi <= 14 else 25), (vortex_cx, 19),
                    color_outer=E.PAL["hot_pink"],
                    color_core=(255, 232, 248),
                    max_width=1.4,
                    progress=1.0,
                    tail=0.1,
                    glow=0.72,
                )
            for u_p, ox_s, oy_s, ph, ch_p, br in vortex_seeds:
                spin = fi * 0.68 + ph + u_p * 6.28
                px_v = vortex_cx + math.cos(spin) * vortex_spread * (0.45 + 0.55 * u_p) + ox_s * 0.7
                py_v = 20.0 + math.sin(spin * 1.3) * (8.5 + abs(oy_s) * 0.65)
                if 0 <= px_v < COLS and 0 <= py_v < ROWS:
                    col_v = E.PAL["white"] if br > 0.85 else (E.PAL["pink_soft"] if br > 0.52 else E.PAL["hot_pink"])
                    canvas.set_cell(int(px_v), int(py_v), ch_p, col_v, glow=0.86 if br > 0.65 else 0.50)

        if 0.0 <= glint_u <= 1.0:
            gx_g = E.lerp(hilt_cell[0], tip_cell[0], glint_u)
            gy_g = E.lerp(hilt_cell[1], tip_cell[1], glint_u)
            _draw_starburst(canvas, gx_g, gy_g, 2.0 + math.sin(glint_u * math.pi) * 6.8, E.PAL["hot_pink"], E.PAL["white"], diag=True, glow=0.98)
            if 0.18 <= glint_u <= 0.68:
                canvas.draw_line(hilt_cell[0], hilt_cell[1], tip_cell[0], tip_cell[1], E.PAL["white"], ch="-", glow=0.95, c_end=E.PAL["pink_soft"])

        for x0, y0, kx, ky, ph, ch_p, col_p in ambient_petals:
            px_a = (x0 - t_loop * COLS * kx + math.sin(t_loop * math.tau * 2 + ph) * 2.2) % COLS
            py_a = (y0 + t_loop * ROWS * ky) % ROWS
            ix_a, iy_a = int(px_a), int(py_a)
            if canvas.chars[iy_a, ix_a] in (32, ord("."), ord(":")):
                canvas.set_cell(ix_a, iy_a, ch_p, col_p, glow=0.30 if ch_p == "*" else 0.18)

        chrom = 1 if fi in (12, 21) else 0
        canvas.add_vhs_hud(
            fi,
            mode="PLAY",
            tape_label="BOSS // SNOW",
            accent=E.PAL["pink_soft"],
            rec_color=E.PAL["hot_pink"],
        )

        im = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.13,
            bloom_strength=0.68,
            bloom_radius=8.5,
            chromatic=chrom,
            vignette=0.28,
            frame_seed=fi,
        )
        frames.append(im)
        if fi == 21:
            keyframe_canvas = canvas.copy()
        if fi in (2, 12, 21):
            qa_frames.append(im)

    assert keyframe_canvas is not None
    meta = E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=168,
        tags=["snow", "boss", "sakura", "kimono", "katana", "teleport", "moon", "torii"],
    )
    return {"meta": meta, "qa": (f"12_snow_petals  (f=2, 12, 21 | {len(frames)}fr)", qa_frames)}


def main() -> None:
    print(f"Canvas: {COLS}x{ROWS}  FONT_SIZE={FONT_SIZE}  ASP={ASP:.4f}  RASTER={W_PX}x{H_PX}")
    results = [
        build_v_limo_chase(),
        build_headhunter_laser(),
        build_mr_kissyface_axe(),
        build_snow_petals(),
    ]
    _make_qa_strip([r["qa"] for r in results], QA_PATH)
    print(f"\nQA strip saved -> {QA_PATH}\n")
    for r in results:
        m = r["meta"]
        print(
            f"{m['id']:22s} | {m['title']:32s} | {m['frames']:2d}fr | "
            f"{m['duration_total_ms']:4d}ms | {m['width']}x{m['height']} | {m['size_kb']:6.1f} KB"
        )


if __name__ == "__main__":
    main()
