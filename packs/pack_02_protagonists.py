"""
Katana ZERO ASCII Pack 2 — Protagonists & Quiet Moments
-------------------------------------------------------
Exports 4 museum-grade CRT ASCII GIFs into d:\\New\\katana_zero_ascii:
  05_subject_zero_slash   - Subject Zero — Iaijutsu Dash
  06_fifteen_dragon_dash  - Fifteen — The Dragon Dash
  07_little_girl_dinos    - The Little Girl — Behemoth & Leviathan
  08_psychiatrist_office  - The Psychiatrist — Session

Run:
  python d:\\New\\katana_zero_ascii\\packs\\pack_02_protagonists.py
"""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Sequence

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = r"d:\New\katana_zero_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))  # 416 x 285 square-pixel true-proportion raster
PAL = E.PAL


def ease_out_cubic(t: float) -> float:
    t = E.clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t: float) -> float:
    t = E.clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_in_cubic(t: float) -> float:
    t = E.clamp01(t)
    return t * t * t


def cell_x(px: float) -> float:
    return px / 4.0


def cell_y(py: float) -> float:
    return py / (4.0 * ASP)


def new_layer() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def tapered_limb(
    dr: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    r0: float,
    r1: float,
    fill: tuple[int, int, int, int] | E.RGB,
    highlight: tuple[int, int, int, int] | E.RGB | None = None,
) -> None:
    """Draw a smooth rounded tapered limb/garment segment."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    rgba = fill if len(fill) == 4 else (*fill, 255)
    if dist < 1e-4:
        dr.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=rgba)
        return
    nx, ny = -dy / dist, dx / dist
    pts = [
        (x0 + nx * r0, y0 + ny * r0),
        (x1 + nx * r1, y1 + ny * r1),
        (x1 - nx * r1, y1 - ny * r1),
        (x0 - nx * r0, y0 - ny * r0),
    ]
    dr.polygon(pts, fill=rgba)
    dr.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=rgba)
    dr.ellipse((x1 - r1, y1 - r1, x1 + r1, y1 + r1), fill=rgba)
    if highlight is not None:
        hrgba = highlight if len(highlight) == 4 else (*highlight, 255)
        hx0, hy0 = x0 + nx * r0 * 0.45, y0 + ny * r0 * 0.45
        hx1, hy1 = x1 + nx * r1 * 0.45, y1 + ny * r1 * 0.45
        dr.line([(hx0, hy0), (hx1, hy1)], fill=hrgba, width=max(1, int(min(r0, r1) * 0.55)))


def draw_poly_shaded(
    dr: ImageDraw.ImageDraw,
    pts: Sequence[tuple[float, float]],
    fill: E.RGB,
    outline: E.RGB | None = None,
    width: int = 2,
    alpha: int = 255,
) -> None:
    dr.polygon(pts, fill=(*fill, alpha))
    if outline is not None:
        dr.line([*pts, pts[0]], fill=(*outline, alpha), width=width, joint="curve")


def apply_rim_light(
    img: Image.Image,
    rim_left: E.RGB | None = None,
    rim_right: E.RGB | None = None,
    rim_top: E.RGB | None = None,
    shift: int = 3,
    glow_behind: bool = False,
) -> Image.Image:
    """Apply crisp directional rim-light outlines around an RGBA character sprite."""
    alpha = img.getchannel("A")
    out = img.copy()

    def _edge_mask(dx: int, dy: int) -> Image.Image:
        shifted = ImageChops.offset(alpha, dx, dy)
        # Clear wrap-around border artifact
        dr_m = ImageDraw.Draw(shifted)
        if dx > 0:
            dr_m.rectangle((0, 0, dx, H_PX), fill=0)
        elif dx < 0:
            dr_m.rectangle((W_PX + dx, 0, W_PX, H_PX), fill=0)
        if dy > 0:
            dr_m.rectangle((0, 0, W_PX, dy), fill=0)
        elif dy < 0:
            dr_m.rectangle((0, H_PX + dy, W_PX, H_PX), fill=0)
        # Pixels inside silhouette whose neighbor in direction (-dx,-dy) was empty
        inv_shifted = ImageChops.invert(shifted)
        edge = ImageChops.multiply(alpha, inv_shifted)
        return edge

    if rim_left is not None:
        m = _edge_mask(shift, 0)
        rim = Image.new("RGBA", img.size, (*rim_left, 255))
        rim.putalpha(m)
        out = Image.alpha_composite(out, rim)

    if rim_right is not None:
        m = _edge_mask(-shift, 0)
        rim = Image.new("RGBA", img.size, (*rim_right, 255))
        rim.putalpha(m)
        out = Image.alpha_composite(out, rim)

    if rim_top is not None:
        m = _edge_mask(0, shift)
        rim = Image.new("RGBA", img.size, (*rim_top, 255))
        rim.putalpha(m)
        out = Image.alpha_composite(out, rim)

    if glow_behind:
        halo = img.filter(ImageFilter.GaussianBlur(radius=4))
        out = Image.alpha_composite(halo, out)

    return out


def make_ghost(img: Image.Image, tint: E.RGB, opacity: float = 0.55) -> Image.Image:
    """Turn an RGBA sprite into a translucent glowing neon ghost afterimage."""
    arr = np.asarray(img.convert("RGBA"), dtype=np.float32)
    a = arr[:, :, 3]
    lum = (0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]) / 255.0
    boost = np.clip(0.55 + lum * 0.65, 0.0, 1.0)
    out = np.zeros_like(arr)
    out[:, :, 0] = tint[0] * boost
    out[:, :, 1] = tint[1] * boost
    out[:, :, 2] = tint[2] * boost
    out[:, :, 3] = a * opacity
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGBA")


def draw_glint_star(
    canvas: E.AsciiCanvas,
    cx: float,
    cy: float,
    rx: int,
    ry: int,
    core_col: E.RGB = (255, 255, 255),
    ray_col: E.RGB = (255, 214, 96),
    glow: float = 0.9,
) -> None:
    """Crisp Katana ZERO 4-point crossflare glint in ASCII cell space."""
    ix, iy = int(round(cx)), int(round(cy))
    canvas.add_glow_radial(cx, cy, max(4.0, rx * 1.5), ray_col, strength=glow * 0.7, tint_bg=0.12)
    canvas.add_glow_radial(cx, cy, 3.0, core_col, strength=glow * 0.85, tint_bg=0.16)
    for dx in range(-rx, rx + 1):
        if dx == 0:
            continue
        t = 1.0 - abs(dx) / max(1, rx + 0.4)
        ch = "=" if t > 0.5 else "-"
        canvas.set_cell(ix + dx, iy, ch, E.lerp_rgb(ray_col, core_col, t), glow=glow * 0.65 * t)
    for dy in range(-ry, ry + 1):
        if dy == 0:
            continue
        t = 1.0 - abs(dy) / max(1, ry + 0.4)
        ch = "|" if t > 0.3 else "."
        canvas.set_cell(ix, iy + dy, ch, E.lerp_rgb(ray_col, core_col, t), glow=glow * 0.65 * t)
    # Subtle tiny diagonal sparkle tips
    if rx >= 3 and ry >= 2:
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ch = "\\" if sx == sy else "/"
            canvas.set_cell(ix + sx, iy + sy, ch, E.lerp_rgb(ray_col, core_col, 0.45), glow=glow * 0.45)
    canvas.set_cell(ix, iy, "*", core_col, glow=min(1.0, glow * 1.15))


def draw_speed_lines(
    canvas: E.AsciiCanvas,
    y0: int,
    y1: int,
    x0: int,
    x1: int,
    count: int,
    color_a: E.RGB,
    color_b: E.RGB,
    seed: int,
    glow: float = 0.55,
) -> None:
    rng = random.Random(seed)
    for _ in range(count):
        yy = rng.randint(y0, y1)
        xa = rng.randint(x0, max(x0, x1 - 12))
        ln = rng.randint(6, 26)
        xb = min(x1, xa + ln)
        col = E.lerp_rgb(color_a, color_b, rng.random())
        ch = rng.choice(("=", "-", "-", "~"))
        for x in range(xa, xb):
            fade = math.sin((x - xa) / max(1, xb - xa) * math.pi)
            if fade > 0.12:
                canvas.set_cell(x, yy, ch, E.scale_rgb(col, 0.45 + 0.55 * fade), glow=glow * fade)


# ===========================================================================
# PIECE 1: 05_subject_zero_slash — Subject Zero — Iaijutsu Dash
# ===========================================================================
def _draw_zero_sprite(
    bx: float,
    by: float,
    pose: str = "crouch",
    t: float = 0.0,
    facing: int = 1,
    rim_left: E.RGB = (0, 240, 255),
    rim_right: E.RGB = (255, 62, 152),
    scale: float = 1.0,
) -> Image.Image:
    """
    Lore-accurate Subject Zero:
      - Long black hair tied in samurai ponytail with YELLOW hairband
      - Apricot skin (face + bare shoulder on opposite side)
      - BLACK one-sleeved kimono/bathrobe with GOLD trim
      - Black hakama pants, brown sandals
      - Sleek silver-white steel katana with gold guard
    (bx, by) is feet-center anchor on the wet dojo-alley floor.
    """
    img, dr = new_layer()
    f = facing
    s = scale

    def P(dx: float, dy: float) -> tuple[float, float]:
        return (bx + dx * f * s, by + dy * s)

    # Pose joint parameters (local coords relative to feet anchor, facing right)
    if pose == "crouch":
        bob = math.sin(t * 2.0 * math.pi) * 2.0
        hip = (-12, -52 + bob)
        shoulder = (14, -92 + bob)
        head = (26, -118 + bob)
        foot_l = (-40, -4)
        knee_l = (-18, -28 + bob * 0.4)
        foot_r = (36, -4)
        knee_r = (32, -32 + bob * 0.4)
        scab_tail = (-66, -44 + bob)
        scab_tip = (22, -62 + bob)
        hilt_end = (48, -68 + bob)
        blade_tip = None
        hair_wave = math.sin(t * 2.0 * math.pi - 0.5) * 6.0
        sleeve_billow = -52 + math.sin(t * 2.0 * math.pi) * 5.0
    elif pose == "dash":
        hip = (-14, -58)
        shoulder = (28, -94)
        head = (46, -116)
        foot_l = (-62, -12)
        knee_l = (-30, -34)
        foot_r = (28, -8)
        knee_r = (32, -36)
        scab_tail = (-80, -48)
        scab_tip = (2, -64)
        hilt_end = (52, -74)
        blade_tip = (100, -82)
        hair_wave = -16.0
        sleeve_billow = -74.0
    elif pose == "slash":
        # Ultra-dynamic low wide follow-through lunge facing right
        bob = math.sin(t * math.pi) * 2.0
        hip = (-10, -56 + bob)
        shoulder = (20, -100 + bob)
        head = (28, -128 + bob)
        foot_l = (-54, -4)
        knee_l = (-26, -32)
        foot_r = (46, -4)
        knee_r = (38, -32)
        scab_tail = (-66, -50)
        scab_tip = (0, -60)
        # Extended katana reaching cleanly toward the massive right-side slash!
        hilt_end = (52, -92 + bob)
        blade_tip = (128, -112 + bob)
        hair_wave = -14.0 + math.sin(t * 2.5) * 5.0
        sleeve_billow = -76.0
    elif pose == "settle":
        bob = math.sin(t * 2.0 * math.pi) * 1.5
        hip = (-2, -64 + bob)
        shoulder = (4, -112 + bob)
        head = (10, -140 + bob)
        foot_l = (-24, -4)
        knee_l = (-14, -34)
        foot_r = (24, -4)
        knee_r = (18, -34)
        scab_tail = (-56, -54 + bob)
        scab_tip = (14, -64 + bob)
        pull = E.clamp01(t)
        hilt_end = (E.lerp(46, 28, pull), -68 + bob)
        blade_tip = (E.lerp(114, 16, pull), -76 + bob) if pull < 0.85 else None
        hair_wave = math.sin(t * 2.0 * math.pi) * 5.0
        sleeve_billow = -34.0
    else:
        raise ValueError(pose)

    robe_dark = (52, 46, 76)
    robe_mid = (84, 76, 120)
    robe_shade = (34, 28, 52)
    hakama_dark = (42, 38, 66)
    hakama_mid = (72, 64, 104)
    gold = PAL["gold"]
    gold_dim = (206, 152, 46)
    skin = PAL["skin"]
    skin_shade = PAL["skin_shade"]
    sandal = (156, 98, 58)
    hair_col = (44, 38, 66)
    hair_hi = (98, 92, 148)
    steel_hi = (246, 250, 255)
    steel_mid = (176, 196, 224)

    # 1. Back hakama leg + brown sandal
    tapered_limb(dr, P(*hip), P(*knee_l), 17 * s, 13 * s, hakama_dark, hakama_mid)
    tapered_limb(dr, P(*knee_l), P(foot_l[0], foot_l[1] - 7), 15 * s, 10 * s, hakama_dark, hakama_mid)
    dr.rounded_rectangle((P(foot_l[0] - 8, foot_l[1] - 9)[0], P(foot_l[0] - 8, foot_l[1] - 9)[1],
                          P(foot_l[0] + 10, foot_l[1] - 1)[0], P(foot_l[0] + 10, foot_l[1] - 1)[1]),
                         radius=3, fill=(*skin_shade, 255))
    dr.rounded_rectangle((P(foot_l[0] - 10, foot_l[1] - 3)[0], P(foot_l[0] - 10, foot_l[1] - 3)[1],
                          P(foot_l[0] + 14, foot_l[1] + 3)[0], P(foot_l[0] + 14, foot_l[1] + 3)[1]),
                         radius=2, fill=(*sandal, 255))

    # 2. Scabbard (saya) tucked at waist
    dr.line([P(*scab_tail), P(*scab_tip)], fill=(44, 36, 66, 255), width=max(4, int(6 * s)))
    dr.line([P(*scab_tail), P(*scab_tip)], fill=(138, 128, 172, 255), width=2)
    dr.ellipse((P(*scab_tip)[0] - 4, P(*scab_tip)[1] - 4, P(*scab_tip)[0] + 4, P(*scab_tip)[1] + 4), fill=(*gold, 255))

    # 3. Flowing long black samurai ponytail arching dramatically with clean silhouette gap!
    tie = P(head[0] - 14, head[1] - 6)
    if pose in ("dash", "slash"):
        tail_pts = [
            tie,
            P(head[0] - 42, head[1] - 18 + hair_wave * 0.25),
            P(head[0] - 84, head[1] - 14 + hair_wave * 0.5),
            P(head[0] - 116, head[1] - 2 + hair_wave * 0.6),
            P(head[0] - 80, head[1] + 4 + hair_wave * 0.4),
            P(head[0] - 36, head[1] - 2),
        ]
    else:
        tail_pts = [
            tie,
            P(head[0] - 32, head[1] - 16 + hair_wave * 0.25),
            P(head[0] - 58, head[1] + 2 + hair_wave * 0.55),
            P(head[0] - 70, head[1] + 30 + hair_wave),
            P(head[0] - 50, head[1] + 22 + hair_wave * 0.7),
            P(head[0] - 30, head[1] + 0),
        ]
    draw_poly_shaded(dr, tail_pts, hair_col, hair_hi, width=2)

    # 4. Wide flowing one-sleeved kimono cape/sleeve billowing lower behind waist
    sleeve_pts = [
        P(shoulder[0] - 10, shoulder[1] + 2),
        P(shoulder[0] + sleeve_billow, shoulder[1] + 22),
        P(hip[0] + sleeve_billow * 0.85, hip[1] + 18),
        P(hip[0] - 8, hip[1] + 6),
    ]
    draw_poly_shaded(dr, sleeve_pts, robe_dark, robe_mid, width=2)
    # Bold GOLD trim along kimono sleeve cuff!
    dr.line([sleeve_pts[1], sleeve_pts[2]], fill=(*gold, 255), width=max(4, int(5 * s)))
    dr.line([sleeve_pts[2], sleeve_pts[3]], fill=(*gold_dim, 255), width=3)

    # 5. Front hakama leg + brown sandal
    tapered_limb(dr, P(*hip), P(*knee_r), 18 * s, 14 * s, hakama_mid, (94, 88, 134))
    tapered_limb(dr, P(*knee_r), P(foot_r[0], foot_r[1] - 7), 16 * s, 11 * s, hakama_dark, hakama_mid)
    dr.rounded_rectangle((P(foot_r[0] - 8, foot_r[1] - 9)[0], P(foot_r[0] - 8, foot_r[1] - 9)[1],
                          P(foot_r[0] + 11, foot_r[1] - 1)[0], P(foot_r[0] + 11, foot_r[1] - 1)[1]),
                         radius=3, fill=(*skin, 255))
    dr.rounded_rectangle((P(foot_r[0] - 10, foot_r[1] - 3)[0], P(foot_r[0] - 10, foot_r[1] - 3)[1],
                          P(foot_r[0] + 16, foot_r[1] + 3)[0], P(foot_r[0] + 16, foot_r[1] + 3)[1]),
                         radius=2, fill=(*sandal, 255))

    # 6. Torso — BLACK one-sleeved kimono with GOLD trim & bare apricot shoulder!
    torso_pts = [
        P(shoulder[0] - 14, shoulder[1] - 4),
        P(shoulder[0] + 16, shoulder[1] - 2),
        P(hip[0] + 15, hip[1] + 8),
        P(hip[0] - 16, hip[1] + 8),
    ]
    draw_poly_shaded(dr, torso_pts, robe_dark, robe_mid, width=2)
    # Prominent bare apricot shoulder & upper chest!
    bare_sh = P(shoulder[0] + 10, shoulder[1] + 4)
    dr.ellipse((bare_sh[0] - 12 * s, bare_sh[1] - 11 * s, bare_sh[0] + 12 * s, bare_sh[1] + 11 * s), fill=(*skin, 255))
    # Draped robe collar slipping diagonally with bold GOLD trim!
    collar_p0 = P(shoulder[0] - 10, shoulder[1] - 4)
    collar_p1 = P(hip[0] + 10, hip[1] + 2)
    dr.polygon([
        collar_p0,
        P(shoulder[0] + 2, shoulder[1] + 12),
        P(hip[0] + 14, hip[1] + 2),
        P(hip[0] - 12, hip[1] + 2),
    ], fill=(*robe_mid, 255))
    dr.polygon([
        P(shoulder[0] - 2, shoulder[1] - 6),
        P(shoulder[0] + 14, shoulder[1] - 2),
        P(shoulder[0] + 5, shoulder[1] + 22),
    ], fill=(*skin, 255))
    dr.line([collar_p0, P(shoulder[0] + 4, shoulder[1] + 20), collar_p1], fill=(*gold, 255), width=max(4, int(5 * s)))
    # Bold GOLD waist obi sash
    dr.line([P(hip[0] - 17, hip[1] - 1), P(hip[0] + 17, hip[1] - 1)], fill=(*gold, 255), width=max(5, int(6 * s)))
    dr.line([P(hip[0] - 17, hip[1] + 6), P(hip[0] + 17, hip[1] + 6)], fill=(*robe_shade, 255), width=3)

    # 7. Head, apricot face, black samurai hair, BRIGHT YELLOW hairband
    hx, hy = P(*head)
    tapered_limb(dr, P(shoulder[0] + 3, shoulder[1] - 4), P(head[0] - 2, head[1] + 9), 7 * s, 6 * s, skin_shade, skin)
    dr.ellipse((hx - 14 * s, hy - 14 * s, hx + 15 * s, hy + 14 * s), fill=(*skin, 255))
    hair_pts = [
        P(head[0] - 16, head[1] + 4),
        P(head[0] - 18, head[1] - 10),
        P(head[0] - 8, head[1] - 20),
        P(head[0] + 8, head[1] - 19),
        P(head[0] + 18, head[1] - 9),
        P(head[0] + 13, head[1] - 3),
        P(head[0] + 4, head[1] - 7),
        P(head[0] - 4, head[1] + 2),
    ]
    draw_poly_shaded(dr, hair_pts, hair_col, hair_hi, width=2)
    # BIG unmistakable YELLOW hairband tying the ponytail!
    dr.ellipse((tie[0] - 8 * s, tie[1] - 8 * s, tie[0] + 8 * s, tie[1] + 8 * s), fill=(*gold, 255))
    # Focused white eye glint
    ex, ey = P(head[0] + 7, head[1] - 1)
    dr.line([(ex - 3, ey), (ex + 5, ey - 1)], fill=(255, 255, 255, 255), width=3)

    # 8. Bare apricot weapon arm reaching cleanly to hilt
    hand_pos = (
        (scab_tip[0] + hilt_end[0]) * 0.5,
        (scab_tip[1] + hilt_end[1]) * 0.5,
    ) if pose != "slash" else (hilt_end[0] - 8, hilt_end[1] + 4)
    elbow = (
        (shoulder[0] + 10 + hand_pos[0]) * 0.5 - (6 if pose == "slash" else 4),
        (shoulder[1] + 2 + hand_pos[1]) * 0.5 + (8 if pose != "slash" else 10),
    )
    tapered_limb(dr, P(shoulder[0] + 10, shoulder[1] + 2), P(*elbow), 8 * s, 6.5 * s, skin, (250, 206, 174))
    tapered_limb(dr, P(*elbow), P(*hand_pos), 6.5 * s, 5.5 * s, skin, (250, 206, 174))

    # 9. Sleek silver-white katana blade + GOLD tsuba guard + dark hilt
    if blade_tip is not None:
        dr.line([P(*scab_tip if pose != "slash" else hilt_end), P(*blade_tip)],
                fill=(*steel_mid, 255), width=max(5, int(7 * s)))
        dr.line([P(*scab_tip if pose != "slash" else hilt_end), P(*blade_tip)],
                fill=(*steel_hi, 255), width=max(2, int(3 * s)))
    hilt_base = P(*scab_tip) if pose != "slash" else P(hilt_end[0] - 18, hilt_end[1] + 8)
    hilt_end_p = P(*hilt_end)
    dr.line([hilt_base, hilt_end_p], fill=(42, 34, 58, 255), width=max(4, int(5 * s)))
    dr.line([hilt_base, hilt_end_p], fill=(160, 148, 178, 255), width=1)
    gx, gy = P(*scab_tip) if pose != "slash" else P(hilt_end[0] - 2, hilt_end[1] + 1)
    dr.ellipse((gx - 6 * s, gy - 7 * s, gx + 6 * s, gy + 7 * s), fill=(*gold, 255))

    return apply_rim_light(img, rim_left=rim_left, rim_right=rim_right, rim_top=None, shift=2)


def _draw_dojo_alley_bg(canvas: E.AsciiCanvas, frame_idx: int, flash: float = 0.0) -> None:
    """Midnight plum dojo-alley stage with distant neon pillars, rain & wet reflections."""
    sky_top = E.lerp_rgb((8, 4, 20), (48, 12, 32), flash * 0.65)
    sky_bot = E.lerp_rgb((28, 10, 44), (92, 18, 42), flash * 0.6)
    canvas.fill_gradient_v(sky_top, sky_bot, 0, 29)
    # Wet alley floor
    canvas.fill_gradient_v((16, 12, 32), (8, 6, 18), 29, ROWS)

    # Distant neon pillars & dark rooftops (pure ASCII architectural backdrop)
    pillars = [
        (8, 5, 13, 28, PAL["cyan"], "KAZ"),
        (24, 9, 28, 28, PAL["magenta"], "001"),
        (48, 4, 53, 28, PAL["purple"], "NWM"),
        (72, 7, 77, 28, PAL["cyan_soft"], "DRG"),
        (90, 5, 95, 28, PAL["crimson"], "ZER"),
    ]
    for x0, y0, x1, y1, col, label in pillars:
        dim_col = E.scale_rgb(col, 0.22)
        canvas.fill_rect(x0, y0, x1, y1, "|", E.scale_rgb(col, 0.16), (14, 8, 28))
        # Bright vertical neon strip edge
        strip_x = x1 if x0 < 50 else x0
        pulse = 0.72 + 0.28 * math.sin(frame_idx * 0.25 + x0)
        for yy in range(y0 + 2, y1 - 3):
            canvas.set_cell(strip_x, yy, "|", E.scale_rgb(col, 0.85 * pulse), glow=0.45 * pulse)
        # Subtle vertical neon sign glyphs
        for i, ch in enumerate(label):
            if y0 + 4 + i * 2 < y1 - 3:
                canvas.set_cell(x0 + 2, y0 + 4 + i * 2, ch, E.scale_rgb(col, 0.68 * pulse), glow=0.35 * pulse)
        # Neon reflection band on wet floor!
        canvas.add_glow_radial(strip_x, 31, 10, col, strength=0.32 * pulse, tint_bg=0.22)
        for ry in range(30, 36):
            spread = ry - 29
            fade = (1.0 - (ry - 30) / 6.5) * 0.6 * pulse
            shimmer = int(math.sin(frame_idx * 0.8 + ry * 1.9 + x0) * 1.4)
            for dx in range(-spread, spread + 1):
                if (dx + ry + frame_idx) % 2 == 0:
                    canvas.set_cell(strip_x + dx + shimmer, ry, "~" if dx % 2 == 0 else "-",
                                    E.scale_rgb(col, fade), glow=0.16 * fade)

    # Horizon curb & wet reflection streaks
    for x in range(COLS):
        canvas.set_cell(x, 29, "=" if x % 3 else "_", (64, 58, 96), glow=0.08)
    # Soft ambient cyan & magenta wash across sky
    canvas.add_glow_radial(22, 16, 26, PAL["cyan"], strength=0.20, tint_bg=0.10)
    canvas.add_glow_radial(82, 15, 28, PAL["magenta"], strength=0.20, tint_bg=0.10)

    # Atmospheric rain behind Zero
    canvas.add_rain(frame_idx, count=78, color=(96, 178, 240), wind=0.38, speed=2.6, ch="/", seed=105, glow=0.16,
                    clip_rect=(0, 0, COLS - 1, 29))
    # Subtle rain splash droplets on wet ground
    rng = random.Random(frame_idx * 37 + 9)
    for _ in range(18):
        sx = rng.randint(4, COLS - 5)
        canvas.set_cell(sx, 29, rng.choice((".", "'", "`")), (152, 224, 255), glow=0.22)


def build_subject_zero_slash() -> dict:
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    total = 32
    floor_y = 236.0

    for i in range(total):
        c = E.AsciiCanvas(COLS, ROWS, bg=PAL["void"], aspect=ASP)
        chromatic = 0
        vhs_tear = 0.0
        flash = 0.0
        bloom = 0.72
        tint_rgb = None
        tint_alpha = 0.0

        # Motion phases:
        # 0..6   crouch anticipation + hilt glint build
        # 7..10  explosive dash left->right with 3 cyan/magenta ghosts
        # 11     whip slash emerging
        # 12..13 HIT-STOP HUGE sweeping crimson-white slash!
        # 14..21 follow-through & flying red spark embers
        # 22..28 calm settle & metallic sheath glint
        # 29..31 Chronos micro-rewind step back to left crouch (seamless loop!)
        if i <= 6:
            dur = 95 if i < 4 else 85
            bx = 104.0
            pose = "crouch"
            t = i / 6.0
        elif i <= 10:
            dur = [40, 35, 35, 45][i - 7]
            p = ease_out_cubic((i - 6) / 4.0)
            bx = E.lerp(104.0, 192.0, p)
            pose = "dash"
            t = (i - 7) / 3.0
            chromatic = 1
        elif i == 11:
            dur = 45
            bx = 196.0
            pose = "slash"
            t = 0.15
            flash = 0.32
            chromatic = 2
        elif i in (12, 13):
            dur = 180 if i == 12 else 110
            bx = 196.0 + (2.5 if i == 12 else -1.5)
            pose = "slash"
            t = 0.55 if i == 12 else 0.78
            flash = 0.85 if i == 12 else 0.42
            chromatic = 3 if i == 12 else 2
            bloom = 0.90
            tint_rgb = PAL["crimson"]
            tint_alpha = 0.07 if i == 12 else 0.03
        elif i <= 21:
            dur = 72
            bx = 196.0
            pose = "slash" if i <= 16 else "settle"
            t = (i - 14) / 7.0 if i <= 16 else (i - 17) / 11.0
        elif i <= 28:
            dur = 86 if i not in (25, 26) else 105
            bx = 196.0
            pose = "settle"
            t = (i - 17) / 11.0
        else:
            dur = 62
            p = ease_in_out((i - 28) / 3.0)
            bx = E.lerp(196.0, 104.0, p)
            pose = "crouch"
            t = 0.0
            chromatic = 2
            vhs_tear = 0.20 if i == 30 else 0.10
            tint_rgb = PAL["cyan"]
            tint_alpha = 0.06

        _draw_dojo_alley_bg(c, i, flash=flash)

        # Ground wet crimson/cyan glow under Zero
        glow_col = PAL["crimson"] if 11 <= i <= 18 else PAL["cyan"]
        c.add_glow_radial(cell_x(bx), 31, 16, glow_col, strength=0.32 + flash * 0.35, tint_bg=0.20)

        # Ghost afterimages during explosive dash (f7..f11) and rewind snap (f29..f31)
        if 7 <= i <= 11:
            ghost_tints = [PAL["cyan"], PAL["violet"], PAL["magenta"]]
            for gi, gtint in enumerate(ghost_tints):
                g_bx = bx - (gi + 1) * (34.0 if i < 11 else 26.0)
                if g_bx < 28:
                    continue
                g_sprite = _draw_zero_sprite(g_bx, floor_y, pose="dash", t=0.5, rim_left=gtint, rim_right=gtint)
                g_img = make_ghost(g_sprite, gtint, opacity=0.50 - gi * 0.12)
                c.composite_raster_ascii(g_img, ramp=E.RAMP_SIMPLE, edge_chars=False,
                                         glow_thresh=0.45, glow_scale=0.45, bg_mix=0.06)
            draw_speed_lines(c, 13, 27, max(2, int(cell_x(bx - 135))), min(COLS - 2, int(cell_x(bx + 18))),
                             count=18, color_a=PAL["cyan"], color_b=PAL["magenta"], seed=i * 53, glow=0.62)
        elif i >= 29:
            g_sprite = _draw_zero_sprite(bx + 32, floor_y, pose="crouch", t=0.0, rim_left=PAL["cyan"], rim_right=PAL["magenta"])
            c.composite_raster_ascii(make_ghost(g_sprite, PAL["cyan"], opacity=0.36),
                                     ramp=E.RAMP_SIMPLE, edge_chars=False, glow_thresh=0.45, glow_scale=0.4, bg_mix=0.06)

        # Composite Subject Zero foreground sprite! (clean solid ASCII body, crisp silhouette)
        z_rim_l = PAL["cyan"] if i < 11 or i > 17 else PAL["cyan_soft"]
        z_rim_r = PAL["white"] if i in (12, 13) else (PAL["crimson"] if 11 <= i <= 17 else PAL["magenta"])
        sprite = _draw_zero_sprite(bx, floor_y, pose=pose, t=t, rim_left=z_rim_l, rim_right=z_rim_r, scale=1.08)
        c.composite_raster_ascii(
            sprite,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.36,
            alpha_thresh=0.14,
            lum_floor=0.04,
            glow_thresh=0.62,
            glow_scale=0.58,
            bg_mix=0.50,
        )

        # Hilt charge glint in anticipation crouch (f4..f6)
        if 4 <= i <= 6:
            gx, gy = cell_x(bx + 22), cell_y(floor_y - 68)
            rad = 2 + (i - 3)
            draw_glint_star(c, gx, gy, rad + 1, max(1, rad - 1), PAL["white"], PAL["gold"], glow=0.95)

        # HUGE sweeping crimson-and-white curved katana slash across the RIGHT side (clear of Zero's silhouette!)
        if 11 <= i <= 19:
            if i == 11:
                prog, tail, w_max = 0.72, 0.0, 2.2
            elif i in (12, 13):
                prog, tail, w_max = 1.0, 0.0, 3.2 if i == 12 else 2.7
            else:
                fade_u = (i - 13) / 6.0
                prog, tail, w_max = 1.0, ease_in_cubic(fade_u) * 0.92, max(0.8, 2.6 * (1.0 - fade_u * 0.72))

            p0, p1, p2 = (54, 28), (102, 18), (66, 3)
            # Crimson glow halo under right-side arc
            c.add_glow_segment(56, 27, 94, 17, radius=7.5, color=PAL["crimson"], strength=0.62 * (1.0 - tail * 0.7), tint_bg=0.20)
            c.add_glow_segment(94, 17, 66, 4, radius=6.8, color=PAL["crimson"], strength=0.58 * (1.0 - tail * 0.7), tint_bg=0.18)
            # Outer fiery magenta-crimson crescent
            c.draw_bezier_slash(p0, p1, p2, PAL["crimson"], PAL["hot_pink"], max_width=w_max,
                                progress=prog, tail=tail, glow=0.88, samples=220)
            # Inner razor white core crescent
            c.draw_bezier_slash((57, 27), (98, 17), (67, 4), PAL["red_neon"], PAL["white"], max_width=max(0.5, w_max * 0.54),
                                progress=prog, tail=min(0.95, tail + 0.05), glow=0.95, samples=200)
            # Dramatic echoing secondary diagonal cut streak
            if 12 <= i <= 17:
                cut_fade = 1.0 if i <= 13 else max(0.15, 1.0 - (i - 13) / 5.0)
                c.add_glow_segment(58, 23, 102, 7, radius=3.8, color=PAL["red_neon"], strength=0.65 * cut_fade, tint_bg=0.12)
                c.draw_line(58, 23, 102, 7, E.scale_rgb(PAL["crimson"], cut_fade),
                            ch="/", c_end=E.scale_rgb(PAL["white"], cut_fade), glow=0.90 * cut_fade, thickness=1)
            # Impact radial flash burst right at peak strike (f12..f13)!
            if i in (12, 13):
                c.add_glow_radial(86, 14, 18 if i == 12 else 14, PAL["white"],
                                  strength=0.55 if i == 12 else 0.28, tint_bg=0.18 if i == 12 else 0.06)
                draw_glint_star(c, 86, 14, 7 if i == 12 else 5, 3 if i == 12 else 2,
                                PAL["white"], PAL["crimson"], glow=0.95)

        # Flying red spark embers bursting across right side (f12..f23)
        if 12 <= i <= 23:
            dt = i - 12
            rng_s = random.Random(777)
            for si in range(28):
                ang = rng_s.uniform(-2.6, 0.7)
                spd = rng_s.uniform(2.2, 7.2)
                ox = 72 + rng_s.uniform(-16, 16)
                oy = 16 + rng_s.uniform(-6, 8)
                sx = ox + math.cos(ang) * spd * (dt + 0.5)
                sy = oy + math.sin(ang) * spd * (dt + 0.5) * 0.55 + 0.12 * dt * dt
                life = max(0.0, 1.0 - dt / rng_s.uniform(7.5, 13.0))
                if life <= 0.08:
                    continue
                col = PAL["gold"] if si % 4 == 0 else (PAL["white"] if life > 0.75 else PAL["red_neon"])
                ch = rng_s.choice(("*", "'", ".", "/"))
                c.set_cell(int(round(sx)), int(round(sy)), ch, E.scale_rgb(col, life), glow=0.85 * life)

        # Calm crisp metallic sheath glint (`*`) at f25..f26!
        if i in (25, 26):
            gx, gy = cell_x(bx + 10), cell_y(floor_y - 66)
            draw_glint_star(c, gx, gy, 5 if i == 25 else 3, 2 if i == 25 else 1,
                            PAL["white"], PAL["cyan_soft"], glow=1.0 if i == 25 else 0.7)

        # Sparse foreground rain droplets for depth
        c.add_rain(i + 11, count=14, color=(150, 220, 255), wind=0.38, speed=3.5, ch=",", seed=409, glow=0.14)

        # Clean VHS HUD
        hud_mode = "REW" if i >= 29 else ("PAUSE" if i == 12 else "PLAY")
        hud_col = PAL["cyan"] if i >= 29 else (PAL["white"] if i == 12 else PAL["pink_soft"])
        c.add_vhs_hud(i, mode=hud_mode, tape_label="SUBJECT ZERO // IAIJUTSU", accent=hud_col, border=True)

        if i == 12:
            keyframe_canvas = c.copy()

        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.13,
            bloom_strength=bloom,
            bloom_radius=9.0,
            chromatic=chromatic,
            vignette=0.28,
            vhs_tear=vhs_tear,
            frame_seed=i,
            tint_rgb=tint_rgb,
            tint_alpha=tint_alpha,
        ))
        durs.append(dur)

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        "05_subject_zero_slash",
        "Subject Zero — Iaijutsu Dash",
        "Characters",
        "Lore-accurate Subject Zero unleashes a crouched iaijutsu draw into a multi-ghost neon dash and massive crimson-white curved katana slash.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["zero", "subject-zero", "katana", "slash", "iaijutsu", "dash"],
    )


# ===========================================================================
# PIECE 2: 06_fifteen_dragon_dash — Fifteen — The Dragon Dash
# ===========================================================================
def _draw_fifteen_sprite(
    bx: float,
    by: float,
    pose: str = "ready",
    t: float = 0.0,
    rim_left: E.RGB = (255, 208, 64),
    rim_right: E.RGB = (255, 58, 92),
    scale: float = 1.0,
) -> Image.Image:
    """
    Lore-accurate Fifteen ("The Dragon"):
      - Tall slim man
      - Long BLONDE waist-length ponytail flowing dynamically behind
      - Unbuttoned BLACK business suit over crisp WHITE shirt, dark trousers
      - Custom katana: WHITE handle, RASPBERRY guard, TWO-TONE YELLOW & CRIMSON blade!
    """
    img, dr = new_layer()
    s = scale

    def P(dx: float, dy: float) -> tuple[float, float]:
        return (bx + dx * s, by + dy * s)

    suit_dark = (40, 38, 56)
    suit_mid = (66, 62, 88)
    shirt_white = (242, 246, 255)
    shirt_shade = (182, 194, 222)
    skin = (238, 196, 166)
    blonde = PAL["blonde"]
    blonde_shade = (188, 142, 48)
    raspberry = (224, 34, 108)
    blade_yellow = (255, 224, 62)
    blade_crimson = (238, 28, 62)

    if pose == "ready":
        bob = math.sin(t * 2.0 * math.pi) * 1.5
        hip = (0, -76 + bob)
        shoulder = (2, -134 + bob)
        head = (5, -162 + bob)
        foot_l, knee_l = (-14, -4), (-8, -40)
        foot_r, knee_r = (16, -4), (11, -40)
        coat_flare = -20 - math.sin(t * 2.0 * math.pi) * 5.0
        hair_sway = math.sin(t * 2.0 * math.pi - 0.6) * 8.0
        # Diagonal blade held boldly forward-upward clear of first enemy!
        hilt_a = (-6, -98 + bob)
        guard_p = (14, -106 + bob)
        tip_p = (88, -124 + bob)
    elif pose == "dash":
        hip = (-6, -74)
        shoulder = (28, -126)
        head = (46, -150)
        foot_l, knee_l = (-48, -12), (-20, -44)
        foot_r, knee_r = (26, -6), (18, -38)
        coat_flare = -70.0
        hair_sway = -28.0
        hilt_a = (4, -104)
        guard_p = (-14, -108)
        tip_p = (-90, -114)
    elif pose == "after":
        bob = math.sin(t * 2.0 * math.pi) * 1.2
        hip = (0, -76 + bob)
        shoulder = (4, -134 + bob)
        head = (8, -162 + bob)
        foot_l, knee_l = (-18, -4), (-10, -40)
        foot_r, knee_r = (18, -4), (12, -40)
        coat_flare = E.lerp(-58.0, -16.0, ease_out_cubic(E.clamp01(t)))
        hair_sway = E.lerp(-22.0, 6.0, ease_out_cubic(E.clamp01(t)))
        hilt_a = (16, -98 + bob)
        guard_p = (2, -92 + bob)
        tip_p = (-72, -62 + bob)
    else:
        raise ValueError(pose)

    # 1. Flowing LONG BLONDE waist-length ponytail curving cleanly behind with gap!
    tie = P(head[0] - 12, head[1] - 4)
    if pose == "dash":
        hair_pts = [
            tie,
            P(head[0] - 38, head[1] - 10),
            P(head[0] - 88, head[1] - 6),
            P(head[0] - 128, head[1] + 4),
            P(head[0] - 90, head[1] + 16),
            P(head[0] - 32, head[1] + 8),
        ]
    else:
        hair_pts = [
            tie,
            P(head[0] - 28, head[1] + 0),
            P(head[0] - 42 + hair_sway * 0.4, head[1] + 34),
            P(head[0] - 44 + hair_sway, head[1] + 82),
            P(head[0] - 30 + hair_sway * 0.85, head[1] + 92),
            P(head[0] - 22 + hair_sway * 0.5, head[1] + 54),
            P(head[0] - 18, head[1] + 12),
        ]
    draw_poly_shaded(dr, hair_pts, blonde, blonde_shade, width=2)
    dr.line([hair_pts[0], hair_pts[1], hair_pts[2], hair_pts[3]], fill=(255, 245, 178, 255), width=2)

    # 2. Billowing unbuttoned black business suit coat tails
    tail_pts = [
        P(shoulder[0] - 14, shoulder[1] + 8),
        P(hip[0] + coat_flare, hip[1] + 28),
        P(hip[0] + coat_flare * 0.35, hip[1] + 38),
        P(hip[0] + 6, hip[1] + 24),
        P(hip[0] + 12, hip[1] + 2),
    ]
    draw_poly_shaded(dr, tail_pts, suit_dark, suit_mid, width=2)

    # 3. Slim dark suit trousers + dress shoes
    tapered_limb(dr, P(*hip), P(*knee_l), 10 * s, 8 * s, suit_dark, suit_mid)
    tapered_limb(dr, P(*knee_l), P(foot_l[0], foot_l[1] - 5), 8 * s, 6 * s, suit_dark, suit_mid)
    dr.rounded_rectangle((P(foot_l[0] - 6, foot_l[1] - 6)[0], P(foot_l[0] - 6, foot_l[1] - 6)[1],
                          P(foot_l[0] + 12, foot_l[1] + 2)[0], P(foot_l[0] + 12, foot_l[1] + 2)[1]),
                         radius=2, fill=(58, 54, 78, 255))

    tapered_limb(dr, P(*hip), P(*knee_r), 11 * s, 8.5 * s, suit_mid, (92, 88, 122))
    tapered_limb(dr, P(*knee_r), P(foot_r[0], foot_r[1] - 5), 8.5 * s, 6.5 * s, suit_dark, suit_mid)
    dr.rounded_rectangle((P(foot_r[0] - 6, foot_r[1] - 6)[0], P(foot_r[0] - 6, foot_r[1] - 6)[1],
                          P(foot_r[0] + 14, foot_r[1] + 2)[0], P(foot_r[0] + 14, foot_r[1] + 2)[1]),
                         radius=2, fill=(68, 62, 92, 255))

    # 4. Crisp WHITE shirt torso framed by unbuttoned BLACK suit lapels!
    shirt_pts = [
        P(shoulder[0] - 11, shoulder[1] - 2),
        P(shoulder[0] + 13, shoulder[1] - 2),
        P(hip[0] + 10, hip[1] + 2),
        P(hip[0] - 10, hip[1] + 2),
    ]
    draw_poly_shaded(dr, shirt_pts, shirt_white, shirt_shade, width=1)
    # Dark belt buckle strip
    dr.line([P(hip[0] - 11, hip[1] + 2), P(hip[0] + 11, hip[1] + 2)], fill=(38, 36, 52, 255), width=4)
    # Unbuttoned jacket left panel
    draw_poly_shaded(dr, [
        P(shoulder[0] - 17, shoulder[1] - 2),
        P(shoulder[0] - 6, shoulder[1] - 2),
        P(shoulder[0] - 2, shoulder[1] + 24),
        P(hip[0] - 4, hip[1] + 26),
        P(hip[0] - 16, hip[1] + 22),
    ], suit_dark, suit_mid, width=2)
    # Unbuttoned jacket right lapel panel
    draw_poly_shaded(dr, [
        P(shoulder[0] + 8, shoulder[1] - 2),
        P(shoulder[0] + 18, shoulder[1] + 2),
        P(hip[0] + 16, hip[1] + 26),
        P(hip[0] + 8, hip[1] + 24),
        P(shoulder[0] + 6, shoulder[1] + 22),
    ], suit_mid, (108, 102, 138), width=2)

    # 5. Tall slim neck, face & sleek blonde hair + sharp eye
    tapered_limb(dr, P(shoulder[0] + 2, shoulder[1] - 2), P(head[0], head[1] + 8), 5.5 * s, 5 * s, skin)
    hx, hy = P(*head)
    dr.ellipse((hx - 10 * s, hy - 12 * s, hx + 12 * s, hy + 12 * s), fill=(*skin, 255))
    hair_top = [
        P(head[0] - 13, head[1] + 2),
        P(head[0] - 12, head[1] - 10),
        P(head[0] - 2, head[1] - 16),
        P(head[0] + 11, head[1] - 14),
        P(head[0] + 14, head[1] - 5),
        P(head[0] + 4, head[1] - 6),
        P(head[0] - 4, head[1] + 0),
    ]
    draw_poly_shaded(dr, hair_top, blonde, (255, 244, 172), width=2)
    # Dark hairband separating tail
    dr.ellipse((tie[0] - 4 * s, tie[1] - 5 * s, tie[0] + 4 * s, tie[1] + 5 * s), fill=(68, 42, 62, 255))
    # Focused piercing eye
    ex, ey = P(head[0] + 6, head[1] - 1)
    dr.line([(ex - 2, ey), (ex + 3, ey)], fill=(255, 255, 255, 255), width=2)

    # 6. Arm holding custom katana
    hand = P(*hilt_a) if pose != "after" else P(hilt_a[0] - 2, hilt_a[1] + 2)
    elbow = P(shoulder[0] + 12, shoulder[1] + 24)
    tapered_limb(dr, P(shoulder[0] + 11, shoulder[1] + 4), elbow, 6.5 * s, 5.5 * s, suit_mid, (100, 96, 130))
    tapered_limb(dr, elbow, hand, 5.5 * s, 4.5 * s, suit_dark, suit_mid)
    dr.ellipse((hand[0] - 4, hand[1] - 4, hand[0] + 4, hand[1] + 4), fill=(*skin, 255))

    # 7. DISTINCTIVE TWO-TONE YELLOW & CRIMSON KATANA + WHITE handle + RASPBERRY guard!
    ha, gp, tp = P(*hilt_a), P(*guard_p), P(*tip_p)
    dx, dy = tp[0] - gp[0], tp[1] - gp[1]
    ln = max(1e-4, math.hypot(dx, dy))
    nx, ny = -dy / ln, dx / ln
    # Yellow upper spine half (bold thickness so both yellow & crimson read crisply in ASCII!)
    y_poly = [
        (gp[0] + nx * 5.2, gp[1] + ny * 5.2),
        (tp[0] + nx * 2.2, tp[1] + ny * 2.2),
        tp,
        gp,
    ]
    # Crimson lower edge half
    r_poly = [
        gp,
        tp,
        (tp[0] - nx * 2.2, tp[1] - ny * 2.2),
        (gp[0] - nx * 5.2, gp[1] - ny * 5.2),
    ]
    dr.polygon(y_poly, fill=(*blade_yellow, 255))
    dr.polygon(r_poly, fill=(*blade_crimson, 255))
    # WHITE handle
    dr.line([ha, gp], fill=(248, 250, 255, 255), width=max(5, int(6 * s)))
    # RASPBERRY tsuba guard
    dr.ellipse((gp[0] - 6.5 * s, gp[1] - 7.5 * s, gp[0] + 6.5 * s, gp[1] + 7.5 * s), fill=(*raspberry, 255))

    return apply_rim_light(img, rim_left=rim_left, rim_right=rim_right, rim_top=None, shift=2)


def _draw_enemy_silhouette(
    bx: float,
    by: float,
    split_offset: float = 0.0,
    tilt_deg: float = 0.0,
    seed: int = 1,
    rim_col: E.RGB = (72, 138, 184),
) -> Image.Image:
    """Dark armed syndicate enemy silhouette with clean horizontal katana cut seam."""
    img_bot, db = new_layer()
    img_top, dt = new_layer()
    rng = random.Random(seed)
    body = (30, 32, 48)
    body_mid = (52, 56, 82)
    cut_y = by - 82

    def _draw_body(dr: ImageDraw.ImageDraw) -> None:
        # Legs
        tapered_limb(dr, (bx - 8, by - 64), (bx - 16, by - 4), 10, 7, body, body_mid)
        tapered_limb(dr, (bx + 8, by - 64), (bx + 15, by - 4), 10, 7, body, body_mid)
        # Torso
        draw_poly_shaded(dr, [
            (bx - 16, by - 118),
            (bx + 16, by - 118),
            (bx + 13, by - 62),
            (bx - 13, by - 62),
        ], body, body_mid, width=2)
        # Head + tactical visor/helmet
        dr.ellipse((bx - 11, by - 144, bx + 11, by - 120), fill=(*body_mid, 255))
        # Red visor dot facing left toward Fifteen
        dr.line([(bx - 9, by - 133), (bx - 2, by - 133)], fill=(255, 42, 68, 255), width=3)
        # Arms holding SMG/rifle aimed left
        gun_y = by - 96 + rng.randint(-4, 4)
        tapered_limb(dr, (bx - 12, by - 110), (bx - 26, gun_y), 6, 5, body, body_mid)
        tapered_limb(dr, (bx + 10, by - 108), (bx - 14, gun_y + 2), 6, 5, body, body_mid)
        dr.rectangle((bx - 48, gun_y - 4, bx - 10, gun_y + 4), fill=(58, 66, 94, 255))
        dr.rectangle((bx - 26, gun_y + 4, bx - 20, gun_y + 16), fill=(46, 50, 72, 255))

    _draw_body(db)
    _draw_body(dt)

    # Slice along slight diagonal seam if split_offset > 0
    if split_offset <= 0.01:
        return apply_rim_light(img_bot, rim_left=rim_col, rim_right=PAL["slate_dark"], shift=2)

    mask_bot = Image.new("L", (W_PX, H_PX), 0)
    mb_dr = ImageDraw.Draw(mask_bot)
    mb_dr.polygon([(0, cut_y + 8), (W_PX, cut_y - 10), (W_PX, H_PX), (0, H_PX)], fill=255)
    mask_top = ImageChops.invert(mask_bot)

    img_bot.putalpha(ImageChops.multiply(img_bot.getchannel("A"), mask_bot))
    img_top.putalpha(ImageChops.multiply(img_top.getchannel("A"), mask_top))

    if abs(tilt_deg) > 0.2:
        img_top = img_top.rotate(tilt_deg, resample=Image.Resampling.BILINEAR, center=(bx, cut_y))
    # Shift upper torso cleanly along cut
    img_top = ImageChops.offset(img_top, int(round(split_offset * 1.4)), int(round(split_offset * 0.45)))

    combined = Image.alpha_composite(img_bot, img_top)
    return apply_rim_light(combined, rim_left=PAL["crimson"], rim_right=rim_col, shift=2)


def _draw_fifteen_bg(canvas: E.AsciiCanvas, frame_idx: int, flash_crimson: float = 0.0, dim: float = 0.0) -> None:
    top = E.scale_rgb(E.lerp_rgb((10, 10, 26), (56, 8, 22), flash_crimson), 1.0 - dim * 0.45)
    bot = E.scale_rgb(E.lerp_rgb((22, 16, 38), (92, 12, 32), flash_crimson), 1.0 - dim * 0.45)
    canvas.fill_gradient_v(top, bot, 0, 29)
    canvas.fill_gradient_v((16, 14, 28), (6, 4, 12), 29, ROWS)

    # Diagonal highway / industrial overpass girders
    girder_col = E.scale_rgb((54, 58, 86), 1.0 - dim * 0.5)
    for gx in (18, 46, 74, 96):
        for y in range(2, 29):
            canvas.set_cell(gx, y, "|", girder_col, glow=0.05)
            canvas.set_cell(gx + 1, y, ":", E.scale_rgb(girder_col, 0.7), glow=0.03)
        canvas.draw_line(gx, 4, gx - 8, 28, E.scale_rgb(girder_col, 0.65), ch="/", glow=0.04)

    # Overhead sleek amber corridor lights
    for lx in (14, 42, 70, 92):
        pulse = 0.8 + 0.2 * math.sin(frame_idx * 0.22 + lx)
        col = E.lerp_rgb(PAL["gold"], PAL["crimson"], flash_crimson)
        for dx in range(-3, 4):
            canvas.set_cell(lx + dx, 4, "=", E.scale_rgb(col, 0.82 * pulse), glow=0.45 * pulse)
        canvas.add_glow_radial(lx, 6, 14, col, strength=0.20 * pulse * (1.0 - dim * 0.4), tint_bg=0.10)
        # Floor reflection streak
        canvas.add_glow_radial(lx, 31, 11, col, strength=0.16 * pulse, tint_bg=0.14)

    # Distant city skyline window specks
    rng = random.Random(215)
    for _ in range(42):
        wx = rng.randint(2, COLS - 3)
        wy = rng.randint(15, 27)
        if canvas.chars[wy, wx] == 32:
            wcol = rng.choice((PAL["amber"], PAL["steel_light"], PAL["cyan_dim"]))
            canvas.set_cell(wx, wy, ".", E.scale_rgb(wcol, 0.35 * (1.0 - dim * 0.5)), glow=0.06)

    for x in range(COLS):
        canvas.set_cell(x, 29, "=" if x % 4 else "_", (68, 60, 88), glow=0.06)


def build_fifteen_dragon_dash() -> dict:
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    total = 32
    floor_y = 238.0
    enemy_xs = [184.0, 244.0, 304.0]

    for i in range(total):
        c = E.AsciiCanvas(COLS, ROWS, bg=PAL["void"], aspect=ASP)
        chromatic = 0
        vhs_tear = 0.0
        flash_c = 0.0
        dim = 0.0
        bloom = 0.70
        tint_rgb = None
        tint_alpha = 0.0

        if i <= 6:
            dur = 95
            bx, pose, t = 58.0, "ready", i / 6.0
        elif i <= 9:
            dur = [75, 65, 55][i - 7]
            bx, pose, t = 58.0, "ready", 1.0
            dim = 0.45 + 0.15 * (i - 7)
        elif i <= 13:
            dur = [35, 35, 35, 45][i - 10]
            p = ease_out_cubic((i - 9) / 4.0)
            bx = E.lerp(58.0, 356.0, p)
            pose, t = "dash", (i - 10) / 3.0
            chromatic = 2
            bloom = 0.88
        elif i <= 18:
            dur = 80
            bx, pose, t = 356.0, "after", (i - 14) / 8.0
        elif i in (19, 20):
            dur = 180 if i == 19 else 110
            bx, pose, t = 356.0 + (2.0 if i == 19 else -1.0), "after", 0.72
            flash_c = 0.78 if i == 19 else 0.45
            chromatic = 3 if i == 19 else 2
            bloom = 0.88
            tint_rgb = PAL["crimson"]
            tint_alpha = 0.08 if i == 19 else 0.04
        elif i <= 27:
            dur = 75
            bx, pose, t = 356.0, "after", 1.0
            flash_c = max(0.0, 0.30 * (1.0 - (i - 20) / 7.0))
        else:
            dur = 56
            bx, pose, t = 58.0 if i >= 30 else 356.0, "ready" if i >= 30 else "after", 0.0
            chromatic = 2
            vhs_tear = 0.28 if i in (29, 30) else 0.12
            tint_rgb = PAL["gold"]
            tint_alpha = 0.07 if i in (29, 30) else 0.03

        _draw_fifteen_bg(c, i, flash_crimson=flash_c, dim=dim)

        # Enemy silhouettes across center-right (clearer rim & unmistakable split offset on f19!)
        for idx, ex in enumerate(enemy_xs):
            if i <= 18 or i >= 30:
                sp_off, tilt = 0.0, 0.0
            elif i in (19, 20):
                sp_off = 9.0 if i == 19 else 12.5
                tilt = -12.0 if idx % 2 == 0 else 11.0
            else:
                fall_u = (i - 20) / 7.0
                sp_off = 12.5 + fall_u * 14.0
                tilt = (-12.0 if idx % 2 == 0 else 11.0) * (1.0 + fall_u * 2.0)

            rim = PAL["blood"] if 22 <= i <= 29 else (PAL["crimson"] if i in (19, 20) else (128, 178, 224))
            es = _draw_enemy_silhouette(ex, floor_y, split_offset=sp_off, tilt_deg=tilt, seed=idx + 11, rim_col=rim)
            if 24 <= i <= 29:
                es = make_ghost(es, PAL["blood_dark"], opacity=max(0.28, 1.0 - (i - 23) * 0.13))
            c.composite_raster_ascii(es, ramp=E.RAMP_SIMPLE, edge_chars=True, edge_thresh=0.38,
                                     lum_floor=0.04, glow_thresh=0.65, glow_scale=0.45, bg_mix=0.48)

            if 14 <= i <= 18:
                cx_e = int(round(cell_x(ex)))
                pulse = 0.65 + 0.35 * math.sin((i - 14) * 1.4 + idx)
                c.add_glow_segment(cx_e - 6, 21, cx_e + 6, 20, radius=3.0, color=PAL["gold"], strength=0.40 * pulse)
                for dx in range(-5, 6):
                    ch = "/" if dx in (-5, 5) else "-"
                    c.set_cell(cx_e + dx, 21 if dx < 0 else 20, ch,
                               E.lerp_rgb(PAL["gold"], PAL["white"], pulse), glow=0.80 * pulse)

        # Dragon Dash end-to-end gold/crimson streak & multi-ghosts (f10..f13)
        if 10 <= i <= 13:
            c.add_glow_segment(4, 21, 98, 20, radius=6.0, color=PAL["gold"], strength=0.78, tint_bg=0.20)
            c.add_glow_segment(6, 22, 96, 19, radius=4.8, color=PAL["crimson"], strength=0.68, tint_bg=0.16)
            for gi, gtint in enumerate((PAL["gold"], PAL["orange"], PAL["crimson"])):
                g_bx = bx - (gi + 1) * 58.0
                if g_bx < 28:
                    continue
                gs = _draw_fifteen_sprite(g_bx, floor_y, pose="dash", t=0.5, rim_left=gtint, rim_right=gtint)
                c.composite_raster_ascii(make_ghost(gs, gtint, opacity=0.56 - gi * 0.14),
                                         ramp=E.RAMP_SIMPLE, edge_chars=False,
                                         glow_thresh=0.42, glow_scale=0.50, bg_mix=0.06)
            for dx in range(4, COLS - 3):
                c.set_cell(dx, 20, "=" if dx % 2 == 0 else "-", PAL["white"], glow=0.92)
                c.set_cell(dx, 21, "-" if dx % 3 else "=", PAL["gold"] if dx % 2 == 0 else PAL["crimson"], glow=0.80)
                if dx % 3 == 0:
                    c.set_cell(dx, 19, "-", PAL["crimson"], glow=0.60)
            draw_speed_lines(c, 11, 27, 4, COLS - 4, 24, PAL["gold"], PAL["crimson"], seed=i * 71, glow=0.68)

        # Synchronized DELAYED directional crimson spray fans behind ALL 3 silhouettes!
        if 19 <= i <= 27:
            dt = i - 19
            for idx, ex in enumerate(enemy_xs):
                cx_e = cell_x(ex)
                if i in (19, 20):
                    # Tight punchy slash-seam glow (never swallowing the split silhouettes!)
                    c.add_glow_radial(cx_e, 20, 8.5 if i == 19 else 6.5, PAL["crimson"],
                                      strength=0.68 if i == 19 else 0.42, tint_bg=0.18)
                    c.draw_line(cx_e - 6, 22, cx_e + 7, 18, PAL["white"], ch="/", c_end=PAL["gold"], glow=0.95)
                rng_b = random.Random(300 + idx * 97)
                count = 28 if i <= 21 else 18
                for bi in range(count):
                    # Dramatic diagonal arterial jet blasting upward-left & right-down!
                    side = 1.0 if bi % 3 != 0 else -1.0
                    ang = (-0.55 if side > 0 else 2.45) + rng_b.uniform(-0.55, 0.55)
                    spd = rng_b.uniform(2.0, 6.4)
                    sx = cx_e + math.cos(ang) * spd * (dt + 0.9)
                    sy = 20.0 + math.sin(ang) * spd * (dt + 0.8) * 0.52 + 0.14 * dt * dt
                    if sy > 33:
                        continue
                    life = max(0.14, 1.0 - dt / rng_b.uniform(6.5, 10.0))
                    col = PAL["white"] if (i == 19 and bi % 7 == 0) else (
                        PAL["red_neon"] if bi % 2 == 0 else PAL["blood"])
                    ch = rng_b.choice(("/", "\\", "*", "#")) if i <= 21 else rng_b.choice(("*", ".", "'"))
                    c.set_cell(int(round(sx)), int(round(sy)), ch, E.scale_rgb(col, life), glow=0.78 * life)
                pool_r = min(7, 2 + dt)
                for px in range(-pool_r, pool_r + 1):
                    c.blend_bg(int(cx_e) + px, 30, PAL["blood"], 0.55)
                    c.set_cell(int(cx_e) + px, 30, "~" if abs(px) < pool_r - 1 else ".", PAL["crimson"], glow=0.20)

        # Composite Fifteen sprite!
        f_rim_l = PAL["gold"]
        f_rim_r = PAL["white"] if i in (19, 20) else PAL["crimson"]
        fs = _draw_fifteen_sprite(bx, floor_y, pose=pose, t=t, rim_left=f_rim_l, rim_right=f_rim_r, scale=1.04)
        c.composite_raster_ascii(
            fs,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.38,
            lum_floor=0.04,
            glow_thresh=0.64,
            glow_scale=0.52,
            bg_mix=0.52,
        )

        # Eye + two-tone blade glint anticipation (f7..f9)
        if 7 <= i <= 9:
            gx, gy = cell_x(bx + 6), cell_y(floor_y - 163)
            draw_glint_star(c, gx, gy, 3 + (i - 7), 1 + (i - 7) // 2, PAL["white"], PAL["gold"], glow=0.95)
            u = (i - 6) / 3.5
            bx_s = cell_x(bx + E.lerp(16, 86, u))
            by_s = cell_y(floor_y - E.lerp(107, 123, u))
            draw_glint_star(c, bx_s, by_s, 3, 1, PAL["white"], PAL["crimson"], glow=0.85)

        if i == 19:
            draw_glint_star(c, cell_x(bx - 56), cell_y(floor_y - 70), 3, 1, PAL["white"], PAL["gold"], glow=0.90)

        # Subtle "THE DRAGON // NULL-15" HUD tag with crisp dark backing bar!
        hud_col = PAL["gold"] if i not in (19, 20) else PAL["warm_white"]
        c.fill_rect(2, 1, 31, 2, " ", None, (12, 6, 16))
        c.put_text(3, 1, " [!] THE DRAGON // NULL-15 ", hud_col, bg=(12, 6, 16), glow=0.42)
        c.put_text(3, 2, " ------------------------- ", E.scale_rgb(PAL["crimson"] if i in (19, 20) else PAL["gold"], 0.65),
                   bg=(12, 6, 16), glow=0.14)
        blink = (i // 4) % 2 == 0
        c.put_text(COLS - 11, 1, " * REC " if blink else "   REC ", PAL["crimson"] if blink else PAL["blood_dark"],
                   bg=(12, 6, 16), glow=0.45 if blink else 0.08)
        c.put_text(3, ROWS - 2, f" T+00:{i * 0.08:04.2f}s // TARGETS: {0 if i >= 19 else 3} ",
                   E.scale_rgb(PAL["warm_white"], 0.80), bg=(10, 6, 18), glow=0.18)

        if i == 19:
            keyframe_canvas = c.copy()

        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.13,
            bloom_strength=bloom,
            bloom_radius=8.5,
            chromatic=chromatic,
            vignette=0.28,
            vhs_tear=vhs_tear,
            frame_seed=i + 100,
            tint_rgb=tint_rgb,
            tint_alpha=tint_alpha,
        ))
        durs.append(dur)

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        "06_fifteen_dragon_dash",
        "Fifteen — The Dragon Dash",
        "Characters",
        "Fifteen (The Dragon) blinks across a dark overpass with his two-tone yellow/crimson katana, pausing in cold stillness before three silhouettes erupt simultaneously.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["fifteen", "dragon", "null-15", "katana", "dash", "crimson"],
    )


# ===========================================================================
# PIECE 3: 07_little_girl_dinos — The Little Girl — Behemoth & Leviathan
# ===========================================================================
def _draw_girl_and_dinos(
    bx: float,
    by: float,
    phase: float,
    lantern_power: float,
) -> Image.Image:
    """
    Warm emotional sprite:
      - Little Girl (messy bob hair, cozy orange/warm-red sweater/coat, leggings, little boots)
      - Behemoth (left hand): cute chubby muted emerald/green plush T-Rex dino
      - Leviathan (right hand): cute soft cyan/blue plush long-neck dino
    """
    img, dr = new_layer()

    bob_body = math.sin(phase) * 2.0
    bob_behemoth = math.sin(phase) * 6.5
    bob_leviathan = math.sin(phase + 1.55) * 7.5
    head_tilt = math.sin(phase * 0.5 + 0.4) * 2.0

    # Warm gold light from right doorway, soft indigo-blue starlight from left
    coat_lit = (242, 108, 48)
    coat_mid = (196, 68, 42)
    coat_shade = (118, 40, 48)
    hair_col = (56, 40, 62)
    hair_hi = (112, 74, 88)
    skin = (242, 198, 168)
    leg_col = (52, 46, 74)
    boot_col = (88, 56, 46)

    # 1. Little legs & cozy boots
    tapered_limb(dr, (bx - 10, by - 46), (bx - 12, by - 10), 8, 6.5, leg_col)
    tapered_limb(dr, (bx + 10, by - 46), (bx + 12, by - 10), 8, 6.5, leg_col)
    dr.rounded_rectangle((bx - 22, by - 12, bx - 4, by + 2), radius=4, fill=(*boot_col, 255))
    dr.rounded_rectangle((bx + 4, by - 12, bx + 22, by + 2), radius=4, fill=(*boot_col, 255))

    # 2. Cozy oversized orange/warm-red sweater/coat (A-line silhouette!)
    coat_sway = math.sin(phase - 0.6) * 3.0
    coat_pts = [
        (bx - 20, by - 96 + bob_body),
        (bx + 20, by - 96 + bob_body),
        (bx + 32 + coat_sway, by - 36 + bob_body * 0.5),
        (bx - 32 + coat_sway, by - 36 + bob_body * 0.5),
    ]
    draw_poly_shaded(dr, coat_pts, coat_mid, coat_lit, width=2)
    # Warm lantern lit right panel + shadowed left fold
    draw_poly_shaded(dr, [
        (bx + 2, by - 96 + bob_body),
        (bx + 20, by - 96 + bob_body),
        (bx + 32 + coat_sway, by - 36 + bob_body * 0.5),
        (bx + 6 + coat_sway * 0.5, by - 36 + bob_body * 0.5),
    ], coat_lit)
    draw_poly_shaded(dr, [
        (bx - 20, by - 96 + bob_body),
        (bx - 6, by - 96 + bob_body),
        (bx - 12 + coat_sway, by - 36 + bob_body * 0.5),
        (bx - 32 + coat_sway, by - 36 + bob_body * 0.5),
    ], coat_shade)
    # Soft cream/amber knit hem & scarf collar!
    dr.line([(bx - 31 + coat_sway, by - 38 + bob_body * 0.5),
             (bx + 31 + coat_sway, by - 38 + bob_body * 0.5)], fill=(255, 198, 128, 255), width=4)
    dr.rounded_rectangle((bx - 19, by - 101 + bob_body, bx + 19, by - 88 + bob_body),
                         radius=5, fill=(248, 186, 118, 255))

    # 3. Little Girl's raised arms holding her plush dinosaurs WIDE & clearly separated!
    hand_l = (bx - 52, by - 116 + bob_behemoth)
    hand_r = (bx + 54, by - 120 + bob_leviathan)
    tapered_limb(dr, (bx - 16, by - 90 + bob_body), hand_l, 9, 7, coat_shade, coat_mid)
    tapered_limb(dr, (bx + 16, by - 90 + bob_body), hand_r, 9, 7, coat_lit, (255, 178, 108))
    dr.ellipse((hand_l[0] - 6, hand_l[1] - 6, hand_l[0] + 6, hand_l[1] + 6), fill=(*skin, 255))
    dr.ellipse((hand_r[0] - 6, hand_r[1] - 6, hand_r[0] + 6, hand_r[1] + 6), fill=(*skin, 255))

    # 4. Head + soft messy bob hair with cute stray tufts
    hx, hy = bx + head_tilt, by - 124 + bob_body
    dr.ellipse((hx - 19, hy - 18, hx + 19, hy + 18), fill=(*skin, 255))
    bob_pts = [
        (hx - 24, hy + 12),
        (hx - 25, hy - 6),
        (hx - 18, hy - 22),
        (hx + 0, hy - 26),
        (hx + 18, hy - 22),
        (hx + 25, hy - 4),
        (hx + 24, hy + 12),
        (hx + 14, hy + 6),
        (hx + 12, hy - 6),
        (hx - 12, hy - 6),
        (hx - 14, hy + 6),
    ]
    draw_poly_shaded(dr, bob_pts, hair_col, hair_hi, width=2)
    dr.polygon([(hx - 3, hy - 24), (hx + 4, hy - 34), (hx + 9, hy - 23)], fill=(*hair_hi, 255))
    dr.ellipse((hx - 9, hy - 2, hx - 5, hy + 3), fill=(36, 26, 48, 255))
    dr.ellipse((hx + 5, hy - 2, hx + 9, hy + 3), fill=(36, 26, 48, 255))
    dr.ellipse((hx - 14, hy + 4, hx - 7, hy + 9), fill=(255, 134, 128, 255))
    dr.ellipse((hx + 7, hy + 4, hx + 14, hy + 9), fill=(255, 134, 128, 255))

    # 5. BEHEMOTH — unmistakable cute emerald/green plush T-Rex in LEFT hand!
    gx, gy = hand_l[0] - 8, hand_l[1] - 26
    g_lit = (78, 224, 144)
    g_mid = (46, 168, 108)
    g_shade = (28, 106, 72)
    # Thick angled T-Rex tail sweeping down-left
    dr.polygon([(gx - 10, gy + 10), (gx - 42, gy + 24), (gx - 10, gy + 28)], fill=(*g_shade, 255))
    # Chubby body tilting slightly right
    dr.ellipse((gx - 18, gy - 2, gx + 16, gy + 30), fill=(*g_mid, 255))
    dr.ellipse((gx - 2, gy + 4, gx + 14, gy + 26), fill=(166, 240, 190, 255))
    # Big cute T-Rex snout/head facing RIGHT with open happy jaw gap!
    dr.rounded_rectangle((gx - 10, gy - 32, gx + 26, gy - 14), radius=7, fill=(*g_lit, 255))
    dr.rounded_rectangle((gx - 4, gy - 12, gx + 22, gy - 2), radius=5, fill=(*g_mid, 255))
    # Dorsal spikes along back of head/spine
    for sx, sy in ((gx - 12, gy - 22), (gx - 16, gy - 10), (gx - 18, gy + 4)):
        dr.polygon([(sx, sy), (sx - 10, sy - 4), (sx, sy + 6)], fill=(*g_lit, 255))
    # Tiny stubby T-Rex arms + legs
    dr.rounded_rectangle((gx + 12, gy + 6, gx + 24, gy + 12), radius=3, fill=(*g_lit, 255))
    dr.rounded_rectangle((gx - 14, gy + 24, gx - 2, gy + 34), radius=4, fill=(*g_shade, 255))
    dr.rounded_rectangle((gx + 2, gy + 24, gx + 14, gy + 34), radius=4, fill=(*g_shade, 255))
    dr.ellipse((gx + 4, gy - 27, gx + 10, gy - 21), fill=(255, 255, 255, 255))

    # 6. LEVIATHAN — unmistakable cute cyan/blue plush long-neck dino in RIGHT hand!
    lx, ly = hand_r[0] + 10, hand_r[1] - 24
    l_lit = (108, 228, 255)
    l_mid = (54, 172, 224)
    l_shade = (32, 108, 158)
    # Graceful sweeping tail curving RIGHT
    dr.polygon([(lx + 10, ly + 12), (lx + 46, ly + 22), (lx + 14, ly + 28)], fill=(*l_shade, 255))
    # Plump oval plush body
    dr.ellipse((lx - 18, ly + 2, lx + 22, ly + 30), fill=(*l_mid, 255))
    dr.ellipse((lx - 10, ly + 8, lx + 8, ly + 26), fill=(184, 242, 255, 255))
    # Sweeping long graceful S-neck soaring UP & LEFT toward Behemoth!
    tapered_limb(dr, (lx - 10, ly + 8), (lx - 18, ly - 16), 9.5, 7, l_mid, l_lit)
    tapered_limb(dr, (lx - 18, ly - 16), (lx - 22, ly - 38), 7, 6, l_mid, l_lit)
    # Cute rounded plesiosaur/bronto head facing LEFT
    dr.ellipse((lx - 40, ly - 48, lx - 10, ly - 28), fill=(*l_lit, 255))
    # Flippers/legs
    dr.rounded_rectangle((lx - 16, ly + 22, lx - 2, ly + 33), radius=4, fill=(*l_shade, 255))
    dr.rounded_rectangle((lx + 6, ly + 22, lx + 20, ly + 33), radius=4, fill=(*l_shade, 255))
    dr.ellipse((lx - 31, ly - 43, lx - 25, ly - 37), fill=(255, 255, 255, 255))

    rim_gold = E.scale_rgb(PAL["gold"], 0.85 * lantern_power)
    return apply_rim_light(img, rim_left=(142, 174, 255), rim_right=rim_gold, rim_top=None, shift=2)


def build_little_girl_dinos() -> dict:
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    total = 30

    # Pre-seed cozy distant city bokeh lights
    rng_city = random.Random(307)
    city_lights: list[tuple[int, int, E.RGB, float]] = []
    for _ in range(52):
        wx = rng_city.randint(1, 86)
        wy = rng_city.randint(18, 25)
        wcol = rng_city.choice((PAL["amber"], PAL["gold"], PAL["cyan_soft"], PAL["pink_soft"], (255, 198, 118)))
        wph = rng_city.uniform(0.0, 2.0 * math.pi)
        city_lights.append((wx, wy, wcol, wph))

    # Pre-seed floating warm amber dust motes & 2 delicate rising hearts
    rng_mote = random.Random(909)
    motes = [
        (rng_mote.uniform(12, 84), rng_mote.uniform(0.0, 1.0), rng_mote.uniform(0.0, 2.0 * math.pi), i % 9 == 0)
        for i in range(18)
    ]

    for i in range(total):
        phase = (i / total) * 2.0 * math.pi
        flicker = 0.94 + 0.06 * math.sin(phase * 3.0) + 0.04 * math.cos(phase * 5.0)
        c = E.AsciiCanvas(COLS, ROWS, bg=(12, 10, 30), aspect=ASP)

        # Deep indigo-violet twilight night sky fading softly to warm dusk rose-plum horizon
        c.fill_gradient_v((10, 9, 32), (32, 20, 62), 0, 17)
        c.fill_gradient_v((32, 20, 62), (76, 38, 68), 17, 25)
        c.fill_gradient_v((30, 20, 42), (16, 12, 26), 25, ROWS)

        # Soft twinkling stars across upper sky
        c.add_stars(i, count=58, color=(205, 224, 255), max_y=17, seed=33)

        # Clean crescent moon upper-left
        mx, my = 18.0, 6.2
        c.add_glow_radial(mx, my, 12, (168, 204, 255), strength=0.32, tint_bg=0.14)
        for yy in range(2, 12):
            for xx in range(10, 27):
                d1 = math.hypot(xx - mx, (yy - my) * ASP)
                d2 = math.hypot(xx - (mx + 2.4), (yy - (my - 0.5)) * ASP)
                if d1 <= 5.0 and d2 >= 4.2:
                    col = PAL["warm_white"] if d1 < 4.3 else (202, 220, 250)
                    c.set_cell(xx, yy, "#" if d1 < 4.0 else "*", col, glow=0.52)

        # Distant Third District layered skyline silhouettes
        buildings = [
            (0, 18, 12), (11, 21, 21), (20, 16, 32), (31, 20, 42),
            (41, 17, 52), (51, 22, 62), (61, 19, 74), (73, 17, 86),
        ]
        for x0, y_top, x1 in buildings:
            c.fill_rect(x0, y_top, x1, 25, " ", None, (22, 16, 40))
            for x in range(x0, x1 + 1):
                c.set_cell(x, y_top, "_", (58, 44, 84), glow=0.06)

        # Soft shimmering warm amber / cyan / pink city bokeh horizon lights!
        for wx, wy, wcol, wph in city_lights:
            tw = 0.52 + 0.48 * (0.5 + 0.5 * math.sin(phase * 2.0 + wph))
            ch = "o" if tw > 0.82 else ("*" if tw > 0.55 else ".")
            c.set_cell(wx, wy, ch, E.scale_rgb(wcol, tw * 0.88), glow=0.28 * tw)

        # Architectural warm doorway & transom window spilling amber light from RIGHT!
        door_x = 89
        c.add_glow_radial(96, 21, 32, PAL["amber"], strength=0.58 * flicker, tint_bg=0.30)
        c.add_glow_radial(96, 20, 16, PAL["gold"], strength=0.58 * flicker, tint_bg=0.34)
        for y in range(26, 36):
            x_left = int(E.lerp(48, 30, (y - 26) / 9.0))
            for x in range(x_left, COLS):
                t_glow = E.clamp01((x - x_left) / (COLS - x_left))
                c.blend_bg(x, y, PAL["amber"], 0.25 * t_glow * flicker)
                if y == 26 and x % 2 == 0:
                    c.set_cell(x, y, "-", E.lerp_rgb((82, 62, 86), PAL["gold"], t_glow * 0.82), glow=0.15 * t_glow)
        # Warm shaded interior gradient (softly textured, NOT a flat yellow block!)
        for y in range(9, 34):
            vt = (y - 9) / 24.0
            for x in range(door_x, COLS):
                ht = (x - door_x) / max(1, COLS - 1 - door_x)
                lum = (0.38 + 0.52 * (1.0 - abs(vt - 0.42))) * (0.65 + 0.35 * ht) * flicker
                bg_c = E.lerp_rgb((78, 38, 22), (218, 142, 46), E.clamp01(lum))
                fg_c = E.lerp_rgb((138, 72, 30), PAL["warm_white"], E.clamp01(lum * 0.9))
                ch = ":" if (x + y) % 3 == 0 else ("." if vt > 0.65 else " ")
                c.set_cell(x, y, ch, fg_c, bg_c, glow=0.22 * lum)
        # Dark recessed wooden doorframe + horizontal glass transom bar!
        for y in range(9, 34):
            c.set_cell(door_x - 1, y, "|", (88, 52, 38), (38, 22, 22), glow=0.06)
            c.set_cell(door_x, y, "|", E.scale_rgb(PAL["gold"], 0.62 * flicker), glow=0.25)
        for x in range(door_x - 1, COLS):
            c.set_cell(x, 8, "=", (108, 66, 46), (38, 22, 22), glow=0.08)
            c.set_cell(x, 14, "-", (118, 68, 36), (52, 26, 18), glow=0.08)
            c.set_cell(x, 22, "-", (118, 68, 36), (52, 26, 18), glow=0.08)
        # Wrought-iron lantern arm outside doorway
        c.put_text(84, 12, "---+", (112, 86, 68))
        c.set_cell(84, 13, "o", PAL["warm_white"], glow=0.95 * flicker)
        c.add_glow_radial(84, 13, 11, PAL["gold"], strength=0.58 * flicker, tint_bg=0.20)

        # Low stone rooftop parapet ledge stretching across left -> doorway
        for x in range(0, door_x - 1):
            c.set_cell(x, 25, "=", E.lerp_rgb((92, 74, 114), PAL["amber"], max(0.0, (x - 46) / 48.0) * 0.65), glow=0.10)
            c.fill_rect(x, 26, x, 27, ":", E.lerp_rgb((56, 44, 72), (128, 86, 54), max(0.0, (x - 46) / 48.0) * 0.7))

        # Cute tiny potted plant on left edge for rooftop coziness
        c.put_art(6, 22, ["\\|/", " # ", "[_]"], (98, 178, 128), glow=0.12)
        c.put_text(6, 24, "[_]", (166, 98, 72), glow=0.06)

        # Little Girl + Behemoth & Leviathan sprite (clean solid plush pixel-ASCII, zero stripy noise!)
        girl_img = _draw_girl_and_dinos(bx=168.0, by=266.0, phase=phase, lantern_power=flicker)
        c.add_glow_radial(cell_x(168 - 60), cell_y(266 - 142), 9, PAL["emerald"], strength=0.28, tint_bg=0.10)
        c.add_glow_radial(cell_x(168 + 64), cell_y(266 - 146), 9, PAL["cyan_soft"], strength=0.30, tint_bg=0.10)
        c.composite_raster_ascii(
            girl_img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=False,
            lum_floor=0.04,
            glow_thresh=0.62,
            glow_scale=0.48,
            bg_mix=0.54,
        )

        # Floating warm amber dust motes & tiny rising hearts drifting gently toward stars!
        for base_x, offset, ph, is_heart in motes:
            u = (i / total + offset) % 1.0
            mx_f = base_x + math.sin(phase + ph) * 2.4
            my_f = 29.0 - u * 25.0
            fade = math.sin(u * math.pi)
            if fade < 0.12:
                continue
            col = PAL["pink_soft"] if is_heart else E.lerp_rgb(PAL["amber"], PAL["warm_white"], fade)
            ix, iy = int(round(mx_f)), int(round(my_f))
            if is_heart:
                c.put_text(ix - 1, iy, "<3", E.scale_rgb(col, fade * 0.92), glow=0.55 * fade, transparent_space=True)
            else:
                ch = "*" if fade > 0.72 else ("." if fade > 0.4 else "'")
                c.set_cell(ix, iy, ch, E.scale_rgb(col, fade * 0.9), glow=0.42 * fade)

        # Quiet warm minimal label in lower-left (no harsh combat VCR clutter!)
        c.put_text(3, ROWS - 2, " THIRD DISTRICT // BEHEMOTH & LEVIATHAN ",
                   E.scale_rgb(PAL["warm_white"], 0.78), bg=(18, 12, 28), glow=0.18)

        if i == 8:
            keyframe_canvas = c.copy()

        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.07,
            bloom_strength=0.68,
            bloom_radius=9.5,
            chromatic=0,
            vignette=0.22,
            frame_seed=i + 200,
        ))
        durs.append(100)  # 30 * 100ms = 3.0s smooth emotional breathing loop

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        "07_little_girl_dinos",
        "The Little Girl — Behemoth & Leviathan",
        "Characters",
        "A quiet warm Third District rooftop moment: the Little Girl gently holds up her plush dinosaurs Behemoth and Leviathan beneath the stars while lantern light spills from the doorway.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["little-girl", "behemoth", "leviathan", "dinos", "rooftop", "warm"],
    )


# ===========================================================================
# PIECE 4: 08_psychiatrist_office — The Psychiatrist — Session
# ===========================================================================
def _draw_office_scene(
    glint_u: float,
    headlight_x: float,
    chronos_pulse: float,
    zero_flinch: float,
    breath: float,
) -> Image.Image:
    """
    True-proportion neo-noir therapy room:
      - Venetian blind moonlight window back-left
      - Psychiatrist seated behind dark wooden desk (grey/brown suit, neat hair, glinting round glasses)
      - Open silver Chronos syringe case glowing electric cyan + brown dossier folder + VHS tape
      - Shadowed foreground silhouette of Subject Zero sitting tensely on the right (ponytail visible!)
    """
    img, dr = new_layer()

    # --- 1. Psychiatrist seated behind desk (center, x ~ 166, clearly separated from blinds!) ---
    px, py = 166.0, 198.0
    suit_mid = (128, 114, 108)
    suit_shade = (82, 72, 72)
    suit_hi = (172, 156, 146)
    shirt_c = (226, 232, 240)
    tie_c = (62, 42, 48)
    skin = (220, 178, 154)
    hair_c = (48, 42, 54)

    # Chair high back slightly behind him
    dr.rounded_rectangle((px - 42, py - 98, px + 42, py + 4), radius=10, fill=(36, 28, 42, 255))
    draw_poly_shaded(dr, [
        (px - 50, py + 6),
        (px - 44, py - 48),
        (px - 18, py - 60),
        (px + 18, py - 60),
        (px + 44, py - 48),
        (px + 50, py + 6),
    ], suit_mid, suit_hi, width=2)
    draw_poly_shaded(dr, [
        (px - 44, py - 48),
        (px - 18, py - 60),
        (px - 14, py + 6),
        (px - 50, py + 6),
    ], suit_shade)
    dr.polygon([(px - 16, py - 60), (px + 16, py - 60), (px, py - 18)], fill=(*shirt_c, 255))
    dr.polygon([(px - 4, py - 58), (px + 4, py - 58), (px + 6, py - 24), (px, py - 16), (px - 6, py - 24)],
               fill=(*tie_c, 255))
    dr.line([(px - 18, py - 60), (px - 2, py - 16)], fill=(*suit_hi, 255), width=3)
    dr.line([(px + 18, py - 60), (px + 2, py - 16)], fill=(*suit_hi, 255), width=3)
    tapered_limb(dr, (px - 42, py - 42), (px - 18, py - 6), 11, 9, suit_shade, suit_mid)
    tapered_limb(dr, (px + 42, py - 42), (px + 18, py - 6), 11, 9, suit_mid, suit_hi)
    dr.ellipse((px - 20, py - 16, px + 20, py + 2), fill=(*skin, 255))

    # Neck + rigid head + neat dark combed-back hair
    tapered_limb(dr, (px, py - 58), (px, py - 74), 10, 9, (178, 136, 114), skin)
    hx, hy = px, py - 94
    dr.ellipse((hx - 21, hy - 23, hx + 21, hy + 23), fill=(*skin, 255))
    dr.pieslice((hx - 21, hy - 23, hx + 21, hy + 23), 100, 260, fill=(172, 132, 112, 255))
    draw_poly_shaded(dr, [
        (hx - 22, hy + 0),
        (hx - 22, hy - 17),
        (hx - 12, hy - 29),
        (hx + 14, hy - 28),
        (hx + 22, hy - 14),
        (hx + 21, hy + 0),
        (hx + 14, hy - 14),
        (hx - 14, hy - 14),
    ], hair_c, (96, 102, 132), width=2)
    dr.line([(hx - 7, hy + 12), (hx + 7, hy + 12)], fill=(116, 78, 72, 255), width=2)

    # ICONIC ROUND GLASSES catching crisp razor-white light (clean bridge gap!)
    lens_col = E.lerp_rgb((210, 232, 248), (255, 255, 255), 0.55 + 0.45 * math.sin(glint_u * math.pi))
    for lx in (hx - 10, hx + 10):
        dr.ellipse((lx - 8, hy - 7, lx + 8, hy + 7), fill=(*lens_col, 255), outline=(36, 40, 52, 255), width=2)
        off = int(E.lerp(-3, 3, glint_u))
        dr.line([(lx - 4 + off, hy - 5), (lx + 2 + off, hy + 5)], fill=(255, 255, 255, 255), width=2)
    dr.line([(hx - 2, hy - 1), (hx + 2, hy - 1)], fill=(36, 40, 52, 255), width=3)

    # --- 2. Dark Wooden Desk spanning center-left foreground ---
    desk_top_y = 194
    draw_poly_shaded(dr, [(18, desk_top_y), (288, desk_top_y), (308, 222), (8, 222)], (96, 58, 42), (144, 88, 62), width=2)
    dr.rectangle((8, 222, 308, H_PX), fill=(52, 32, 26, 255))
    # Subtle wood paneling & drawer pulls
    dr.rectangle((26, 232, 134, 276), outline=(88, 56, 42, 255), width=2)
    dr.rectangle((164, 232, 286, 276), outline=(88, 56, 42, 255), width=2)
    dr.line([(70, 248), (90, 248)], fill=(182, 152, 102, 255), width=3)
    dr.line([(215, 248), (235, 248)], fill=(182, 152, 102, 255), width=3)

    # --- 3. Props ON the desk surface ---
    # Brown dossier folder + VHS tape cassette on left
    draw_poly_shaded(dr, [(40, 200), (104, 200), (112, 218), (34, 218)], (152, 108, 66), (204, 158, 102), width=2)
    dr.line([(48, 207), (92, 207)], fill=(238, 224, 198, 255), width=2)
    # Black VHS tape cassette
    dr.rectangle((54, 184, 96, 198), fill=(44, 42, 58, 255), outline=(120, 128, 158, 255), width=2)
    dr.line([(60, 190), (90, 190)], fill=(228, 64, 96, 255), width=2)

    # Open SILVER Chronos syringe case glowing electric cyan!
    cx0, cy0, cx1, cy1 = 192, 190, 274, 216
    # Open lid hinged upward
    draw_poly_shaded(dr, [(cx0 + 4, cy0 - 28), (cx1 - 4, cy0 - 28), (cx1, cy0), (cx0, cy0)],
                     (164, 184, 208), (232, 242, 255), width=2)
    # Silver tray base
    draw_poly_shaded(dr, [(cx0, cy0), (cx1, cy0), (cx1 + 6, cy1), (cx0 - 6, cy1)],
                     (138, 156, 182), (222, 236, 252), width=2)
    # Glowing electric cyan Chronos syringe & vials inside tray!
    cyan_g = E.lerp_rgb(PAL["chronos"], (210, 255, 255), chronos_pulse * 0.7)
    for vx in (cx0 + 18, cx0 + 34, cx0 + 50, cx0 + 66):
        dr.rectangle((vx - 4, cy0 + 4, vx + 4, cy1 - 4), fill=(*cyan_g, 255))
        dr.line([(vx - 3, cy0 + 6), (vx - 3, cy1 - 6)], fill=(255, 255, 255, 255), width=1)
    # Tiny red warning LED dot on case corner
    led_c = E.lerp_rgb((118, 16, 28), (255, 42, 72), chronos_pulse)
    dr.ellipse((cx1 - 10, cy0 - 22, cx1 - 2, cy0 - 14), fill=(*led_c, 255))

    # --- 4. Right foreground: shadowed silhouette of Subject Zero sitting tensely! ---
    zx, zy = 356.0 + zero_flinch * 2.5, 286.0 + breath * 2.0
    z_col = (24, 24, 42)
    z_mid = (46, 44, 72)
    # Low leather chair back on right edge
    dr.rounded_rectangle((334, 164, 412, H_PX), radius=14, fill=(32, 24, 38, 255))
    # Tense hunched shoulders & robe facing left toward Psychiatrist
    draw_poly_shaded(dr, [
        (zx - 46, zy),
        (zx - 38, 162 + breath * 2.0),
        (zx - 8, 146 + breath * 2.0),
        (zx + 36, 152 + breath * 2.0),
        (zx + 52, zy),
    ], z_col, z_mid, width=2)
    # Head in tense profile looking left
    zhx, zhy = zx - 10, 118 + breath * 2.0
    dr.ellipse((zhx - 22, zhy - 24, zhx + 22, zhy + 24), fill=(*z_col, 255))
    # Unmistakable samurai ponytail sweeping right + subtle yellow hairband glint!
    draw_poly_shaded(dr, [
        (zhx + 14, zhy - 6),
        (zhx + 36, zhy - 2),
        (zhx + 48, zhy + 24),
        (zhx + 34, zhy + 44),
        (zhx + 22, zhy + 24),
        (zhx + 12, zhy + 6),
    ], z_col, z_mid, width=2)
    # Yellow hairband catching sliver of moonlight
    dr.ellipse((zhx + 12, zhy - 9, zhx + 22, zhy + 3), fill=(218, 178, 56, 255))

    # Crisp directional cyan moonlight rim on left side of Psychiatrist & Zero!
    # Apply subtle headlight tint on rim during car pass
    hl_rim = E.lerp_rgb(PAL["cyan_soft"], PAL["warm_white"], max(0.0, 1.0 - abs(headlight_x - 32.0) / 28.0) * 0.45)
    return apply_rim_light(img, rim_left=hl_rim, rim_right=(72, 62, 88), shift=3)


def build_psychiatrist_office() -> dict:
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    total = 32

    for i in range(total):
        phase = (i / total) * 2.0 * math.pi
        c = E.AsciiCanvas(COLS, ROWS, bg=(8, 10, 20), aspect=ASP)

        # Clock ticks sharply 3 discrete seconds: 0 -> 1 -> 2, micro-rewind on f31!
        if i < 10:
            sec_tick = 0
            tick_flash = max(0.0, 1.0 - i / 2.5)
        elif i < 20:
            sec_tick = 1
            tick_flash = max(0.0, 1.0 - (i - 10) / 2.5)
        elif i < 31:
            sec_tick = 2
            tick_flash = max(0.0, 1.0 - (i - 20) / 2.5)
        else:
            sec_tick = 0
            tick_flash = 0.7

        headlight_x = E.lerp(-18.0, 88.0, i / 31.0)
        hl_strength = max(0.0, 1.0 - abs(headlight_x - 30.0) / 36.0)
        chronos_pulse = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(phase * 3.0))
        if tick_flash > 0.3:
            chronos_pulse = min(1.0, chronos_pulse + tick_flash * 0.45)

        glint_u = E.clamp01((i - 10) / 8.0) if 10 <= i <= 18 else 0.0
        zero_flinch = 1.0 if 15 <= i <= 18 else 0.0
        breath = math.sin(phase)

        # Back wall dark slate-plum gradient
        c.fill_gradient_v((14, 18, 34), (10, 10, 22), 0, 28)
        c.fill_gradient_v((10, 8, 18), (6, 4, 12), 28, ROWS)

        # Subtle rain outside large Venetian blind window LEFT of Psychiatrist (cols 3..46, rows 3..21)
        wx0, wy0, wx1, wy1 = 3, 3, 46, 21
        c.fill_rect(wx0, wy0, wx1, wy1, " ", None,
                    E.lerp_rgb((18, 44, 68), (64, 118, 146), hl_strength * 0.65))
        c.add_rain(i, count=30, color=(138, 222, 255), wind=0.22, speed=2.2, ch="|",
                   seed=808, glow=0.16, clip_rect=(wx0, wy0, wx1, wy1))
        hx_win = max(wx0, min(wx1, int(round(headlight_x))))
        if wx0 - 12 < headlight_x < wx1 + 12:
            c.add_glow_radial(hx_win, 14, 20, E.lerp_rgb(PAL["cyan"], PAL["warm_white"], 0.45),
                              strength=0.50 * hl_strength, tint_bg=0.26)
        for y in range(wy0, wy1 + 1):
            if y % 2 == 0:
                c.fill_rect(wx0, y, wx1, y, "=", E.lerp_rgb((24, 32, 48), (68, 86, 108), hl_strength * 0.35),
                            (10, 12, 24))
            else:
                slat_c = E.lerp_rgb((82, 198, 232), PAL["warm_white"], hl_strength * 0.32)
                c.fill_rect(wx0, y, wx1, y, "-", slat_c,
                            E.lerp_rgb((22, 72, 104), (62, 118, 138), hl_strength * 0.45), glow=0.20)
        c.draw_box(wx0 - 1, wy0 - 1, wx1 + 1, wy1 + 1, (92, 112, 142), glow=0.12)

        # Angled Venetian blind light stripes sweeping across dark back wall!
        for sy_base in range(4, 25, 4):
            c.add_glow_segment(48, sy_base, 88, sy_base + 5, radius=2.0,
                               color=PAL["cyan_soft"], strength=0.13 + hl_strength * 0.13, tint_bg=0.07)

        # Crisp round ticking WALL CLOCK above right of desk (cx=72, cy=9)
        clx, cly = 72, 9
        c.add_glow_radial(clx, cly, 13, PAL["cyan_soft"], strength=0.16 + tick_flash * 0.22, tint_bg=0.08)
        for yy in range(3, 16):
            for xx in range(61, 84):
                d = math.hypot(xx - clx, (yy - cly) * ASP)
                if d <= 8.0:
                    c.set_cell(xx, yy, " ", None, (20, 24, 38))
                elif d <= 9.5:
                    ch = "-" if abs(yy - cly) > 3 else "|"
                    if abs(xx - clx) > 3 and abs(yy - cly) > 1:
                        ch = "/" if (xx - clx) * (yy - cly) < 0 else "\\"
                    c.set_cell(xx, yy, ch, (186, 200, 224), (28, 32, 48), glow=0.24)
        c.set_cell(clx, cly - 4, "|", PAL["warm_white"], glow=0.35)
        c.set_cell(clx, cly + 4, "|", PAL["warm_white"], glow=0.35)
        c.set_cell(clx - 7, cly, "-", PAL["warm_white"], glow=0.35)
        c.set_cell(clx + 7, cly, "-", PAL["warm_white"], glow=0.35)
        c.draw_line(clx, cly, clx - 2, cly - 3, PAL["white"], ch="\\", glow=0.38)
        c.draw_line(clx, cly, clx - 5, cly - 2, PAL["white"], ch="-", glow=0.36)
        sec_angles = [-math.pi / 2, -math.pi / 2 + 0.42, -math.pi / 2 + 0.84]
        ang = sec_angles[sec_tick]
        tx = clx + math.cos(ang) * 7.2
        ty = cly + math.sin(ang) * (7.2 / ASP)
        c.draw_line(clx, cly, tx, ty, PAL["red_neon"], ch=".", glow=0.72 + tick_flash * 0.35)
        c.set_cell(clx, cly, "*", PAL["gold"], glow=0.65)
        if tick_flash > 0.35:
            c.put_text(clx + 11, cly - 1, "tick", E.scale_rgb(PAL["red_neon"], tick_flash), glow=0.45 * tick_flash)

        # Composite true-proportion Psychiatrist + Desk + Chronos Case + Zero Silhouette!
        office_img = _draw_office_scene(glint_u, headlight_x, chronos_pulse, zero_flinch, breath)
        c.composite_raster_ascii(
            office_img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=False,
            lum_floor=0.04,
            glow_thresh=0.64,
            glow_scale=0.48,
            bg_mix=0.64,
        )

        # Bright electric cyan bloom over open Chronos syringe case + red warning LED pulse!
        c.add_glow_radial(cell_x(232), cell_y(202), 12, PAL["chronos"],
                          strength=0.40 + chronos_pulse * 0.45, tint_bg=0.22)
        c.set_cell(int(cell_x(266)), int(cell_y(172)), "*",
                   E.lerp_rgb(PAL["blood_dark"], PAL["red_neon"], chronos_pulse), glow=0.95 * chronos_pulse)

        # Razor-sharp menacing glint across Psychiatrist's round glasses (NO huge white blob!)
        if 11 <= i <= 17:
            g_str = math.sin((i - 10) / 8.0 * math.pi)
            draw_glint_star(c, cell_x(156), cell_y(104), 2, 1,
                            PAL["white"], PAL["cyan_soft"], glow=0.72 * g_str)
            draw_glint_star(c, cell_x(176), cell_y(104), 2, 1,
                            PAL["white"], PAL["cyan_soft"], glow=0.72 * g_str)
        # Subtle unmistakable Zero yellow hairband highlight on right foreground!
        c.set_cell(int(round(cell_x(363))), int(round(cell_y(115 + breath * 2.0))), "*", PAL["gold"], glow=0.55)

        # Subtle caption bar "INJECT. REMEMBER. OBEY." fading quietly in and out on lower band
        if 4 <= i <= 27:
            if i < 10:
                cap_a = (i - 4) / 6.0
            elif i > 21:
                cap_a = (27 - i) / 6.0
            else:
                cap_a = 1.0
            cap_text = "INJECT.   REMEMBER.   OBEY."
            c.fill_rect(26, 33, 77, 35, " ", None, (8, 6, 14))
            cap_col = E.lerp_rgb(PAL["steel_light"], PAL["white"], cap_a)
            if 14 <= i <= 18:
                cap_col = E.lerp_rgb(cap_col, PAL["cyan_soft"], 0.45)
            c.put_text_center(34, cap_text, E.scale_rgb(cap_col, 0.25 + 0.75 * cap_a),
                              bg=(8, 6, 14), glow=0.45 * cap_a)
            c.put_text(3, 1, " SESSION #14 // CHRONOS PROTOCOL ",
                       E.scale_rgb(PAL["cyan_soft"], 0.62), bg=(10, 12, 22), glow=0.18)
        else:
            c.put_text(3, 1, " SESSION #14 // CHRONOS PROTOCOL ",
                       E.scale_rgb(PAL["cyan_soft"], 0.58), bg=(10, 12, 22), glow=0.15)

        if i == 15:
            keyframe_canvas = c.copy()

        chromatic = 1 if i in (15, 31) else 0
        vhs_tear = 0.22 if i == 31 else 0.0
        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.14,
            bloom_strength=0.70,
            bloom_radius=8.5,
            chromatic=chromatic,
            vignette=0.34,
            vhs_tear=vhs_tear,
            frame_seed=i + 300,
        ))
        durs.append(95 if i not in (10, 20) else 115)  # 30*95 + 2*115 = 3080ms (~3.0s)

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        "08_psychiatrist_office",
        "The Psychiatrist — Session",
        "Characters",
        "Tense Venetian-blind moonlight cuts across the Psychiatrist's office as his round glasses glint, the wall clock ticks, and an open Chronos syringe case pulses before Subject Zero.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["psychiatrist", "chronos", "office", "zero", "noir", "therapy"],
    )


# ===========================================================================
# QA Strip Builder (4 rows x 3 keyframes per piece)
# ===========================================================================
def build_qa_strip(metas: list[dict], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    picks = {
        "05_subject_zero_slash": [3, 9, 12],
        "06_fifteen_dragon_dash": [3, 11, 19],
        "07_little_girl_dinos": [0, 10, 22],
        "08_psychiatrist_office": [3, 15, 25],
    }
    tw, th = 440, 302
    pad = 14
    label_h = 26
    sheet_w = 3 * tw + 4 * pad
    sheet_h = 4 * (th + label_h) + 5 * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (12, 10, 20))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 15)
    except OSError:
        font = ImageFont.load_default()

    for row_idx, m in enumerate(metas):
        gif_path = os.path.join(ROOT, m["gif"])
        im = Image.open(gif_path)
        n = getattr(im, "n_frames", 1)
        f_indices = picks.get(m["id"], [0, n // 2, n - 1])
        for col_idx, fi in enumerate(f_indices):
            im.seek(min(fi, n - 1))
            frame_rgb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x = pad + col_idx * (tw + pad)
            y = pad + row_idx * (th + label_h + pad)
            dr.text((x + 4, y + 3), f"{m['id']}  [frame {fi}/{n - 1}]", fill=(232, 240, 255), font=font)
            sheet.paste(frame_rgb, (x, y + label_h))
            dr.rectangle((x - 1, y + label_h - 1, x + tw, y + label_h + th), outline=(72, 62, 104), width=1)

    sheet.save(out_path, optimize=True)
    print(f"QA strip saved -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    print("Building Katana ZERO ASCII Pack 2 (Protagonists)...")
    metas = [
        build_subject_zero_slash(),
        build_fifteen_dragon_dash(),
        build_little_girl_dinos(),
        build_psychiatrist_office(),
    ]
    for m in metas:
        print(
            f"  [OK] {m['id']}: {m['frames']}f, {m['duration_total_ms']}ms, "
            f"{m['width']}x{m['height']}, {m['size_kb']} KB"
        )
    qa_path = os.path.join(ROOT, "_qa", "pack_02.png")
    build_qa_strip(metas, qa_path)


if __name__ == "__main__":
    main()
