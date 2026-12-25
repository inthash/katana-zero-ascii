"""
Pack 4 — Nightmares & Lore
Katana ZERO Animated ASCII CRT GIFs:
  13_comedy_and_tragedy     — Comedy & Tragedy — The Masked Men
  14_psychiatrist_boss_form — Secret Boss — Chronos Withdrawal
  15_leon_slaughterhouse    — Leon von Alvensleben — Slaughterhouse
  16_cromag_war_flashback   — Cromag War — Flashback Reel
"""
from __future__ import annotations

import math
import os
import random
import sys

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
CATEGORY = "Nightmares & Lore"


# ---------------------------------------------------------------------------
# Small Helpers
# ---------------------------------------------------------------------------
def _rgba_blank() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _poly_pts(pts: list[tuple[float, float]]) -> list[tuple[int, int]]:
    return [(int(round(x)), int(round(y))) for x, y in pts]


def _draw_capsule_px(
    dr: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    w: float,
    fill: tuple[int, int, int, int],
) -> None:
    dr.line([(x0, y0), (x1, y1)], fill=fill, width=max(1, int(round(w))))
    r = w * 0.5
    dr.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=fill)
    dr.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=fill)


def _clear_oval_bg(canvas: E.AsciiCanvas, cx_px: float, cy_px: float, rx_px: float, ry_px: float, bg: E.RGB) -> None:
    """Darken an oval on canvas so glowing rings behind masks never bleed through eye sockets."""
    cx = cx_px / 4.0
    cy = cy_px / (4.0 * ASP)
    rx = rx_px / 4.0
    ry = ry_px / (4.0 * ASP)
    for y in range(max(0, int(cy - ry) - 1), min(ROWS, int(cy + ry) + 2)):
        for x in range(max(0, int(cx - rx) - 1), min(COLS, int(cx + rx) + 2)):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                canvas.bg[y, x] = bg
                canvas.chars[y, x] = 32
                canvas.glow[y, x] *= 0.08


def _composite_hero(
    canvas: E.AsciiCanvas,
    img: Image.Image,
    edge_thresh: float = 0.22,
    glow_thresh: float = 0.58,
    glow_scale: float = 0.65,
    bg_mix: float = 0.30,
    ramp: str = E.RAMP_SIMPLE,
    lum_floor: float = 0.03,
) -> None:
    canvas.composite_raster_ascii(
        img,
        ramp=ramp,
        edge_chars=True,
        edge_thresh=edge_thresh,
        lum_floor=lum_floor,
        glow_thresh=glow_thresh,
        glow_scale=glow_scale,
        bg_mix=bg_mix,
    )


def _stamp_silhouette_dark(canvas: E.AsciiCanvas, img: Image.Image, fill_bg: E.RGB = (12, 8, 10)) -> None:
    """Occlude the canvas behind opaque pixels of a true-proportion RGBA silhouette cleanly."""
    rgba = img.convert("RGBA").resize((COLS, ROWS), Image.Resampling.BILINEAR)
    arr = np.asarray(rgba, dtype=np.float32) / 255.0
    alpha = arr[:, :, 3]
    for y in range(ROWS):
        for x in range(COLS):
            if alpha[y, x] > 0.55:
                canvas.bg[y, x] = fill_bg
                canvas.chars[y, x] = 32
                canvas.glow[y, x] *= 0.12


def _add_seam_particles(
    canvas: E.AsciiCanvas,
    u: float,
    count: int,
    seed: int,
    chars: str,
    color_a: E.RGB,
    color_b: E.RGB,
    x_range: tuple[int, int] = (0, COLS - 1),
    y_range: tuple[int, int] = (0, ROWS - 1),
    vy_cycles: int = 1,
    vx_cycles: int = 0,
    glow: float = 0.20,
    twinkle: bool = True,
) -> None:
    rng = random.Random(seed)
    x0, x1 = x_range
    y0, y1 = y_range
    w = max(1, x1 - x0 + 1)
    h = max(1, y1 - y0 + 1)
    for _ in range(count):
        bx = rng.random()
        by = rng.random()
        sp_y = rng.choice([1, 1, 2]) * vy_cycles
        sp_x = rng.choice([-1, 0, 1]) * vx_cycles if vx_cycles else 0
        ph = rng.random() * math.tau
        mix = rng.random()
        ch = rng.choice(chars)
        fx = (bx + u * sp_x) % 1.0
        fy = (by + u * sp_y) % 1.0
        px = int(x0 + fx * w)
        py = int(y0 + fy * h)
        br = (0.45 + 0.55 * (0.5 + 0.5 * math.sin(u * math.tau * 2 + ph))) if twinkle else rng.uniform(0.5, 1.0)
        col = E.scale_rgb(E.lerp_rgb(color_a, color_b, mix), br)
        if x0 <= px <= x1 and y0 <= py <= y1:
            canvas.set_cell(px, py, ch, col, glow=glow * br)


def _draw_spotlight_cone(
    canvas: E.AsciiCanvas,
    apex_x: float,
    base_half_w: float,
    color: E.RGB,
    intensity: float,
    y_end: int = ROWS - 4,
    phase: float = 0.0,
) -> None:
    if intensity <= 0.03:
        return
    for y in range(0, min(ROWS, y_end)):
        t = y / max(1, y_end - 1)
        hw = 2.4 + t * base_half_w
        fall_y = (1.0 - 0.55 * t) * intensity
        xa = max(0, int(apex_x - hw - 1))
        xb = min(COLS - 1, int(apex_x + hw + 1))
        for x in range(xa, xb + 1):
            d = abs(x - apex_x) / max(0.5, hw)
            if d > 1.0:
                continue
            edge = (1.0 - d * d) ** 1.4
            a = edge * fall_y
            canvas.blend_bg(x, y, color, a * 0.20)
            canvas.add_glow(x, y, color, a * 0.16)
            if 0.87 < d <= 1.0 and y % 2 == 0 and a > 0.06:
                ch = "/" if x < apex_x else "\\"
                canvas.set_cell(x, y, ch, E.scale_rgb(color, min(1.0, a * 1.3)), glow=a * 0.28)
            elif d < 0.72 and a > 0.16 and (x * 41 + y * 19 + int(phase * 4)) % 37 == 0:
                canvas.set_cell(x, y, ".", E.scale_rgb(color, min(1.0, a * 1.1)), glow=a * 0.18)


def _draw_dashed_ring(
    canvas: E.AsciiCanvas,
    cx: float,
    cy: float,
    r: float,
    color: E.RGB,
    strength: float,
    phase: float = 0.0,
    ch_main: str = ":",
    ch_hi: str = "*",
) -> None:
    if strength <= 0.04 or r <= 0.5:
        return
    steps = max(28, int(r * 4.5))
    for k in range(steps):
        ang = (k / steps) * math.tau + phase
        x = cx + math.cos(ang) * r
        y = cy + math.sin(ang) * (r / ASP)
        ix, iy = int(round(x)), int(round(y))
        if not canvas.in_bounds(ix, iy):
            continue
        pulse = 0.52 + 0.48 * math.sin(ang * 4.0 - phase * 2.0)
        if pulse > 0.28:
            c = ch_hi if pulse > 0.82 else (ch_main if pulse > 0.52 else ".")
            col = E.scale_rgb(color, min(1.0, strength * pulse))
            canvas.set_cell(ix, iy, c, col, glow=strength * pulse * 0.58)


