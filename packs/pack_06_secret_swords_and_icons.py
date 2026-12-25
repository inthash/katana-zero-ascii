"""
Katana ZERO ASCII CRT GIFs — Pack 06: Secret Swords & Icons
-----------------------------------------------------------
Pieces:
  21_katana_secret_swords   - The 5 Secret Swords (35f, ~3.5s)
  22_chronos_syringe_vial   - Chronos — Vial & Pulse (32f, ~2.8s)
  23_vhs_tapes_stack        - Mission Tapes — VHS Shelf (32f, ~3.0s)
  24_yes_that_should_work   - Yes, That Should Work. (32f, ~2.9s)
"""
from __future__ import annotations

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = r"d:\New\katana_zero_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))
CATEGORY = "Weapons & Icons"

PAL = E.PAL


def px_to_cell(px: float, py: float) -> tuple[float, float]:
    return (px * COLS / W_PX, py * ROWS / H_PX)


def rot_pt(ox: float, oy: float, ux: float, uy: float, along: float, perp: float) -> tuple[float, float]:
    """Local weapon coords (along axis, perpendicular) -> image pixels."""
    nx, ny = -uy, ux
    return (ox + ux * along + nx * perp, oy + uy * along + ny * perp)


def draw_star_flare(
    dr: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_outer: float,
    color: tuple[int, int, int, int],
    core_color: tuple[int, int, int, int] = (255, 255, 255, 255),
    r_inner: float | None = None,
) -> None:
    if r_outer < 1.0:
        return
    ri = r_outer * 0.22 if r_inner is None else r_inner
    pts = []
    for i in range(8):
        ang = i * (math.pi / 4.0)
        rad = r_outer if i % 2 == 0 else ri
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    dr.polygon(pts, fill=color)
    cr = max(1.0, ri * 0.85)
    dr.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=core_color)


# ===========================================================================
# PIECE 1: 21_katana_secret_swords — "The 5 Secret Swords"
# ===========================================================================
SWORDS = [
    {
        "id": "prism",
        "name": "PRISM SWORD",
        "sub": "SPECTRUM: FULL REFRACTION // RAINBOW TRAIL",
        "accent": (110, 240, 255),
        "accent2": (255, 72, 195),
        "bg_top": (10, 6, 26),
        "bg_mid": (26, 12, 48),
    },
    {
        "id": "masters",
        "name": "SWORD OF MASTERS",
        "sub": "PASSIVE: FULL-HP EMERALD ENERGY BEAM",
        "accent": PAL["emerald"],
        "accent2": PAL["gold"],
        "bg_top": (4, 14, 16),
        "bg_mid": (10, 36, 30),
    },
    {
        "id": "claymore",
        "name": "CLAYMORE PROTOTYPE",
        "sub": "MASS: EXTREME // HEAVY DEFLECT GREATSWORD",
        "accent": PAL["silver"],
        "accent2": (255, 96, 68),
        "bg_top": (8, 12, 22),
        "bg_mid": (26, 32, 48),
    },
    {
        "id": "phoenix",
        "name": "PHOENIX EDGE",
        "sub": "ELEMENT: INCENDIARY IGNITION // FLAME JET",
        "accent": PAL["orange"],
        "accent2": PAL["gold"],
        "bg_top": (18, 6, 10),
        "bg_mid": (46, 14, 14),
    },
    {
        "id": "savant",
        "name": "SAVANT KNIFE",
        "sub": "VELOCITY: HYPER-SPEED // TRIPLE BLITZ EDGE",
        "accent": PAL["cyan"],
        "accent2": PAL["white"],
        "bg_top": (4, 10, 22),
        "bg_mid": (8, 28, 52),
    },
]


def _draw_key_icon(c: E.AsciiCanvas, x: int, y: int, phase: float, accent: tuple[int, int, int]) -> None:
    shimmer = 0.55 + 0.45 * math.sin(phase)
    kc = E.lerp_rgb(PAL["gold"], PAL["white"], max(0.0, shimmer - 0.35))
    c.put_text(x, y, "KEY", E.scale_rgb(accent, 0.85), glow=0.25)
    c.put_text(x + 4, y, "(o)==m", kc, glow=0.55 * shimmer)


def _draw_ellipse_ring(
    c: E.AsciiCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fg: tuple[int, int, int],
    ch: str = "=",
    glow: float = 0.4,
) -> None:
    steps = max(48, int(rx * 5))
    for i in range(steps):
        a = (i / steps) * math.tau
        x = int(round(cx + math.cos(a) * rx))
        y = int(round(cy + math.sin(a) * ry))
        # Subtle dimmer back edge for 3D depth
        front = 0.55 + 0.45 * max(0.0, math.sin(a))
        cc = ch if abs(math.cos(a)) < 0.85 else ("(" if math.cos(a) < 0 else ")")
        c.set_cell(x, y, cc, E.scale_rgb(fg, front), glow=glow * front)


def _draw_prism_sword(dr: ImageDraw.ImageDraw, ox: float, oy: float, ux: float, uy: float, lf: int, t: float) -> None:
    def P(a: float, p: float) -> tuple[float, float]:
        return rot_pt(ox, oy, ux, uy, a, p)

    # Pommel crystal & grip
    pommel = [P(-78, 0), P(-68, -9), P(-58, 0), P(-68, 9)]
    dr.polygon(pommel, fill=(210, 100, 255, 255), outline=(255, 255, 255, 255))
    grip = [P(-60, -7), P(-10, -7.5), P(-10, 7.5), P(-60, 7)]
    dr.polygon(grip, fill=(46, 34, 72, 255), outline=(140, 210, 255, 255))
    for i in range(6):
        ga = -56 + i * 8.5
        col = E.hsv_to_rgb((i * 0.14 + t * 0.25) % 1.0, 0.80, 0.96) + (255,)
        dr.polygon([P(ga, -7.5), P(ga + 4, -7.5), P(ga + 7, 7.5), P(ga + 3, 7.5)], fill=col)

    # Faceted rainbow prism blade (slender curved crystal katana)
    segs = 11
    for i in range(segs):
        a0 = 2 + i * 20.5
        a1 = a0 + 21.5
        u0 = i / segs
        u1 = (i + 1) / segs
        curve0 = -8.5 * (u0 ** 1.75)
        curve1 = -8.5 * (u1 ** 1.75)
        w0 = 13.0 * (1.0 - 0.16 * u0)
        w1 = 13.0 * (1.0 - 0.16 * u1)
        hue0 = (u0 * 0.92 + lf * 0.10) % 1.0
        hue1 = (u0 * 0.92 + 0.12 + lf * 0.10) % 1.0
        c_top = E.hsv_to_rgb(hue0, 0.88, 0.95) + (255,)
        c_bot = E.hsv_to_rgb(hue1, 0.78, 0.92) + (255,)
        dr.polygon([P(a0, curve0 - w0), P(a1, curve1 - w1), P(a1, curve1), P(a0, curve0)], fill=c_top)
        dr.polygon([P(a0, curve0), P(a1, curve1), P(a1, curve1 + w1 * 0.75), P(a0, curve0 + w0 * 0.75)], fill=c_bot)
        dr.line([P(a0, curve0 - w0 * 0.85), P(a1, curve1 + w1 * 0.68)], fill=(255, 255, 255, 200), width=1)
        dr.line([P(a0, curve0 + w0 * 0.75), P(a1, curve1 + w1 * 0.75)], fill=(255, 255, 255, 255), width=2)
        dr.line([P(a0, curve0 - w0), P(a1, curve1 - w1)], fill=(220, 240, 255, 240), width=1)

    # Clean tapered crystal kissaki tip
    cb = -8.5
    wb = 13.0 * 0.84
    a_end = 2 + segs * 20.5
    tip_pt = P(a_end + 34, cb - 9)
    dr.polygon([P(a_end, cb - wb), tip_pt, P(a_end, cb + wb * 0.75)], fill=(210, 246, 255, 255))
    dr.line([P(a_end, cb - wb), tip_pt], fill=(255, 255, 255, 255), width=2)
    dr.line([P(a_end, cb + wb * 0.75), tip_pt], fill=(255, 255, 255, 255), width=2)

    # Crisp specular sheen sliding along blade (kept subtle so rainbow hues stay vibrant)
    glint_a = 30 + (lf / 6.0) * 195
    gu = clamp01_local(glint_a / 245.0)
    gc = -8.5 * (gu ** 1.75)
    dr.polygon([P(glint_a - 10, gc - 12), P(glint_a + 6, gc - 12), P(glint_a + 14, gc + 9), P(glint_a - 2, gc + 9)],
               fill=(255, 255, 255, 175))

    # Crystal diamond tsuba guard
    tsuba = [P(-12, -24), P(6, -15), P(10, 0), P(6, 15), P(-12, 24), P(-20, 0)]
    dr.polygon(tsuba, fill=(100, 230, 255, 255), outline=(255, 255, 255, 255))
    dr.polygon([P(-8, -14), P(3, -7), P(3, 7), P(-8, 14), P(-14, 0)], fill=(255, 96, 220, 255))
    dr.line([P(-12, -24), P(6, 15)], fill=(255, 255, 255, 255), width=2)

    # Clean floating rainbow prism sparkles & falling droplets (no stray thick line near tip!)
    burst = 1.0 if lf in (2, 3) else (0.72 if lf in (1, 4) else 0.45)
    rng = random.Random(101 + lf)
    for k in range(8):
        sa = rng.uniform(22, 215)
        sc = -8.5 * ((sa / 245.0) ** 1.75)
        side = -1 if k % 2 == 0 else 1
        pt = P(sa, sc + side * rng.uniform(22, 42))
        col = E.hsv_to_rgb((k * 0.13 + lf * 0.14) % 1.0, 0.90, 1.0) + (255,)
        draw_star_flare(dr, pt[0], pt[1], rng.uniform(7, 13) * burst, col)
    # Multicolored falling prism droplets below blade
    for k in range(6):
        da = 45 + k * 30
        dp = 24 + ((lf * 6 + k * 9) % 28)
        dpt = P(da, dp)
        dcol = E.hsv_to_rgb((k * 0.16 + lf * 0.12) % 1.0, 0.92, 1.0) + (235,)
        dr.ellipse((dpt[0] - 2.5, dpt[1] - 3.5, dpt[0] + 2.5, dpt[1] + 3.5), fill=dcol)