# ---------------------------------------------------------------------------
# PIECE 1: Comedy & Tragedy — The Masked Men
# ---------------------------------------------------------------------------
def _draw_masked_figure(
    dr_occ: ImageDraw.ImageDraw,
    dr: ImageDraw.ImageDraw,
    cx: float,
    top_y: float,
    is_comedy: bool,
    u: float,
    glitch: bool,
) -> None:
    """
    Tall sleek levitating theatrical men:
      is_comedy=True  -> Bright GOLD grinning mask + high collar obsidian trenchcoat
      is_comedy=False -> Cool SILVER weeping mask + high collar obsidian trenchcoat
    """
    ang = u * math.tau
    sway = math.sin(ang + (0.0 if is_comedy else math.pi)) * 4.0
    hem_a = math.sin(ang * 2.0 + (0.3 if is_comedy else 2.2)) * 7.0
    hem_b = math.cos(ang * 2.0 + (1.0 if is_comedy else 3.4)) * 6.0

    if is_comedy:
        rim = (255, 214, 78, 255)
        rim_soft = (176, 122, 36, 255)
        coat_dark = (20, 16, 28, 255)
        coat_mid = (46, 38, 56, 255)
        coat_hi = (118, 86, 44, 255)
        m_hi = (255, 248, 196, 255)
        m_main = (255, 206, 52, 255)
        m_mid = (202, 134, 26, 255)
        m_shade = (112, 62, 14, 255)
        eye_flare = (255, 58, 84, 255) if glitch else (255, 232, 120, 255)
    else:
        rim = (138, 238, 255, 255)
        rim_soft = (82, 142, 186, 255)
        coat_dark = (16, 20, 34, 255)
        coat_mid = (38, 48, 72, 255)
        coat_hi = (98, 132, 176, 255)
        m_hi = (248, 252, 255, 255)
        m_main = (204, 220, 242, 255)
        m_mid = (128, 152, 190, 255)
        m_shade = (64, 82, 118, 255)
        eye_flare = (0, 252, 255, 255) if glitch else (168, 238, 255, 255)

    # 1. Angular tailored shoulders & flowing waist-tapered trenchcoat silhouette (ends y~top_y+204!)
    coat_pts = [
        (cx - 18, top_y + 72),
        (cx - 50, top_y + 84),          # crisp broad left shoulder
        (cx - 46, top_y + 114),
        (cx - 32 + sway * 0.2, top_y + 132),   # subtle tailored waist cinch!
        (cx - 54 + hem_a * 0.6, top_y + 196),
        (cx - 34 + hem_b * 0.7, top_y + 186),
        (cx - 18 + sway * 0.5, top_y + 204),
        (cx + sway * 0.4, top_y + 180),
        (cx + 18 + sway * 0.5, top_y + 204),
        (cx + 34 + hem_a * 0.7, top_y + 186),
        (cx + 54 + hem_b * 0.6, top_y + 196),
        (cx + 32 + sway * 0.2, top_y + 132),
        (cx + 46, top_y + 114),
        (cx + 50, top_y + 84),          # crisp broad right shoulder
        (cx + 18, top_y + 72),
    ]
    dr_occ.polygon(_poly_pts(coat_pts), fill=(255, 255, 255, 255))
    dr.polygon(_poly_pts(coat_pts), fill=coat_dark)

    # Subtle inner double-breasted coat lapels & sharp outer rim-light
    dr.polygon(
        _poly_pts([
            (cx - 28, top_y + 82),
            (cx - 10, top_y + 116),
            (cx + 10, top_y + 116),
            (cx + 28, top_y + 82),
            (cx + 18, top_y + 74),
            (cx - 18, top_y + 74),
        ]),
        fill=coat_mid,
    )
    # Dark vertical center slit
    dr.line([(cx, top_y + 92), (cx + sway * 0.4, top_y + 180)], fill=(12, 10, 18, 255), width=4)
    # Tie / ascot glint beneath collar
    dr.polygon(_poly_pts([(cx - 5, top_y + 82), (cx + 5, top_y + 82), (cx + 3, top_y + 106), (cx, top_y + 112), (cx - 3, top_y + 106)]), fill=rim_soft)
    # Sculpted vertical fabric drape highlights
    dr.line([(cx - 24, top_y + 134), (cx - 40 + hem_a * 0.5, top_y + 192)], fill=coat_hi, width=2)
    dr.line([(cx + 24, top_y + 134), (cx + 40 + hem_b * 0.5, top_y + 192)], fill=coat_hi, width=2)
    # Crisp glowing shoulder & coat outer rim!
    dr.line([(cx - 50, top_y + 84), (cx - 18, top_y + 72)], fill=rim, width=4)
    dr.line([(cx + 50, top_y + 84), (cx + 18, top_y + 72)], fill=rim, width=4)
    dr.line([(cx - 50, top_y + 84), (cx - 32 + sway * 0.2, top_y + 132), (cx - 54 + hem_a * 0.6, top_y + 196)], fill=rim, width=3)
    dr.line([(cx + 50, top_y + 84), (cx + 32 + sway * 0.2, top_y + 132), (cx + 54 + hem_b * 0.6, top_y + 196)], fill=rim, width=3)

    # 2. Expressive arms & crisp gloved hands emerging naturally from broad shoulders
    if is_comedy:
        # Left arm curved gracefully outward with upturned theatrical palm
        _draw_capsule_px(dr_occ, cx - 48, top_y + 88, cx - 64, top_y + 126, 15, (255, 255, 255, 255))
        _draw_capsule_px(dr_occ, cx - 64, top_y + 126, cx - 72, top_y + 98 + math.sin(ang) * 4, 12, (255, 255, 255, 255))
        _draw_capsule_px(dr, cx - 48, top_y + 88, cx - 64, top_y + 126, 14, coat_mid)
        dr.line([(cx - 55, top_y + 88), (cx - 70, top_y + 126)], fill=rim, width=3)
        _draw_capsule_px(dr, cx - 64, top_y + 126, cx - 72, top_y + 100 + math.sin(ang) * 4, 11, coat_dark)
        hy = top_y + 92 + math.sin(ang) * 4
        dr.ellipse([cx - 80, hy - 8, cx - 64, hy + 8], fill=m_main, outline=m_hi, width=2)
        # Right arm bent subtly across waist
        _draw_capsule_px(dr_occ, cx + 48, top_y + 88, cx + 56, top_y + 128, 14, (255, 255, 255, 255))
        _draw_capsule_px(dr, cx + 48, top_y + 88, cx + 56, top_y + 128, 13, coat_mid)
        _draw_capsule_px(dr, cx + 56, top_y + 128, cx + 30, top_y + 126, 10, coat_dark)
        dr.ellipse([cx + 22, top_y + 119, cx + 36, top_y + 132], fill=m_mid, outline=rim, width=1)
    else:
        # Tragedy: solemn lowered right arm, pensive hand raised near collar on left
        _draw_capsule_px(dr_occ, cx + 48, top_y + 88, cx + 64, top_y + 126, 15, (255, 255, 255, 255))
        _draw_capsule_px(dr_occ, cx + 64, top_y + 126, cx + 74, top_y + 106 - math.sin(ang) * 4, 12, (255, 255, 255, 255))
        _draw_capsule_px(dr, cx + 48, top_y + 88, cx + 64, top_y + 126, 14, coat_mid)
        dr.line([(cx + 55, top_y + 88), (cx + 70, top_y + 126)], fill=rim, width=3)
        _draw_capsule_px(dr, cx + 64, top_y + 126, cx + 74, top_y + 106 - math.sin(ang) * 4, 11, coat_dark)
        hy = top_y + 102 - math.sin(ang) * 4
        dr.ellipse([cx + 66, hy - 8, cx + 82, hy + 8], fill=m_main, outline=m_hi, width=2)
        _draw_capsule_px(dr_occ, cx - 48, top_y + 88, cx - 56, top_y + 126, 14, (255, 255, 255, 255))
        _draw_capsule_px(dr, cx - 48, top_y + 88, cx - 56, top_y + 126, 13, coat_mid)
        _draw_capsule_px(dr, cx - 56, top_y + 126, cx - 28, top_y + 120, 10, coat_dark)
        dr.ellipse([cx - 35, top_y + 113, cx - 21, top_y + 126], fill=m_mid, outline=rim, width=1)

    # 3. Sharp high upturned coat collar cradling the neck (kept below mask sides so oval pops!)
    collar = [
        (cx - 36, top_y + 78),
        (cx - 42, top_y + 54),
        (cx - 24, top_y + 62),
        (cx, top_y + 78),
        (cx + 24, top_y + 62),
        (cx + 42, top_y + 54),
        (cx + 36, top_y + 78),
    ]
    dr_occ.polygon(_poly_pts(collar), fill=(255, 255, 255, 255))
    dr.polygon(_poly_pts(collar), fill=(20, 16, 28, 255))
    dr.line([(cx - 42, top_y + 54), (cx - 24, top_y + 62), (cx, top_y + 78), (cx + 24, top_y + 62), (cx + 42, top_y + 54)], fill=rim, width=3)

    # 4. Sleek shadowed head/hair backing (oval silhouette slightly wider above)
    mcx = cx + sway * 0.15
    mcy = top_y + 36
    dr_occ.ellipse([mcx - 36, mcy - 38, mcx + 36, mcy + 36], fill=(255, 255, 255, 255))
    dr.ellipse([mcx - 35, mcy - 37, mcx + 35, mcy + 34], fill=(16, 14, 24, 255), outline=rim_soft, width=2)

    # 5. SCULPTED ICONIC THEATRICAL MASK (clean smooth metallic dome -> razor-legible eyes/mouth!)
    mask_pts = []
    for k in range(32):
        th = (k / 32.0) * math.tau
        sy = math.sin(th)
        sx = math.cos(th)
        taper = 1.0 - 0.22 * max(0.0, sy)
        mask_pts.append((mcx + sx * 32.0 * taper, mcy + sy * 36.0))
    dr.polygon(_poly_pts(mask_pts), fill=m_mid)
    inner_pts = [(x * 0.90 + mcx * 0.10, y * 0.90 + (mcy - 1) * 0.10) for x, y in mask_pts]
    dr.polygon(_poly_pts(inner_pts), fill=m_main)
    # Soft glossy sheen only on upper brow (no noisy internal Sobel ovals near eyes!)
    dr.ellipse([mcx - 16, mcy - 31, mcx + 16, mcy - 19], fill=m_hi)
    dr.polygon(_poly_pts(mask_pts), outline=m_hi)

    hole = (8, 4, 12, 255)
    if is_comedy:
        # Clean arched happy-eerie UPWARD crescent eye slits (^ ^)
        for ex_s in (-1, 1):
            ex = mcx + ex_s * 13
            ey = mcy - 8
            dr.arc([ex - 8, ey - 7, ex + 8, ey + 9], start=190, end=350, fill=hole, width=7)
            if glitch:
                dr.ellipse([ex - 3, ey - 5, ex + 3, ey], fill=eye_flare)
        # DRAMATIC BOLD U-SHAPED THEATRICAL GRIN!
        drop = 4 if glitch else 0
        smile_pts = [
            (mcx - 22, mcy + 5),
            (mcx - 15, mcy + 21 + drop),
            (mcx, mcy + 26 + drop),
            (mcx + 15, mcy + 21 + drop),
            (mcx + 22, mcy + 5),
            (mcx + 13, mcy + 14),
            (mcx, mcy + 16),
            (mcx - 13, mcy + 14),
        ]
        dr.polygon(_poly_pts(smile_pts), fill=hole)
        if glitch:
            for tx in (-10, 0, 10):
                dr.line([(mcx + tx, mcy + 15), (mcx + tx, mcy + 22)], fill=(255, 232, 168, 255), width=2)
    else:
        # Mournful sloping eyes + unmistakable glowing silver-cyan teardrop trails!
        for ex_s in (-1, 1):
            ex = mcx + ex_s * 13
            ey = mcy - 8
            dr.arc([ex - 8, ey - 9, ex + 8, ey + 7], start=10, end=170, fill=hole, width=7)
            if glitch:
                dr.ellipse([ex - 3, ey - 1, ex + 3, ey + 4], fill=eye_flare)
            # Bold vertical glistening tear tracks streaming down past cheeks!
            tx = ex + 4 * ex_s
            t_col = (108, 248, 255, 255)
            dr.line([(tx, ey + 6), (tx + ex_s * 2, ey + 38)], fill=t_col, width=4)
            dp = (u * 2.0 + (0.0 if ex_s < 0 else 0.5)) % 1.0
            dy = ey + 16 + dp * 42
            dr.ellipse([tx - 3 + ex_s, dy - 3, tx + 3 + ex_s, dy + 3], fill=(238, 252, 255, 255))
        # DRAMATIC BOLD INVERTED FROWN!
        frown_pts = [
            (mcx - 21, mcy + 24),
            (mcx - 13, mcy + 11),
            (mcx, mcy + 8),
            (mcx + 13, mcy + 11),
            (mcx + 21, mcy + 24),
            (mcx + 12, mcy + 18),
            (mcx, mcy + 16),
            (mcx - 12, mcy + 18),
        ]
        dr.polygon(_poly_pts(frown_pts), fill=hole)


def build_comedy_and_tragedy() -> dict:
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None

    glitch_set = {13, 14, 27, 28}
    for i in range(n_frames):
        u = i / n_frames
        ang = u * math.tau
        is_glitch = i in glitch_set

        canvas = E.AsciiCanvas(COLS, ROWS, bg=E.PAL["void"], aspect=ASP)
        canvas.fill_gradient_v((4, 2, 10), (14, 8, 24))

        spot_l = 0.30 + 0.70 * (0.5 + 0.5 * math.cos(ang))
        spot_r = 0.30 + 0.70 * (0.5 - 0.5 * math.cos(ang))
        if is_glitch:
            spot_l, spot_r = 0.90, 0.90
        _draw_spotlight_cone(canvas, 31.5, 17.0, E.PAL["gold"], spot_l * 0.74, y_end=33, phase=ang)
        _draw_spotlight_cone(canvas, 71.5, 17.0, E.PAL["cyan_soft"], spot_r * 0.74, y_end=33, phase=ang + 1.5)

        # Generous breathing room above heads AND well clear of row 35 whisper text!
        bob_l_px = -6.0 * math.sin(ang)
        bob_r_px = 6.0 * math.sin(ang)
        com_top = 34.0 + bob_l_px
        tra_top = 34.0 + bob_r_px

        com_cy = (com_top + 34.0) / (4.0 * ASP)
        tra_cy = (tra_top + 34.0) / (4.0 * ASP)
        for ring_k in range(3):
            rp = (u * 2.0 + ring_k / 3.0) % 1.0
            rad = 10.0 + rp * 20.0
            st = (1.0 - rp) * (0.95 if not is_glitch else 1.0)
            _draw_dashed_ring(canvas, 31.5, com_cy, rad, E.PAL["gold"], st * (0.55 + 0.45 * spot_l), phase=ang + ring_k, ch_main="o", ch_hi="*")
            _draw_dashed_ring(canvas, 71.5, tra_cy, rad, E.PAL["cyan"], st * (0.55 + 0.45 * spot_r), phase=-ang - ring_k, ch_main="o", ch_hi="*")

        canvas.add_glow_radial(31.5, com_cy, 15.0, E.PAL["amber"], strength=0.35 * spot_l, tint_bg=0.14)
        canvas.add_glow_radial(71.5, tra_cy, 15.0, E.PAL["cyan"], strength=0.35 * spot_r, tint_bg=0.14)

        _add_seam_particles(
            canvas, u, count=36, seed=101, chars=".:~^'`",
            color_a=(90, 72, 130), color_b=(168, 148, 210),
            x_range=(4, COLS - 5), y_range=(4, ROWS - 5), vy_cycles=-1, glow=0.16,
        )

        # Levitation mist band beneath hovering coat tails (row 32)
        for x in range(14, COLS - 14):
            wave = 0.5 + 0.5 * math.sin(x * 0.20 + ang * 2.0)
            if x % 2 == 0 and wave > 0.32:
                col = E.lerp_rgb((118, 92, 54), (58, 118, 148), (x - 14) / (COLS - 28))
                canvas.set_cell(x, 32, "~" if wave > 0.68 else ".", E.scale_rgb(col, 0.85 * wave), glow=0.18)

        _clear_oval_bg(canvas, 126.0, com_top + 34.0, 30.0, 34.0, bg=(8, 4, 12))
        _clear_oval_bg(canvas, 286.0, tra_top + 34.0, 30.0, 34.0, bg=(6, 6, 16))

        # Render sleek occluded silhouettes + crisp metallic masks!
        occ, dr_occ = _rgba_blank()
        img, dr = _rgba_blank()
        _draw_masked_figure(dr_occ, dr, 126.0, com_top, is_comedy=True, u=u, glitch=is_glitch)
        _draw_masked_figure(dr_occ, dr, 286.0, tra_top, is_comedy=False, u=u, glitch=is_glitch)
        _stamp_silhouette_dark(canvas, occ, fill_bg=(10, 6, 16))
        _composite_hero(
            canvas, img, edge_thresh=0.26, glow_thresh=0.50, glow_scale=0.66,
            bg_mix=0.34, ramp=E.RAMP_SIMPLE, lum_floor=0.04,
        )

        # Vertical subtle divider rune
        for y in range(6, 30):
            if (y + i) % 3 == 0:
                canvas.set_cell(51, y, ":" if y % 2 else ".", E.scale_rgb((150, 120, 185), 0.35), glow=0.12)

        # Crisp short VHS glitch slice lines (subtle so masks remain unmistakably legible!)
        if is_glitch:
            rng = random.Random(i * 77 + 3)
            for _ in range(5):
                gy = rng.randint(15, 31)
                gx0 = rng.randint(10, 48)
                gx1 = min(COLS - 8, gx0 + rng.randint(12, 26))
                col = E.PAL["cyan"] if rng.random() < 0.5 else E.PAL["gold"]
                for x in range(gx0, gx1):
                    canvas.set_cell(x, gy, rng.choice("=-~:/"), col, glow=0.52)

        # Clean negative-space bottom whisper text (completely unobstructed!)
        if is_glitch:
            canvas.put_text_center(35, "L I F E  /  D E A T H", E.PAL["white"], bg=(12, 4, 20), glow=0.65)
        elif i < n_frames // 2:
            fade = math.sin((i / (n_frames // 2)) * math.pi)
            if fade > 0.10:
                canvas.put_text_center(35, "L I F E . . .", E.scale_rgb(E.PAL["gold"], 0.40 + 0.60 * fade), glow=0.45 * fade)
        else:
            fade = math.sin(((i - n_frames // 2) / (n_frames // 2)) * math.pi)
            if fade > 0.10:
                canvas.put_text_center(35, "D E A T H . . .", E.scale_rgb(E.PAL["cyan_soft"], 0.40 + 0.60 * fade), glow=0.45 * fade)

        bc = (72, 68, 96)
        for dx in range(3):
            canvas.set_cell(2 + dx, 1, "=" if dx else "+", bc, glow=0.1)
            canvas.set_cell(COLS - 3 - dx, 1, "=" if dx else "+", bc, glow=0.1)
            canvas.set_cell(2 + dx, ROWS - 2, "=" if dx else "+", bc, glow=0.1)
            canvas.set_cell(COLS - 3 - dx, ROWS - 2, "=" if dx else "+", bc, glow=0.1)
        canvas.put_text(6, 1, "THE MASKS", E.scale_rgb(E.PAL["silver"], 0.48), glow=0.15)
        canvas.put_text(COLS - 14, 1, "??:??:??", E.scale_rgb(E.PAL["gold"] if i < 16 else E.PAL["cyan_soft"], 0.48), glow=0.15)

        if i == 8:
            keyframe = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.14,
            bloom_strength=0.68,
            bloom_radius=8.5,
            chromatic=3 if is_glitch else 0,
            vignette=0.34,
            vhs_tear=0.36 if is_glitch else 0.0,
            grain=0.0,
            frame_seed=i,
        )
        frames.append(rendered)
        durs.append(60 if is_glitch else (120 if i in (0, 16) else 95))

    assert keyframe is not None
    return E.export_piece(
        ROOT,
        "13_comedy_and_tragedy",
        "Comedy & Tragedy — The Masked Men",
        CATEGORY,
        "The enigmatic duo in bright gold (grinning Comedy) and cool silver (weeping Tragedy) masks levitating beneath alternating spotlights and psychokinetic rings.",
        frames,
        keyframe,
        durations_ms=durs,
        colors=128,
        tags=["comedy", "tragedy", "masks", "gold", "silver", "lore", "vhs"],
    )


# ---------------------------------------------------------------------------
# PIECE 2: Secret Boss — Chronos Withdrawal
# ---------------------------------------------------------------------------
def _draw_syringe_px(
    dr: ImageDraw.ImageDraw,
    bx: float,
    by: float,
    ang_rad: float,
    scale: float,
    liquid_col: tuple[int, int, int, int],
    outline_col: tuple[int, int, int, int],
) -> None:
    ca, sa = math.cos(ang_rad), math.sin(ang_rad)
    nx, ny = -sa, ca
    tip_x, tip_y = bx + ca * 34 * scale, by + sa * 34 * scale
    hub_x, hub_y = bx + ca * 10 * scale, by + sa * 10 * scale
    dr.line([(hub_x, hub_y), (tip_x, tip_y)], fill=(255, 255, 255, 255), width=max(3, int(3.2 * scale)))
    b_back_x, b_back_y = bx - ca * 26 * scale, by - sa * 26 * scale
    hw = 7.0 * scale
    barrel = [
        (b_back_x + nx * hw, b_back_y + ny * hw),
        (hub_x + nx * hw, hub_y + ny * hw),
        (hub_x - nx * hw, hub_y - ny * hw),
        (b_back_x - nx * hw, b_back_y - ny * hw),
    ]
    dr.polygon(_poly_pts(barrel), fill=(32, 38, 54, 255), outline=outline_col)
    l_end_x, l_end_y = bx - ca * 16 * scale, by - sa * 16 * scale
    hw_i = 4.6 * scale
    liq = [
        (l_end_x + nx * hw_i, l_end_y + ny * hw_i),
        (hub_x - ca * 2 * scale + nx * hw_i, hub_y - sa * 2 * scale + ny * hw_i),
        (hub_x - ca * 2 * scale - nx * hw_i, hub_y - sa * 2 * scale - ny * hw_i),
        (l_end_x - nx * hw_i, l_end_y - ny * hw_i),
    ]
    dr.polygon(_poly_pts(liq), fill=liquid_col)
    dr.ellipse([tip_x - 3 * scale, tip_y - 3 * scale, tip_x + 3 * scale, tip_y + 3 * scale], fill=liquid_col)
    p_x, p_y = bx - ca * 36 * scale, by - sa * 36 * scale
    dr.line([(b_back_x, b_back_y), (p_x, p_y)], fill=outline_col, width=max(2, int(2.6 * scale)))
    dr.line([(p_x + nx * 8 * scale, p_y + ny * 8 * scale), (p_x - nx * 8 * scale, p_y - ny * 8 * scale)], fill=(245, 248, 255, 255), width=max(3, int(3.2 * scale)))


def _draw_psychiatrist_boss(
    dr_occ: ImageDraw.ImageDraw,
    dr: ImageDraw.ImageDraw,
    u: float,
    pulse: float,
    is_strobe: bool,
    shake_x: float,
    shake_y: float,
) -> None:
    ang = u * math.tau
    cx = W_PX * 0.5 + shake_x
    cy_shift = shake_y + math.sin(ang * 2.0) * 2.5

    crim = (255, 36, 68, 255)
    crim_hi = (255, 132, 154, 255)
    cyan = (24, 242, 255, 255)
    body_dark = (22, 12, 26, 255)
    bone = (234, 218, 228, 255)
    bone_shade = (158, 120, 144, 255)

    # 1. Bold continuous undulating syringe tendrils fanning symmetrically outward!
    tendril_defs = [
        (-1, 178, 56, 72, -36, 0.0, False),
        (-1, 200, 42, 142, -26, 1.3, True),
        (-1, 224, 56, 216, 28, 2.5, False),
        (1, 178, 360, 70, -38, 0.6, True),
        (1, 200, 374, 140, -24, 1.9, False),
        (1, 224, 360, 214, 28, 3.1, True),
    ]
    for side, ay, tx, ty, bend, ph, is_cy in tendril_defs:
        wob = math.sin(ang * 2.0 + ph) * (8.0 + pulse * 6.0)
        sx = cx + side * 62.0
        sy = ay + cy_shift
        ex = tx + side * (pulse * 8.0)
        ey = ty + wob
        mx = (sx + ex) * 0.5
        my = (sy + ey) * 0.5 + bend + math.sin(ang * 3.0 + ph) * 8.0
        col_main = cyan if is_cy else crim
        col_hi = (196, 255, 255, 255) if is_cy else crim_hi

        pts = []
        steps = 18
        for s in range(steps + 1):
            t = s / steps
            omt = 1.0 - t
            pts.append((omt * omt * sx + 2 * omt * t * mx + t * t * ex, omt * omt * sy + 2 * omt * t * my + t * t * ey))
        for s in range(steps):
            t = s / steps
            thick = max(6, int(round(16.0 * (1.0 - 0.50 * t) + pulse * 2.0)))
            dr_occ.line([pts[s], pts[s + 1]], fill=(255, 255, 255, 255), width=thick + 2)
            dr.line([pts[s], pts[s + 1]], fill=col_main, width=thick)
            dr.line([pts[s], pts[s + 1]], fill=(30, 12, 26, 255), width=max(2, thick - 6))
            if s % 2 == 0:
                dr.line([pts[s], pts[s + 1]], fill=col_hi, width=2)

        dx = ex - pts[-2][0]
        dy = ey - pts[-2][1]
        t_ang = math.atan2(dy, dx)
        liq = (255, 48, 86, 255) if not is_cy else (36, 248, 255, 255)
        _draw_syringe_px(dr, ex, ey, t_ang, scale=0.88 + 0.12 * pulse, liquid_col=liq, outline_col=(232, 240, 255, 255))

    # 2. Towering hunched boss shoulders & suit torso
    stretch = pulse * 8.0
    torso = [
        (cx - 122, 286),
        (cx - 114, 206 - stretch * 0.4),
        (cx - 94, 152 - stretch * 0.6),
        (cx - 50, 130 - stretch * 0.4),
        (cx + 50, 130 - stretch * 0.4),
        (cx + 94, 152 - stretch * 0.6),
        (cx + 114, 206 - stretch * 0.4),
        (cx + 122, 286),
    ]
    dr_occ.polygon(_poly_pts(torso), fill=(255, 255, 255, 255))
    dr.polygon(_poly_pts(torso), fill=body_dark)
    # Sharp dual-tone shoulder rim light
    dr.line([(cx - 114, 206), (cx - 94, 152), (cx - 50, 130)], fill=crim, width=5)
    dr.line([(cx + 114, 206), (cx + 94, 152), (cx + 50, 130)], fill=cyan, width=5)
    # Clean crisp suit lapels framing central pulsing heart/veins
    dr.polygon(_poly_pts([(cx - 46, 134), (cx - 18, 286), (cx + 18, 286), (cx + 46, 134)]), fill=(34, 10, 24, 255))
    dr.line([(cx - 46, 134), (cx - 12, 224), (cx - 28, 286)], fill=bone_shade, width=4)
    dr.line([(cx + 46, 134), (cx + 12, 224), (cx + 28, 286)], fill=bone_shade, width=4)
    for vx in (-1, 0, 1):
        vcol = cyan if (is_strobe and vx == 0) else crim
        dr.line([(cx, 206), (cx + vx * 26, 238), (cx + vx * 44, 272)], fill=vcol, width=3)
    dr.ellipse([cx - 13 - pulse * 4, 194 - pulse * 4, cx + 13 + pulse * 4, 220 + pulse * 4], fill=(255, 42, 78, 255), outline=(255, 220, 232, 255), width=2)

    # 3. Distorted elongated terrifying Psychiatrist head!
    hcx = cx + (math.sin(ang * 4.0) * 2.5 if is_strobe else 0.0)
    hcy = 96.0 + cy_shift - stretch * 0.4
    hrx = 58.0
    hry = 76.0 + stretch * 0.6

    dr_occ.ellipse([hcx - hrx, hcy - hry, hcx + hrx, hcy + hry], fill=(255, 255, 255, 255))
    dr.rectangle([hcx - 24, hcy + 42, hcx + 24, hcy + 88], fill=(28, 12, 24, 255))
    dr.ellipse([hcx - hrx, hcy - hry, hcx + hrx, hcy + hry], fill=(38, 20, 34, 255))
    dr.ellipse([hcx - hrx * 0.88, hcy - hry * 0.90, hcx + hrx * 0.88, hcy + hry * 0.55], fill=(116, 84, 108, 255))
    dr.ellipse([hcx - hrx * 0.72, hcy - hry * 0.86, hcx + hrx * 0.68, hcy - hry * 0.06], fill=bone)
    jaw = [
        (hcx - hrx * 0.84, hcy + 6),
        (hcx - hrx * 0.66, hcy + hry * 0.74),
        (hcx, hcy + hry * 1.02),
        (hcx + hrx * 0.66, hcy + hry * 0.74),
        (hcx + hrx * 0.84, hcy + 6),
    ]
    dr.polygon(_poly_pts(jaw), fill=(172, 136, 156, 255))
    dr.arc([hcx - hrx, hcy - hry, hcx + hrx, hcy + hry], start=95, end=270, fill=crim, width=5)
    dr.arc([hcx - hrx, hcy - hry, hcx + hrx, hcy + hry], start=270, end=85, fill=cyan, width=5)

    # Crooked spectacles + blazing hollow red/cyan eyes!
    eye_y = hcy - 18
    for s_idx, ex_s in enumerate((-1, 1)):
        ex = hcx + ex_s * 24
        dr.ellipse([ex - 16, eye_y - 16, ex + 16, eye_y + 15], fill=(10, 4, 12, 255))
        dr.ellipse([ex - 19, eye_y - 18, ex + 19, eye_y + 17], outline=(242, 232, 248, 255), width=2)
        e_col = (cyan if s_idx == 0 else crim) if is_strobe else (crim if s_idx == 0 else cyan)
        pr = 7 + pulse * 3
        dr.ellipse([ex - pr, eye_y - pr * 0.9, ex + pr, eye_y + pr * 0.9], fill=e_col)
        dr.ellipse([ex - pr * 0.42, eye_y - pr * 0.42, ex + pr * 0.42, eye_y + pr * 0.42], fill=(255, 255, 255, 255))
        dr.line([(ex, eye_y + 11), (ex, eye_y + 24 + pulse * 6)], fill=e_col, width=3)
    dr.line([(hcx - 5, eye_y - 2), (hcx + 5, eye_y - 2)], fill=(248, 240, 252, 255), width=3)

    # Sunken dark nasal cavity
    dr.polygon(_poly_pts([(hcx - 4, hcy + 4), (hcx + 4, hcy + 4), (hcx + 7, hcy + 14), (hcx - 7, hcy + 14)]), fill=(14, 4, 14, 255))

    # WIDE RAZOR-SHARP MANIC JAGGED GRIN (stays high contrast even on strobe frames!)
    gy0 = hcy + 19
    gy1 = hcy + 58 + pulse * 10
    mouth = [
        (hcx - 50, gy0 - 5),
        (hcx - 32, gy0 + 7),
        (hcx, gy0 + 11),
        (hcx + 32, gy0 + 7),
        (hcx + 50, gy0 - 5),
        (hcx + 38, gy1 - 5),
        (hcx + 16, gy1 + 5),
        (hcx, gy1 + 8),
        (hcx - 16, gy1 + 5),
        (hcx - 38, gy1 - 5),
    ]
    dr.polygon(_poly_pts(mouth), fill=(8, 2, 10, 255), outline=(255, 76, 112, 255))
    for tx in range(-36, 37, 12):
        curve = (1.0 - (tx / 50.0) ** 2) * 9.0
        dr.polygon(
            _poly_pts([(hcx + tx - 3.5, gy0 + curve), (hcx + tx + 3.5, gy0 + curve), (hcx + tx, gy0 + curve + 12)]),
            fill=(255, 250, 252, 255),
        )
        if abs(tx) <= 28:
            dr.polygon(
                _poly_pts([(hcx + tx - 3.0, gy1 - (1.0 - curve / 9.0) * 5), (hcx + tx + 3.0, gy1 - (1.0 - curve / 9.0) * 5), (hcx + tx, gy1 - 14)]),
                fill=(235, 204, 224, 255),
            )


def _draw_cracked_pill(canvas: E.AsciiCanvas, cx: int, cy: int, flipped: bool, glow: float) -> None:
    if not (3 <= cx <= COLS - 6 and 3 <= cy <= ROWS - 4):
        return
    c1 = E.PAL["cyan"] if not flipped else E.PAL["crimson"]
    c2 = E.PAL["white"] if not flipped else E.PAL["hot_pink"]
    canvas.put_text(cx - 2, cy, "(", E.PAL["silver"], glow=glow * 0.5)
    canvas.put_text(cx - 1, cy, "##", c1, glow=glow)
    canvas.put_text(cx + 1, cy, "/", E.PAL["gold"], glow=glow)
    canvas.put_text(cx + 2, cy, "##", c2, glow=glow)
    canvas.put_text(cx + 4, cy, ")", E.PAL["silver"], glow=glow * 0.5)


def build_psychiatrist_boss() -> dict:
    n_frames = 30
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None

    strobe_frames = {7, 8, 19, 20}
    for i in range(n_frames):
        u = i / n_frames
        beat1 = math.exp(-((i - 7.0) ** 2) / 3.8)
        beat2 = math.exp(-((i - 19.0) ** 2) / 4.2)
        pulse = max(beat1, beat2 * 1.05)
        is_strobe = i in strobe_frames

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(8, 2, 10), aspect=ASP)
        canvas.fill_gradient_v(E.lerp_rgb((6, 2, 12), (24, 4, 14), pulse * 0.45), E.lerp_rgb((16, 4, 14), (48, 6, 22), pulse * 0.65))

        _add_seam_particles(
            canvas, u, count=64, seed=202, chars="|:;!10/\\",
            color_a=(58, 122, 148), color_b=(168, 32, 62),
            vy_cycles=2, glow=0.20 + pulse * 0.20,
        )

        # Rapid heartbeat shock-rings radiating outward
        for rk in range(3):
            rp = (u * 2.0 + rk / 3.0) % 1.0
            rad = 11.0 + rp * 46.0
            st = (1.0 - rp) * (0.50 + 0.50 * pulse)
            rcol = E.PAL["cyan"] if (rk == 1 and not is_strobe) else E.PAL["crimson"]
            _draw_dashed_ring(canvas, COLS * 0.5, 16.0, rad, rcol, st, phase=u * math.tau, ch_main=":", ch_hi="#")

        canvas.add_glow_radial(COLS * 0.5, 14.5, 22.0 + pulse * 8.0, E.PAL["crimson"], strength=0.38 + pulse * 0.32, tint_bg=0.14)
        canvas.add_glow_radial(COLS * 0.5 + 8, 13.0, 12.0, E.PAL["cyan"], strength=0.20 + (0.20 if is_strobe else 0.0), tint_bg=0.06)

        rng = random.Random(i * 19 + 5)
        sx = rng.uniform(-5.0, 5.0) if is_strobe else 0.0
        sy = rng.uniform(-2.5, 2.5) if is_strobe else 0.0

        pills = [
            (9, 7, False), (92, 8, True), (10, 29, True), (91, 28, False),
            (20, 34, False), (83, 33, True),
        ]
        for pidx, (px, py, fl) in enumerate(pills):
            by = py + int(round(math.sin(u * math.tau + pidx * 1.1) * 1.3))
            _draw_cracked_pill(canvas, px, by, fl ^ (is_strobe and pidx % 2 == 0), glow=0.35 + pulse * 0.30)

        occ, dr_occ = _rgba_blank()
        img, dr = _rgba_blank()
        _draw_psychiatrist_boss(dr_occ, dr, u, pulse, is_strobe, sx, sy)
        _stamp_silhouette_dark(canvas, occ, fill_bg=(10, 4, 12))
        _composite_hero(
            canvas, img, edge_thresh=0.19, glow_thresh=0.52, glow_scale=0.66,
            bg_mix=0.30, ramp=E.RAMP_SIMPLE, lum_floor=0.04,
        )

        # Thin razor glitch rays emitted from outer edges on strobe (leaves grin & eyes super sharp!)
        if is_strobe:
            for side_x0, side_x1, rcol in ((2, 34, E.PAL["crimson"]), (69, COLS - 3, E.PAL["cyan"])):
                canvas.add_glow_segment(side_x0, 10, side_x1, 10, 1.0, rcol, strength=0.45, tint_bg=0.06)
                for x in range(side_x0, side_x1, 2):
                    canvas.set_cell(x, 10, "-", E.PAL["white"], glow=0.55)

        if is_strobe:
            canvas.put_text_center(36, "T A K E   Y O U R   M E D I C I N E", E.PAL["red_neon"], bg=(18, 2, 10), glow=0.72)
        elif pulse > 0.35:
            canvas.put_text_center(36, "CHRONOS // WITHDRAWAL", E.PAL["cyan"], bg=(10, 4, 14), glow=0.55)
        else:
            canvas.put_text_center(36, "CHRONOS // DEPLETED", E.scale_rgb(E.PAL["crimson"], 0.72), glow=0.25)

        canvas.put_text(3, 1, "ERR://PSYCH_04", E.PAL["crimson"] if is_strobe else E.scale_rgb(E.PAL["crimson"], 0.78), glow=0.35)
        canvas.put_text(COLS - 14, 1, f"BPM: {182 + int(pulse * 58)}", E.PAL["cyan"], glow=0.35)

        if i == 18:
            keyframe = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.15,
            bloom_strength=0.68 + (0.06 if is_strobe else 0.0),
            bloom_radius=8.5,
            chromatic=4 if i in (7, 19) else (3 if is_strobe else 0),
            vignette=0.36,
            vhs_tear=0.44 if is_strobe else (0.10 if pulse > 0.45 else 0.0),
            grain=0.0,
            frame_seed=i,
            tint_rgb=(190, 12, 46) if is_strobe else None,
            tint_alpha=0.06 if is_strobe else 0.0,
        )
        frames.append(rendered)
        durs.append(65 if is_strobe else (115 if i in (0, 13, 25) else 80))

    assert keyframe is not None
    return E.export_piece(
        ROOT,
        "14_psychiatrist_boss_form",
        "Secret Boss — Chronos Withdrawal",
        CATEGORY,
        "The grotesque Psychiatrist hallucination boss looming through crimson/cyan static, flanked by undulating syringe tendrils, heartbeat shock-rings, and cracked pills.",
        frames,
        keyframe,
        durations_ms=durs,
        colors=128,
        tags=["boss", "psychiatrist", "chronos", "horror", "glitch", "secret"],
    )


# ---------------------------------------------------------------------------
# PIECE 3: Leon von Alvensleben — Slaughterhouse
# ---------------------------------------------------------------------------
def _draw_leon_chamber_px(dr_occ: ImageDraw.ImageDraw, dr: ImageDraw.ImageDraw, u: float, alarm: bool) -> None:
    cx = 208.0
    rim = (255, 78, 92, 255) if alarm else (96, 255, 198, 255)
    rim_hi = (255, 224, 228, 255) if alarm else (232, 255, 248, 255)
    body = (16, 22, 24, 255) if not alarm else (28, 12, 16, 255)
    eye = (255, 68, 86, 255) if alarm else (240, 255, 255, 255)
    bob = math.sin(u * math.tau) * 1.4

    # Leon in glowing cryo glass chamber (rows 19..29 -> y=144..222 px)
    leon_pts = [
        (cx - 28, 228),
        (cx - 24, 180 + bob),
        (cx - 10, 170 + bob),
        (cx + 10, 170 + bob),
        (cx + 24, 180 + bob),
        (cx + 28, 228),
    ]
    dr_occ.polygon(_poly_pts(leon_pts), fill=(255, 255, 255, 255))
    dr.polygon(_poly_pts(leon_pts), fill=body)
    dr.line([(cx - 28, 228), (cx - 24, 180 + bob), (cx - 10, 170 + bob)], fill=rim_hi, width=3)
    dr.line([(cx + 28, 228), (cx + 24, 180 + bob), (cx + 10, 170 + bob)], fill=rim_hi, width=3)
    dr.line([(cx - 10, 171 + bob), (cx, 192 + bob), (cx + 10, 171 + bob)], fill=rim, width=2)
    dr_occ.ellipse([cx - 13, 145 + bob, cx + 13, 172 + bob], fill=(255, 255, 255, 255))
    dr.ellipse([cx - 13, 145 + bob, cx + 13, 172 + bob], fill=body, outline=rim_hi, width=2)
    dr.line([(cx - 9, 158 + bob), (cx - 2, 158 + bob)], fill=eye, width=3)
    dr.line([(cx + 2, 158 + bob), (cx + 9, 158 + bob)], fill=eye, width=3)

    # Central monitor flickering surveillance silhouette (inside rows 4..15, y=30..112 px)
    mcx = 208.0
    m_rim = (255, 72, 88, 255) if alarm else (72, 255, 168, 255)
    m_fill = (32, 8, 14, 255) if alarm else (12, 34, 28, 255)
    jitter = math.sin(u * math.tau * 4.0) * (2.5 if alarm else 1.0)
    mon_pts = [
        (mcx - 32 + jitter, 114),
        (mcx - 28 + jitter, 76),
        (mcx - 14 + jitter, 66),
        (mcx + 14 + jitter, 66),
        (mcx + 28 + jitter, 76),
        (mcx + 32 + jitter, 114),
    ]
    dr_occ.polygon(_poly_pts(mon_pts), fill=(255, 255, 255, 255))
    dr.polygon(_poly_pts(mon_pts), fill=m_fill)
    dr.line([(mcx - 32 + jitter, 114), (mcx - 28 + jitter, 76), (mcx - 14 + jitter, 66)], fill=m_rim, width=3)
    dr.line([(mcx + 32 + jitter, 114), (mcx + 28 + jitter, 76), (mcx + 14 + jitter, 66)], fill=m_rim, width=3)
    dr_occ.ellipse([mcx - 15 + jitter, 38, mcx + 15 + jitter, 69], fill=(255, 255, 255, 255))
    dr.ellipse([mcx - 15 + jitter, 38, mcx + 15 + jitter, 69], fill=m_fill, outline=m_rim, width=2)
    dr.line([(mcx - 9 + jitter, 52), (mcx - 3 + jitter, 52)], fill=(255, 255, 255, 255), width=3)
    dr.line([(mcx + 3 + jitter, 52), (mcx + 9 + jitter, 52)], fill=(255, 255, 255, 255), width=3)


def _draw_monitor_frame(
    canvas: E.AsciiCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    label: str,
    accent: E.RGB,
    bg: E.RGB,
    alarm: bool,
    blink: bool,
) -> None:
    canvas.fill_rect(x0, y0, x1, y1, " ", accent, bg)
    canvas.draw_box(x0, y0, x1, y1, accent, bg=None, glow=0.28 if not alarm else 0.42, h_ch="-", v_ch="|", c_ch="+")
    canvas.put_text(x0 + 2, y0, f" {label} ", E.PAL["white"] if alarm else accent, bg=bg, glow=0.35)
    rec_c = E.PAL["red_neon"] if (blink or alarm) else E.scale_rgb(accent, 0.45)
    canvas.set_cell(x1 - 2, y0, "*" if blink else "o", rec_c, bg=bg, glow=0.52 if blink else 0.14)


def _draw_thin_laser(canvas: E.AsciiCanvas, x0: float, y0: float, x1: float, y1: float, color: E.RGB, core: E.RGB) -> None:
    """Razor-thin crisp Katana ZERO laser beam (no thick blurry candy-cane blotches!)."""
    canvas.add_glow_segment(x0, y0, x1, y1, 0.60, color, strength=0.28, tint_bg=0.02)
    dx, dy = x1 - x0, y1 - y0
    steps = max(1, int(max(abs(dx), abs(dy) * 1.8) * 1.25))
    ch = E._angle_char(dx, dy)
    for k in range(steps + 1):
        t = k / steps
        ix = int(round(x0 + dx * t))
        iy = int(round(y0 + dy * t))
        if canvas.in_bounds(ix, iy):
            canvas.set_cell(ix, iy, ch, core if k % 3 == 0 else color, glow=0.34)


def build_leon_slaughterhouse() -> dict:
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None

    alarm_set = {17, 18, 19, 20, 21}
    for i in range(n_frames):
        u = i / n_frames
        ang = u * math.tau
        alarm = i in alarm_set
        blink = (i // 3) % 2 == 0

        if alarm:
            bg_top, bg_bot = (22, 4, 8), (12, 4, 8)
            pri = E.PAL["red_neon"]
            sec = E.PAL["amber"]
            dim = (118, 22, 34)
            scr_bg = (18, 4, 10)
        else:
            bg_top, bg_bot = (4, 12, 12), (6, 18, 16)
            pri = E.PAL["green_crt"]
            sec = E.PAL["cyan"]
            dim = (18, 86, 62)
            scr_bg = (4, 16, 16)

        canvas = E.AsciiCanvas(COLS, ROWS, bg=bg_top, aspect=ASP)
        canvas.fill_gradient_v(bg_top, bg_bot)

        # Symmetrical wall of 7 retro glowing CRT security monitors
        _draw_monitor_frame(canvas, 3, 2, 29, 10, "CAM 01", pri, scr_bg, alarm, blink)
        _draw_monitor_frame(canvas, 3, 12, 29, 20, "CAM 02", sec if not alarm else pri, scr_bg, alarm, not blink)
        _draw_monitor_frame(canvas, 3, 22, 29, 30, "CAM 03", pri, scr_bg, alarm, blink)

        _draw_monitor_frame(canvas, 74, 2, 100, 10, "CAM 04", sec if not alarm else pri, scr_bg, alarm, not blink)
        _draw_monitor_frame(canvas, 74, 12, 100, 20, "CAM 05", pri, scr_bg, alarm, blink)
        _draw_monitor_frame(canvas, 74, 22, 100, 30, "CAM 06", pri, scr_bg, alarm, not blink)

        _draw_monitor_frame(canvas, 32, 2, 71, 18, "CAM 07 // MAIN", pri, scr_bg, alarm, blink)

        # CAM 01: Hallway wireframe + scan bar
        scan1 = 3 + ((i * 2) % 6)
        for y in range(3, 9):
            for x in range(5, 28):
                if y == scan1:
                    canvas.set_cell(x, y, "-" if x % 2 else "=", E.scale_rgb(pri, 0.72), glow=0.28)
                elif (x in (9, 23) and 4 <= y <= 7) or (y in (4, 7) and 9 <= x <= 23):
                    canvas.set_cell(x, y, ":" if y != 4 else "-", dim, glow=0.10)

        # CAM 02: Oscillating ECG/Chronos waveform
        for x in range(5, 28):
            wv = math.sin((x - 5) * 0.48 - ang * 2.0) * 2.1
            wy = int(round(16.0 + wv))
            ch = "^" if wv < -1.3 else ("v" if wv > 1.3 else "-")
            canvas.set_cell(x, wy, ch, pri if not alarm else E.PAL["white"], glow=0.45)

        # CAM 03: Static bars + reticle
        rng3 = random.Random(i * 13 + 9)
        for y in range(23, 29):
            if rng3.random() < 0.40:
                sx = rng3.randint(5, 16)
                canvas.put_text(sx, y, rng3.choice(["==--::", "::::..", "###==="]), E.scale_rgb(pri, 0.48), glow=0.14)
        canvas.put_text_center(26, "[+]" if blink else " + ", sec, cx=16, glow=0.45)

        # CAM 04: Sonar/radar sweep
        rcx, rcy = 87, 6
        for dx in range(-9, 10, 2):
            canvas.set_cell(rcx + dx, rcy, "-", dim, glow=0.08)
        for dy in range(-3, 4):
            canvas.set_cell(rcx, rcy + dy, "|", dim, glow=0.08)
        rx = int(round(rcx + math.cos(ang) * 7.5))
        ry = int(round(rcy + math.sin(ang) * 2.6))
        canvas.draw_line(rcx, rcy, rx, ry, sec, ch="*", glow=0.42)
        canvas.set_cell(rcx + 4, rcy + 1, "O" if blink else "o", E.PAL["red_neon"] if alarm else E.PAL["gold"], glow=0.55)

        # CAM 05: Live spectrum telemetry bars
        for b_idx, bx_col in enumerate(range(77, 98, 2)):
            bh = 1 + int(round((0.5 + 0.5 * math.sin(ang * 2.0 + b_idx * 0.75)) * 4.5))
            for k in range(bh):
                col = E.PAL["white"] if k == bh - 1 else (sec if k % 2 else pri)
                canvas.set_cell(bx_col, 18 - k, "#" if k < bh - 1 else "=", col, glow=0.38)

        # CAM 06: Static horizontal bars
        for y in range(23, 29):
            line_ch = "-" if (y + i) % 2 == 0 else ":"
            canvas.put_text(76, y, line_ch * 22, E.scale_rgb(dim, 0.85), glow=0.08)

        # Central glowing glass cryo chamber (dark high-contrast interior behind Leon!)
        chamber_bg = (3, 12, 14) if not alarm else (18, 4, 8)
        canvas.fill_rect(35, 19, 68, 30, " ", sec, chamber_bg)
        canvas.draw_box(35, 19, 68, 30, sec if not alarm else pri, glow=0.32, h_ch="=", v_ch="|", c_ch="#")
        for gx in (37, 66):
            for gy in range(20, 30):
                canvas.set_cell(gx, gy, "|", E.scale_rgb(sec, 0.42), glow=0.18)
        _add_seam_particles(
            canvas, u, count=14, seed=303, chars=".o*",
            color_a=sec, color_b=(220, 255, 245),
            x_range=(39, 64), y_range=(20, 29), vy_cycles=-1, glow=0.22,
        )

        # Subtle phosphor rim glow around chamber/monitor
        canvas.add_glow_radial(51.5, 10.0, 20.0, pri, strength=0.22 if not alarm else 0.36, tint_bg=0.06)
        canvas.add_glow_radial(51.5, 24.5, 12.0, sec if not alarm else pri, strength=0.24, tint_bg=0.07)

        # Sharp occluded Leon + monitor silhouettes!
        occ, dr_occ = _rgba_blank()
        img, dr = _rgba_blank()
        _draw_leon_chamber_px(dr_occ, dr, u, alarm)
        _stamp_silhouette_dark(canvas, occ, fill_bg=(6, 14, 16) if not alarm else (16, 6, 8))
        _composite_hero(
            canvas, img, edge_thresh=0.17, glow_thresh=0.45, glow_scale=0.62,
            bg_mix=0.22, ramp=E.RAMP_SIMPLE, lum_floor=0.04,
        )

        # Foreground shadowed control console spanning bottom rows 31..35 (clean padding!)
        canvas.fill_rect(8, 31, 95, 35, " ", pri, (6, 10, 12) if not alarm else (16, 4, 8))
        canvas.draw_box(8, 31, 95, 35, E.scale_rgb(pri, 0.65), h_ch="=", v_ch="|", c_ch="+", glow=0.20)
        for lx in range(12, 92, 4):
            led_on = ((lx // 4 + i) % 5 == 0)
            led_col = E.PAL["red_neon"] if (alarm or lx % 12 == 0) else (E.PAL["amber"] if lx % 8 == 0 else pri)
            canvas.set_cell(lx, 33, "O" if led_on else ".", led_col if led_on else E.scale_rgb(led_col, 0.42), glow=0.52 if led_on else 0.08)
        canvas.put_text_center(32, "[  SLAUGHTERHOUSE TERMINAL  //  SUBJECT: NULL  ]", E.scale_rgb(pri, 0.90), glow=0.24)
        canvas.put_text_center(34, "=== [:::::::::::::::] ===  [==][==][==]  === [:::::::::::::::] ===", dim, glow=0.10)

        # Razor-thin sweeping automated RED/MAGENTA laser tripwires drawn BEHIND critical UI labels!
        ly_a = 10.5 + math.sin(ang) * 7.0
        ly_b = 27.5 - math.sin(ang) * 5.0
        laser_col = E.PAL["red_neon"] if alarm else E.PAL["magenta"]
        _draw_thin_laser(canvas, 2, ly_a, 101, ly_b, laser_col, E.PAL["white"])

        ly_c = 28.0 + math.cos(ang) * 4.0
        ly_d = 11.5 - math.cos(ang) * 5.5
        _draw_thin_laser(canvas, 2, ly_c, 101, ly_d, E.PAL["red_neon"], E.PAL["pink_soft"])

        # Two crisp vertical sniper-trap sight beams crossing cleanly along left/right flanks
        sx1 = 51.5 + math.sin(ang) * 26.0
        sx2 = 51.5 - math.sin(ang) * 26.0
        for sxx in (sx1, sx2):
            canvas.add_glow_segment(sxx, 2, sxx, 30, 0.7, E.PAL["red_neon"], strength=0.35, tint_bg=0.03)
            ix = int(round(sxx))
            for y in range(2, 31, 2):
                canvas.set_cell(ix, y, "|", E.PAL["red_neon"], glow=0.42)

        if alarm:
            canvas.put_text_center(24, "[ + ]", E.PAL["white"], bg=chamber_bg, cx=51, glow=0.80)

        # Re-stamp ALL crisp UI readouts ON TOP of laser beams so text is 100% razor legible!
        canvas.put_text(6, 9, "SEC-A CORRIDOR", E.scale_rgb(pri, 0.85), bg=scr_bg, glow=0.18)
        canvas.put_text(6, 19, "SYNC: " + ("ERR!" if alarm else "99.4%"), sec if not alarm else pri, bg=scr_bg, glow=0.22)
        canvas.put_text(6, 29, "SUBLEVEL 04", E.scale_rgb(pri, 0.85), bg=scr_bg, glow=0.18)
        canvas.put_text(77, 9, "MOTION: ACTIVE", pri, bg=scr_bg, glow=0.18)
        canvas.put_text(77, 19, "TRAPS: ARMED", sec, bg=scr_bg, glow=0.22)
        canvas.put_text_center(25, "!! BREACH !!" if alarm else "[ LOCKED ]", E.PAL["white"] if alarm else pri, bg=scr_bg, cx=87, glow=0.52)
        canvas.put_text(77, 29, "DOOR: SEALED", E.scale_rgb(pri, 0.85), bg=scr_bg, glow=0.18)
        readout = "!! ALARM // INTRUDER !!" if alarm else "CHRONOS // NULL"
        canvas.put_text_center(16, f" {readout} ", E.PAL["white"] if alarm else E.PAL["cyan"], bg=scr_bg, cx=51, glow=0.62)

        canvas.put_text(3, 1, "SLAUGHTERHOUSE // LVL -4", pri, bg=bg_top, glow=0.32)
        status_txt = "!! ALARM ACTIVE !!" if alarm else "SURVEILLANCE: ONLINE"
        canvas.put_text(COLS - len(status_txt) - 3, 1, status_txt, E.PAL["red_neon"] if alarm else sec, bg=bg_top, glow=0.45)
        canvas.put_text_center(36, "LEON VON ALVENSLEBEN // ARCHIVE 04", E.scale_rgb(sec if not alarm else pri, 0.78), glow=0.20)

        if i == 6:
            keyframe = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.15,
            bloom_strength=0.62,
            bloom_radius=7.5,
            chromatic=3 if alarm else 0,
            vignette=0.32,
            vhs_tear=0.24 if i in (17, 21) else 0.0,
            grain=0.0,
            frame_seed=i,
            tint_rgb=(255, 24, 52) if alarm else None,
            tint_alpha=0.06 if alarm else 0.0,
        )
        frames.append(rendered)
        durs.append(75 if alarm else (105 if i in (0, 12) else 88))

    assert keyframe is not None
    return E.export_piece(
        ROOT,
        "15_leon_slaughterhouse",
        "Leon von Alvensleben — Slaughterhouse",
        CATEGORY,
        "Stacked CRT security monitors displaying waveforms, radar, and CHRONOS // NULL above Leon's cryo chamber silhouette, crossed by sweeping red/magenta laser tripwires.",
        frames,
        keyframe,
        durations_ms=durs,
        colors=96,
        tags=["leon", "slaughterhouse", "crt", "surveillance", "lasers", "bunker"],
    )


# ---------------------------------------------------------------------------
# PIECE 4: Cromag War — Flashback Reel
# ---------------------------------------------------------------------------
def _composite_backlit_silhouette(
    canvas: E.AsciiCanvas,
    body_img: Image.Image,
    rim_img: Image.Image,
    fill_bg: E.RGB = (10, 6, 8),
    rim_glow: float = 0.65,
) -> None:
    """
    True movie-poster backlit silhouette renderer:
      1) Opaque obsidian body clears bright horizon sky behind character cleanly
         (leaving pure dark negative silhouette shape!)
      2) Crisp glowing amber/steel rim & blade glints composite cleanly on top!
    """
    _stamp_silhouette_dark(canvas, body_img, fill_bg=fill_bg)
    canvas.composite_raster_ascii(
        rim_img,
        ramp=E.RAMP_SIMPLE,
        edge_chars=True,
        edge_thresh=0.16,
        lum_floor=0.10,
        glow_thresh=0.45,
        glow_scale=rim_glow,
        bg_mix=0.15,
    )


def _draw_cromag_layers_px(
    dr_bg: ImageDraw.ImageDraw,
    dr_sil: ImageDraw.ImageDraw,
    dr_rim: ImageDraw.ImageDraw,
    u: float,
) -> None:
    ang = u * math.tau
    wind = math.sin(ang * 2.0)

    # 1. Sleek distant military helicopter hovering high in cold steel-blue sky
    hx = 278.0 + math.sin(ang) * 14.0
    hy = 52.0 + math.cos(ang * 2.0) * 3.0
    # Tail boom + fin
    heli_tail = [
        (hx + 12, hy - 2), (hx + 40, hy - 4), (hx + 46, hy - 14),
        (hx + 50, hy - 14), (hx + 45, hy - 1), (hx + 12, hy + 3),
    ]
    dr_sil.polygon(_poly_pts(heli_tail), fill=(255, 255, 255, 255))
    dr_rim.line(_poly_pts(heli_tail[:4]), fill=(182, 214, 240, 255), width=2)
    # Compact fuselage
    dr_sil.ellipse([hx - 17, hy - 7, hx + 15, hy + 8], fill=(255, 255, 255, 255))
    dr_rim.chord([hx - 16, hy - 6, hx - 2, hy + 4], start=120, end=270, fill=(176, 224, 255, 255))
    dr_rim.line([(hx - 17, hy + 12), (hx + 13, hy + 12)], fill=(172, 204, 232, 255), width=2)
    # Thin spinning rotor blur line
    bw = 30.0 + math.sin(ang * 8.0) * 6.0
    dr_rim.line([(hx - 1 - bw, hy - 12), (hx - 1 + bw, hy - 12)], fill=(214, 232, 248, 255), width=1)
    if int(u * 8) % 2 == 0:
        dr_rim.ellipse([hx + 45, hy - 17, hx + 50, hy - 12], fill=(255, 68, 56, 255))

    # 2. Dark ruined buildings pushed to LEFT & RIGHT FLANKS so CENTER burning sky
    #    frames Young Zero & Young Fifteen cleanly as RAZOR-SHARP SILHOUETTES!
    ruin_dark = (26, 16, 14, 255)
    ruin_rim = (255, 152, 54, 255)
    ruins = [
        [(18, 230), (18, 128), (48, 122), (54, 144), (66, 134), (72, 230)],
        [(68, 230), (68, 162), (96, 154), (104, 180), (112, 230)],
        [(306, 230), (306, 174), (324, 158), (338, 172), (348, 146), (362, 230)],
        [(356, 230), (356, 130), (398, 120), (398, 230)],
    ]
    for rpts in ruins:
        dr_bg.polygon(_poly_pts(rpts), fill=ruin_dark)
        dr_bg.line(_poly_pts(rpts[1:-1]), fill=ruin_rim, width=2)
    fires = [(34, 164), (82, 182), (328, 182), (376, 156)]
    for fx, fy in fires:
        if math.sin(ang * 4.0 + fx) > -0.35:
            dr_bg.rectangle([fx - 4, fy - 4, fx + 4, fy + 4], fill=(255, 176, 62, 255))

    # 3. Foreground rocky ridge silhouette (solid dark + hot blazing amber crest!)
    ridge = [
        (16, 286), (16, 234), (74, 224), (138, 216), (208, 212),
        (276, 216), (340, 226), (398, 240), (398, 286),
    ]
    dr_sil.polygon(_poly_pts(ridge), fill=(255, 255, 255, 255))
    dr_rim.line(_poly_pts(ridge[1:-1]), fill=(255, 162, 58, 255), width=3)

    # 4. YOUNG ZERO (left-center, iconic Cromag War bandana + sunglasses + drawn katana!)
    zx, zy = 160.0, 214.0
    amber = (255, 188, 72, 255)
    steel = (168, 214, 252, 255)

    # Athletic wide stance legs
    _draw_capsule_px(dr_sil, zx - 9, zy - 46, zx - 22, zy + 4, 15, (255, 255, 255, 255))
    _draw_capsule_px(dr_sil, zx + 9, zy - 46, zx + 20, zy + 4, 15, (255, 255, 255, 255))
    # Torso / tactical field jacket
    dr_sil.polygon(_poly_pts([(zx - 21, zy - 96), (zx + 21, zy - 96), (zx + 17, zy - 42), (zx - 17, zy - 42)]), fill=(255, 255, 255, 255))
    # Jacket coat-tail blowing right
    dr_sil.polygon(_poly_pts([(zx + 11, zy - 74), (zx + 36 + wind * 6, zy - 44), (zx + 12, zy - 42)]), fill=(255, 255, 255, 255))
    # Head & spiky hair crown
    dr_sil.ellipse([zx - 15, zy - 124, zx + 15, zy - 93], fill=(255, 255, 255, 255))
    dr_sil.polygon(_poly_pts([(zx - 15, zy - 114), (zx - 8, zy - 130), (zx + 6, zy - 127), (zx + 16, zy - 118)]), fill=(255, 255, 255, 255))
    # Two long fluttering BANDANA TAILS silhouetted crisply into the open bright sky!
    for ti, off_y in enumerate((-5, 7)):
        tx1 = zx + 28
        ty1 = zy - 114 + off_y + wind * 4 + ti * 2
        tx2 = zx + 48 + ti * 5
        ty2 = zy - 110 + off_y * 1.4 - wind * 6
        dr_sil.line([(zx + 13, zy - 114), (tx1, ty1), (tx2, ty2)], fill=(255, 255, 255, 255), width=3)
        dr_rim.line([(zx + 13, zy - 114), (tx1, ty1), (tx2, ty2)], fill=(255, 206, 108, 255), width=1)
    # Bandana wrap & crisp reflective sunglasses glint!
    dr_rim.line([(zx - 14, zy - 114), (zx + 14, zy - 114)], fill=amber, width=2)
    dr_rim.line([(zx - 11, zy - 106), (zx - 2, zy - 106)], fill=(248, 252, 255, 255), width=2)
    # Sharp back/shoulder rim lines (amber inner edge facing fire, cold steel outer edge facing chopper!)
    dr_rim.line([(zx - 21, zy - 96), (zx - 17, zy - 42)], fill=steel, width=2)
    dr_rim.line([(zx + 21, zy - 96), (zx + 17, zy - 42)], fill=amber, width=2)
    dr_rim.line([(zx - 15, zy - 120), (zx - 8, zy - 130), (zx + 6, zy - 127)], fill=amber, width=2)
    # Arm holding katana hilt cleanly
    _draw_capsule_px(dr_sil, zx - 18, zy - 86, zx - 34, zy - 56, 10, (255, 255, 255, 255))

    # 5. YOUNG FIFTEEN ("THE DRAGON") (taller right-center hero, tapered coat, dark flowing ponytail!)
    fx, fy = 250.0, 214.0
    _draw_capsule_px(dr_sil, fx - 10, fy - 46, fx - 20, fy + 4, 14, (255, 255, 255, 255))
    _draw_capsule_px(dr_sil, fx + 10, fy - 46, fx + 22, fy + 4, 14, (255, 255, 255, 255))
    coat15 = [
        (fx - 20, fy - 108), (fx + 20, fy - 108),
        (fx + 14, fy - 76),                                 # sleek tailored waist cinch!
        (fx + 38 + wind * 6, fy - 34), (fx + 16, fy - 46),
        (fx + 4, fy - 52),                                  # clear leg gap between boots!
        (fx - 14, fy - 42), (fx - 24, fy - 58), (fx - 14, fy - 78),
    ]
    dr_sil.polygon(_poly_pts(coat15), fill=(255, 255, 255, 255))
    dr_sil.ellipse([fx - 14, fy - 136, fx + 14, fy - 105], fill=(255, 255, 255, 255))
    # Signature LONG DARK PONYTAIL billowing into the bright sky!
    pt1 = (fx + 27, fy - 126 + wind * 5)
    pt2 = (fx + 52, fy - 114 - wind * 7)
    pt3 = (fx + 66, fy - 100 + wind * 4)
    dr_sil.line([(fx + 12, fy - 124), pt1, pt2, pt3], fill=(255, 255, 255, 255), width=6)
    dr_rim.line([(fx + 12, fy - 127), pt1, pt2, pt3], fill=amber, width=1)
    # Crisp dual rim lighting on tall windswept trenchcoat
    dr_rim.line([(fx - 20, fy - 108), (fx - 14, fy - 78), (fx - 24, fy - 58)], fill=amber, width=2)
    dr_rim.line([(fx + 20, fy - 108), (fx + 14, fy - 76), (fx + 38 + wind * 6, fy - 34)], fill=steel, width=2)
    dr_rim.arc([fx - 14, fy - 136, fx + 14, fy - 105], start=180, end=360, fill=amber, width=2)
    _draw_capsule_px(dr_sil, fx + 18, fy - 92, fx + 38, fy - 62, 10, (255, 255, 255, 255))


def build_cromag_war_flashback() -> dict:
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None

    for i in range(n_frames):
        u = i / n_frames
        ang = u * math.tau
        flicker = 0.03 * math.sin(ang * 5.0)

        canvas = E.AsciiCanvas(COLS, ROWS, bg=E.PAL["sepia_dark"], aspect=ASP)

        # Inside film gate (cols 6..97): cold steel-blue sky -> blazing amber/gold horizon!
        for y in range(ROWS):
            t = y / max(1, ROWS - 1)
            if t < 0.30:
                col = E.lerp_rgb((12, 22, 42), (34, 48, 72), t / 0.30)
            elif t < 0.54:
                col = E.lerp_rgb((34, 48, 72), (168, 78, 30), (t - 0.30) / 0.24)
            elif t < 0.74:
                col = E.lerp_rgb((168, 78, 30), (244, 146, 44), (t - 0.54) / 0.20)
            else:
                col = E.lerp_rgb((96, 48, 22), (22, 12, 10), (t - 0.74) / 0.26)
            col = E.scale_rgb(col, 0.94 + flicker)
            canvas.bg[y, 6:98] = col

        # Radiant blazing horizon directly BEHIND the two young NULL soldiers!
        canvas.add_glow_radial(51.0, 21.0, 32.0, E.PAL["orange"], strength=0.58 + flicker, tint_bg=0.22)
        canvas.add_glow_radial(51.0, 20.0, 18.0, E.PAL["gold"], strength=0.45, tint_bg=0.16)

        # Subtle rising smoke plumes ONLY along outer flanks (keep center hero silhouettes super clean!)
        for sx_b, phase_k in ((18.0, 0.0), (26.0, 0.35), (78.0, 0.15), (88.0, 0.65)):
            sy_b = 18.0 - ((u + phase_k) % 1.0) * 10.0
            for dx in range(-4, 5):
                for dy in range(-1, 2):
                    if (dx / 4.5) ** 2 + (dy / 1.5) ** 2 <= 1.0:
                        px, py = int(round(sx_b + dx)), int(round(sy_b + dy))
                        if 6 <= px <= 97 and 2 <= py <= 20:
                            canvas.set_cell(px, py, "." if dy < 0 else ":", (86, 62, 54), glow=0.04)

        # Helicopter sweeping cold white/cyan searchlight cone cutting through upper sky!
        hx_cell = (278.0 + math.sin(ang) * 14.0) / 4.0
        hy_cell = (52.0 + math.cos(ang * 2.0) * 3.0) / (4.0 * ASP)
        beam_tx = 50.0 + math.sin(ang) * 26.0
        for y in range(int(hy_cell) + 1, 26):
            t = (y - hy_cell) / max(1.0, 26.0 - hy_cell)
            cx_b = E.lerp(hx_cell - 2.0, beam_tx, t)
            hw = 1.0 + t * 5.8
            for x in range(max(6, int(cx_b - hw)), min(98, int(cx_b + hw) + 1)):
                d = abs(x - cx_b) / max(0.5, hw)
                if d <= 1.0:
                    a = (1.0 - d * d) * (1.0 - 0.38 * t) * 0.56
                    canvas.blend_bg(x, y, (206, 232, 255), a * 0.38)
                    canvas.add_glow(x, y, E.PAL["cyan_soft"], a * 0.24)
                    if 0.80 < d <= 1.0 and y % 2 == 0:
                        canvas.set_cell(x, y, "/" if x < cx_b else "\\", E.scale_rgb((210, 236, 255), a * 1.25), glow=a * 0.26)

        # Drifting glowing orange ash embers
        _add_seam_particles(
            canvas, u, count=36, seed=404, chars=".*'+",
            color_a=E.PAL["amber"], color_b=E.PAL["gold"],
            x_range=(7, 96), y_range=(2, 34), vy_cycles=-1, vx_cycles=1, glow=0.32,
        )

        # Layer 1: Flank ruins | Layer 2: Backlit solid dark silhouettes + crisp glowing rim!
        bg_img, dr_bg = _rgba_blank()
        sil_img, dr_sil = _rgba_blank()
        rim_img, dr_rim = _rgba_blank()
        _draw_cromag_layers_px(dr_bg, dr_sil, dr_rim, u)
        _composite_hero(canvas, bg_img, edge_thresh=0.20, glow_thresh=0.58, glow_scale=0.50, bg_mix=0.28, ramp=E.RAMP_SIMPLE, lum_floor=0.04)
        _composite_backlit_silhouette(canvas, sil_img, rim_img, fill_bg=(10, 6, 8), rim_glow=0.62)

        # Razor-sharp single-cell gleaming ASCII katanas for Zero & Fifteen (zero chunky bloom!)
        canvas.draw_line(31, 21, 16, 28, E.PAL["white"], ch="/", glow=0.45, c_end=E.PAL["cyan_soft"])
        canvas.set_cell(32, 20, "+", E.PAL["gold"], glow=0.45)
        canvas.draw_line(72, 20, 86, 14, E.PAL["white"], ch="/", glow=0.45, c_end=E.PAL["cyan_soft"])
        canvas.draw_line(58, 12, 54, 9, E.PAL["warm_white"], ch="\\", glow=0.35)

        # Occasional vintage vertical film scratch line
        if i in (5, 6, 19, 25):
            sx_scr = 14 + (i * 19) % 74
            for y in range(2, ROWS - 2):
                if (y + i) % 3 != 0:
                    canvas.set_cell(sx_scr, y, "|", (186, 148, 96), glow=0.14)

        # Scrolling sepia film sprocket margins
        canvas.fill_rect(0, 0, 5, ROWS - 1, " ", E.PAL["sepia_light"], (14, 10, 8))
        canvas.fill_rect(98, 0, COLS - 1, ROWS - 1, " ", E.PAL["sepia_light"], (14, 10, 8))
        for y in range(ROWS):
            canvas.set_cell(5, y, "|", E.scale_rgb(E.PAL["sepia_mid"], 0.85), glow=0.10)
            canvas.set_cell(98, y, "|", E.scale_rgb(E.PAL["sepia_mid"], 0.85), glow=0.10)

        period = 6.0
        scroll = (u * 2.0 * period) % period
        hole_bg = (214, 174, 118)
        hole_edge = (242, 212, 162)
        for y in range(ROWS):
            ph = (y + scroll) % period
            if 1.0 <= ph <= 3.6:
                for hx in (1, 2, 3):
                    canvas.set_cell(hx, y, " " if hx == 2 else ":", hole_edge, bg=hole_bg, glow=0.20)
                for hx in (100, 101, 102):
                    canvas.set_cell(hx, y, " " if hx == 101 else ":", hole_edge, bg=hole_bg, glow=0.20)

        # Vintage film header & minimal bottom title
        canvas.put_text(8, 2, "MEM // 7 YEARS AGO", E.PAL["warm_white"], bg=(22, 18, 24), glow=0.35)
        canvas.put_text(COLS - 21, 2, "CROMAG WAR", E.PAL["sepia_light"], bg=(22, 18, 24), glow=0.25)
        canvas.put_text_center(35, "ZERO  //  FIFTEEN", E.scale_rgb(E.PAL["sepia_light"], 0.88), bg=(16, 10, 10), glow=0.22)

        if i == 10:
            keyframe = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.14,
            bloom_strength=0.62,
            bloom_radius=8.0,
            chromatic=1 if i in (5, 19) else 0,
            vignette=0.34,
            vhs_tear=0.18 if i == 19 else 0.0,
            grain=0.0,
            frame_seed=i,
            tint_rgb=(176, 118, 56),
            tint_alpha=0.04 + max(0.0, flicker * 0.35),
        )
        frames.append(rendered)
        durs.append(115 if i in (0, 16) else (70 if i in (5, 19) else 94))

    assert keyframe is not None
    return E.export_piece(
        ROOT,
        "16_cromag_war_flashback",
        "Cromag War — Flashback Reel",
        CATEGORY,
        "Sepia-amber and cold steel-blue war memory film reel with scrolling sprockets, burning ruins, sweeping helicopter searchlight, and Young Zero & Fifteen on the ridge.",
        frames,
        keyframe,
        durations_ms=durs,
        colors=128,
        tags=["cromag", "flashback", "zero", "fifteen", "war", "film", "helicopter"],
    )


# ---------------------------------------------------------------------------
# QA Contact Sheet Builder (4 rows x 3 keyframes = 12 thumbnails)
# ---------------------------------------------------------------------------
def build_qa_sheet(metas: list[dict], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 416, 285
    pad = 12
    header_h = 26
    sheet_w = pad + 3 * (tw + pad)
    sheet_h = pad + len(metas) * (th + header_h + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (10, 10, 18))
    dr = ImageDraw.Draw(sheet)

    for row_i, meta in enumerate(metas):
        gif_path = os.path.join(ROOT, meta["gif"])
        im = Image.open(gif_path)
        n = getattr(im, "n_frames", 1)
        if meta["id"] == "13_comedy_and_tragedy":
            picks = [4, 14, 22]
        elif meta["id"] == "14_psychiatrist_boss_form":
            picks = [2, 7, 19]
        elif meta["id"] == "15_leon_slaughterhouse":
            picks = [4, 19, 27]
        elif meta["id"] == "16_cromag_war_flashback":
            picks = [4, 12, 24]
        else:
            picks = [min(n - 1, max(0, p)) for p in (2, n // 3, int(n * 0.62))]

        ry = pad + row_i * (th + header_h + pad)
        dr.text(
            (pad, ry + 4),
            f"{meta['id']}  |  {meta['title']}  |  {meta['frames']}f  {meta['duration_total_ms']}ms  {meta['size_kb']}KB  |  picks={picks}",
            fill=(235, 240, 255),
        )
        for col_i, fidx in enumerate(picks):
            im.seek(fidx)
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.BILINEAR)
            tx = pad + col_i * (tw + pad)
            ty = ry + header_h
            sheet.paste(thumb, (tx, ty))
            dr.rectangle([tx, ty, tx + tw - 1, ty + th - 1], outline=(70, 82, 110))
            dr.text((tx + 6, ty + 6), f"f={fidx}", fill=(255, 232, 120))

    sheet.save(out_path)


def main() -> None:
    print(f"Canvas: {COLS}x{ROWS}, font={FONT_SIZE}, ASP={ASP:.4f}, raster={W_PX}x{H_PX}")
    builders = [
        build_comedy_and_tragedy,
        build_psychiatrist_boss,
        build_leon_slaughterhouse,
        build_cromag_war_flashback,
    ]
    metas = []
    for fn in builders:
        print(f"Building {fn.__name__}...")
        meta = fn()
        print(f"  -> {meta['id']}: {meta['frames']}f, {meta['duration_total_ms']}ms, {meta['width']}x{meta['height']}, {meta['size_kb']} KB")
        metas.append(meta)

    qa_path = os.path.join(ROOT, "_qa", "pack_04.png")
    build_qa_sheet(metas, qa_path)
    print(f"QA sheet saved to {qa_path}")


if __name__ == "__main__":
    main()