def clamp01_local(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def _draw_masters_sword(dr: ImageDraw.ImageDraw, ox: float, oy: float, ux: float, uy: float, lf: int, t: float) -> None:
    def P(a: float, p: float) -> tuple[float, float]:
        return rot_pt(ox, oy, ux, uy, a, p)

    # Heroic heavy broadsword pommel & grip
    dr.polygon([P(-86, 0), P(-74, -12), P(-62, -10), P(-56, 0), P(-62, 10), P(-74, 12)],
               fill=(255, 208, 64, 255), outline=(255, 248, 210, 255))
    dr.polygon([P(-60, -8.5), P(-10, -9.5), P(-10, 9.5), P(-60, 8.5)],
               fill=(28, 86, 124, 255), outline=(90, 230, 195, 255))
    for i in range(5):
        ga = -55 + i * 9.5
        dr.line([P(ga, -8.5), P(ga + 6, 8.5)], fill=(255, 210, 80, 255), width=2)

    # Classic double-edged broadsword blade
    dr.polygon([
        P(2, -17), P(210, -14.5), P(256, 0), P(210, 14.5), P(2, 17)
    ], fill=(168, 210, 224, 255), outline=(255, 255, 255, 255))
    # Bright top edge bevel
    dr.polygon([P(2, -17), P(210, -14.5), P(256, 0), P(206, -4), P(2, -5)], fill=(228, 252, 245, 255))
    # Shaded lower edge bevel
    dr.polygon([P(2, 5), P(206, 4), P(256, 0), P(210, 14.5), P(2, 17)], fill=(96, 148, 152, 255))
    # Glowing emerald central fuller groove
    glow_mix = 0.65 + 0.35 * math.sin(lf * 0.9)
    dr.polygon([P(10, -5), P(188, -3.8), P(205, 0), P(188, 3.8), P(10, 5)],
               fill=E.lerp_rgb((24, 150, 108), (120, 255, 200), glow_mix) + (255,))
    dr.line([P(12, 0), P(248, 0)], fill=(255, 255, 255, 230), width=2)
    # Crisp ricasso gold trim
    dr.polygon([P(0, -19), P(22, -18), P(22, 18), P(0, 19)], fill=(215, 175, 58, 255), outline=(255, 240, 165, 255))
    dr.line([P(18, -14), P(18, 14)], fill=(56, 255, 178, 255), width=3)

    # Ornate winged golden crossguard
    wing_top = [P(-12, -12), P(-6, -34), P(12, -46), P(24, -40), P(10, -24), P(6, -12)]
    wing_bot = [P(-12, 12), P(-6, 34), P(12, 46), P(24, 40), P(10, 24), P(6, 12)]
    dr.polygon(wing_top, fill=(255, 204, 62, 255), outline=(255, 248, 200, 255))
    dr.polygon(wing_bot, fill=(238, 172, 42, 255), outline=(255, 240, 185, 255))
    dr.polygon([P(-14, -15), P(8, -15), P(12, 0), P(8, 15), P(-14, 15), P(-18, 0)],
               fill=(255, 212, 74, 255), outline=(255, 255, 225, 255))
    # Emerald jewel core
    gem = [P(-10, 0), P(-2, -9), P(6, 0), P(-2, 9)]
    dr.polygon(gem, fill=(56, 255, 172, 255), outline=(255, 255, 255, 255))

    # Glowing emerald/gold crescent energy wave beam flying off tip!
    if lf >= 1:
        prog = (lf - 1) / 5.0
        dist = 195 + prog * 95
        radius = 48 + prog * 30
        c_beam = P(dist, 0)
        # Draw crescent using thick layered outer + inner arc polygon
        outer_pts = []
        inner_pts = []
        base_ang = math.atan2(uy, ux)
        span = 1.18 - 0.1 * prog
        thick = 26 * (1.0 - 0.35 * prog)
        for i in range(17):
            u = (i / 16.0) * 2.0 - 1.0
            a = base_ang + u * span
            outer_pts.append((c_beam[0] - math.cos(base_ang) * radius * 0.4 + math.cos(a) * radius,
                              c_beam[1] - math.sin(base_ang) * radius * 0.4 + math.sin(a) * radius))
            inner_r = radius - thick * (1.0 - u * u * 0.85)
            inner_pts.append((c_beam[0] - math.cos(base_ang) * radius * 0.4 + math.cos(a) * inner_r,
                              c_beam[1] - math.sin(base_ang) * radius * 0.4 + math.sin(a) * inner_r))
        dr.polygon(outer_pts + inner_pts[::-1], fill=(38, 238, 162, 235))
        # Inner gold-white leading edge
        mid_pts = []
        for i in range(17):
            u = (i / 16.0) * 2.0 - 1.0
            a = base_ang + u * (span * 0.92)
            mr = radius - thick * 0.32 * (1.0 - u * u * 0.8)
            mid_pts.append((c_beam[0] - math.cos(base_ang) * radius * 0.4 + math.cos(a) * mr,
                            c_beam[1] - math.sin(base_ang) * radius * 0.4 + math.sin(a) * mr))
        dr.line(outer_pts, fill=(255, 255, 255, 255), width=4)
        dr.line(mid_pts, fill=(255, 218, 86, 255), width=3)


def _draw_claymore_prototype(dr: ImageDraw.ImageDraw, ox: float, oy: float, ux: float, uy: float, lf: int, t: float) -> None:
    def P(a: float, p: float) -> tuple[float, float]:
        return rot_pt(ox, oy, ux, uy, a, p)

    # Wide shock-arc sweeping cleanly off the tip & front edge (no clipping HUD!)
    if lf >= 1:
        prog = (lf - 1) / 5.0
        sweep_cx, sweep_cy = 232.0, 152.0
        r_out = 92 + prog * 28
        thick = 22 * (1.0 - 0.45 * prog)
        start_a = -1.78 + prog * 0.10
        end_a = 0.42 - prog * 0.08
        outer_p, inner_p = [], []
        for i in range(22):
            u = i / 21.0
            a = start_a + (end_a - start_a) * u
            taper = math.sin(u * math.pi) ** 0.65
            outer_p.append((sweep_cx + math.cos(a) * r_out, sweep_cy + math.sin(a) * r_out))
            inner_p.append((sweep_cx + math.cos(a) * (r_out - thick * taper),
                            sweep_cy + math.sin(a) * (r_out - thick * taper)))
        dr.polygon(outer_p + inner_p[::-1], fill=(150, 174, 208, 195))
        dr.line(outer_p, fill=(245, 250, 255, 255), width=3)

    # Heavy hexagonal counterweight pommel & two-handed grip
    dr.polygon([P(-102, 0), P(-92, -15), P(-74, -15), P(-64, 0), P(-74, 15), P(-92, 15)],
               fill=(136, 152, 182, 255), outline=(240, 246, 255, 255))
    dr.polygon([P(-68, -11), P(-10, -11), P(-10, 11), P(-68, 11)],
               fill=(56, 54, 72, 255), outline=(182, 196, 220, 255))
    for i in range(6):
        ga = -62 + i * 9
        dr.line([P(ga, -10), P(ga + 4, 10)], fill=(120, 134, 160, 255), width=3)

    # Massive chunky greatsword slab blade
    blade = [P(4, -27), P(206, -24), P(248, -10), P(260, 0), P(248, 10), P(206, 24), P(4, 27)]
    dr.polygon(blade, fill=(138, 154, 184, 255), outline=(248, 252, 255, 255))
    # Bright angled steel flats
    dr.polygon([P(4, -27), P(206, -24), P(248, -10), P(204, -11), P(4, -12)], fill=(214, 226, 246, 255))
    dr.polygon([P(4, 12), P(204, 11), P(248, 10), P(206, 24), P(4, 27)], fill=(86, 100, 128, 255))
    # Industrial center slab recessed channel
    dr.polygon([P(24, -11), P(192, -9.5), P(214, 0), P(192, 9.5), P(24, 11)],
               fill=(64, 74, 96, 255), outline=(186, 200, 224, 255))
    # Hazard stripes & vent cutouts near base
    for i in range(3):
        va = 38 + i * 18
        dr.polygon([P(va, -7), P(va + 9, -7), P(va + 5, 7), P(va - 4, 7)], fill=(255, 92, 56, 255))
    # Glowing core rivets along center spine
    for i in range(5):
        ra = 104 + i * 21
        rp = P(ra, 0)
        dr.ellipse((rp[0] - 3.5, rp[1] - 3.5, rp[0] + 3.5, rp[1] + 3.5), fill=(210, 232, 255, 255))
    # Metallic glint line
    dr.line([P(6, -25), P(248, -9)], fill=(255, 255, 255, 255), width=3)

    # Oversized bolted rectangular industrial crossguard
    dr.polygon([P(-16, -42), P(14, -39), P(18, 39), P(-16, 42)],
               fill=(108, 122, 152, 255), outline=(240, 248, 255, 255))
    dr.polygon([P(-10, -34), P(8, -32), P(8, -14), P(-10, -14)], fill=(255, 116, 62, 255))
    dr.polygon([P(-10, 14), P(8, 14), P(8, 32), P(-10, 34)], fill=(255, 116, 62, 255))
    # Bolts
    for bp in (-30, -20, 20, 30):
        pt = P(-1, bp)
        dr.ellipse((pt[0] - 3, pt[1] - 3, pt[0] + 3, pt[1] + 3), fill=(245, 248, 255, 255))


def _draw_phoenix_edge(dr: ImageDraw.ImageDraw, ox: float, oy: float, ux: float, uy: float, lf: int, t: float) -> None:
    def P(a: float, p: float) -> tuple[float, float]:
        return rot_pt(ox, oy, ux, uy, a, p)

    # Roaring orange/gold flame jet eruption behind blade!
    rng = random.Random(404 + lf)
    intensity = 1.15 if lf in (2, 3) else (0.9 if lf in (1, 4) else 0.65)
    for k in range(18):
        a = 18 + k * 12.8
        u = a / 245.0
        curve = -18.0 * (u ** 1.65)
        base_pt = P(a, curve - 12)
        wave = math.sin(lf * 1.4 + k * 0.9) * 10
        flame_len = (22 + 30 * math.sin(u * math.pi) + rng.uniform(-6, 12)) * intensity
        f_ang = -1.65 + rng.uniform(-0.32, 0.25) - 0.12 * u
        tip_pt = (base_pt[0] + math.cos(f_ang) * flame_len + wave * 0.4,
                  base_pt[1] + math.sin(f_ang) * flame_len)
        l_pt = P(a - 11, curve - 6)
        r_pt = P(a + 11, curve - 6)
        dr.polygon([l_pt, tip_pt, r_pt], fill=(235, 58, 22, 235))
        # Mid orange tongue
        mid_tip = (lerp_f(base_pt[0], tip_pt[0], 0.72), lerp_f(base_pt[1], tip_pt[1], 0.72))
        dr.polygon([P(a - 7, curve - 8), mid_tip, P(a + 7, curve - 8)], fill=(255, 142, 34, 245))
        # Hot gold core tongue
        core_tip = (lerp_f(base_pt[0], tip_pt[0], 0.44), lerp_f(base_pt[1], tip_pt[1], 0.44))
        dr.polygon([P(a - 4, curve - 9), core_tip, P(a + 4, curve - 9)], fill=(255, 228, 112, 255))

    # Pommel ember orb & crimson-wrapped hilt
    pm = P(-76, 0)
    dr.ellipse((pm[0] - 11, pm[1] - 11, pm[0] + 11, pm[1] + 11), fill=(255, 140, 32, 255), outline=(255, 240, 140, 255))
    dr.ellipse((pm[0] - 5, pm[1] - 5, pm[0] + 5, pm[1] + 5), fill=(255, 245, 205, 255))
    dr.polygon([P(-66, -8), P(-10, -8.5), P(-10, 8.5), P(-66, 8)],
               fill=(76, 20, 30, 255), outline=(255, 118, 46, 255))
    for i in range(6):
        ga = -60 + i * 9
        dr.line([P(ga, -8), P(ga + 6, 8)], fill=(255, 186, 62, 255), width=2)

    # Dark curved obsidian talon blade with glowing molten veins
    segs = 10
    outer_top, outer_bot = [], []
    for i in range(segs + 1):
        u = i / segs
        a = 2 + u * 238
        curve = -18.0 * (u ** 1.65)
        w = 16.5 * (1.0 - 0.15 * u) if u < 0.85 else 16.5 * (1.0 - (u - 0.85) * 3.8)
        outer_top.append(P(a, curve - w * 0.85))
        outer_bot.append(P(a, curve + w * 0.9))
    tip = P(266, -24)
    dr.polygon(outer_top + [tip] + outer_bot[::-1], fill=(54, 34, 42, 255), outline=(255, 152, 48, 255))
    # Serrated dorsal feather vents
    for i in range(1, segs - 1):
        u = i / segs
        a = 2 + u * 238
        curve = -18.0 * (u ** 1.65)
        dr.polygon([P(a - 6, curve - 13), P(a + 3, curve - 24), P(a + 10, curve - 12)],
                   fill=(255, 112, 28, 255), outline=(255, 224, 110, 255))
    # Glowing molten edge & fissure line
    dr.line(outer_bot + [tip], fill=(255, 224, 96, 255), width=4)
    dr.line([P(16, -2), P(78, -5), P(138, -8), P(198, -14), P(250, -21)], fill=(255, 148, 36, 255), width=3)
    dr.line([P(30, -1), P(96, -5), P(164, -10), P(228, -18)], fill=(255, 240, 168, 255), width=1)

    # Swept phoenix-wing guard
    dr.polygon([P(-16, -10), P(-2, -32), P(26, -42), P(12, -22), P(8, -10)],
               fill=(255, 112, 28, 255), outline=(255, 232, 128, 255))
    dr.polygon([P(-16, 10), P(-2, 32), P(26, 42), P(12, 22), P(8, 10)],
               fill=(228, 68, 24, 255), outline=(255, 212, 92, 255))
    dr.polygon([P(-12, -14), P(8, -14), P(14, 0), P(8, 14), P(-12, 14)],
               fill=(255, 194, 52, 255), outline=(255, 250, 215, 255))


def lerp_f(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _draw_savant_knife(dr: ImageDraw.ImageDraw, ox: float, oy: float, ux: float, uy: float, lf: int, t: float) -> None:
    def P(a: float, p: float) -> tuple[float, float]:
        return rot_pt(ox, oy, ux, uy, a, p)

    # Sleek high-tech ringed tactical pommel
    rc = P(-76, 0)
    dr.ellipse((rc[0] - 18, rc[1] - 18, rc[0] + 18, rc[1] + 18), fill=(52, 68, 92, 255), outline=(0, 240, 255, 255), width=3)
    dr.ellipse((rc[0] - 10, rc[1] - 10, rc[0] + 10, rc[1] + 10), fill=(10, 18, 34, 255), outline=(180, 250, 255, 255), width=2)

    # Skeletal high-tech grip
    dr.polygon([P(-60, -10), P(-12, -12), P(-12, 12), P(-60, 10)],
               fill=(40, 52, 74, 255), outline=(110, 232, 255, 255))
    for i in range(4):
        ga = -52 + i * 10
        dr.polygon([P(ga, -5), P(ga + 6, -5), P(ga + 6, 5), P(ga, 5)], fill=(0, 240, 255, 255))

    # Angular cyber-guard
    dr.polygon([P(-16, -24), P(6, -32), P(18, -16), P(10, 0), P(18, 16), P(6, 32), P(-16, 24), P(-6, 0)],
               fill=(74, 96, 128, 255), outline=(0, 240, 255, 255))

    # Compact, wide recurved tactical dagger blade (crisp titanium/cyan contrast!)
    blade = [P(6, -22), P(68, -26), P(134, -22), P(178, -6), P(198, 0),
             P(174, 12), P(122, 28), P(58, 24), P(6, 22)]
    dr.polygon(blade, fill=(92, 118, 152, 255), outline=(210, 252, 255, 255))
    # Bright cyan edge strip
    edge_poly = [P(6, 12), P(62, 14), P(124, 18), P(174, 8), P(198, 0), P(174, 12), P(122, 28), P(58, 24), P(6, 22)]
    dr.polygon(edge_poly, fill=(0, 210, 245, 255))
    dr.line([P(6, 22), P(58, 24), P(122, 28), P(174, 12), P(198, 0)], fill=(255, 255, 255, 255), width=3)
    # Bright steel upper bevel
    dr.polygon([P(6, -22), P(68, -26), P(134, -22), P(178, -6), P(198, 0), P(132, -10), P(66, -12), P(6, -10)],
               fill=(188, 222, 246, 255))
    # Glowing triangular tech fuller cutout
    dr.polygon([P(24, -7), P(128, -4), P(146, 2), P(124, 8), P(24, 8)],
               fill=(0, 232, 255, 255), outline=(255, 255, 255, 255))
    dr.polygon([P(34, -3), P(120, -1), P(126, 2), P(118, 4), P(34, 4)], fill=(245, 255, 255, 255))

    # Crisp thin triple cyan blitz slashes framing the blade without obscuring it!
    slashes = [
        ((232, 46), (318, 72), (382, 114)),   # slash 1: upper-right snap arc
        ((254, 174), (324, 130), (390, 74)),  # slash 2: rising cross blitz
        ((234, 138), (308, 170), (376, 202)), # slash 3: low rapid slash
    ]
    for si, (p0, p1, p2) in enumerate(slashes):
        active = (lf == 1 and si == 0) or (lf == 2 and si in (0, 1)) or (lf in (3, 4)) or (lf == 5 and si in (1, 2))
        if not active:
            continue
        fade = 1.0 if lf in (1, 2, 3) else (0.78 if lf == 4 else 0.5)
        pts_hi = []
        pts_lo = []
        for i in range(15):
            u = i / 14.0
            om = 1.0 - u
            bx = om * om * p0[0] + 2 * om * u * p1[0] + u * u * p2[0]
            by = om * om * p0[1] + 2 * om * u * p1[1] + u * u * p2[1]
            w = 4.6 * (math.sin(u * math.pi) ** 0.72) * fade
            nx, ny = -(p2[1] - p0[1]), (p2[0] - p0[0])
            ln = max(1e-4, math.hypot(nx, ny))
            nx, ny = nx / ln, ny / ln
            pts_hi.append((bx + nx * w, by + ny * w))
            pts_lo.append((bx - nx * w, by - ny * w))
        dr.polygon(pts_hi + pts_lo[::-1], fill=(0, 224, 255, int(225 * fade)))
        mid = [((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5) for a, b in zip(pts_hi, pts_lo)]
        dr.line(mid, fill=(255, 255, 255, int(255 * fade)), width=2)


def build_secret_swords():
    frames = []
    durs = []
    keyframe_canvas = None
    swords_samples = []

    for si, sw in enumerate(SWORDS):
        for lf in range(7):
            f_idx = si * 7 + lf
            t = f_idx / 35.0 * math.tau
            c = E.AsciiCanvas(COLS, ROWS, bg=sw["bg_top"], aspect=ASP)
            c.fill_gradient_v(sw["bg_top"], sw["bg_mid"], 0, 24)
            c.fill_gradient_v(sw["bg_mid"], (6, 4, 14), 24, ROWS)

            accent = sw["accent"]
            accent2 = sw["accent2"]

            # Vertical armory pedestal glow pillar
            for y in range(2, 31):
                for x in range(36, 68):
                    d = abs(x - 52) / 16.0
                    s = max(0.0, 1.0 - d * d) * (0.28 if lf in (2, 3) else 0.18)
                    c.blend_bg(x, y, accent, s * 0.55)
            c.add_glow_radial(52, 16, 28, accent, strength=0.45 if lf in (2, 3) else 0.28, tint_bg=0.14)
            c.add_glow_radial(58, 12, 18, accent2, strength=0.32 if lf in (2, 3) else 0.18, tint_bg=0.10)

            # Subtle sci-fi perspective floor grid below pedestal
            for gx in range(8, 97, 8):
                c.draw_line(gx, 31, 52 + (gx - 52) * 0.62, 26, E.scale_rgb(accent, 0.24), ch=".", glow=0.05)
            for gy in (27, 29, 31):
                for x in range(18, 86, 2):
                    c.set_cell(x, gy, "-", E.scale_rgb(accent, 0.22), glow=0.06)
            # Flat perspective elliptical holo-pedestal cleanly beneath blade!
            pulse_r = 1.8 if lf in (2, 3) else 0.0
            _draw_ellipse_ring(c, 52, 29.0, 30.0 + pulse_r, 2.2, accent, ch="=", glow=0.55)
            _draw_ellipse_ring(c, 52, 29.0, 19.0 + pulse_r * 0.5, 1.3, accent2, ch="-", glow=0.38)
            c.add_glow_radial(52, 29, 22, accent, strength=0.22, tint_bg=0.10)

            # Subtle floating ambient stars / dust in lab
            c.add_stars(f_idx, count=34, color=E.scale_rgb(accent, 0.7), max_y=28, seed=11 + si * 5)

            # Build weapon raster at 416x285 square pixels
            img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)

            # Subtle breathing bob & recoil shift per weapon
            bob = math.sin(lf * 0.85) * 4.5
            swap_slide = -34.0 * (1.0 - lf) if lf == 0 else 0.0
            shake_x = (3.5 if lf == 2 else (-2.5 if lf == 3 else 0.0)) if sw["id"] in ("claymore", "savant") else 0.0
            shake_y = (-2.0 if lf == 2 else (1.5 if lf == 3 else 0.0)) if sw["id"] == "claymore" else 0.0

            if sw["id"] == "prism":
                ox, oy = 148 + swap_slide, 184 + bob
                ang = -0.45
                _draw_prism_sword(dr, ox, oy, math.cos(ang), math.sin(ang), lf, t)
            elif sw["id"] == "masters":
                ox, oy = 132 + swap_slide, 192 + bob
                ang = -0.44
                _draw_masters_sword(dr, ox, oy, math.cos(ang), math.sin(ang), lf, t)
            elif sw["id"] == "claymore":
                ox, oy = 132 + swap_slide + shake_x, 194 + bob + shake_y
                ang = -0.38
                _draw_claymore_prototype(dr, ox, oy, math.cos(ang), math.sin(ang), lf, t)
            elif sw["id"] == "phoenix":
                ox, oy = 138 + swap_slide, 196 + bob
                ang = -0.43
                _draw_phoenix_edge(dr, ox, oy, math.cos(ang), math.sin(ang), lf, t)
            else:  # savant
                ox, oy = 138 + swap_slide + shake_x, 174 + bob
                ang = -0.36
                _draw_savant_knife(dr, ox, oy, math.cos(ang), math.sin(ang), lf, t)

            c.composite_raster_ascii(
                img,
                ramp=E.RAMP_SIMPLE,
                edge_chars=True,
                edge_thresh=0.20,
                lum_floor=0.04,
                glow_thresh=0.58,
                glow_scale=0.56,
                bg_mix=0.34,
            )

            # Signature pure-ASCII VFX overlays per weapon!
            if sw["id"] == "prism":
                rng = random.Random(700 + lf)
                for k in range(16):
                    dx = 26 + rng.randint(0, 58)
                    dy = 5 + (rng.randint(0, 21) + lf * 2) % 22
                    hcol = E.hsv_to_rgb((k * 0.11 + lf * 0.13) % 1.0, 0.9, 1.0)
                    ch = rng.choice(["*", "+", ".", "'", "o"])
                    c.set_cell(dx, dy, ch, hcol, glow=0.72)
                c.add_glow_segment(28, 25, 84, 7, 6.0, (120, 240, 255), strength=0.25, tint_bg=0.09)
                c.add_glow_segment(46, 18, 84, 7, 5.5, (255, 80, 210), strength=0.22, tint_bg=0.08)
            elif sw["id"] == "masters":
                if lf >= 1:
                    p = (lf - 1) / 5.0
                    bx = 76 + p * 16
                    by = 12 - p * 3
                    c.draw_bezier_slash(
                        (bx - 12, by - 8), (bx + 8, by + 2), (bx - 2, by + 13),
                        color_outer=PAL["emerald"], color_core=PAL["white"],
                        max_width=1.8, progress=1.0, glow=0.80, samples=120,
                    )
                    c.add_glow_radial(bx + 2, by + 1, 13, PAL["gold"], strength=0.45, tint_bg=0.12)
            elif sw["id"] == "claymore":
                if lf in (1, 2, 3, 4):
                    p = (lf - 1) / 3.0
                    c.draw_bezier_slash(
                        (56, 7), (80 + p * 5, 11), (88 + p * 4, 24),
                        color_outer=PAL["silver"], color_core=PAL["white"],
                        max_width=1.5, progress=min(1.0, 0.65 + p * 0.35), tail=max(0.0, p * 0.25),
                        glow=0.70, samples=120,
                    )
                    rng = random.Random(303 + lf)
                    for _ in range(12):
                        sx = rng.randint(68, 95)
                        sy = rng.randint(7, 25)
                        c.set_cell(sx, sy, rng.choice(["*", "+", "\\", "/"]), PAL["white"], glow=0.68)
            elif sw["id"] == "phoenix":
                rng = random.Random(505 + lf)
                for _ in range(26):
                    ex = rng.randint(24, 86)
                    ey = rng.randint(5, 24 - max(0, (ex - 50) // 6))
                    fc = rng.choice([PAL["gold"], PAL["amber"], PAL["orange"], PAL["crimson"]])
                    c.set_cell(ex, ey, rng.choice(["^", "*", "'", ".", "+"]), fc, glow=0.75)
                c.add_glow_segment(28, 22, 84, 6, 9.5, PAL["orange"], strength=0.44, tint_bg=0.14)
            elif sw["id"] == "savant":
                if lf in (1, 2, 3, 4, 5):
                    c.add_glow_segment(60, 7, 94, 15, 4.5, PAL["cyan"], strength=0.38, tint_bg=0.08)
                    if lf >= 2:
                        c.add_glow_segment(64, 23, 96, 10, 4.5, PAL["white"], strength=0.32, tint_bg=0.06)
                    if lf in (3, 4):
                        c.add_glow_segment(60, 18, 94, 27, 4.5, PAL["cyan"], strength=0.36, tint_bg=0.08)
                rng = random.Random(909 + lf)
                for _ in range(12):
                    c.set_cell(rng.randint(56, 94), rng.randint(6, 27), rng.choice(["*", "+", "-"]), PAL["cyan"], glow=0.70)

            # Armory outer corner frame
            bc = E.scale_rgb(accent, 0.55)
            for dx in range(5):
                c.set_cell(2 + dx, 1, "=" if dx else "+", bc, glow=0.2)
                c.set_cell(COLS - 3 - dx, 1, "=" if dx else "+", bc, glow=0.2)
                c.set_cell(2 + dx, ROWS - 2, "=" if dx else "+", bc, glow=0.2)
                c.set_cell(COLS - 3 - dx, ROWS - 2, "=" if dx else "+", bc, glow=0.2)
            for y in range(2, 5):
                c.set_cell(2, y, "|", bc, glow=0.18)
                c.set_cell(COLS - 3, y, "|", bc, glow=0.18)

            # Header bar & progress dots & secret key icon
            c.put_text(4, 2, "SECRET LAB // ARMORY ARCHIVE", PAL["warm_white"], bg=(12, 8, 22), glow=0.35)
            dots = " ".join("[#]" if k == si else "[.]" for k in range(5))
            c.put_text_center(2, dots, accent, bg=(12, 8, 22), glow=0.45)
            _draw_key_icon(c, COLS - 15, 2, f_idx * 0.55, accent)

            # Crisp bottom weapon readout plate
            c.draw_box(16, 32, 87, 36, fg=accent, bg=(8, 6, 18), glow=0.35, h_ch="=", v_ch="|", c_ch="+")
            main_lbl = f"SECRET LAB // {si + 1}/5 {sw['name']}"
            c.put_text_center(33, main_lbl, PAL["white"], glow=0.55)
            c.put_text_center(34, sw["sub"], E.lerp_rgb(accent, PAL["white"], 0.35), glow=0.35)
            # Animated mini scan bar
            bar_w = 24
            fill_w = int(round(((lf + 1) / 7.0) * bar_w))
            bar = "[" + "#" * fill_w + "-" * (bar_w - fill_w) + "]"
            c.put_text_center(35, bar, accent2, glow=0.4)

            # Render with snappy chromatic punch on swap / peak impact frames
            chrom = 2 if lf == 0 else (1 if (lf == 2 and sw["id"] in ("claymore", "prism")) else 0)
            tear = 0.16 if lf == 0 else 0.0
            bloom = 0.72 if lf in (2, 3) else 0.56
            tint = accent if lf == 2 else None
            tint_a = 0.05 if lf == 2 else 0.0
            im = E.render_canvas(
                c, font_size=FONT_SIZE, scanlines=0.14, bloom_strength=bloom, bloom_radius=8.5,
                chromatic=chrom, vignette=0.28, vhs_tear=tear, frame_seed=f_idx + 10,
                tint_rgb=tint, tint_alpha=tint_a,
            )
            frames.append(im)
            # Timing: fast enter (65ms), charge (80ms), punchy hit-stop (165ms, 130ms), settle (85-95ms)
            dur = [65, 80, 165, 130, 95, 85, 80][lf]
            durs.append(dur)

            if lf == 3:
                swords_samples.append((sw["name"], im))
                if sw["id"] == "prism":
                    keyframe_canvas = c

    if keyframe_canvas is None:
        keyframe_canvas = E.AsciiCanvas(COLS, ROWS, aspect=ASP)

    meta = E.export_piece(
        ROOT, "21_katana_secret_swords", "The 5 Secret Swords", CATEGORY,
        "Neon secret-lab armory cycling through Prism Sword, Sword of Masters, Claymore Prototype, Phoenix Edge, and Savant Knife with signature VFX bursts.",
        frames, keyframe_canvas, durations_ms=durs, colors=160,
        tags=["weapons", "secret", "prism", "masters", "claymore", "phoenix", "savant"],
    )
    return meta, frames, swords_samples


# ===========================================================================
# PIECE 2: 22_chronos_syringe_vial — "Chronos — Vial & Pulse"
# ===========================================================================
def build_chronos_syringe():
    N = 32
    frames = []
    durs = []
    keyframe_canvas = None
    impact_f = 19

    # Geometry of the syringe (angled -24 deg across center!)
    ang = math.radians(-24.0)
    ux, uy = math.cos(ang), math.sin(ang)
    tip_x, tip_y = 148.0, 152.0  # pixel coords; maps to cell (37.0, 20.3)
    tip_cx, tip_cy = px_to_cell(tip_x, tip_y)
    ekg_y = 29  # EKG baseline row

    def P(a: float, p: float) -> tuple[float, float]:
        return rot_pt(tip_x, tip_y, ux, uy, a, p)

    # Pre-seed bubbles inside the barrel
    rng_b = random.Random(222)
    bubbles = [
        (rng_b.uniform(76, 174), rng_b.uniform(-16, 16), rng_b.uniform(2.0, 4.8), rng_b.uniform(0, math.tau))
        for _ in range(18)
    ]

    for f in range(N):
        phase = (f / N) * math.tau
        c = E.AsciiCanvas(COLS, ROWS, bg=(6, 6, 18), aspect=ASP)
        c.fill_gradient_v((6, 6, 20), (10, 14, 30), 0, 24)
        c.fill_gradient_v((10, 14, 30), (6, 4, 14), 24, ROWS)

        # Atmospheric bokeh & subtle Chronos mist
        c.add_glow_radial(60, 12, 34, PAL["chronos"], strength=0.36, tint_bg=0.14)
        c.add_glow_radial(38, 22, 22, PAL["magenta"], strength=0.18, tint_bg=0.06)
        c.add_stars(f, count=26, color=PAL["cyan_soft"], max_y=28, seed=22)

        # Compute droplet state for seamless 32-frame loop
        # f=0..5 swell, f=6..10 stretch, f=11 pinch off, f=12..18 fall, f=19 splash, f=20..31 ripple settle
        plunger_push = 0.0
        if f <= 10:
            plunger_push = 6.5 * math.sin((f / 10.0) * math.pi * 0.5)
        else:
            plunger_push = 6.5 * max(0.0, 1.0 - (f - 10) / 18.0)

        # Expanding concentric cyan/magenta ripple rings (modulo N for seamless loop!)
        df_ring = (f - impact_f) % N
        if df_ring <= 22:
            rp1 = df_ring * 3.1
            rp2 = max(0.0, (df_ring - 3) * 2.55)
            rp3 = max(0.0, (df_ring - 6) * 2.05)
            for rr, rcol, rch in (
                (rp1, PAL["cyan"], "="),
                (rp2, PAL["magenta"], "-"),
                (rp3, PAL["cyan_soft"], "."),
            ):
                if 1.2 < rr < 66:
                    fade = max(0.0, 1.0 - rr / 66.0)
                    c.draw_circle(
                        tip_cx, ekg_y, rr,
                        E.scale_rgb(rcol, 0.35 + 0.65 * fade),
                        ch=rch, ring_width=0.95, glow=0.65 * fade,
                    )

        # Build sharp syringe + droplet RGBA raster at 416x285
        img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)

        # Plunger rod & thumb plate behind barrel
        rod_start = 166.0 - plunger_push
        rod_end = 228.0 - plunger_push
        dr.polygon([P(rod_start, -6.5), P(rod_end, -6.5), P(rod_end, 6.5), P(rod_start, 6.5)],
                   fill=(128, 144, 174, 255), outline=(235, 245, 255, 255))
        dr.line([P(rod_start, -3), P(rod_end, -3)], fill=(255, 255, 255, 220), width=2)
        # Thumb disc
        dr.polygon([P(rod_end, -22), P(rod_end + 8, -22), P(rod_end + 8, 22), P(rod_end, 22)],
                   fill=(185, 202, 228, 255), outline=(255, 255, 255, 255))

        # Glass barrel outer silhouette (large macro close-up!)
        b0, b1 = 68.0, 190.0
        br = 25.0
        dr.polygon([P(b0, -br), P(b1, -br), P(b1, br), P(b0, br)],
                   fill=(24, 52, 76, 175), outline=(180, 242, 255, 255))

        # Glowing swirling electric-cyan Chronos liquid inside barrel
        liq_end = min(b1 - 14, rod_start - 3.0)
        liq_start = b0 + 3.0
        slosh = math.sin(phase) * 3.0
        liq_poly = [P(liq_start, -br + 4), P(liq_end, -br + 4 + slosh * 0.35),
                    P(liq_end, br - 4 + slosh * 0.35), P(liq_start, br - 4)]
        dr.polygon(liq_poly, fill=(14, 196, 238, 235))
        # Inner electric-cyan swirl bands (kept balanced so bubbles & ticks stay crisp!)
        for k in range(3):
            ya = -12 + k * 10
            sw_pts = []
            for s in range(10):
                u = s / 9.0
                la = liq_start + u * (liq_end - liq_start)
                lp = ya + math.sin(phase * 2.0 + u * 5.0 + k * 1.8) * 3.2
                sw_pts.append(P(la, lp))
            dr.line(sw_pts, fill=(136, 240, 255, 165), width=2)

        # Animated ascending bubbles rising toward the upper wall / plunger
        for ba, bp, rad, ph in bubbles:
            # Move upward in screen-Y (which shifts along & -perp)
            rise = ((f * 1.7 + ph * 8.0) % 36.0) - 18.0
            bu_a = liq_start + 8 + ((ba - 76 + f * 1.2) % max(20.0, liq_end - liq_start - 14))
            bu_p = max(-br + 8, min(br - 8, bp - rise * 0.55))
            pt = P(bu_a, bu_p)
            dr.ellipse((pt[0] - rad, pt[1] - rad, pt[0] + rad, pt[1] + rad),
                       fill=(190, 255, 255, 210), outline=(255, 255, 255, 255))

        # Black/steel rubber plunger stopper inside glass barrel
        st0 = liq_end - 1.0
        st1 = liq_end + 11.0
        dr.polygon([P(st0, -br + 3), P(st1, -br + 3), P(st1, br - 3), P(st0, br - 3)],
                   fill=(48, 56, 76, 255), outline=(140, 198, 222, 255))
        dr.line([P(st0 + 4, -br + 4), P(st0 + 4, br - 4)], fill=(120, 152, 184, 255), width=2)

        # Glass barrel top specular streak & bottom dark tint
        dr.line([P(b0 + 4, -br + 5), P(b1 - 4, -br + 5)], fill=(255, 255, 255, 240), width=4)
        dr.line([P(b0 + 6, -br + 11), P(b1 - 12, -br + 11)], fill=(180, 245, 255, 165), width=2)
        dr.line([P(b0 + 4, br - 2), P(b1 - 4, br - 2)], fill=(96, 212, 245, 215), width=2)

        # Graduation tick marks on glass barrel
        for i in range(9):
            ta = b0 + 12 + i * 11.5
            tl = 9.0 if i % 2 == 0 else 5.0
            dr.line([P(ta, -br + 2), P(ta, -br + 2 + tl)], fill=(255, 255, 255, 235), width=2)

        # Rear metallic flange collar
        dr.polygon([P(b1 - 2, -br - 16), P(b1 + 8, -br - 16), P(b1 + 8, br + 16), P(b1 - 2, br + 16)],
                   fill=(172, 190, 218, 255), outline=(255, 255, 255, 255))

        # Front steel cap & tapered nozzle hub
        dr.polygon([P(b0 - 12, -13), P(b0 + 2, -br - 2), P(b0 + 2, br + 2), P(b0 - 12, 13)],
                   fill=(162, 184, 214, 255), outline=(255, 255, 255, 255))
        dr.polygon([P(b0 - 20, -6), P(b0 - 10, -10), P(b0 - 10, 10), P(b0 - 20, 6)],
                   fill=(206, 224, 248, 255), outline=(255, 255, 255, 255))

        # Razor-sharp gleaming steel needle down to tip (0, 0)
        dr.polygon([P(0, 0), P(b0 - 19, -3.5), P(b0 - 19, 3.5)],
                   fill=(228, 240, 255, 255), outline=(255, 255, 255, 255))
        dr.line([P(0, 0), P(b0 - 19, -2)], fill=(255, 255, 255, 255), width=2)

        # Glint sparkle sliding down needle tip
        if f in (0, 1, 10, 11, 19):
            draw_star_flare(dr, tip_x + 12, tip_y - 5, 11.0 if f == 19 else 8.0, (120, 250, 255, 255))

        # Falling / forming luminous cyan Chronos droplet!
        ekg_py = ekg_y * H_PX / ROWS
        if f <= 5:
            # Bead swells right at tip
            r = 2.5 + (f / 5.0) * 4.2
            dr.ellipse((tip_x - r, tip_y + 1, tip_x + r, tip_y + 1 + r * 2.1),
                       fill=(64, 244, 255, 255), outline=(255, 255, 255, 255))
        elif f <= 10:
            # Stretches into elongated teardrop hanging from needle tip
            u = (f - 5) / 5.0
            dy_drop = 10 + u * 16
            r = 5.6 + 1.0 * (1.0 - u)
            dr.polygon([
                (tip_x - 2.0, tip_y + 1), (tip_x + 2.0, tip_y + 1),
                (tip_x + r, tip_y + dy_drop), (tip_x, tip_y + dy_drop + r * 1.45), (tip_x - r, tip_y + dy_drop),
            ], fill=(56, 242, 255, 255), outline=(255, 255, 255, 255))
            dr.ellipse((tip_x - r * 0.45, tip_y + dy_drop - r * 0.3, tip_x + r * 0.45, tip_y + dy_drop + r * 0.5),
                       fill=(245, 255, 255, 255))
        elif f <= 18:
            # Detached free-fall toward EKG line
            u = (f - 11) / 7.5
            y_d = tip_y + 24 + (ekg_py - (tip_y + 24)) * (u ** 1.75)
            stretch = 8.0 + u * 9.0
            r = 6.2 - u * 0.6
            # Luminous trailing streak
            dr.polygon([(tip_x - 1.5, max(tip_y + 4, y_d - 22)), (tip_x + 1.5, max(tip_y + 4, y_d - 22)),
                        (tip_x + r * 0.65, y_d), (tip_x - r * 0.65, y_d)], fill=(24, 212, 255, 190))
            dr.polygon([(tip_x, y_d - stretch), (tip_x + r, y_d), (tip_x, y_d + r * 1.2), (tip_x - r, y_d)],
                       fill=(86, 248, 255, 255), outline=(255, 255, 255, 255))
            dr.ellipse((tip_x - 2.5, y_d - 2.5, tip_x + 2.5, y_d + 2.5), fill=(255, 255, 255, 255))
        elif f in (19, 20):
            # Splash crown on EKG peak!
            spread = 10.0 if f == 19 else 18.0
            for dx, dy in ((-spread, -14), (-spread * 0.55, -24), (spread * 0.55, -22), (spread, -13)):
                dr.ellipse((tip_x + dx - 3, ekg_py + dy - 3, tip_x + dx + 3, ekg_py + dy + 3),
                           fill=(180, 252, 255, 255))
            draw_star_flare(dr, tip_x, ekg_py - 2, 20.0 if f == 19 else 11.0, (255, 72, 180, 255))

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.20,
            lum_floor=0.04,
            glow_thresh=0.58,
            glow_scale=0.56,
            bg_mix=0.34,
        )

        # Glow halos along Chronos liquid and needle tip
        c.add_glow_segment(px_to_cell(*P(b0 + 6, 0))[0], px_to_cell(*P(b0 + 6, 0))[1],
                           px_to_cell(*P(liq_end, 0))[0], px_to_cell(*P(liq_end, 0))[1],
                           radius=9.5, color=PAL["chronos"], strength=0.32, tint_bg=0.14)
        if f <= 18:
            c.add_glow_radial(tip_cx, tip_cy + (0 if f < 11 else ((f - 11) / 7.5) ** 1.75 * (ekg_y - tip_cy)),
                              9.0, PAL["cyan"], strength=0.72, tint_bg=0.14)

        # Animated glowing EKG heartbeat waveform across bottom
        beat_amp = 1.0 if df_ring < 7 else (0.52 + 0.12 * math.sin(phase))
        prev_pt = None
        scan_x = int((f / N) * 96) + 4
        for x in range(4, 100):
            # Heartbeat QRS waveform centered cleanly at tip_cx!
            d = (x - tip_cx)
            dy = 0.0
            if abs(d + 11) < 3.0:
                dy = -1.6 * math.cos((d + 11) / 3.0 * math.pi * 0.5)  # P wave
            elif -4.0 <= d < -1.5:
                dy = 2.0 * ((d + 4.0) / 2.5)  # Q dip
            elif -1.5 <= d <= 1.5:
                dy = -6.8 * beat_amp * math.cos(d / 1.5 * math.pi * 0.5) + 1.0  # Tall R spike!
            elif 1.5 < d <= 4.5:
                dy = 2.8 * beat_amp * math.cos((d - 2.8) / 1.7 * math.pi * 0.5)  # S dip
            elif abs(d - 12) < 4.5:
                dy = -2.0 * math.cos((d - 12) / 4.5 * math.pi * 0.5)  # T wave
            # Gentle ripple travelling outward after impact
            if df_ring <= 18:
                rd = abs(d) - df_ring * 2.9
                if abs(rd) < 3.5:
                    dy += math.sin(rd * 1.4) * (1.0 - df_ring / 19.0) * 1.2
            yy = ekg_y + dy
            col_dist = abs(x - tip_cx)
            wave_col = E.lerp_rgb(PAL["white"] if df_ring < 3 else PAL["cyan"], PAL["magenta"],
                                  min(1.0, col_dist / 36.0))
            if abs(x - scan_x) < 4:
                wave_col = E.lerp_rgb(wave_col, PAL["white"], 0.65)
            if prev_pt is not None:
                c.draw_line(prev_pt[0], prev_pt[1], x, yy, wave_col, ch="-" if abs(yy - prev_pt[1]) < 0.8 else None,
                            glow=0.72 if abs(d) < 8 else 0.42)
            prev_pt = (x, yy)
        if f in (19, 20):
            c.add_glow_radial(tip_cx, ekg_y - 2, 16, PAL["cyan"], strength=0.9, tint_bg=0.22)
            c.add_glow_radial(tip_cx, ekg_y, 24, PAL["magenta"], strength=0.5, tint_bg=0.14)

        # Left-side compact telemetry readout balancing the angled barrel
        c.draw_box(4, 4, 29, 9, fg=PAL["cyan_dim"], bg=(8, 8, 22), glow=0.22, h_ch="-", v_ch="|", c_ch="+")
        bpm = 138 + int(8 * math.sin(phase)) + (16 if df_ring < 4 else 0)
        c.put_text(6, 5, "SUBJECT : ZERO", PAL["warm_white"], glow=0.35)
        c.put_text(6, 6, f"PULSE   : {bpm:3d} BPM", PAL["cyan"] if df_ring >= 3 else PAL["magenta"], glow=0.45)
        c.put_text(6, 7, "PURITY  : 99.8%", PAL["emerald"], glow=0.35)
        c.put_text(6, 8, "FLOW    : DILATED", PAL["cyan_soft"], glow=0.3)

        # Subtle targeting crosshair at needle tip
        c.set_cell(int(tip_cx) - 3, int(tip_cy), "-", E.scale_rgb(PAL["cyan"], 0.55), glow=0.25)
        c.set_cell(int(tip_cx) + 3, int(tip_cy), "-", E.scale_rgb(PAL["cyan"], 0.55), glow=0.25)

        # Bottom main readout (clear vertical spacing above VHS footer at y=36)
        c.put_text_center(33, " CHRONOS // DOSE ACTIVE ", PAL["cyan"] if f not in (19, 20) else PAL["white"], bg=(6, 6, 18), glow=0.55)
        c.put_text_center(34, " PRECOGNITION SYNC: [##########] ONLINE ", PAL["magenta"], bg=(6, 6, 18), glow=0.35)

        c.add_vhs_hud(f, mode="PLAY", tape_label="LAB // CHRONOS VIAL", accent=PAL["cyan_soft"], border=True)

        chrom = 2 if f == 19 else (1 if f == 20 else 0)
        bloom = 0.92 if f in (19, 20) else 0.72
        tint = PAL["cyan"] if f == 19 else None
        im = E.render_canvas(
            c, font_size=FONT_SIZE, scanlines=0.14, bloom_strength=bloom, bloom_radius=9.5,
            chromatic=chrom, vignette=0.28, frame_seed=f + 100, tint_rgb=tint, tint_alpha=0.08 if tint else 0.0,
        )
        frames.append(im)
        # Hit-stop on impact frame 19!
        dur = 140 if f == 19 else (115 if f == 20 else (105 if f in (9, 10) else 80))
        durs.append(dur)
        if f == 19:
            keyframe_canvas = c

    meta = E.export_piece(
        ROOT, "22_chronos_syringe_vial", "Chronos — Vial & Pulse", CATEGORY,
        "Macro close-up of a glowing cyan Chronos glass syringe dripping onto an animated EKG heartbeat line with expanding cyan/magenta ripple rings.",
        frames, keyframe_canvas, durations_ms=durs, colors=160,
        tags=["chronos", "syringe", "vial", "ekg", "pulse", "icon"],
    )
    return meta, frames


# ===========================================================================
# PIECE 3: 23_vhs_tapes_stack — "Mission Tapes — VHS Shelf"
# ===========================================================================
TAPES = [
    ("01", "FACTORY", PAL["amber"], (74, 52, 24)),
    ("02", "HOTEL", PAL["emerald"], (20, 62, 52)),
    ("03", "CLUB", PAL["magenta"], (76, 18, 56)),
    ("04", "PRISON", PAL["crimson"], (68, 22, 32)),
    ("05", "STUDIO", PAL["cyan"], (18, 58, 78)),
    ("06", "MANSION", PAL["gold"], (68, 56, 22)),
    ("07", "CHINATOWN", PAL["red_neon"], (84, 22, 28)),
    ("08", "BUNKER", PAL["cyan"], (42, 16, 48)),
]


def _draw_hero_vhs_cassette(
    dr: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    w: float,
    h: float,
    accent: tuple[int, int, int],
    spin_ang: float,
    is_bunker: bool,
    glitch_shift: float,
) -> None:
    gx = glitch_shift
    # 3/4 depth top bevel face
    d_x, d_y = 14.0, -12.0
    top_face = [
        (x0 + gx, y0), (x0 + d_x + gx, y0 + d_y),
        (x0 + w + d_x + gx, y0 + d_y), (x0 + w + gx, y0),
    ]
    dr.polygon(top_face, fill=(68, 72, 96, 255), outline=(170, 198, 232, 255))
    # Depth right bevel face
    right_face = [
        (x0 + w + gx, y0), (x0 + w + d_x + gx, y0 + d_y),
        (x0 + w + d_x + gx, y0 + h + d_y), (x0 + w + gx, y0 + h),
    ]
    dr.polygon(right_face, fill=(44, 46, 68, 255), outline=(120, 148, 184, 255))
    # Main cassette dark plastic shell
    dr.rounded_rectangle((x0 + gx, y0, x0 + w + gx, y0 + h), radius=6,
                         fill=(38, 40, 58, 255), outline=(156, 182, 218, 255), width=2)
    # Protective hinged dust-flap seam across top
    dr.rectangle((x0 + 6 + gx, y0 + 5, x0 + w - 6 + gx, y0 + 22),
                 fill=(54, 58, 82, 255), outline=(112, 134, 168, 255))
    dr.line([(x0 + 8 + gx, y0 + 14), (x0 + w - 8 + gx, y0 + 14)], fill=(20, 22, 36, 255), width=2)

    # Colored adhesive mission sticker label band (dark crisp center for sharp text readability!)
    ly0, ly1 = y0 + 30, y0 + 66
    dr.rectangle((x0 + 14 + gx, ly0, x0 + w - 14 + gx, ly1),
                 fill=(24, 18, 36, 255),
                 outline=accent + (255,), width=2)
    # Bold neon stripe accent on sticker left/right
    dr.rectangle((x0 + 14 + gx, ly0, x0 + 26 + gx, ly1), fill=accent + (255,))
    dr.rectangle((x0 + w - 26 + gx, ly0, x0 + w - 14 + gx, ly1), fill=(PAL["magenta"] if is_bunker else accent) + (255,))
    dr.line([(x0 + 28 + gx, ly0 + 4), (x0 + w - 28 + gx, ly0 + 4)], fill=accent + (200,), width=1)
    dr.line([(x0 + 28 + gx, ly1 - 4), (x0 + w - 28 + gx, ly1 - 4)], fill=(PAL["magenta"] if is_bunker else accent) + (200,), width=1)

    # Recessed lower window bay holding TWO clear transparent tape-reel windows!
    wy0, wy1 = y0 + 78, y0 + h - 18
    dr.rounded_rectangle((x0 + 14 + gx, wy0, x0 + w - 14 + gx, wy1), radius=5,
                         fill=(18, 18, 30, 255), outline=(128, 148, 182, 255), width=2)

    # Two animated spinning magnetic tape reels visible through windows!
    reel_y = (wy0 + wy1) * 0.5
    reel_xs = (x0 + w * 0.29 + gx, x0 + w * 0.71 + gx)
    tape_rads = (30.0, 22.0)  # Left reel fuller, right reel winding
    for ri, (rx, tr) in enumerate(zip(reel_xs, tape_rads)):
        # Window cutout glass highlight
        dr.ellipse((rx - 33, reel_y - 33, rx + 33, reel_y + 33),
                   fill=(24, 30, 46, 255), outline=accent + (220,), width=2)
        # Wound dark magnetic tape spool
        dr.ellipse((rx - tr, reel_y - tr, rx + tr, reel_y + tr),
                   fill=(58, 42, 52, 255), outline=(165, 130, 145, 255), width=1)
        # White spoked hub rotating smoothly!
        hub_r = 16.0
        dr.ellipse((rx - hub_r, reel_y - hub_r, rx + hub_r, reel_y + hub_r),
                   fill=(215, 228, 248, 255), outline=(255, 255, 255, 255), width=2)
        for sp in range(3):
            a = spin_ang + sp * (math.tau / 3.0) + ri * 0.5
            x1 = rx + math.cos(a) * (hub_r - 2)
            y1 = reel_y + math.sin(a) * (hub_r - 2)
            dr.line([(rx, reel_y), (x1, y1)], fill=(28, 34, 52, 255), width=5)
        # Gear notches inside hub
        dr.ellipse((rx - 5.5, reel_y - 5.5, rx + 5.5, reel_y + 5.5),
                   fill=(accent if is_bunker else (28, 34, 52)) + (255,),
                   outline=(255, 255, 255, 255))

    # Central horizontal magnetic tape window strip connecting reels
    dr.rectangle((x0 + w * 0.42 + gx, reel_y - 12, x0 + w * 0.58 + gx, reel_y + 12),
                 fill=(32, 42, 62, 255), outline=(150, 210, 235, 220))
    dr.line([(x0 + w * 0.42 + gx, reel_y - 4), (x0 + w * 0.58 + gx, reel_y - 4)], fill=accent + (255,), width=2)
    dr.line([(x0 + w * 0.42 + gx, reel_y + 4), (x0 + w * 0.58 + gx, reel_y + 4)], fill=(255, 255, 255, 200), width=1)

    # Molded grip screw holes
    for sx, sy in ((x0 + 10, y0 + h - 9), (x0 + w - 10, y0 + h - 9), (x0 + w * 0.5, y0 + h - 8)):
        dr.ellipse((sx - 2.5 + gx, sy - 2.5, sx + 2.5 + gx, sy + 2.5), fill=(180, 198, 225, 255))


def build_vhs_tapes_stack():
    N = 32
    frames = []
    durs = []
    keyframe_canvas = None

    for f in range(N):
        # Cycle cleanly 0..6 (2f each = 14f), spotlight BUNKER (7) for 16f (14..29), quick wrap (30..31)
        if f < 14:
            sel = f // 2
            sub_t = (f % 2) / 1.0
            pull_out = 0.55 + 0.45 * sub_t
        elif f < 30:
            sel = 7
            pull_out = min(1.0, 0.5 + (f - 14) * 0.25)
        else:
            sel = 7 - (f - 29) * 3
            sel = max(0, sel)
            pull_out = 0.4

        code, name, accent, dark_bg = TAPES[sel]
        is_bunker = (sel == 7)
        is_glitch = is_bunker and f in (17, 21, 26)

        c = E.AsciiCanvas(COLS, ROWS, bg=(8, 5, 18), aspect=ASP)
        c.fill_gradient_v((8, 5, 20), (22, 10, 34), 0, 26)
        c.fill_gradient_v((22, 10, 34), (8, 4, 14), 26, ROWS)

        # Ambient neon wall glow reflecting active mission color
        c.add_glow_radial(74, 17, 30, accent, strength=0.45 if is_bunker else 0.30, tint_bg=0.14)
        c.add_glow_radial(26, 6 + sel * 3 + 1, 18, PAL["magenta"] if is_bunker else accent, strength=0.35, tint_bg=0.12)

        # Shelf rack framing on left side
        shelf_x0, shelf_x1 = 4, 41
        c.draw_line(shelf_x0 - 1, 4, shelf_x0 - 1, 31, PAL["steel_light"], ch="|", glow=0.15)
        c.draw_line(shelf_x1 + 1, 4, shelf_x1 + 1, 31, PAL["steel"], ch="|", glow=0.10)
        for x in range(shelf_x0 - 1, shelf_x1 + 10):
            c.set_cell(x, 31, "=", PAL["steel_light"], glow=0.2)
        c.put_text(shelf_x0 + 1, 4, "VHS MISSION TOWER [08]", PAL["steel_light"], glow=0.2)

        # Draw stacked tower of 8 VHS cassette spines!
        for i, (tc, tname, tacc, tbg) in enumerate(TAPES):
            sy = 6 + i * 3
            active = (i == sel)
            slide = int(round(6 * pull_out)) if active else 0
            x0 = shelf_x0 + slide
            x1 = shelf_x1 + slide

            # Top perspective bevel row
            bevel_c = E.lerp_rgb(tacc, PAL["white"], 0.25 if active else 0.0) if active else E.scale_rgb(tacc, 0.35)
            for x in range(x0, x1 + 1):
                ch = "/" if x == x0 else ("\\" if x == x1 else ("=" if active else "-"))
                c.set_cell(x, sy, ch, bevel_c, bg=tbg if active else E.scale_rgb(tbg, 0.65),
                           glow=0.55 if active else 0.12)

            # Spine main label row
            spine_bg = E.lerp_rgb(tbg, tacc, 0.28) if active else E.scale_rgb(tbg, 0.72)
            c.fill_rect(x0, sy + 1, x1, sy + 1, " ", fg=tacc, bg=spine_bg)
            c.set_cell(x0, sy + 1, "|", bevel_c, bg=spine_bg, glow=0.45 if active else 0.12)
            c.set_cell(x0 + 1, sy + 1, "#", tacc if active else E.scale_rgb(tacc, 0.65), bg=spine_bg,
                       glow=0.65 if active else 0.15)
            c.set_cell(x0 + 2, sy + 1, "#", tacc if active else E.scale_rgb(tacc, 0.65), bg=spine_bg,
                       glow=0.65 if active else 0.15)
            lbl = f" {tc} {tname}"
            txt_c = PAL["white"] if active else E.lerp_rgb(tacc, PAL["warm_white"], 0.5)
            c.put_text(x0 + 3, sy + 1, lbl, txt_c, bg=spine_bg, glow=0.6 if active else 0.15)
            # Tiny window reel dots on right end of spine
            c.put_text(x1 - 7, sy + 1, "[o|o]" if active else "[.|.]",
                       PAL["cyan"] if active else E.scale_rgb(tacc, 0.5), bg=spine_bg,
                       glow=0.5 if active else 0.08)
            c.set_cell(x1, sy + 1, "|", bevel_c, bg=spine_bg, glow=0.45 if active else 0.12)

            # Bottom lip row
            lip_c = PAL["magenta"] if (active and is_bunker) else E.scale_rgb(tacc, 0.45 if active else 0.22)
            for x in range(x0, x1 + 1):
                ch = "+" if x in (x0, x1) else ("_" if active else "-")
                c.set_cell(x, sy + 2, ch, lip_c, bg=E.scale_rgb(tbg, 0.55), glow=0.45 if active else 0.06)

            # Bright cyan/magenta selection bracket around active pulled-out spine
            if active:
                bc = PAL["magenta"] if (f % 4 < 2 and is_bunker) else PAL["cyan"]
                c.set_cell(x0 - 2, sy + 1, ">", bc, glow=0.85)
                c.set_cell(x0 - 1, sy + 1, ">", PAL["white"], glow=0.75)
                c.set_cell(x1 + 1, sy + 1, "<", bc, glow=0.85)
                # Horizontal dashed pull guide line linking spine to hero cassette
                ay = sy + 1
                hy = 17
                if x1 + 2 < 54:
                    c.draw_line(x1 + 2, ay, 53, hy, bc, ch="-" if abs(ay - hy) < 4 else None, glow=0.48)
                    c.set_cell(54, hy, ">", PAL["white"], glow=0.75)

        # Hero pulled-out VHS cassette raster on right half of canvas!
        img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        hx0 = 220.0 + (pull_out - 0.5) * 16.0
        hy0 = 76.0
        hw, hh = 170.0, 134.0
        g_shift = random.Random(f * 31).choice([-5.0, 5.0]) if is_glitch else 0.0
        _draw_hero_vhs_cassette(dr, hx0, hy0, hw, hh, accent, f * 0.42, is_bunker, g_shift)

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.19,
            lum_floor=0.04,
            glow_thresh=0.52,
            glow_scale=0.68,
            bg_mix=0.35,
        )

        # Crisp ASCII text stamped cleanly onto the hero cassette adhesive sticker label!
        label_cx = int(round((hx0 + hw * 0.5 + g_shift) * COLS / W_PX))
        label_y = int(round((hy0 + 46) * ROWS / H_PX))
        sticker_bg = (14, 10, 24)
        banner_txt = f" {code} // {name} "
        c.put_text_center(label_y, banner_txt, PAL["white"], bg=sticker_bg, glow=0.72, cx=label_cx)
        sub_txt = " REC: SP [LOCKED] " if is_bunker else " REC: SP [READY] "
        c.put_text_center(label_y + 1, sub_txt, PAL["gold"] if is_bunker else accent,
                          bg=sticker_bg, glow=0.45, cx=label_cx)

        # Glowing cyan/magenta selection bracket around the entire hero cassette
        bx0 = int(round((hx0 - 8) * COLS / W_PX))
        bx1 = int(round((hx0 + hw + 18) * COLS / W_PX))
        by0 = int(round((hy0 - 16) * ROWS / H_PX))
        by1 = int(round((hy0 + hh + 6) * ROWS / H_PX))
        bcol1 = PAL["cyan"] if (f % 4 < 2) else PAL["magenta"]
        bcol2 = PAL["magenta"] if (f % 4 < 2) else PAL["cyan"]
        for d in range(4):
            c.set_cell(bx0 + d, by0, "=" if d else "+", bcol1, glow=0.75)
            c.set_cell(bx1 - d, by0, "=" if d else "+", bcol2, glow=0.75)
            c.set_cell(bx0 + d, by1, "=" if d else "+", bcol2, glow=0.75)
            c.set_cell(bx1 - d, by1, "=" if d else "+", bcol1, glow=0.75)
        for d in range(1, 3):
            c.set_cell(bx0, by0 + d, "|", bcol1, glow=0.75)
            c.set_cell(bx1, by0 + d, "|", bcol2, glow=0.75)
            c.set_cell(bx0, by1 - d, "|", bcol2, glow=0.75)
            c.set_cell(bx1, by1 - d, "|", bcol1, glow=0.75)

        # Static sparkles when spotlighting BUNKER
        if is_bunker:
            rng_s = random.Random(600 + f)
            for _ in range(28 if is_glitch else 12):
                sx = rng_s.randint(46, COLS - 3)
                sy = rng_s.randint(4, 32)
                if c.chars[sy, sx] == 32 or is_glitch:
                    c.set_cell(sx, sy, rng_s.choice([".", "*", ":", "'"]),
                               rng_s.choice([PAL["cyan"], PAL["magenta"], PAL["white"]]), glow=0.65)

        # Bottom CRT prompt readout
        prompt = f"> SELECT TAPE // {code} {name}" + ("  [!]" if (is_bunker and (f // 2) % 2 == 0) else "  _")
        c.put_text(6, 33, prompt, PAL["cyan"] if not is_glitch else PAL["magenta"], bg=(12, 6, 22), glow=0.58)
        c.put_text(COLS - 28, 33, "REELS: SPIN  [2x]", PAL["pink_soft"], bg=(12, 6, 22), glow=0.35)
        c.add_vhs_hud(f, mode="PAUSE" if is_bunker else "FF", tape_label="TAPE ARCHIVE // 8 MISSIONS",
                      accent=accent, border=True)

        chrom = 2 if is_glitch else (1 if (is_bunker and f % 5 == 0) else 0)
        tear = 0.16 if is_glitch else 0.0
        im = E.render_canvas(
            c, font_size=FONT_SIZE, scanlines=0.15, bloom_strength=0.76 if is_bunker else 0.65,
            bloom_radius=8.5, chromatic=chrom, vignette=0.28, vhs_tear=tear, grain=0.0, frame_seed=f + 300,
        )
        frames.append(im)
        dur = 130 if f == 14 else (105 if is_bunker else 80)
        durs.append(dur)
        if f == 22:
            keyframe_canvas = c

    meta = E.export_piece(
        ROOT, "23_vhs_tapes_stack", "Mission Tapes — VHS Shelf", CATEGORY,
        "Stacked shelf of all 8 Katana ZERO mission VHS tapes cycling down to a spotlighted Bunker cassette with spinning magnetic tape reels and glitch shimmer.",
        frames, keyframe_canvas, durations_ms=durs, colors=160,
        tags=["vhs", "tapes", "mission", "bunker", "shelf", "retro"],
    )
    return meta, frames


# ===========================================================================
# PIECE 4: 24_yes_that_should_work — "Yes, That Should Work."
# ===========================================================================
def _draw_enemy_silhouette(
    dr: ImageDraw.ImageDraw,
    cx: float,
    feet_y: float,
    facing: int,
    weapon: str,
    slashed: bool,
    split_shift: float,
) -> None:
    """Draw bold dark neo-noir enemy silhouette with strong bright rim light & visor dot."""
    body_c = (74, 54, 102, 255)
    rim_c = (255, 82, 110, 255) if slashed else (238, 198, 255, 255)
    dx_top = facing * split_shift * 0.9 if slashed else 0.0
    dy_top = -split_shift * 0.45 if slashed else 0.0

    # Legs (lower half stays grounded)
    dr.polygon([(cx - 10, feet_y - 24), (cx - 2, feet_y - 24), (cx - 6, feet_y), (cx - 13, feet_y)], fill=body_c, outline=rim_c, width=2)
    dr.polygon([(cx + 2, feet_y - 24), (cx + 10, feet_y - 24), (cx + 13, feet_y), (cx + 6, feet_y)], fill=body_c, outline=rim_c, width=2)
    # Torso (shifts slightly diagonally once slashed!)
    tx, ty = cx + dx_top, feet_y + dy_top
    dr.polygon([
        (tx - 12, ty - 48), (tx + 12, ty - 48), (tx + 10, ty - 23), (tx - 10, ty - 23)
    ], fill=body_c, outline=rim_c, width=2)
    # Head
    dr.ellipse((tx - 9, ty - 65, tx + 9, ty - 47), fill=body_c, outline=rim_c, width=2)
    # Glowing visor / alert eye
    eye_col = (255, 48, 72, 255) if slashed else (255, 224, 96, 255)
    dr.ellipse((tx + facing * 3 - 3.0, ty - 59, tx + facing * 3 + 3.0, ty - 53), fill=eye_col)

    # Weapon silhouette
    if weapon == "smg":
        dr.line([(tx + facing * 6, ty - 40), (tx + facing * 26, ty - 38)], fill=(235, 210, 255, 255), width=5)
        dr.line([(tx + facing * 26, ty - 38), (tx + facing * 30, ty - 38)], fill=(255, 240, 180, 255), width=2)
    elif weapon == "rifle":
        dr.line([(tx + facing * 4, ty - 42), (tx + facing * 34, ty - 40)], fill=(235, 210, 255, 255), width=5)
    elif weapon == "katana":
        dr.line([(tx + facing * 4, ty - 38), (tx + facing * 32, ty - 60)], fill=(255, 200, 220, 255), width=3)
    else:  # shotgun
        dr.line([(tx + facing * 6, ty - 40), (tx + facing * 32, ty - 36)], fill=(235, 210, 255, 255), width=6)


def _draw_zero_silhouette(dr: ImageDraw.ImageDraw, cx: float, feet_y: float, facing: int = 1) -> None:
    robe_c = (44, 52, 86, 255)
    rim_c = (0, 240, 255, 255)
    dr.polygon([(cx - 10, feet_y - 48), (cx + 10, feet_y - 48), (cx + 15, feet_y - 8), (cx - 15, feet_y - 8)],
               fill=robe_c, outline=rim_c, width=2)
    dr.polygon([(cx - 8, feet_y - 10), (cx - 1, feet_y - 10), (cx - 5, feet_y), (cx - 11, feet_y)], fill=robe_c)
    dr.polygon([(cx + 2, feet_y - 10), (cx + 10, feet_y - 10), (cx + 12, feet_y), (cx + 5, feet_y)], fill=robe_c)
    dr.ellipse((cx - 8, feet_y - 64, cx + 8, feet_y - 48), fill=robe_c, outline=rim_c, width=2)
    # Flowing hair tail
    dr.polygon([(cx - facing * 4, feet_y - 59), (cx - facing * 20, feet_y - 54), (cx - facing * 14, feet_y - 48)],
               fill=(80, 96, 138, 255), outline=rim_c)
    # Katana held ready
    dr.line([(cx + facing * 6, feet_y - 34), (cx + facing * 38, feet_y - 44)], fill=(255, 255, 255, 255), width=3)


def build_yes_that_should_work():
    N = 32
    frames = []
    durs = []
    keyframe_canvas = None

    # Enemy anchor positions in pixel coordinates (416x285)
    # Lower floor y=232 (cell 30.9), Upper platform y=132 (cell 17.6)
    enemies = [
        {"cx": 96.0, "feet": 230.0, "facing": 1, "weapon": "smg", "hit_f": 4},
        {"cx": 154.0, "feet": 132.0, "facing": 1, "weapon": "rifle", "hit_f": 6},
        {"cx": 298.0, "feet": 132.0, "facing": -1, "weapon": "katana", "hit_f": 8},
        {"cx": 334.0, "feet": 230.0, "facing": -1, "weapon": "shotgun", "hit_f": 10},
    ]
    # Zig-zag lightning dash path in cell coordinates
    path_nodes = [
        (8.0, 26.0),
        (24.0, 24.5),  # Enemy 1
        (38.5, 13.0),  # Enemy 2
        (74.5, 13.0),  # Enemy 3
        (83.5, 25.5),  # Enemy 4
        (68.0, 27.5),  # Follow-through land
    ]

    for f in range(N):
        c = E.AsciiCanvas(COLS, ROWS, bg=(10, 4, 14), aspect=ASP)

        # PHASE A: Corridor replay (f = 0..15)
        if f <= 15:
            c.fill_gradient_v((14, 6, 22), (24, 10, 32), 0, 22)
            c.fill_gradient_v((24, 10, 32), (10, 4, 14), 22, ROWS)

            # Atmospheric backlit hallway skylight glow behind upper corridor
            c.add_glow_radial(52, 13, 30, (112, 56, 152), strength=0.28, tint_bg=0.14)
            c.add_glow_radial(24, 24, 14, (235, 36, 72), strength=0.18 if f >= 12 else 0.08, tint_bg=0.06)

            # Architecture raster at 416x285
            img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)

            # Corridor backlit window panes (upper center) & subtle backlit panels behind lower floor enemies
            for wx in (110, 178, 246):
                dr.rectangle((wx, 48, wx + 54, 118), fill=(62, 36, 88, 210), outline=(146, 92, 188, 255), width=2)
                dr.line([(wx + 27, 48), (wx + 27, 118)], fill=(116, 72, 156, 255), width=2)
            for lx in (74, 306):
                dr.rectangle((lx, 158, lx + 48, 230), fill=(52, 24, 64, 190), outline=(138, 66, 128, 255), width=1)

            # Platforms (upper mezzanine left & right + lower floor)
            dr.rectangle((22, 132, 212, 142), fill=(66, 48, 86, 255), outline=(218, 72, 112, 255), width=2)
            dr.rectangle((236, 132, 392, 142), fill=(66, 48, 86, 255), outline=(218, 72, 112, 255), width=2)
            dr.rectangle((18, 230, 398, 242), fill=(72, 52, 92, 255), outline=(228, 68, 108, 255), width=2)
            # Central glass skylight pane shattered when Zero dashes through!
            if f < 6:
                dr.rectangle((212, 134, 236, 139), fill=(112, 238, 255, 215), outline=(255, 255, 255, 255))
            # Support steel columns & stairs
            for sx in (60, 188, 260, 360):
                dr.rectangle((sx, 142, sx + 8, 230), fill=(40, 28, 54, 255), outline=(108, 64, 112, 255))
            # Doorways
            dr.rectangle((20, 174, 42, 230), fill=(18, 54, 72, 255), outline=(0, 240, 255, 255), width=2)
            dr.rectangle((376, 174, 396, 230), fill=(62, 18, 32, 255), outline=(255, 48, 72, 255), width=2)

            # Laser sight line from Enemy 3 before being cut!
            if f < 8:
                dr.line([(282, 86), (168, 110)], fill=(255, 36, 62, 210), width=2)

            # Zero entering at left doorway (f=0..3) and follow-through landing (f>=11)
            if f <= 3:
                _draw_zero_silhouette(dr, 38.0 + f * 3.0, 230.0, facing=1)
            elif f >= 11:
                _draw_zero_silhouette(dr, 272.0, 230.0, facing=-1)

            # Draw 4 enemies (split cleanly once slashed!)
            for ei, en in enumerate(enemies):
                slashed = f >= en["hit_f"]
                split_s = min(14.0, (f - en["hit_f"] + 1) * 2.2) if slashed else 0.0
                _draw_enemy_silhouette(dr, en["cx"], en["feet"], en["facing"], en["weapon"], slashed, split_s)

            # Crimson slash marks frozen boldly across all 4 enemies on freeze frames!
            for ei, en in enumerate(enemies):
                if f >= en["hit_f"]:
                    sx, sy = en["cx"], en["feet"] - 36
                    grow = 38.0 if f >= 12 else 26.0
                    dr.line([(sx - grow, sy + 24), (sx + grow, sy - 26)], fill=(255, 28, 62, 255), width=7 if f >= 12 else 5)
                    dr.line([(sx - grow * 0.85, sy + 20), (sx + grow * 0.85, sy - 22)], fill=(255, 232, 238, 255), width=2)

            c.composite_raster_ascii(
                img,
                ramp=E.RAMP_SIMPLE,
                edge_chars=True,
                edge_thresh=0.22,
                lum_floor=0.04,
                glow_thresh=0.52,
                glow_scale=0.68,
                bg_mix=0.32,
            )

            # Lightning-fast zig-zagging bright cyan/white katana trail!
            if f >= 4:
                seg_prog = min(5.0, (f - 3) * 0.72) if f < 12 else 5.0
                fade_ghost = 1.0 if f < 12 else max(0.24, 0.50 - (f - 12) * 0.08)
                for si in range(5):
                    sp = max(0.0, min(1.0, seg_prog - si))
                    if sp <= 0.01:
                        continue
                    p0, p1 = path_nodes[si], path_nodes[si + 1]
                    ex = E.lerp(p0[0], p1[0], sp)
                    ey = E.lerp(p0[1], p1[1], sp)
                    mx = (p0[0] + ex) * 0.5
                    my = (p0[1] + ey) * 0.5 - (1.8 if si in (0, 2) else 0.0)
                    c.draw_bezier_slash(
                        p0, (mx, my), (ex, ey),
                        color_outer=E.scale_rgb(PAL["cyan"], fade_ghost),
                        color_core=E.scale_rgb(PAL["white"], fade_ghost),
                        max_width=1.6 if f < 12 else 0.65,
                        progress=1.0,
                        glow=0.88 * fade_ghost,
                        samples=85,
                    )
                    c.add_glow_segment(p0[0], p0[1], ex, ey, 6.0, PAL["cyan"], strength=0.38 * fade_ghost, tint_bg=0.08)

            # Sparks & shattered glass particles on strikes!
            for ei, en in enumerate(enemies):
                if en["hit_f"] <= f <= en["hit_f"] + 5:
                    ecx, ecy = px_to_cell(en["cx"], en["feet"] - 36)
                    age = f - en["hit_f"]
                    if age == 0:
                        c.add_glow_radial(ecx, ecy, 16, PAL["white"], strength=0.95, tint_bg=0.22)
                        c.add_glow_radial(ecx, ecy, 22, PAL["cyan"], strength=0.75, tint_bg=0.16)
                    rng = random.Random(800 + ei * 17 + f)
                    for _ in range(14):
                        ang_s = rng.uniform(0, math.tau)
                        spd = (age + 1.0) * rng.uniform(1.6, 3.8)
                        sx = int(round(ecx + math.cos(ang_s) * spd))
                        sy = int(round(ecy + math.sin(ang_s) * spd / ASP))
                        col = PAL["crimson"] if f >= 12 else rng.choice([PAL["white"], PAL["cyan"], PAL["gold"]])
                        c.set_cell(sx, sy, rng.choice(["*", "+", "/", "\\", "'"]), col, glow=0.88)

            # Alert [!] above enemies before slash
            for en in enemies:
                if f < en["hit_f"] and f >= 1:
                    ecx, ecy = px_to_cell(en["cx"], en["feet"] - 72)
                    c.put_text(int(ecx) - 1, int(ecy), "[!]", PAL["gold"], glow=0.65)

            # Crimson slash freeze payoff halos!
            if f >= 12:
                for en in enemies:
                    ecx, ecy = px_to_cell(en["cx"], en["feet"] - 36)
                    c.add_glow_radial(ecx, ecy, 15, PAL["crimson"], strength=0.72, tint_bg=0.18)
                c.put_text_center(4, " [ 4 / 4 TARGETS ELIMINATED ] ", PAL["white"], bg=(92, 10, 28), glow=0.72)

            # Crisp crimson-bordered CRT replay frame
            bc = PAL["crimson"] if (f % 4 < 2 or f >= 12) else PAL["red_neon"]
            c.draw_box(2, 2, COLS - 3, ROWS - 3, fg=bc, glow=0.55, h_ch="=", v_ch="|", c_ch="+")
            c.put_text(5, 2, " > REPLAY // TAPE #04 ", PAL["white"], bg=(36, 6, 16), glow=0.55)
            rec_lbl = " * LOCKED " if f >= 12 else " * REC "
            c.put_text(COLS - 15, 2, rec_lbl, PAL["red_neon"], bg=(36, 6, 16), glow=0.6)
            c.put_text(5, ROWS - 3, " PLAN EXECUTION: KATANA DASH ", PAL["pink_soft"], bg=(24, 6, 14), glow=0.35)

            chrom = 3 if f in (4, 6, 8, 10, 12) else (1 if f >= 13 else 0)
            tear = 0.22 if f == 12 else 0.0
            tint = PAL["crimson"] if f == 12 else (PAL["cyan"] if f in (4, 8, 10) else None)
            tint_a = 0.10 if f in (10, 12) else (0.06 if tint else 0.0)
            im = E.render_canvas(
                c, font_size=FONT_SIZE, scanlines=0.16, bloom_strength=0.92 if f in (10, 12) else 0.72,
                bloom_radius=9.5, chromatic=chrom, vignette=0.32, vhs_tear=tear, frame_seed=f + 500,
                tint_rgb=tint, tint_alpha=tint_a,
            )

        # PHASE B: Sharp hard cut / VHS bloom stamp! (f = 16..17)
        elif f in (16, 17):
            c.fill_gradient_v((46, 10, 28) if f == 16 else (20, 8, 24), (10, 4, 14), 0, ROWS)
            for y in range(2, ROWS - 2, 2):
                for x in range(3, COLS - 3):
                    if (x + y + f * 3) % 7 == 0:
                        c.set_cell(x, y, "-", PAL["magenta"] if f == 16 else PAL["gold"], glow=0.55)
            c.add_glow_radial(52, 19, 44, PAL["warm_white"] if f == 16 else PAL["gold"], strength=0.85, tint_bg=0.25)
            im = E.render_canvas(
                c, font_size=FONT_SIZE, scanlines=0.18, bloom_strength=1.05, bloom_radius=12.0,
                chromatic=3, vignette=0.25, vhs_tear=0.45, frame_seed=f + 600,
                tint_rgb=PAL["warm_white"] if f == 16 else PAL["magenta"], tint_alpha=0.18 if f == 16 else 0.08,
            )

        # PHASE C: Iconic bold ASCII quote banner! (f = 18..29)
        elif f <= 29:
            c.fill_gradient_v((10, 5, 18), (20, 8, 28), 0, 20)
            c.fill_gradient_v((20, 8, 28), (8, 4, 14), 20, ROWS)

            # Warm golden-magenta radiant bloom centered behind quote
            bloom_p = 1.35 if f == 18 else (1.15 if f == 19 else 0.85 + 0.08 * math.sin(f * 0.8))
            c.add_glow_radial(52, 17, 42, PAL["gold"], strength=0.28 * bloom_p, tint_bg=0.14)
            c.add_glow_radial(52, 24, 34, PAL["magenta"], strength=0.24 * bloom_p, tint_bg=0.10)

            # Subtle drifting gold/magenta embers
            rng = random.Random(240)
            for i in range(36):
                ex = rng.randint(4, COLS - 5)
                ey = (rng.randint(2, ROWS - 3) - (f - 18) // 2) % (ROWS - 4) + 2
                col = PAL["gold"] if i % 2 == 0 else PAL["magenta"]
                c.set_cell(ex, ey, rng.choice([".", "*", "'", "+"]), E.scale_rgb(col, 0.55), glow=0.35)

            # Elegant corner brackets
            bc = PAL["gold"]
            for dx in range(6):
                c.set_cell(4 + dx, 3, "=" if dx else "+", bc, glow=0.45)
                c.set_cell(COLS - 5 - dx, 3, "=" if dx else "+", bc, glow=0.45)
                c.set_cell(4 + dx, ROWS - 4, "=" if dx else "+", bc, glow=0.45)
                c.set_cell(COLS - 5 - dx, ROWS - 4, "=" if dx else "+", bc, glow=0.45)
            for dy in range(1, 3):
                c.set_cell(4, 3 + dy, "|", bc, glow=0.45)
                c.set_cell(COLS - 5, 3 + dy, "|", bc, glow=0.45)
                c.set_cell(4, ROWS - 4 - dy, "|", bc, glow=0.45)
                c.set_cell(COLS - 5, ROWS - 4 - dy, "|", bc, glow=0.45)

            # Bold 5x5 ASCII banner text: "YES, THAT" / "SHOULD WORK."
            c.draw_big_text(
                "YES, THAT", cx=52, y0=10, fill_ch="#",
                fg=PAL["white"], fg_bottom=PAL["warm_white"], shadow_fg=(142, 24, 82),
                glow=0.78 * min(1.2, bloom_p), scale_x=1, scale_y=1, spacing=1, edge_ch=":",
            )
            c.draw_big_text(
                "SHOULD WORK.", cx=52, y0=18, fill_ch="#",
                fg=PAL["warm_white"], fg_bottom=PAL["gold"], shadow_fg=(142, 24, 82),
                glow=0.82 * min(1.2, bloom_p), scale_x=1, scale_y=1, spacing=1, edge_ch=":",
            )

            # Animated magenta neon underline sweeping cleanly beneath "SHOULD WORK."
            ul_prog = min(1.0, (f - 18) / 4.0)
            half_w = int(round(36 * ul_prog))
            for x in range(52 - half_w, 52 + half_w + 1):
                c.set_cell(x, 25, "=", PAL["magenta"], glow=0.85)
                if abs(x - 52) == half_w and ul_prog < 1.0:
                    c.set_cell(x, 25, "*", PAL["white"], glow=1.0)
            c.add_glow_segment(52 - half_w, 25, 52 + half_w, 25, 5.5, PAL["magenta"], strength=0.65, tint_bg=0.14)

            # Subtle tape click indicator
            blink = (f // 3) % 2 == 0
            c.put_text_center(29, "[o] TAPE CLICK // PLAN CONFIRMED" if blink else "[ ] TAPE CLICK // PLAN CONFIRMED",
                              PAL["pink_soft"] if blink else PAL["gold"], glow=0.45)
            c.put_text_center(31, "> PRESS SPACE TO EXECUTE", E.scale_rgb(PAL["warm_white"], 0.7), glow=0.25)

            chrom = 2 if f == 18 else (1 if f == 19 else 0)
            tear = 0.14 if f == 18 else 0.0
            im = E.render_canvas(
                c, font_size=FONT_SIZE, scanlines=0.14, bloom_strength=0.95 if f == 18 else 0.78,
                bloom_radius=10.0, chromatic=chrom, vignette=0.28, vhs_tear=tear, frame_seed=f + 700,
            )
            if f == 24:
                keyframe_canvas = c

        # PHASE D: Fast crimson rewind flicker back to f=0 (f = 30..31)
        else:
            c.fill_gradient_v((24, 6, 18), (10, 4, 14), 0, ROWS)
            c.draw_box(2, 2, COLS - 3, ROWS - 3, fg=PAL["crimson"], glow=0.5, h_ch="=", v_ch="|", c_ch="+")
            c.put_text_center(18, "<<  REWINDING TAPE  <<", PAL["red_neon"], bg=(28, 6, 18), glow=0.75)
            for y in range(4, ROWS - 4, 3):
                c.put_text(6, y, "-" * (COLS - 12), E.scale_rgb(PAL["crimson"], 0.35), glow=0.2)
            im = E.render_canvas(
                c, font_size=FONT_SIZE, scanlines=0.2, bloom_strength=0.82, bloom_radius=9.0,
                chromatic=3, vignette=0.32, vhs_tear=0.45, frame_seed=f + 800,
                tint_rgb=PAL["crimson"], tint_alpha=0.12,
            )

        frames.append(im)
        # Pacing: tense setup -> blistering dashes -> crunchy freeze -> punchy quote hold!
        if f <= 3:
            dur = 95
        elif f <= 11:
            dur = 60
        elif f == 12:
            dur = 160
        elif f <= 15:
            dur = 100
        elif f <= 17:
            dur = 55
        elif f == 18:
            dur = 110
        elif f <= 29:
            dur = 95
        else:
            dur = 75
        durs.append(dur)

    meta = E.export_piece(
        ROOT, "24_yes_that_should_work", "Yes, That Should Work.", CATEGORY,
        "End-of-room CRT replay showing a zig-zag cyan katana dash eliminating 4 silhouetted enemies across a multi-level corridor, cutting hard to the iconic YES, THAT SHOULD WORK. ASCII banner.",
        frames, keyframe_canvas, durations_ms=durs, colors=160,
        tags=["replay", "quote", "yes-that-should-work", "slash", "vhs", "iconic"],
    )
    return meta, frames


# ===========================================================================
# QA Strip Builders
# ===========================================================================
def build_qa_sheet(rows_data: list[tuple[str, list[Image.Image]]], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 416, 285  # crisp 0.5x preview of 832x570
    pad = 14
    hdr = 26
    n_rows = len(rows_data)
    n_cols = len(rows_data[0][1])
    sheet_w = pad + n_cols * (tw + pad)
    sheet_h = pad + n_rows * (th + hdr + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (10, 8, 18))
    dr = ImageDraw.Draw(sheet)

    for ri, (label, imgs) in enumerate(rows_data):
        by = pad + ri * (th + hdr + pad)
        for ci, im in enumerate(imgs):
            bx = pad + ci * (tw + pad)
            tile = im.resize((tw, th), Image.Resampling.LANCZOS)
            dr.rectangle((bx - 1, by + hdr - 1, bx + tw, by + hdr + th), outline=(92, 224, 255))
            sheet.paste(tile, (bx, by + hdr))
            dr.text((bx + 4, by + 6), f"{label} [key {ci + 1}]", fill=(245, 240, 220))
    sheet.save(out_path)
    print(f"QA sheet saved: {out_path} ({sheet.width}x{sheet.height})")


def build_swords_strip(swords_samples: list[tuple[str, Image.Image]], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 416, 285
    pad = 12
    hdr = 24
    # 3 top + 2 bottom centered for crisp high-res inspection
    sheet_w = pad + 3 * (tw + pad)
    sheet_h = pad + 2 * (th + hdr + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (10, 8, 18))
    dr = ImageDraw.Draw(sheet)
    positions = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)]
    for (name, im), (col, row) in zip(swords_samples, positions):
        bx = pad + col * (tw + pad)
        if row == 1:
            bx += (tw + pad) // 2
        by = pad + row * (th + hdr + pad)
        tile = im.resize((tw, th), Image.Resampling.LANCZOS)
        dr.rectangle((bx - 1, by + hdr - 1, bx + tw, by + hdr + th), outline=(255, 198, 92))
        sheet.paste(tile, (bx, by + hdr))
        dr.text((bx + 4, by + 5), name, fill=(255, 245, 220))
    sheet.save(out_path)
    print(f"Swords QA sheet saved: {out_path} ({sheet.width}x{sheet.height})")


def main():
    print(f"Building Pack 06 ({COLS}x{ROWS}, font={FONT_SIZE}, ASP={ASP:.4f}, raster={W_PX}x{H_PX})...")
    m1, f1, sw_samples = build_secret_swords()
    print(" ->", m1["id"], m1["frames"], "frames", m1["duration_total_ms"], "ms", m1["size_kb"], "KB")

    m2, f2 = build_chronos_syringe()
    print(" ->", m2["id"], m2["frames"], "frames", m2["duration_total_ms"], "ms", m2["size_kb"], "KB")

    m3, f3 = build_vhs_tapes_stack()
    print(" ->", m3["id"], m3["frames"], "frames", m3["duration_total_ms"], "ms", m3["size_kb"], "KB")

    m4, f4 = build_yes_that_should_work()
    print(" ->", m4["id"], m4["frames"], "frames", m4["duration_total_ms"], "ms", m4["size_kb"], "KB")

    qa_rows = [
        ("21_secret_swords", [f1[3], f1[10], f1[24]]),        # Prism, Masters, Phoenix
        ("22_chronos_vial", [f2[8], f2[15], f2[19]]),         # Stretch, Fall, Splash+EKG+Ripple
        ("23_vhs_tapes_stack", [f3[5], f3[15], f3[26]]),      # Club, Bunker enter, Bunker glitch
        ("24_yes_that_work", [f4[7], f4[12], f4[24]]),        # Dash 2, Freeze payoff, Quote banner
    ]
    build_qa_sheet(qa_rows, os.path.join(ROOT, "_qa", "pack_06.png"))
    build_swords_strip(sw_samples, os.path.join(ROOT, "_qa", "pack_06_swords.png"))
    print("Pack 06 complete!")


if __name__ == "__main__":
    main()
