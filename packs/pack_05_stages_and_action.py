"""
Katana ZERO ASCII CRT GIF Pack 5 — Levels & Action
--------------------------------------------------
17_club_neon_electrohead     — Club Neon — DJ Electrohead (32f, ~2.4s)
18_highway_motorcycle        — Highway — Midnight Escape (30f, ~2.1s)
19_chinatown_dragon_lanterns — Chinatown — Red Lanterns (32f, ~3.0s)
20_factory_and_prison        — Factory & Prison — Lockdown Alert (32f, ~2.6s)
"""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\New\katana_zero_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E  # noqa: E402

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))
CATEGORY = "Levels & Action"
PAL = E.PAL


def _sx(cx: float) -> float:
    return cx * (W_PX / COLS)


def _sy(cy: float) -> float:
    return cy * (H_PX / ROWS)


def _new_canvas(bg: E.RGB = PAL["void"]) -> E.AsciiCanvas:
    return E.AsciiCanvas(COLS, ROWS, bg=bg, aspect=ASP)


def _new_rgba() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _draw_beam_poly(
    c: E.AsciiCanvas,
    ox: float,
    oy: float,
    tx: float,
    ty: float,
    half_w_start: float,
    half_w_end: float,
    color: E.RGB,
    strength: float = 0.42,
    tint_bg: float = 0.22,
    ascii_dust: str = "",
) -> None:
    """Draw a smooth volumetric light cone/wedge in cell coordinates (aspect-corrected)."""
    yy, xx = np.mgrid[0:ROWS, 0:COLS].astype(np.float32)
    px, py = xx, yy * ASP
    ax, ay = float(ox), float(oy) * ASP
    bx, by = float(tx), float(ty) * ASP
    abx, aby = bx - ax, by - ay
    seg_len = math.hypot(abx, aby)
    if seg_len < 1e-4:
        return
    ux, uy = abx / seg_len, aby / seg_len
    rx, ry = -uy, ux
    dx, dy = px - ax, py - ay
    along = dx * ux + dy * uy
    perp = np.abs(dx * rx + dy * ry)
    t = along / seg_len
    hw = half_w_start + (half_w_end - half_w_start) * np.clip(t, 0.0, 1.0)
    inside = (t >= 0.0) & (t <= 1.0) & (perp <= hw)
    if not np.any(inside):
        return
    edge = np.zeros_like(t, dtype=np.float32)
    edge[inside] = np.clip(1.0 - perp[inside] / np.maximum(hw[inside], 1e-3), 0.0, 1.0) ** 1.35
    fade = np.clip(1.0 - 0.62 * t, 0.08, 1.0)
    w = edge * fade * strength
    c.glow[:, :, 0] = np.minimum(255.0, c.glow[:, :, 0] + color[0] * w)
    c.glow[:, :, 1] = np.minimum(255.0, c.glow[:, :, 1] + color[1] * w)
    c.glow[:, :, 2] = np.minimum(255.0, c.glow[:, :, 2] + color[2] * w)
    if tint_bg > 0.0:
        a = np.clip(w * tint_bg, 0.0, 0.80)[:, :, None]
        col_arr = np.array(color, dtype=np.float32)[None, None, :]
        c.bg = np.clip(c.bg.astype(np.float32) * (1.0 - a) + col_arr * a, 0, 255).astype(np.uint8)
    if ascii_dust:
        ys, xs = np.nonzero(inside & (w > strength * 0.30))
        for y_i, x_i in zip(ys.tolist(), xs.tolist()):
            if c.chars[y_i, x_i] == 32 and ((x_i * 7 + y_i * 13) % 4 == 0):
                ch = ascii_dust[(x_i + y_i) % len(ascii_dust)]
                c.set_cell(
                    x_i,
                    y_i,
                    ch,
                    E.lerp_rgb(PAL["night"], color, float(w[y_i, x_i]) / max(strength, 1e-3) * 0.9),
                    glow=0.08,
                )


def _draw_zero_ninja(
    dr: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    scale: float,
    facing: int,
    pose: str,
    phase: float,
    rim_col: E.RGB = PAL["cyan"],
    rim_col2: E.RGB = PAL["magenta"],
    alpha: int = 255,
    solid_fill: bool = True,
    fill_dark: E.RGB = (14, 10, 26),
    fill_mid: E.RGB = (32, 26, 52),
    rim_w: float = 1.0,
) -> None:
    """High-contrast iconic silhouette of Zero for rooftop leaps & prison corridor dashes."""
    s = scale
    f = facing  # +1 right, -1 left
    robe_dark = (*fill_dark, alpha)
    robe_mid = (*fill_mid, alpha)
    rim1 = (*rim_col, alpha)
    rim2 = (*rim_col2, alpha)
    blade = (250, 252, 255, alpha)
    skin = (238, 190, 160, alpha)

    if pose == "leap":
        head_x, head_y = cx + 10 * s * f, cy - 12 * s
        hip_x, hip_y = cx - 4 * s * f, cy + 2 * s
        knee_f = (cx + 12 * s * f, cy + 5 * s)
        foot_f = (cx + 6 * s * f, cy + 16 * s)
        knee_b = (cx - 14 * s * f, cy + 7 * s)
        foot_b = (cx - 26 * s * f, cy + 13 * s)
        tail = [
            (head_x - 3 * s * f, head_y - 3 * s),
            (head_x - 19 * s * f, head_y - 7 * s + math.sin(phase) * 3.5 * s),
            (head_x - 35 * s * f, head_y - 2 * s - math.cos(phase) * 3.5 * s),
            (head_x - 24 * s * f, head_y + 4 * s),
            (head_x - 9 * s * f, head_y + 3 * s),
        ]
        cape = [
            (cx + 3 * s * f, cy - 8 * s),
            (cx - 16 * s * f, cy - 4 * s),
            (cx - 34 * s * f, cy + 3 * s + math.sin(phase + 1.0) * 4 * s),
            (cx - 26 * s * f, cy + 11 * s),
            (hip_x, hip_y + 5 * s),
        ]
        kb0 = (cx + 4 * s * f, cy - 3 * s)
        kb1 = (cx - 34 * s * f, cy - 18 * s)
    elif pose == "crouch":
        head_x, head_y = cx + 4 * s * f, cy - 7 * s
        hip_x, hip_y = cx - 2 * s * f, cy + 6 * s
        knee_f = (cx + 11 * s * f, cy + 9 * s)
        foot_f = (cx + 10 * s * f, cy + 17 * s)
        knee_b = (cx - 12 * s * f, cy + 10 * s)
        foot_b = (cx - 16 * s * f, cy + 17 * s)
        tail = [
            (head_x - 3 * s * f, head_y - 2 * s),
            (head_x - 16 * s * f, head_y - 4 * s + math.sin(phase) * 2.5 * s),
            (head_x - 24 * s * f, head_y + 3 * s),
            (head_x - 10 * s * f, head_y + 2 * s),
        ]
        cape = [
            (cx, cy - 4 * s),
            (cx - 15 * s * f, cy + 2 * s),
            (cx - 22 * s * f, cy + 14 * s),
            (hip_x - 5 * s * f, hip_y + 9 * s),
        ]
        kb0 = (cx + 2 * s * f, cy + 2 * s)
        kb1 = (cx - 28 * s * f, cy - 8 * s)
    else:  # "dash"
        head_x, head_y = cx + 16 * s * f, cy - 12 * s
        hip_x, hip_y = cx - 6 * s * f, cy + 3 * s
        stride = math.sin(phase) * 11 * s
        knee_f = (cx + 11 * s * f + stride * 0.4, cy + 11 * s)
        foot_f = (cx + 18 * s * f + stride, cy + 25 * s)
        knee_b = (cx - 14 * s * f - stride * 0.4, cy + 12 * s)
        foot_b = (cx - 26 * s * f - stride, cy + 23 * s)
        tail = [
            (head_x - 4 * s * f, head_y - 3 * s),
            (head_x - 24 * s * f, head_y - 6 * s + math.sin(phase * 1.2) * 3.5 * s),
            (head_x - 44 * s * f, head_y - 2 * s - math.sin(phase * 1.2) * 3.5 * s),
            (head_x - 30 * s * f, head_y + 4 * s),
            (head_x - 11 * s * f, head_y + 3 * s),
        ]
        cape = [
            (cx + 8 * s * f, cy - 9 * s),
            (cx - 20 * s * f, cy - 6 * s),
            (cx - 46 * s * f, cy + 3 * s + math.sin(phase) * 4.5 * s),
            (cx - 35 * s * f, cy + 12 * s),
            (cx - 18 * s * f, cy + 9 * s),
            (hip_x, hip_y + 6 * s),
        ]
        kb0 = (cx + 7 * s * f, cy - 1 * s)
        kb1 = (cx - 40 * s * f, cy + 8 * s)

    # Flowing cape / haori tails
    dr.polygon(cape, fill=robe_dark if solid_fill else None, outline=rim2)
    dr.line(cape[:3], fill=rim1, width=max(3, int(3.2 * s)))
    # Ponytail
    dr.polygon(tail, fill=robe_dark if solid_fill else None, outline=rim1)
    dr.line(tail[:3], fill=rim1, width=max(2, int(2.6 * s)))
    # Katana blade
    dr.line([kb0, kb1], fill=rim1, width=max(4, int(4.8 * s)))
    dr.line([kb0, kb1], fill=blade, width=max(2, int(2.4 * s)))
    # Legs
    lw = max(4, int(6.2 * s))
    dr.line([(hip_x, hip_y), knee_b, foot_b], fill=robe_mid, width=lw)
    dr.line([knee_b, foot_b], fill=rim2, width=max(2, int(2.0 * s)))
    dr.line([(hip_x, hip_y), knee_f, foot_f], fill=robe_dark, width=lw)
    dr.line([knee_f, foot_f], fill=rim1, width=max(2, int(2.5 * s)))
    # Torso
    torso = [
        (head_x - 6 * s * f, head_y + 5 * s),
        (head_x + 5 * s * f, head_y + 6 * s),
        (hip_x + 6 * s * f, hip_y + 5 * s),
        (hip_x - 7 * s * f, hip_y + 3 * s),
    ]
    dr.polygon(torso, fill=robe_mid if solid_fill else None, outline=rim1)
    dr.line([torso[1], torso[2]], fill=rim1, width=max(2, int(2.6 * s)))
    # Head & face highlight
    hr = 7.0 * s
    dr.ellipse(
        [head_x - hr, head_y - hr, head_x + hr, head_y + hr],
        fill=robe_dark,
        outline=rim1,
        width=max(2, int(2.8 * s)),
    )
    dr.arc(
        [head_x - hr * 0.9, head_y - hr * 0.85, head_x + hr * 0.9, head_y + hr * 0.85],
        start=-35 if f > 0 else 145,
        end=55 if f > 0 else 235,
        fill=skin,
        width=max(2, int(2.8 * s)),
    )


# ===========================================================================
# 17. Club Neon — DJ Electrohead
# ===========================================================================
def build_club_neon() -> dict:
    piece_id = "17_club_neon_electrohead"
    title = "Club Neon — DJ Electrohead"
    n_frames = 32
    durs = []
    for f in range(n_frames):
        sub = f % 8
        if sub == 0:
            durs.append(95)
        elif sub == 4:
            durs.append(78)
        else:
            durs.append(70)
    # Total = 2372ms (~2.4s)

    eq_rng = random.Random(1707)
    eq_phases = [eq_rng.uniform(0, 6.28) for _ in range(26)]
    eq_freqs = [eq_rng.choice([1, 2, 2, 3, 4]) for _ in range(26)]

    crowd = []
    rng_c = random.Random(909)
    for x in range(2, COLS - 2, 4):
        crowd.append({
            "x": x + rng_c.randint(-1, 1),
            "h": rng_c.randint(4, 5),
            "phase": rng_c.uniform(0, math.pi * 2),
            "hands_up": rng_c.random() < 0.62,
            "col": rng_c.choice([PAL["cyan"], PAL["magenta"], PAL["violet"], PAL["gold"]]),
        })

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        u = f / n_frames
        beat_idx = f // 8
        beat_sub = (f % 8) / 8.0
        kick = math.exp(-beat_sub * 4.4)
        double_kick = math.exp(-((f % 4) / 4.0) * 4.0)
        bob = int(round(kick * 1.4))

        c = _new_canvas(PAL["void"])
        c.fill_gradient_v((8, 4, 20), (22, 6, 36), 0, 26)
        c.fill_gradient_v((16, 6, 28), (6, 4, 12), 26, ROWS)

        # 1. Expanding circular bass shockwave rings behind DJ Electrohead
        head_cx, head_cy = COLS / 2.0, 14.0 + bob * 0.45
        for r_idx in range(2):
            prog = (f / 8.0 + r_idx * 0.5) % 1.0
            rad = 9.0 + prog * 40.0
            fade = (1.0 - prog) ** 1.35
            r_col = E.lerp_rgb(PAL["cyan"], PAL["magenta"], (beat_idx * 0.4 + prog) % 1.0)
            c.draw_circle(
                head_cx,
                head_cy,
                rad,
                E.scale_rgb(r_col, 0.48 + 0.52 * fade),
                ch="o" if fade > 0.55 else (":" if fade > 0.28 else "."),
                glow=0.35 * fade,
                ring_width=0.9,
            )

        # 2. Towering pulsing bass equalizer spectrum bars (cyan -> magenta -> gold)
        n_bars = 26
        bar_xs = [2 + i * 4 for i in range(n_bars)]
        for i, bx in enumerate(bar_xs):
            center_dist = abs((bx + 1.5) - head_cx) / (COLS * 0.5)
            max_h = int(11 + center_dist * 14)
            wave = 0.5 + 0.5 * math.sin(2 * math.pi * (u * eq_freqs[i]) + eq_phases[i])
            bh = max(2, int(round((0.30 + 0.70 * wave) * max_h * (0.70 + 0.44 * kick))))
            bh = min(max_h + 2, bh)
            y_base = 28
            for step in range(bh):
                yy = y_base - step
                if yy < 4:
                    break
                frac = step / max(1, max_h)
                if frac < 0.48:
                    col = E.lerp_rgb(PAL["cyan"], PAL["magenta"], frac / 0.48)
                else:
                    col = E.lerp_rgb(PAL["magenta"], PAL["gold"], (frac - 0.48) / 0.52)
                dim = 0.36 if 34 <= bx <= 66 else 0.94
                ch = "=" if step % 2 == 0 else "#"
                for dx in range(3):
                    c.set_cell(bx + dx, yy, ch, E.scale_rgb(col, dim), glow=0.18 * dim + 0.08 * kick)
            py = y_base - bh - (1 if kick > 0.55 else 0)
            if 4 <= py <= y_base:
                for dx in range(3):
                    c.set_cell(bx + dx, py, "-", E.scale_rgb(PAL["white"], 0.85 if center_dist > 0.25 else 0.35), glow=0.35)

        # 3. Criss-crossing diagonal laser spotlight cones (kept behind visor & tighter glow!)
        sw1 = math.sin(2 * math.pi * u) * 28.0
        sw2 = math.sin(2 * math.pi * u + math.pi * 0.7) * 26.0
        _draw_beam_poly(c, 7, 3, 52 + sw1, 30, 0.7, 7.2, PAL["cyan"], strength=0.28 + 0.12 * kick, tint_bg=0.09)
        _draw_beam_poly(c, COLS - 8, 3, 52 - sw1, 30, 0.7, 7.2, PAL["magenta"], strength=0.30 + 0.12 * kick, tint_bg=0.09)
        _draw_beam_poly(c, 24, 3, 56 + sw2, 29, 0.4, 4.6, PAL["gold"], strength=0.18 + 0.10 * double_kick, tint_bg=0.06)
        _draw_beam_poly(c, COLS - 25, 3, 48 - sw2, 29, 0.4, 4.6, PAL["violet"], strength=0.18 + 0.10 * double_kick, tint_bg=0.06)
        # Sharp directional ASCII laser rays flanking center
        c.draw_line(9, 3, 40 + sw1 * 0.6, 26, PAL["cyan_soft"], ch=None, glow=0.35)
        c.draw_line(COLS - 10, 3, 64 - sw1 * 0.6, 26, PAL["hot_pink"], ch=None, glow=0.35)

        # Overhead club lighting truss
        c.fill_rect(0, 2, COLS - 1, 2, ch="=", fg=PAL["steel"], bg=(14, 8, 24), glow=0.10)
        for lx in range(6, COLS - 5, 10):
            lit = ((lx // 10) + beat_idx) % 2 == 0
            lc = [PAL["cyan"], PAL["magenta"], PAL["gold"], PAL["hot_pink"]][(lx // 10) % 4]
            c.set_cell(lx, 3, "V", lc if lit else E.scale_rgb(lc, 0.45), glow=0.45 if lit else 0.10)
            c.set_cell(lx + 1, 3, "o", PAL["white"] if lit else lc, glow=0.55 if lit else 0.12)
            c.set_cell(lx + 2, 3, "V", lc if lit else E.scale_rgb(lc, 0.45), glow=0.45 if lit else 0.10)

        # 4. Hero raster-to-ASCII layer: DJ Electrohead + Headphones + Booth & Twin Turntables
        img, dr = _new_rgba()
        hx = _sx(head_cx)
        hy = _sy(13.0 + bob * 0.6)

        # Shoulders & Synthwave Jacket
        sh_y = hy + 54
        jacket = [
            (hx - 86, _sy(25.0)),
            (hx - 70, sh_y + 8),
            (hx - 36, sh_y - 8),
            (hx + 36, sh_y - 8),
            (hx + 70, sh_y + 8),
            (hx + 86, _sy(25.0)),
        ]
        dr.polygon(jacket, fill=(22, 16, 40, 255))
        dr.line(jacket[:3], fill=(*PAL["cyan"], 255), width=6)
        dr.line(jacket[3:], fill=(*PAL["magenta"], 255), width=6)
        dr.polygon(
            [(hx - 30, sh_y - 10), (hx - 12, sh_y + 40), (hx + 12, sh_y + 40), (hx + 30, sh_y - 10)],
            fill=(12, 8, 24, 255),
            outline=(*PAL["hot_pink"], 255),
        )
        dr.line([(hx - 18, sh_y - 6), (hx, sh_y + 36), (hx + 18, sh_y - 6)], fill=(*PAL["cyan"], 255), width=4)

        # Arms: left arm scratching vinyl; right arm pumping on beat drop!
        scratch = math.sin(2 * math.pi * u * 4.0) * 14
        l_elbow = (hx - 82, _sy(21.2 + bob * 0.4))
        l_hand = (_sx(31) + scratch, _sy(24.8))
        dr.line([(hx - 62, sh_y + 10), l_elbow, l_hand], fill=(34, 26, 56, 255), width=16)
        dr.line([(hx - 64, sh_y + 8), l_elbow, l_hand], fill=(*PAL["cyan"], 255), width=4)
        dr.ellipse([l_hand[0] - 8, l_hand[1] - 7, l_hand[0] + 8, l_hand[1] + 7], fill=(*PAL["warm_white"], 255))

        if beat_idx in (0, 3) and beat_sub < 0.65:
            pump = math.sin(beat_sub * math.pi) * 18
            r_elbow = (hx + 88, _sy(17.2) - pump * 0.5)
            r_hand = (hx + 98, _sy(10.0) - pump)
        else:
            r_elbow = (hx + 80, _sy(20.8 + bob * 0.4))
            r_hand = (_sx(72) - scratch * 0.7, _sy(24.8))
        dr.line([(hx + 62, sh_y + 10), r_elbow, r_hand], fill=(34, 26, 56, 255), width=16)
        dr.line([(hx + 64, sh_y + 8), r_elbow, r_hand], fill=(*PAL["magenta"], 255), width=4)
        dr.ellipse([r_hand[0] - 8, r_hand[1] - 7, r_hand[0] + 8, r_hand[1] + 7], fill=(*PAL["warm_white"], 255))

        # Massive Glowing Headphone Band
        dr.arc([hx - 64, hy - 58, hx + 64, hy + 48], start=188, end=352, fill=(*PAL["cyan"], 255), width=12)
        dr.arc([hx - 62, hy - 56, hx + 62, hy + 46], start=192, end=348, fill=(*PAL["white"], 255), width=4)

        # Oversized Glowing Headphone Earcups
        cup_pulse = int(kick * 4)
        for side, col_c in ((-1, PAL["cyan"]), (1, PAL["magenta"])):
            ex = hx + side * 58
            ey = hy + 2
            dr.rounded_rectangle(
                [ex - 16 - cup_pulse, ey - 28, ex + 16 + cup_pulse, ey + 28],
                radius=10,
                fill=(20, 14, 38, 255),
                outline=(*col_c, 255),
                width=6,
            )
            dr.ellipse([ex - 7, ey - 15, ex + 7, ey + 15], fill=(*E.lerp_rgb(col_c, PAL["white"], 0.4 + 0.35 * kick), 255))

        # Iconic Large LED-Screen Helmet
        hw, hh = 48, 36
        dr.rounded_rectangle(
            [hx - hw, hy - hh, hx + hw, hy + hh],
            radius=13,
            fill=(10, 6, 20, 255),
            outline=(*PAL["hot_pink"], 255),
            width=7,
        )
        dr.rounded_rectangle(
            [hx - hw + 6, hy - hh + 6, hx + hw - 6, hy + hh - 6],
            radius=8,
            fill=(6, 4, 14, 255),
            outline=(*PAL["cyan"], 255),
            width=3,
        )
        dr.line([(hx - 14, hy - hh), (hx + 14, hy - hh)], fill=(*PAL["gold"], 255), width=5)

        # DJ Booth & Twin Turntables Console (x=14..90, y=23.2..30.6)
        bx0, bx1 = _sx(14), _sx(90)
        by_top, by_mid, by_bot = _sy(23.2), _sy(26.6), _sy(30.4)
        booth_top = [(bx0 + 18, by_top), (bx1 - 18, by_top), (bx1, by_mid), (bx0, by_mid)]
        dr.polygon(booth_top, fill=(18, 14, 32, 255), outline=(*PAL["cyan"], 255))
        dr.line([(bx0 + 18, by_top), (bx1 - 18, by_top)], fill=(*PAL["cyan"], 255), width=4)
        dr.rectangle([bx0, by_mid, bx1, by_bot], fill=(12, 8, 22, 255), outline=(*PAL["magenta"], 255), width=4)

        # Twin Spinning Vinyl Turntables with high-contrast grooves & rotating strobe markers
        for tx_c, spin_dir, accent in ((_sx(30), 1.0, PAL["cyan"]), (_sx(74), -1.0, PAL["magenta"])):
            ty_c = _sy(25.0)
            rx_p, ry_p = 46, 13
            dr.ellipse(
                [tx_c - rx_p, ty_c - ry_p, tx_c + rx_p, ty_c + ry_p],
                fill=(10, 10, 20, 255),
                outline=(*accent, 255),
                width=5,
            )
            dr.ellipse(
                [tx_c - rx_p + 11, ty_c - ry_p + 3, tx_c + rx_p - 11, ty_c + ry_p - 3],
                outline=(100, 118, 160, 255),
                width=2,
            )
            dr.ellipse([tx_c - 12, ty_c - 4, tx_c + 12, ty_c + 4], fill=(*PAL["gold"], 255))
            for k in range(4):
                ang = (2 * math.pi * u * 3.0 * spin_dir) + k * math.pi * 0.5
                dx = math.cos(ang) * (rx_p - 9)
                dy = math.sin(ang) * (ry_p - 2)
                dr.ellipse([tx_c + dx - 3, ty_c + dy - 2, tx_c + dx + 3, ty_c + dy + 2], fill=(*PAL["white"], 255))
            arm_x = tx_c + (40 if spin_dir > 0 else -40)
            dr.line([(arm_x, ty_c - 11), (tx_c + (18 if spin_dir > 0 else -18), ty_c + 3)], fill=(*PAL["silver"], 255), width=3)

        # Center Mixer frame
        dr.rectangle([_sx(44), _sy(23.6), _sx(60), _sy(26.2)], fill=(10, 8, 22, 255), outline=(*PAL["gold"], 255), width=3)

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.22,
            glow_thresh=0.60,
            glow_scale=0.52,
            bg_mix=0.28,
        )

        # 5. CRITICAL FIX: Clear all residual bloom inside the dark LED helmet visor so every face pattern is RAZOR-SHARP!
        face_cx = int(round(head_cx))
        face_cy = int(round(13 + bob * 0.55))
        vx0, vx1 = face_cx - 9, face_cx + 9
        vy0, vy1 = face_cy - 3, face_cy + 2
        c.glow[vy0 : vy1 + 1, vx0 : vx1 + 1] = 0.0
        c.fill_rect(vx0, vy0, vx1, vy1, ch=" ", fg=PAL["cyan"], bg=(6, 4, 14))
        c.draw_box(vx0, vy0, vx1, vy1, PAL["cyan"] if beat_idx % 2 == 0 else PAL["hot_pink"], bg=(6, 4, 14), glow=0.18, h_ch="-", v_ch="|", c_ch="+")

        if beat_idx == 0:
            # Classic grinning rave LED smiley — ultra crisp!
            c.put_text_center(face_cy - 2, "[^^]       [^^]", PAL["cyan"], bg=(6, 4, 14), glow=0.35, cx=face_cx)
            c.put_text_center(face_cy - 1, " \\   ___   / ", PAL["white"], bg=(6, 4, 14), glow=0.30, cx=face_cx)
            c.put_text_center(face_cy,     "  \\==###==/  ", PAL["hot_pink"], bg=(6, 4, 14), glow=0.38, cx=face_cx)
            c.put_text_center(face_cy + 1, "    '---'    ", PAL["gold"], bg=(6, 4, 14), glow=0.32, cx=face_cx)
        elif beat_idx == 1:
            # Animated mini LED equalizer inside helmet!
            cols_led = [PAL["cyan"], PAL["hot_pink"], PAL["gold"], PAL["cyan"], PAL["magenta"], PAL["gold"], PAL["cyan"]]
            for i_l in range(7):
                lh = 1 + int(round((0.5 + 0.5 * math.sin(f * 0.95 + i_l * 1.15)) * 3.0))
                lx_p = face_cx - 6 + i_l * 2
                for step_l in range(lh):
                    c.set_cell(lx_p, face_cy + 1 - step_l, "#", cols_led[i_l], bg=(6, 4, 14), glow=0.38)
                    c.set_cell(lx_p + 1, face_cy + 1 - step_l, "=", cols_led[i_l], bg=(6, 4, 14), glow=0.28)
        elif beat_idx == 2:
            # Pulsing neon sine wave across the visor
            for dx in range(-7, 8):
                sy_w = int(round(math.sin((dx * 0.55) + f * 0.9) * 1.5))
                col_w = E.lerp_rgb(PAL["cyan"], PAL["hot_pink"], (dx + 7) / 14.0)
                c.set_cell(face_cx + dx, face_cy + sy_w - 1, "#" if sy_w == 0 else "*", col_w, bg=(6, 4, 14), glow=0.40)
        else:
            # Crisp hype drop face!
            if beat_sub < 0.55:
                c.put_text_center(face_cy - 2, " >>       << ", PAL["gold"], bg=(6, 4, 14), glow=0.38, cx=face_cx)
                c.put_text_center(face_cy - 1, "  \\  ---  /  ", PAL["white"], bg=(6, 4, 14), glow=0.30, cx=face_cx)
                c.put_text_center(face_cy,     "  | D R O P |", PAL["hot_pink"], bg=(6, 4, 14), glow=0.42, cx=face_cx)
                c.put_text_center(face_cy + 1, "   '====='   ", PAL["cyan"], bg=(6, 4, 14), glow=0.35, cx=face_cx)
            else:
                c.put_text_center(face_cy - 2, " XX       XX ", PAL["red_neon"], bg=(6, 4, 14), glow=0.40, cx=face_cx)
                c.put_text_center(face_cy - 1, "  =========  ", PAL["gold"], bg=(6, 4, 14), glow=0.38, cx=face_cx)
                c.put_text_center(face_cy,     "  [###|###]  ", PAL["white"], bg=(6, 4, 14), glow=0.40, cx=face_cx)
                c.put_text_center(face_cy + 1, "   '====='   ", PAL["magenta"], bg=(6, 4, 14), glow=0.35, cx=face_cx)

        # Center mixer fader & dual VU indicators
        xf_x = 51 + int(round(math.sin(2 * math.pi * u * 2.0) * 4))
        c.put_text(46, 25, "---[===]---", PAL["gold"], bg=(10, 6, 18), glow=0.22)
        c.set_cell(xf_x, 25, "#", PAL["white"], bg=(10, 6, 18), glow=0.48)

        # Clean dark booth fascia banner with crisp Club Neon label
        c.fill_rect(15, 27, 89, 29, ch=" ", fg=PAL["magenta"], bg=(12, 6, 22))
        c.glow[27:30, 15:90] *= 0.25
        chev = "\\/\\/\\/\\/\\/\\/\\/\\/"
        c.put_text(16, 28, chev, PAL["cyan"] if beat_idx % 2 == 0 else PAL["magenta"], bg=(12, 6, 22), glow=0.25)
        c.put_text(72, 28, chev, PAL["magenta"] if beat_idx % 2 == 0 else PAL["cyan"], bg=(12, 6, 22), glow=0.25)
        label_str = "<<< CLUB NEON // 120 BPM >>>" if f % 8 == 0 else "    CLUB NEON // 120 BPM    "
        c.put_text_center(28, label_str, PAL["gold"] if f % 8 == 0 else PAL["hot_pink"], bg=(12, 6, 22), glow=0.35)
        c.put_text(15, 29, "=" * 75, PAL["magenta"], bg=(10, 6, 18), glow=0.18)

        # 6. Crisp Silhouetted Dancing Crowd along the bottom edge (clean dark silhouettes with bright rim!)
        c.glow[31:ROWS, :] *= 0.20
        for person in crowd:
            pbob = int(round((0.5 + 0.5 * math.sin(2 * math.pi * u * 4.0 + person["phase"])) * 1.2 + kick * 0.6))
            px = person["x"]
            py = ROWS - 2 - person["h"] + pbob
            rim = E.scale_rgb(person["col"], 0.72 + 0.28 * kick)
            # Clear spot behind head & shoulders
            c.set_cell(px, py, "o", rim, bg=(6, 4, 12), glow=0.28)
            if person["hands_up"]:
                arm_up = ((f + int(person["phase"] * 2)) % 8) < 5
                c.set_cell(px - 1, py - (1 if arm_up else 0), "\\" if arm_up else "/", rim, bg=(6, 4, 12), glow=0.22)
                c.set_cell(px + 1, py - (1 if arm_up else 0), "/" if arm_up else "\\", rim, bg=(6, 4, 12), glow=0.22)
            for yy in range(py + 1, ROWS - 1):
                for dx in range(-1, 2):
                    if yy == py + 1:
                        c.set_cell(px + dx, yy, "#", rim if dx in (-1, 1) else (32, 18, 48), bg=(6, 4, 12), glow=0.10)
                    else:
                        c.set_cell(px + dx, yy, "M", (20, 12, 34), bg=(6, 4, 12))

        # 7. VHS HUD
        c.add_vhs_hud(f, mode="PLAY", tape_label="TAPE // CLUB NEON", accent=PAL["cyan"], rec_color=PAL["magenta"])

        if f == 0:
            keyframe_canvas = c.copy()

        frames.append(
            E.render_canvas(
                c,
                font_size=FONT_SIZE,
                scanlines=0.14,
                bloom_strength=0.44,
                bloom_radius=5.2,
                chromatic=1 if (f % 8 == 0) else 0,
                vignette=0.26,
                vhs_tear=0.06 if f == 24 else 0.0,
                frame_seed=f + 100,
            )
        )

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        "DJ Electrohead spinning behind twin glowing vinyl turntables in Club Neon with an animated LED helmet (smiley/equalizer/wave/drop), sweeping laser cones, pulsing cyan-magenta-gold spectrum bars, bass shockwaves, and bobbing crowd.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=76,
        tags=["club-neon", "electrohead", "synthwave", "music", "neon", "stage"],
    )


# ===========================================================================
# 18. Highway — Midnight Escape
# ===========================================================================
def build_highway_motorcycle() -> dict:
    piece_id = "18_highway_motorcycle"
    title = "Highway — Midnight Escape"
    n_frames = 30
    durs = [70] * n_frames
    durs[7] = 85
    durs[22] = 80
    durs[14] = 60
    durs[29] = 60
    # Total = 2105ms (~2.1s)

    bldg_rng = random.Random(1818)
    buildings = []
    bx = 0
    while bx < COLS:
        bw = bldg_rng.randint(5, 11)
        bh = bldg_rng.randint(5, 12)
        wins = []
        for wy in range(2, bh - 1, 2):
            for wx in range(1, bw - 1, 2):
                if bldg_rng.random() < 0.50:
                    wins.append((wx, wy, bldg_rng.choice([PAL["cyan"], PAL["magenta"], PAL["gold"]])))
        beacon = bldg_rng.random() < 0.45
        buildings.append({"x": bx, "w": bw, "h": bh, "wins": wins, "beacon": beacon})
        bx += bw + bldg_rng.randint(0, 2)

    spark_rng = random.Random(4404)
    sparks = [
        {
            "phase": spark_rng.uniform(0, 1.0),
            "spd": spark_rng.uniform(0.95, 1.55),
            "vy": spark_rng.uniform(-0.85, 0.45),
            "col": spark_rng.choice([PAL["gold"], PAL["amber"], PAL["magenta"], PAL["white"]]),
            "ch": spark_rng.choice(["*", "-", "'", "."]),
            "tier": spark_rng.choice([0, 1]),
        }
        for _ in range(38)
    ]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        u = f / n_frames
        c = _new_canvas(PAL["void"])
        c.fill_gradient_v((6, 4, 16), (20, 8, 36), 0, 14)
        c.fill_gradient_v((20, 8, 36), (48, 12, 42), 14, 21)
        c.fill_gradient_v((14, 12, 26), (8, 6, 18), 21, ROWS)

        c.add_stars(f // 3, count=26, color=PAL["cyan_soft"], max_y=11, seed=18)

        # 1. Far Parallax: New Mecca Skyline
        sky_off = int(round(u * COLS))
        horizon_y = 22
        for b in buildings:
            for wrap in (0, -COLS, COLS):
                x0 = b["x"] - sky_off + wrap
                x1 = x0 + b["w"] - 1
                if x1 < 0 or x0 >= COLS:
                    continue
                y0 = horizon_y - b["h"]
                for yy in range(max(0, y0), horizon_y):
                    for xx in range(max(0, x0), min(COLS, x1 + 1)):
                        edge = (xx == x0 or xx == x1 or yy == y0)
                        c.set_cell(xx, yy, "|" if xx in (x0, x1) else ("-" if yy == y0 else " "), E.scale_rgb(PAL["purple_dark"], 0.85) if edge else (12, 6, 22), bg=(8, 5, 18))
                for wx, wy, wc in b["wins"]:
                    px, py = x0 + wx, y0 + wy
                    if 0 <= px < COLS and 0 <= py < horizon_y:
                        c.set_cell(px, py, ":", E.scale_rgb(wc, 0.72), glow=0.22)
                if b["beacon"] and 0 <= x0 + b["w"] // 2 < COLS and y0 - 1 >= 2:
                    lit = ((f + b["x"]) // 5) % 2 == 0
                    c.set_cell(x0 + b["w"] // 2, y0 - 1, "*", PAL["red_neon"] if lit else PAL["blood_dark"], glow=0.55 if lit else 0.04)

        # 2. Overhead Helicopter & Sweeping Searchlight Beam (angled softly behind Zero!)
        heli_x = 20.0 + math.sin(2 * math.pi * u) * 4.0
        heli_y = 5.8 + math.sin(2 * math.pi * u * 2.0) * 0.5
        spot_tx = 50.0 + math.sin(2 * math.pi * u + 0.4) * 14.0
        _draw_beam_poly(
            c,
            heli_x + 3.0,
            heli_y + 1.5,
            spot_tx,
            32.0,
            0.9,
            8.5,
            PAL["warm_white"],
            strength=0.28,
            tint_bg=0.14,
            ascii_dust=".:",
        )

        # 3. Mid-ground Highway Lamp Posts flashing warm gold streaks
        lamp_period = 26.0
        lamp_off = (u * lamp_period * 4.0) % lamp_period
        for k in range(-1, 6):
            lx = int(round(k * lamp_period - lamp_off))
            if -6 <= lx < COLS + 6:
                for dx in range(-2, 10):
                    tx = lx + dx
                    if 0 <= tx < COLS:
                        fade = max(0.0, 1.0 - abs(dx - 2) / 8.0)
                        c.set_cell(tx, 14, "=" if dx < 4 else "-", E.scale_rgb(PAL["gold"], fade * 0.88), glow=0.45 * fade)
                c.add_glow_radial(lx + 1, 14, 8.5, PAL["amber"], strength=0.30, tint_bg=0.10)
                if 0 <= lx < COLS:
                    for py in range(15, 25):
                        c.set_cell(lx, py, "|", E.scale_rgb(PAL["steel"], 0.72))
                if 0 <= lx + 1 < COLS:
                    c.set_cell(lx + 1, 14, "o", PAL["warm_white"], glow=0.70)

        # 4. Foreground Guardrail & Blistering Asphalt Road
        rail_off = int(round((u * 120.0) % 10.0))
        for x in range(COLS):
            c.set_cell(x, 24, "=", PAL["steel"], bg=(16, 14, 26), glow=0.06)
            if (x + rail_off) % 10 == 0:
                c.set_cell(x, 25, "|", E.scale_rgb(PAL["steel"], 0.75), bg=(12, 10, 20))
                c.set_cell(x, 26, "|", E.scale_rgb(PAL["steel"], 0.65), bg=(12, 10, 20))
            else:
                c.set_cell(x, 25, "-", (44, 48, 68), bg=(10, 8, 18))

        dash_off = int(round((u * 208.0) % 16.0))
        for x in range(COLS):
            if (x + dash_off) % 16 < 9:
                c.set_cell(x, 32, "=", PAL["gold"], bg=(14, 10, 22), glow=0.25)
            else:
                c.set_cell(x, 32, ".", (38, 32, 54), bg=(10, 8, 18))
        edge_off = int(round((u * 288.0) % 12.0))
        for x in range(COLS):
            ch_e = "#" if (x + edge_off) % 12 < 6 else "-"
            c.set_cell(x, 35, ch_e, PAL["magenta"] if (x + edge_off) % 12 < 6 else PAL["steel"], bg=(8, 5, 16), glow=0.20 if ch_e == "#" else 0.0)

        # Headlight beam cutting RIGHT ahead of the motorcycle nose!
        _draw_beam_poly(c, 72.5, 23.5, 103.5, 28.0, 1.3, 8.2, PAL["cyan"], strength=0.58, tint_bg=0.28, ascii_dust="=-.")
        _draw_beam_poly(c, 72.5, 23.5, 96.0, 26.5, 0.5, 3.0, PAL["white"], strength=0.55, tint_bg=0.18)

        # Hot magenta taillight streak whipping LEFT behind the tail cowl (cleanly stopping at rear wheel!)
        c.add_glow_segment(2.0, 23.4, 34.0, 23.4, 2.5, PAL["magenta"], strength=0.62, tint_bg=0.22)
        for tx in range(2, 34):
            frac = (tx - 2) / 32.0
            ch_t = "=" if frac > 0.45 else ("-" if frac > 0.15 else ".")
            col_t = E.lerp_rgb(PAL["magenta"], PAL["white"], frac ** 2.4)
            c.set_cell(tx, 23, ch_t, col_t, glow=0.55 * frac)

        # 5. Hero Raster-to-ASCII: Chunkier Helicopter + Larger High-Contrast Motorcycle & Zero!
        img, dr = _new_rgba()

        # --- Overhead Dark Helicopter (bold readable silhouette) ---
        hpx, hpy = _sx(heli_x), _sy(heli_y)
        rotor_w = 58 if f % 2 == 0 else 30
        dr.line([(hpx - rotor_w, hpy - 14), (hpx + rotor_w, hpy - 14)], fill=(*PAL["cyan_soft"], 240), width=4)
        dr.line([(hpx, hpy - 14), (hpx, hpy - 4)], fill=(*PAL["steel_light"], 255), width=5)
        dr.polygon([(hpx - 10, hpy - 3), (hpx - 56, hpy - 8), (hpx - 56, hpy), (hpx - 10, hpy + 6)], fill=(18, 22, 38, 255), outline=(*PAL["steel_light"], 255))
        dr.polygon([(hpx - 58, hpy - 16), (hpx - 50, hpy - 16), (hpx - 46, hpy + 3), (hpx - 56, hpy + 3)], fill=(24, 26, 42, 255), outline=(*PAL["red_neon"], 255))
        dr.ellipse([hpx - 22, hpy - 8, hpx + 26, hpy + 14], fill=(16, 20, 34, 255), outline=(*PAL["cyan_soft"], 255), width=3)
        dr.pieslice([hpx - 4, hpy - 6, hpx + 25, hpy + 11], start=-70, end=35, fill=(*PAL["cyan"], 240))
        dr.line([(hpx - 16, hpy + 18), (hpx + 20, hpy + 18)], fill=(*PAL["steel_light"], 255), width=4)
        dr.ellipse([hpx + 9, hpy + 10, hpx + 18, hpy + 18], fill=(*PAL["warm_white"], 255))

        # --- Larger Sleek Cyberpunk Motorcycle + Zero (facing RIGHT!) ---
        susp = math.sin(f * 1.45) * 2.0
        road_y = _sy(32.0)
        rw_x, fw_x = _sx(40.5), _sx(68.5)
        w_rad = 31
        rw_y = road_y - w_rad
        fw_y = road_y - w_rad + 1

        # Spinning spoked wheels — bold circular tires popping sharply from the road!
        spin = u * 2 * math.pi * 6.0
        for wx, wy, rim_c in ((rw_x, rw_y, PAL["magenta"]), (fw_x, fw_y, PAL["cyan"])):
            dr.ellipse([wx - w_rad, wy - w_rad, wx + w_rad, wy + w_rad], fill=(12, 10, 22, 255), outline=(*PAL["silver"], 255), width=7)
            dr.ellipse([wx - w_rad + 8, wy - w_rad + 8, wx + w_rad - 8, wy + w_rad - 8], outline=(*rim_c, 255), width=5)
            for sp_i in range(4):
                a = spin + sp_i * math.pi * 0.5
                p0 = (wx + math.cos(a) * (w_rad - 10), wy + math.sin(a) * (w_rad - 10))
                p1 = (wx - math.cos(a) * (w_rad - 10), wy - math.sin(a) * (w_rad - 10))
                dr.line([p0, p1], fill=(*E.lerp_rgb(rim_c, PAL["white"], 0.55), 255), width=3)
            dr.ellipse([wx - 6, wy - 6, wx + 6, wy + 6], fill=(*PAL["white"], 255))

        # Aggressive curved futuristic motorcycle fairing (Akira/Katana ZERO style!)
        by = susp
        chassis = [
            (rw_x - 28, rw_y - 20 + by),  # Rear tail cowling
            (rw_x - 4, rw_y - 34 + by),   # Seat dip
            (_sx(54), rw_y - 44 + by),    # High sculpted tank hump
            (fw_x + 12, fw_y - 38 + by),  # Nose cowl
            (fw_x + 20, fw_y - 18 + by),  # Headlight chin
            (fw_x - 4, fw_y - 26 + by),   # Clean arched top over front tire!
            (fw_x - 24, fw_y - 10 + by),  # Behind front tire
            (_sx(54), rw_y - 4 + by),     # Belly engine pan
            (rw_x + 20, rw_y - 12 + by),  # Clean gap over rear tire
            (rw_x - 10, rw_y - 18 + by),  # Rear fender arch
        ]
        dr.polygon(chassis, fill=(36, 28, 62, 255))
        dr.line(chassis[:5], fill=(*PAL["cyan"], 255), width=4)
        dr.line([chassis[6], chassis[7], chassis[8]], fill=(*PAL["magenta"], 255), width=3)
        dr.line([(_sx(49), rw_y - 20 + by), (_sx(57), rw_y - 20 + by)], fill=(*PAL["gold"], 255), width=3)
        # Angled front fork
        dr.line([(fw_x, fw_y), (fw_x - 11, fw_y - 44 + by)], fill=(*PAL["silver"], 255), width=4)
        # Handlebar grip raised clearly
        dr.line([(fw_x - 11, fw_y - 44 + by), (fw_x - 18, fw_y - 46 + by)], fill=(*PAL["white"], 255), width=4)
        # Swept twin exhaust pipes
        dr.line([(rw_x + 10, rw_y - 4 + by), (rw_x - 32, rw_y - 12 + by)], fill=(*PAL["steel_light"], 255), width=5)
        # Headlight & Taillight
        dr.ellipse([fw_x + 11, fw_y - 35 + by, fw_x + 25, fw_y - 18 + by], fill=(*PAL["white"], 255), outline=(*PAL["cyan"], 255), width=3)
        dr.rectangle([rw_x - 34, rw_y - 24 + by, rw_x - 21, rw_y - 12 + by], fill=(*PAL["magenta"], 255))

        # --- Zero: unmistakable fierce samurai biker popping cleanly above the bike! ---
        zhip = (_sx(47.0), rw_y - 39 + by)
        zshoulder = (_sx(55.5), rw_y - 66 + by)
        zhead = (_sx(58.5), rw_y - 83 + by)
        whip1 = math.sin(f * 1.15) * 6.0
        whip2 = math.cos(f * 1.35) * 7.0

        # Gleaming angled steel-white Katana slicing sharply UP & BACK into the night sky!
        kh_hand = (_sx(46.0), rw_y - 54 + by)
        kh_pommel = (_sx(51.5), rw_y - 47 + by)
        kh_tip = (_sx(13.0), rw_y - 95 + by + whip1 * 0.2)
        dr.line([kh_hand, kh_tip], fill=(*PAL["cyan_soft"], 255), width=7)
        dr.line([kh_hand, kh_tip], fill=(*PAL["white"], 255), width=4)
        # Hilt & Gold Tsuba handguard
        dr.line([kh_pommel, kh_hand], fill=(*PAL["steel_light"], 255), width=5)
        dr.line([(kh_hand[0] - 4, kh_hand[1] + 5), (kh_hand[0] + 5, kh_hand[1] - 4)], fill=(*PAL["gold"], 255), width=4)

        # Billowing gold-trimmed black samurai robe flying back behind seat
        robe = [
            (_sx(52.5), rw_y - 63 + by),
            (_sx(34.0), rw_y - 58 + by + whip1 * 0.35),
            (_sx(13.0), rw_y - 52 + by + whip1),
            (_sx(25.0), rw_y - 42 + by + whip2 * 0.5),
            (_sx(14.0), rw_y - 35 + by + whip2),
            (_sx(37.0), rw_y - 32 + by),
            zhip,
        ]
        dr.polygon(robe, fill=(26, 22, 46, 255))
        dr.line(robe[:3], fill=(*PAL["cyan"], 255), width=3)
        dr.line([robe[2], robe[3], robe[4], robe[5]], fill=(*PAL["gold"], 255), width=4)

        # Bent rider leg & boot with crisp gold sash & cyan edge
        dr.line([zhip, (_sx(55.5), rw_y - 24 + by), (_sx(51.5), rw_y - 8 + by)], fill=(38, 34, 62, 255), width=13)
        dr.line([(_sx(55.5), rw_y - 24 + by), (_sx(51.5), rw_y - 8 + by)], fill=(*PAL["gold"], 255), width=3)
        dr.ellipse([_sx(48.5), rw_y - 12 + by, _sx(55.5), rw_y - 5 + by], fill=(*PAL["cyan_soft"], 255))

        # Hunched samurai torso — black haori + bold WHITE collar + GOLD belt/lapel trim!
        torso = [
            (_sx(45.5), rw_y - 38 + by),
            (_sx(52.0), rw_y - 68 + by),
            (_sx(61.5), rw_y - 61 + by),
            (_sx(55.0), rw_y - 32 + by),
        ]
        dr.polygon(torso, fill=(32, 28, 54, 255))
        # Gold trim edges & obi belt sash
        dr.line([torso[0], torso[1]], fill=(*PAL["gold"], 255), width=4)
        dr.line([torso[0], torso[3]], fill=(*PAL["gold"], 255), width=5)
        dr.line([torso[2], torso[3]], fill=(*PAL["white"], 255), width=3)
        # Distinct bright WHITE inner kimono collar framing the neck!
        collar = [
            (zshoulder[0] - 5, zshoulder[1] - 4),
            (zshoulder[0] + 9, zshoulder[1] + 2),
            (zshoulder[0] + 4, zshoulder[1] + 15),
            (zshoulder[0] - 7, zshoulder[1] + 8),
        ]
        dr.polygon(collar, fill=(*PAL["white"], 255))

        # Forward arm gripping handlebar + rear arm holding katana hilt
        dr.line([zshoulder, (fw_x - 16, fw_y - 45 + by)], fill=(38, 34, 62, 255), width=9)
        dr.line([zshoulder, (fw_x - 16, fw_y - 45 + by)], fill=(*PAL["gold"], 255), width=3)
        dr.ellipse([fw_x - 20, fw_y - 49 + by, fw_x - 12, fw_y - 41 + by], fill=(255, 196, 152, 255))
        dr.line([(_sx(52.5), rw_y - 60 + by), kh_hand], fill=(38, 34, 62, 255), width=8)
        dr.line([(_sx(52.5), rw_y - 60 + by), kh_hand], fill=(*PAL["cyan_soft"], 255), width=2)

        # Neck + Head + Bright APRICOT cheek/jaw highlight!
        dr.rectangle([zhead[0] - 4, zhead[1] + 7, zhead[0] + 6, zhead[1] + 17], fill=(255, 196, 152, 255))
        dr.ellipse([zhead[0] - 13, zhead[1] - 13, zhead[0] + 13, zhead[1] + 13], fill=(22, 20, 38, 255))
        # Crisp bright apricot face profile facing right
        dr.pieslice([zhead[0] - 9, zhead[1] - 10, zhead[0] + 13, zhead[1] + 12], start=-38, end=72, fill=(255, 200, 154, 255))
        # Hair crown dark bang overlapping forehead
        dr.pieslice([zhead[0] - 13, zhead[1] - 14, zhead[0] + 12, zhead[1] + 6], start=170, end=352, fill=(26, 22, 46, 255))
        # Bright YELLOW signature hairband wrapping across the crown & fluttering tie!
        hairband_y = zhead[1] - 3
        dr.line([(zhead[0] - 13, hairband_y - 1), (zhead[0] + 11, hairband_y - 3)], fill=(255, 228, 48, 255), width=5)
        dr.line([(zhead[0] - 13, hairband_y), (zhead[0] - 25, hairband_y + 3 + whip1 * 0.25)], fill=(255, 228, 48, 255), width=4)
        # Sleek black-with-cyan-rim ponytail whipping straight back!
        pt_tail = [
            (zhead[0] - 10, zhead[1] - 7),
            (zhead[0] - 40, zhead[1] - 9 + whip1 * 0.45),
            (zhead[0] - 76, zhead[1] - 4 + whip2 * 0.6),
            (zhead[0] - 58, zhead[1] + 4 + whip1 * 0.35),
            (zhead[0] - 26, zhead[1] + 2),
        ]
        dr.polygon(pt_tail, fill=(22, 24, 42, 255))
        dr.line(pt_tail[:3], fill=(*PAL["cyan"], 255), width=4)
        dr.line([pt_tail[1], pt_tail[2]], fill=(*PAL["white"], 255), width=2)

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.22,
            glow_thresh=0.60,
            glow_scale=0.56,
            bg_mix=0.28,
        )

        # 6. Sparkling Exhaust Embers & Rear Tire Sparks spraying backward!
        for sp in sparks:
            t_sp = (u * 2.5 * sp["spd"] + sp["phase"]) % 1.0
            sx_e = (33.0 if sp["tier"] == 0 else 38.0) - t_sp * 34.0
            sy_e = (26.2 if sp["tier"] == 0 else 31.4) + sp["vy"] * t_sp * 4.5 - abs(math.sin(t_sp * 9.0)) * (1.2 if sp["tier"] == 1 else 0.3)
            fade = (1.0 - t_sp) ** 0.85
            ix, iy = int(round(sx_e)), int(round(sy_e))
            if 0 <= ix < COLS and 0 <= iy < ROWS:
                c.set_cell(ix, iy, sp["ch"], E.scale_rgb(sp["col"], fade), glow=0.55 * fade)

        # High-speed horizontal wind lines
        sl_rng = random.Random(2026)
        for i in range(10):
            sy_l = sl_rng.randint(3, 21)
            sx_l = int(COLS - ((u * 220 + sl_rng.uniform(0, COLS * 2)) % (COLS + 20)))
            slen = sl_rng.randint(4, 9)
            sc = PAL["cyan_soft"] if i % 2 == 0 else PAL["hot_pink"]
            for d in range(slen):
                if 0 <= sx_l + d < COLS and c.chars[sy_l, sx_l + d] == 32:
                    c.set_cell(sx_l + d, sy_l, "-", E.scale_rgb(sc, 0.38), glow=0.10)

        c.add_glow_radial(72.5, 23.5, 6.5, PAL["white"], strength=0.48, tint_bg=0.10)

        # 7. VHS HUD
        c.add_vhs_hud(f, mode="FF", tape_label="HIGHWAY // 01:14 AM", accent=PAL["cyan"], rec_color=PAL["magenta"])

        if f == 7:
            keyframe_canvas = c.copy()

        frames.append(
            E.render_canvas(
                c,
                font_size=FONT_SIZE,
                scanlines=0.14,
                bloom_strength=0.56,
                bloom_radius=7.5,
                chromatic=1 if (f in (7, 8, 22)) else 0,
                vignette=0.28,
                frame_seed=f + 200,
            )
        )

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        "Kinetic side-scrolling midnight chase: Zero leaning low on a cyberpunk motorcycle with ponytail and katana streaming straight back, parallax New Mecca skyline, warm gold highway lamps, overhead helicopter spotlight, and spraying exhaust sparks.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=112,
        tags=["highway", "motorcycle", "zero", "chase", "helicopter", "parallax"],
    )


# ===========================================================================
# 19. Chinatown — Red Lanterns
# ===========================================================================
def build_chinatown_lanterns() -> dict:
    piece_id = "19_chinatown_dragon_lanterns"
    title = "Chinatown — Red Lanterns"
    n_frames = 32
    durs = [94] * n_frames
    durs[7] = 105
    durs[23] = 105
    durs[0] = 88
    durs[16] = 88
    # Total = 3018ms (~3.0s)

    st_rng = random.Random(1919)
    steams = [
        {
            "x": st_rng.uniform(22, 82),
            "phase": st_rng.uniform(0, 1.0),
            "w": st_rng.uniform(5.0, 9.5),
            "col": st_rng.choice([PAL["cyan_soft"], PAL["pink_soft"], PAL["warm_white"]]),
        }
        for _ in range(18)
    ]

    sign_left = ["[=]", "/#\\", "<+>", "|H|", "=:=", "[O]", "///", "-+-"]
    sign_right = ["<*>", "[=]", "=+=", "|X|", "\\#/", "[:]", "###", "-=-"]
    sign_mid = ["[+]", "-=-", "/#\\", "[|]"]

    # 6 hanging red-and-gold lanterns positioned HIGH across the top catenary so the moon & leaping Zero shine clearly below!
    lantern_xs = [21, 33, 45, 58, 70, 82]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        u = f / n_frames
        c = _new_canvas(PAL["void"])
        c.fill_gradient_v((8, 6, 22), (22, 8, 40), 0, 16)
        c.fill_gradient_v((22, 8, 40), (52, 14, 44), 16, 29)
        c.fill_gradient_v((32, 10, 32), (8, 6, 18), 29, ROWS)

        c.add_stars(f // 4, count=20, color=PAL["cyan_soft"], max_y=12, seed=19)

        # 1. CRITICAL FIX: Large serene PALE CYAN MOON in the open sky corridor BELOW the lanterns!
        moon_cx, moon_cy = 52.0, 18.8
        c.add_glow_radial(moon_cx, moon_cy, 19.0, PAL["cyan_soft"], strength=0.38, tint_bg=0.28, falloff=1.9)
        c.draw_circle(moon_cx, moon_cy, 10.2, (148, 224, 240), ch=":", fill=True, glow=0.20, bg_tint=(68, 152, 180), bg_alpha=0.36)
        c.draw_circle(moon_cx, moon_cy, 7.6, (212, 244, 255), ch=".", fill=True, glow=0.24, bg_tint=(136, 212, 232), bg_alpha=0.45)

        # 2. Distant misty Chinatown pagoda silhouette along lower horizon
        for x in range(18, 86):
            if 32 <= x <= 42:
                h = 8 + (2 - abs(x - 37) // 2)
            elif 62 <= x <= 74:
                h = 8 + (2 - abs(x - 68) // 2)
            else:
                h = 5 + ((x * 7) % 3 == 0)
            y0 = 35 - h
            for yy in range(y0, ROWS):
                c.blend_bg(x, yy, (16, 8, 28), 0.72)
                if yy == y0:
                    c.set_cell(x, yy, "-", (78, 52, 98))
                elif (x % 4 == 0) and yy % 3 == 0 and yy < 34:
                    c.set_cell(x, yy, ".", PAL["amber"] if (x + yy) % 2 == 0 else PAL["magenta"], glow=0.18)

        # 3. Drifting steam vents rising lazily from alley below
        for st in steams:
            ts = (u + st["phase"]) % 1.0
            sy_s = 36.0 - ts * 12.0
            sx_s = st["x"] + math.sin(ts * 6.28 + st["phase"] * 5) * 2.5
            fade = math.sin(ts * math.pi) * 0.56
            rad_x = int(st["w"] * (0.55 + 0.55 * ts))
            for dx in range(-rad_x, rad_x + 1):
                ix, iy = int(round(sx_s + dx)), int(round(sy_s))
                if 23 <= iy < ROWS - 1 and 14 <= ix < COLS - 14:
                    df = 1.0 - abs(dx) / max(1, rad_x)
                    if df > 0.25 and ((ix + iy + f) % 2 == 0):
                        c.set_cell(ix, iy, "@" if df > 0.72 else (":" if df > 0.45 else "."), E.scale_rgb(st["col"], fade * df), glow=0.10 * fade)

        # 4. Tight warm crimson/amber halos around the 6 high-hung red lanterns (NO white blowout!)
        lantern_pos: list[tuple[float, float, float]] = []
        for idx, lx in enumerate(lantern_xs):
            t_sag = (lx - 14.0) / (90.0 - 14.0)
            cy_cable = 2.6 + 1.8 * math.sin(t_sag * math.pi)
            sway = math.sin(2 * math.pi * u - idx * 0.55) * 0.24
            l_end_x = lx + math.sin(sway) * 2.2
            l_end_y = cy_cable + math.cos(sway) * 2.2
            lantern_pos.append((lx, cy_cable, sway))
            c.add_glow_radial(l_end_x, l_end_y + 1.0, 8.8, PAL["crimson"], strength=0.45, tint_bg=0.22, falloff=2.0)
            c.add_glow_radial(l_end_x, l_end_y + 1.0, 4.2, PAL["amber"], strength=0.26, tint_bg=0.10, falloff=1.8)

        # 5. Hero RGBA Raster: Pagoda Eaves + High Cable + 6 RED & GOLD Lanterns + LARGE Zero Leaping across Moon!
        img, dr = _new_rgba()

        # Catenary cable
        cable_pts = []
        for i_c in range(32):
            tc = i_c / 31.0
            cx_c = _sx(14.0 + tc * (90.0 - 14.0))
            cy_c = _sy(2.6 + 1.8 * math.sin(tc * math.pi))
            cable_pts.append((cx_c, cy_c))
        dr.line(cable_pts, fill=(*PAL["gold"], 230), width=3)

        # 6 Distinct Lush RED & GOLD Paper Lanterns
        for idx, (lx, cy_cable, sway) in enumerate(lantern_pos):
            ax_c, ay_c = _sx(lx), _sy(cy_cable)
            bx_c = ax_c + math.sin(sway) * 16
            by_c = ay_c + math.cos(sway) * 13
            dr.line([(ax_c, ay_c), (bx_c, by_c)], fill=(*PAL["gold"], 255), width=3)
            lw, lh = 16, 13
            # Deep vibrant RED paper lantern body (NOT orange/white!)
            dr.ellipse([bx_c - lw, by_c - 1, bx_c + lw, by_c + lh * 2], fill=(215, 18, 42, 255), outline=(*PAL["red_neon"], 255), width=3)
            # Warm golden-amber center glow band (small so red stays unmistakable!)
            dr.ellipse([bx_c - lw * 0.56, by_c + 5, bx_c + lw * 0.56, by_c + lh * 2 - 7], fill=(255, 148, 32, 255))
            dr.ellipse([bx_c - lw * 0.28, by_c + 9, bx_c + lw * 0.28, by_c + lh * 2 - 11], fill=(*PAL["gold"], 255))
            # Paper ribs
            for r_dy in (8, 13, 18):
                dr.line([(bx_c - lw + 2, by_c + r_dy), (bx_c + lw - 2, by_c + r_dy)], fill=(110, 6, 20, 220), width=2)
            # Lacquered dark/gold top & bottom caps
            dr.rectangle([bx_c - 8, by_c - 4, bx_c + 8, by_c + 1], fill=(22, 12, 16, 255), outline=(*PAL["gold"], 255), width=2)
            dr.rectangle([bx_c - 8, by_c + lh * 2 - 2, bx_c + 8, by_c + lh * 2 + 3], fill=(22, 12, 16, 255), outline=(*PAL["gold"], 255), width=2)
            # Swaying gold tassel (compact so it leaves clean sky above the moon!)
            tx_e = bx_c + math.sin(sway * 1.65) * 12
            ty_e = by_c + lh * 2 + 12
            dr.line([(bx_c, by_c + lh * 2 + 3), (tx_e, ty_e)], fill=(*PAL["gold"], 255), width=3)

        # Sweeping Upturned Pagoda Eaves framing Left & Right!
        for side in (-1, 1):
            def mx(val: float) -> float:
                return val if side < 0 else (W_PX - val)

            pillar = [(mx(0), _sy(21.5)), (mx(28), _sy(21.5)), (mx(28), H_PX), (mx(0), H_PX)]
            dr.polygon(pillar, fill=(22, 12, 26, 255), outline=(*PAL["crimson"], 255))
            dr.polygon([(mx(24), _sy(21.5)), (mx(72), _sy(21.0)), (mx(28), _sy(25.2))], fill=(78, 18, 28, 255), outline=(*PAL["amber"], 255))
            roof_top = [
                (mx(0), _sy(14.6)),
                (mx(22), _sy(17.2)),
                (mx(48), _sy(19.6)),
                (mx(80), _sy(20.4)),
                (mx(104), _sy(18.8)),
                (mx(116), _sy(15.6)),  # Sweeping dragon-tail tip!
            ]
            roof_bot = [
                (mx(108), _sy(19.4)),
                (mx(80), _sy(22.0)),
                (mx(36), _sy(22.4)),
                (mx(0), _sy(22.4)),
            ]
            dr.polygon(roof_top + roof_bot, fill=(22, 22, 44, 255))
            dr.line(roof_top, fill=(*PAL["cyan_soft"], 255), width=5)
            dr.line(roof_bot, fill=(*PAL["crimson"], 255), width=4)
            for rib_x in (14, 30, 46, 62, 78, 94):
                dr.line([(mx(rib_x), _sy(16.6 + rib_x * 0.04)), (mx(rib_x + 4), _sy(21.8))], fill=(*PAL["steel_light"], 190), width=2)

            # Upper corner mini-eave anchoring cable
            up_roof = [
                (mx(0), _sy(1.8)),
                (mx(46), _sy(3.2)),
                (mx(60), _sy(2.6)),
                (mx(66), _sy(1.6)),
                (mx(54), _sy(4.6)),
                (mx(0), _sy(5.2)),
            ]
            dr.polygon(up_roof, fill=(20, 16, 34, 255))
            dr.line(up_roof[:4], fill=(*PAL["cyan_soft"], 255), width=3)

        # Agile LARGE Silhouette of Zero leaping cleanly DEAD CENTER across the pale cyan moon!
        def _zero_state(t_u: float) -> tuple[float, float, int, str]:
            if t_u < 0.08:
                return (18.5, 17.5, 1, "crouch")
            if t_u < 0.44:
                p = (t_u - 0.08) / 0.36
                zx = E.lerp(18.5, 85.5, p)
                zy = 18.8 - math.sin(p * math.pi) * 0.6
                return (zx, zy, 1, "leap")
            if t_u < 0.54:
                return (85.5, 17.5, -1, "crouch")
            if t_u < 0.90:
                p = (t_u - 0.54) / 0.36
                zx = E.lerp(85.5, 18.5, p)
                zy = 18.8 - math.sin(p * math.pi) * 0.2
                return (zx, zy, -1, "leap")
            return (18.5, 17.5, 1, "crouch")

        zx_now, zy_now, z_dir, z_pose = _zero_state(u)
        if z_pose == "leap":
            for lag, alpha_g, rc in ((0.06, 90, PAL["magenta"]), (0.03, 150, PAL["cyan"])):
                gx, gy, gd, gp = _zero_state((u - lag) % 1.0)
                if gp == "leap":
                    _draw_zero_ninja(dr, _sx(gx), _sy(gy), 1.06, gd, "leap", f * 0.4, rim_col=rc, rim_col2=PAL["cyan"], alpha=alpha_g)
        # Stark obsidian samurai silhouette against the bright moon!
        _draw_zero_ninja(
            dr,
            _sx(zx_now),
            _sy(zy_now),
            1.15,
            z_dir,
            z_pose,
            f * 0.45,
            rim_col=(24, 14, 42),
            rim_col2=PAL["magenta"],
            alpha=255,
            fill_dark=(16, 10, 28),
            fill_mid=(28, 18, 46),
        )

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.22,
            glow_thresh=0.64,
            glow_scale=0.45,
            bg_mix=0.34,
        )

        # 6. Vertical Glowing Neon Signboards (pure geometric ASCII!)
        def _draw_neon_sign(sx: int, sy: int, glyphs: Sequence[str], fg_c: E.RGB, border_c: E.RGB, flicker: float = 1.0) -> None:
            w = 5
            h = len(glyphs) + 2
            c.draw_box(sx, sy, sx + w - 1, sy + h - 1, E.scale_rgb(border_c, flicker), bg=(14, 6, 24), glow=0.45 * flicker)
            for i_g, line in enumerate(glyphs):
                c.put_text(sx + 1, sy + 1 + i_g, line[:3], E.scale_rgb(fg_c, flicker), bg=(12, 5, 20), glow=0.52 * flicker)
            c.add_glow_radial(sx + 2, sy + h / 2.0, 7.5, border_c, strength=0.28 * flicker, tint_bg=0.12)

        flk = 0.42 if f in (11, 25) else 1.0
        _draw_neon_sign(5, 23, sign_left, PAL["gold"], PAL["magenta"], flicker=1.0)
        _draw_neon_sign(COLS - 10, 23, sign_right, PAL["white"], PAL["cyan"], flicker=flk)
        _draw_neon_sign(13, 26, sign_mid, PAL["warm_white"], PAL["gold"], flicker=0.92)

        # 7. Diagonal Slanted Neon Rain
        c.add_rain(f, count=64, color=PAL["cyan_soft"], wind=0.42, speed=2.6, ch="/", seed=1901, glow=0.12)
        c.add_rain(f, count=22, color=PAL["hot_pink"], wind=0.42, speed=3.2, ch="/", seed=1902, glow=0.16, clip_rect=(0, 18, COLS - 1, ROWS - 1))
        c.add_rain(f, count=14, color=PAL["red_neon"], wind=0.42, speed=2.2, ch="/", seed=1903, glow=0.16, clip_rect=(18, 4, 86, 15))

        # 8. VHS HUD
        c.add_vhs_hud(f, mode="PLAY", tape_label="CHINATOWN // RAIN", accent=PAL["pink_soft"], rec_color=PAL["red_neon"])

        if f == 8:
            keyframe_canvas = c.copy()

        frames.append(
            E.render_canvas(
                c,
                font_size=FONT_SIZE,
                scanlines=0.14,
                bloom_strength=0.52,
                bloom_radius=7.0,
                vignette=0.25,
                frame_seed=f + 300,
            )
        )

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        "Rain-drenched Chinatown pagoda rooftops illuminated by a serene pale cyan moon, six high-hung swaying red-and-gold paper lanterns, vertical neon ASCII signboards, alley steam vents, and Zero leaping dramatically eave-to-eave across the moon.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=112,
        tags=["chinatown", "lanterns", "rain", "pagoda", "rooftops", "zero"],
    )


# ===========================================================================
# 20. Factory & Prison — Lockdown Alert
# ===========================================================================
def build_factory_prison() -> dict:
    piece_id = "20_factory_and_prison"
    title = "Factory & Prison — Lockdown Alert"
    n_frames = 32
    durs = [80] * n_frames
    durs[14] = 105  # Peak center dash hit-stop!
    durs[15] = 95
    durs[0] = 90
    durs[16] = 90
    # Total = 2620ms (~2.6s)

    sp_rng = random.Random(2020)
    overhead_sparks = [
        {"phase": sp_rng.uniform(0, 1.0), "vx": sp_rng.uniform(-6.0, 6.0), "spd": sp_rng.uniform(0.85, 1.35), "ch": sp_rng.choice(["*", "'", ".", "+"])}
        for _ in range(24)
    ]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        u = f / n_frames
        c = _new_canvas(PAL["slate_dark"])
        # Dark slate industrial chamber (slightly lifted center bay so Zero silhouettes POP!)
        c.fill_gradient_v((10, 12, 22), (20, 22, 34), 0, 12)
        c.fill_gradient_v((22, 24, 38), (12, 12, 22), 12, 33)
        c.fill_gradient_v((16, 12, 20), (8, 6, 14), 33, ROWS)

        for py in (14, 21, 28):
            for x in range(COLS):
                c.set_cell(x, py, "-", (38, 42, 60))
                if x % 12 == 0:
                    c.set_cell(x, py, "+", (60, 66, 88))
        # Recessed center steel vault door (slightly warmer slate so dark Zero reads crisply!)
        c.draw_box(35, 15, 68, 32, (64, 70, 92), bg=(20, 22, 34), glow=0.04)
        c.draw_box(39, 18, 64, 32, (52, 58, 78), bg=(18, 20, 32), glow=0.03)
        for yy in range(20, 32, 3):
            c.put_text(42, yy, "== == == == == == ==", (44, 48, 66))

        # 1. Rotating Red Emergency Siren Dome & Alternating Sweeping Crimson Wedges!
        siren_cx, siren_cy = 52.0, 10.5
        siren_ang = 2 * math.pi * u
        dx_dir = math.cos(siren_ang)
        beam_l = max(0.0, -dx_dir)
        beam_r = max(0.0, dx_dir)
        front_flash = abs(math.sin(siren_ang)) ** 3.0

        if beam_l > 0.08:
            _draw_beam_poly(
                c, siren_cx - 1, siren_cy, 1.0, 25.0 + math.sin(siren_ang * 2) * 3.5,
                1.4, 14.0, PAL["red_neon"], strength=0.62 * beam_l, tint_bg=0.38, ascii_dust=":.="
            )
        if beam_r > 0.08:
            _draw_beam_poly(
                c, siren_cx + 1, siren_cy, COLS - 2.0, 25.0 - math.sin(siren_ang * 2) * 3.5,
                1.4, 14.0, PAL["red_neon"], strength=0.62 * beam_r, tint_bg=0.38, ascii_dust=":.="
            )
        c.add_glow_radial(siren_cx, siren_cy, 16.0 + front_flash * 22.0, PAL["red_neon"], strength=0.48 + 0.36 * front_flash, tint_bg=0.22 + 0.16 * front_flash)

        # 2. Ultra-Legible Flashing Warning Light Strip (`LOCKDOWN` / `BREACH`)
        show_lock = (f // 8) % 2 == 0
        flash_on = (f % 4) in (0, 1)
        strip_col = PAL["red_neon"] if show_lock else PAL["gold"]
        inner_bg = (28, 4, 10) if (show_lock and flash_on) else ((24, 14, 4) if flash_on else (12, 6, 12))
        c.fill_rect(22, 3, 81, 5, ch=" ", fg=strip_col, bg=inner_bg)
        hz = "/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\/\\"
        c.put_text(24, 3, hz, strip_col if flash_on else E.scale_rgb(strip_col, 0.45), bg=inner_bg, glow=0.32 if flash_on else 0.08)
        c.put_text(24, 5, hz, strip_col if flash_on else E.scale_rgb(strip_col, 0.45), bg=inner_bg, glow=0.32 if flash_on else 0.08)
        msg = " [!]  !  L O C K D O W N  !  [!] " if show_lock else " [!]  >>  B R E A C H  <<  [!] "
        msg_fg = PAL["white"] if flash_on else strip_col
        c.put_text_center(4, msg, msg_fg, bg=(8, 4, 10), glow=0.38 if flash_on else 0.15, cx=52)
        for sx_l in (18, 85):
            lc = PAL["red_neon"] if flash_on else PAL["blood_dark"]
            c.set_cell(sx_l, 4, "(", lc, glow=0.45 if flash_on else 0.08)
            c.set_cell(sx_l + 1, 4, "#", PAL["white"] if flash_on else lc, glow=0.65 if flash_on else 0.08)
            c.set_cell(sx_l + 2, 4, ")", lc, glow=0.45 if flash_on else 0.08)

        # 3. Overhead Grated Catwalk & Billowing Industrial Steam Pipes
        cat_tint = E.lerp_rgb(PAL["steel_light"], PAL["red_neon"], 0.25 + 0.35 * front_flash)
        for x in range(COLS):
            c.set_cell(x, 7, "-", E.scale_rgb(cat_tint, 0.72), bg=(18, 18, 28), glow=0.06)
            c.set_cell(x, 8, "X" if x % 2 == 0 else "/", E.scale_rgb(cat_tint, 0.60), bg=(20, 20, 32))
            c.set_cell(x, 9, "#", E.scale_rgb(PAL["steel"], 0.88), bg=(12, 12, 20))
            if x % 6 in (0, 3):
                c.set_cell(x, 6, "|", E.scale_rgb(PAL["steel"], 0.72))

        for y_p in (13, 14):
            for x_p in range(0, 30):
                col_p = E.lerp_rgb(PAL["steel_light"], PAL["crimson"], beam_l * 0.45)
                c.set_cell(x_p, y_p, "=" if y_p == 13 else "_", col_p, bg=(20, 22, 34))
            for x_p in range(74, COLS):
                col_p = E.lerp_rgb(PAL["steel_light"], PAL["crimson"], beam_r * 0.45)
                c.set_cell(x_p, y_p, "=" if y_p == 13 else "_", col_p, bg=(20, 22, 34))
        c.put_text(27, 13, "[O]", PAL["red_neon"], bg=(20, 12, 24), glow=0.38)
        c.put_text(74, 13, "[O]", PAL["red_neon"], bg=(20, 12, 24), glow=0.38)

        # Siren dome mounted sharply under center catwalk
        c.put_text(48, 9, "+===+===+", PAL["steel_light"], bg=(16, 10, 18))
        c.put_text(49, 10, "/#####\\", PAL["red_neon"], bg=(42, 6, 14), glow=0.72)
        c.put_text(49, 11, "|#(*)#|", PAL["white"] if front_flash > 0.35 else PAL["gold"], bg=(64, 10, 18), glow=0.85)
        c.put_text(49, 12, "\\=====/", PAL["crimson"], bg=(28, 6, 14), glow=0.58)

        # 4. Bold Rhythmic Billowing WHITE Steam Plumes erupting horizontally inward from BOTH valves!
        for side_v, vx, vdir, delay in (("L", 30.0, 1.0, 0.0), ("R", 73.0, -1.0, 0.5)):
            burst_t = (u + delay) % 1.0
            if burst_t < 0.85:
                p_b = burst_t / 0.85
                for j in range(22):
                    jt = p_b - j * 0.028
                    if jt <= 0.0 or jt > 0.90:
                        continue
                    dist = jt * 28.0
                    sx_v = vx + vdir * dist
                    sy_v = 13.5 - (jt ** 1.3) * 2.5
                    fade = (1.0 - jt / 0.90) ** 0.9
                    spread_y = 0 if jt < 0.16 else (1 if jt < 0.42 else 2)
                    sc = E.lerp_rgb(PAL["white"], (185, 212, 238), jt * 0.55)
                    for oy in range(-spread_y, spread_y + 1):
                        if (j + oy) % 2 == 0 or jt < 0.35:
                            ch_s = "@" if (fade > 0.55 and abs(oy) <= 1) else ("*" if fade > 0.32 else ":")
                            ix = int(round(sx_v))
                            iy = int(round(sy_v + oy))
                            if 0 <= ix < COLS and 10 <= iy < 32:
                                wf = fade * (1.0 - abs(oy) / max(1, spread_y + 1.5))
                                c.set_cell(ix, iy, ch_s, E.scale_rgb(sc, 0.62 + 0.38 * wf), glow=0.22 * wf)
                                c.blend_bg(ix, iy, sc, 0.28 * wf)

        # 5. Hero RGBA Layer: Crisp TALL Upright-Crouched Zero Sprinting Behind the Prison Bars!
        def _draw_prison_runner(
            px: float,
            py_foot: float,
            phase: float,
            ghost: bool = False,
            ghost_col: E.RGB = PAL["cyan"],
            alpha: int = 255,
        ) -> None:
            # Tall upright-crouched sprint (~16.5 rows tall from head to boots!)
            # Stride cycle separates front & rear legs cleanly with negative space between!
            st = math.sin(phase)
            st2 = math.cos(phase)
            bounce = abs(st) * 6.0
            hip = (px - 2, py_foot - 52 - bounce)
            shoulder = (px + 12, py_foot - 86 - bounce)
            head = (px + 17, py_foot - 102 - bounce)

            if ghost:
                col_g = (18, 86, 108, 210)
                # Subtle dimmed teal-cyan afterimage (pre-multiplied because composite_raster_ascii keeps full RGB!)
                dr.ellipse([head[0] - 9, head[1] - 9, head[0] + 9, head[1] + 9], outline=col_g, width=2)
                dr.line([shoulder, hip], fill=col_g, width=5)
                dr.line([hip, (px + 18 * st, py_foot - 24), (px + 25 * st - 4, py_foot - 4)], fill=col_g, width=5)
                dr.line([hip, (px - 18 * st, py_foot - 24), (px - 26 * st - 4, py_foot - 6)], fill=col_g, width=5)
                return

            # 1) Flowing high-arched ponytail tapering back from the yellow hairband!
            pt = [
                (head[0] - 9, head[1] - 6),
                (head[0] - 28, head[1] - 11 + st2 * 4.0),
                (head[0] - 48, head[1] - 4 - st * 4.0),
                (head[0] - 32, head[1] + 2 + st2 * 3.0),
                (head[0] - 12, head[1] + 2),
            ]
            dr.polygon(pt, fill=(24, 24, 46, 255))
            dr.line(pt[:3], fill=(*PAL["cyan"], 255), width=4)

            # 2) Gleaming angled steel-white Katana slicing sharply UP & RIGHT/BACK into open chamber!
            grip = (hip[0] - 14, shoulder[1] + 18)
            pommel = (grip[0] + 9, grip[1] + 7)
            tip = (grip[0] - 54, grip[1] - 44)
            dr.line([grip, tip], fill=(*PAL["cyan"], 255), width=7)
            dr.line([grip, tip], fill=(*PAL["white"], 255), width=4)
            dr.line([pommel, grip], fill=(*PAL["steel_light"], 255), width=5)
            dr.line([(grip[0] - 4, grip[1] + 4), (grip[0] + 4, grip[1] - 4)], fill=(*PAL["gold"], 255), width=4)

            # 3) Rear pumping leg & boot (wide separation from front leg!)
            knee_b = (hip[0] - 14 - st * 15, hip[1] + 24 + max(0.0, st) * 4)
            foot_b = (hip[0] - 28 - st * 24, py_foot - 5 - max(0.0, -st) * 14)
            dr.line([hip, knee_b, foot_b], fill=(44, 38, 68, 255), width=12)
            dr.line([knee_b, foot_b], fill=(*PAL["red_neon"], 255), width=3)
            dr.ellipse([foot_b[0] - 6, foot_b[1] - 4, foot_b[0] + 8, foot_b[1] + 5], fill=(*PAL["gold"], 255))

            # 4) Rear short billowing haori coat tail (tucked higher so leg gap reads clearly!)
            haori = [
                (shoulder[0] - 6, shoulder[1] + 10),
                (hip[0] - 20, hip[1] - 2 + st * 3),
                (hip[0] - 28, hip[1] + 6 + st2 * 3),
                (hip[0] - 6, hip[1] + 6),
                (hip[0] + 6, hip[1] + 2),
            ]
            dr.polygon(haori, fill=(28, 24, 48, 255))
            dr.line([haori[1], haori[2], haori[3]], fill=(*PAL["gold"], 255), width=4)

            # 5) Front pumping leg & boot (high athletic knee drive!)
            knee_f = (hip[0] + 16 + st * 12, hip[1] + 20 - max(0.0, st) * 6)
            foot_f = (hip[0] + 10 + st * 24, py_foot - 3 - max(0.0, st) * 10)
            dr.line([hip, knee_f, foot_f], fill=(56, 48, 86, 255), width=13)
            dr.line([knee_f, foot_f], fill=(*PAL["cyan_soft"], 255), width=3)
            dr.ellipse([foot_f[0] - 6, foot_f[1] - 4, foot_f[0] + 9, foot_f[1] + 5], fill=(*PAL["white"], 255))

            # 6) Diagonal athletic torso (~25 deg forward lean) + WHITE collar + GOLD obi sash!
            torso = [
                (shoulder[0] - 10, shoulder[1] - 2),
                (shoulder[0] + 10, shoulder[1] + 2),
                (hip[0] + 10, hip[1] + 5),
                (hip[0] - 10, hip[1] + 3),
            ]
            dr.polygon(torso, fill=(40, 34, 66, 255))
            dr.line([torso[1], torso[2]], fill=(*PAL["white"], 255), width=3)
            dr.line([torso[0], torso[3]], fill=(*PAL["cyan_soft"], 255), width=3)
            # Bold gold belt/sash wrapping waist
            dr.line([(hip[0] - 11, hip[1] + 1), (hip[0] + 11, hip[1] + 3)], fill=(*PAL["gold"], 255), width=6)
            # Crisp WHITE kimono collar at neckline
            dr.polygon([
                (shoulder[0] - 4, shoulder[1] - 4),
                (shoulder[0] + 9, shoulder[1] + 2),
                (shoulder[0] + 4, shoulder[1] + 15),
                (shoulder[0] - 6, shoulder[1] + 9),
            ], fill=(*PAL["white"], 255))

            # 7) Pumping arms (rear holding katana grip; front bent forward!)
            dr.line([(shoulder[0] - 4, shoulder[1] + 5), grip], fill=(42, 36, 68, 255), width=8)
            elbow_f = (shoulder[0] + 16, shoulder[1] + 18)
            hand_f = (shoulder[0] + 24, shoulder[1] + 8 - st * 4)
            dr.line([shoulder, elbow_f, hand_f], fill=(56, 48, 86, 255), width=9)
            dr.line([elbow_f, hand_f], fill=(*PAL["gold"], 255), width=3)
            dr.ellipse([hand_f[0] - 4, hand_f[1] - 4, hand_f[0] + 4, hand_f[1] + 4], fill=(255, 198, 154, 255))

            # 8) Rounded Head + Apricot face profile + Bright YELLOW signature hairband!
            dr.rectangle([head[0] - 3, head[1] + 7, head[0] + 5, head[1] + 16], fill=(255, 198, 154, 255))
            dr.ellipse([head[0] - 12, head[1] - 12, head[0] + 12, head[1] + 12], fill=(26, 22, 44, 255))
            dr.pieslice([head[0] - 8, head[1] - 9, head[0] + 12, head[1] + 11], start=-38, end=70, fill=(255, 200, 154, 255))
            dr.pieslice([head[0] - 12, head[1] - 13, head[0] + 11, head[1] + 5], start=172, end=352, fill=(28, 24, 48, 255))
            # Yellow hairband across forehead + small flutter tail!
            dr.line([(head[0] - 12, head[1] - 2), (head[0] + 10, head[1] - 4)], fill=(255, 228, 48, 255), width=5)
            dr.line([(head[0] - 12, head[1] - 1), (head[0] - 22, head[1] + 3 + st * 2)], fill=(255, 228, 48, 255), width=3)

        img, dr = _new_rgba()
        p_dash = ((f + 2) / 28.0) % 1.0
        zx = E.lerp(12.0, 92.0, p_dash)
        py_foot = _sy(32.8)
        # Subtle separated speed afterimage trailing cleanly behind
        if p_dash > 0.16:
            gx = E.lerp(12.0, 92.0, p_dash - 0.14)
            _draw_prison_runner(_sx(gx), py_foot, f * 0.85 - 1.5, ghost=True, ghost_col=PAL["cyan"], alpha=48)
        _draw_prison_runner(_sx(zx), py_foot, f * 0.85, ghost=False)

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.22,
            glow_thresh=0.60,
            glow_scale=0.58,
            bg_mix=0.28,
        )

        # 6. Heavy Solid Foreground Vertical Steel Prison Bars framing Left & Right (+ 2 thin mid bars Zero zips BEHIND!)
        bar_xs = [
            (3, 2, beam_l),
            (9, 2, beam_l),
            (15, 2, beam_l),
            (21, 2, beam_l * 0.85),
            (34, 1, beam_l * 0.55),
            (69, 1, beam_r * 0.55),
            (81, 2, beam_r * 0.85),
            (87, 2, beam_r),
            (93, 2, beam_r),
            (99, 2, beam_r),
        ]
        for y_bar in (19, 29):
            for x_w0, x_w1, lit_b in ((0, 24, beam_l), (79, COLS - 1, beam_r)):
                bc = E.lerp_rgb(PAL["steel_light"], PAL["red_neon"], 0.14 + 0.48 * lit_b)
                c.fill_rect(x_w0, y_bar, x_w1, y_bar, ch="=", fg=bc, bg=(18, 16, 26), glow=0.12 * lit_b)

        for bx, bw, lit_b in bar_xs:
            hilite = E.lerp_rgb(PAL["silver"], PAL["red_neon"], 0.10 + 0.55 * lit_b)
            shade = E.lerp_rgb(PAL["steel"], (96, 18, 28), 0.18 + 0.50 * lit_b)
            for yy in range(10, 34):
                if bw == 2:
                    c.set_cell(bx, yy, "[", hilite, bg=(12, 10, 18), glow=0.10 * lit_b)
                    c.set_cell(bx + 1, yy, "#" if yy in (19, 29) else "|", shade, bg=(10, 8, 16), glow=0.04)
                else:
                    c.set_cell(bx, yy, "|", E.scale_rgb(hilite, 0.85), glow=0.10 * lit_b)

        # 7. Sparks Showering Downward (catwalk junction box + brief clean katana spark burst BELOW Zero's blade!)
        for sp in overhead_sparks:
            ts = (u * 2.0 * sp["spd"] + sp["phase"]) % 1.0
            sx_s = 34.0 + sp["vx"] * ts
            sy_s = 10.0 + (ts ** 1.65) * 23.0
            fade = 1.0 - ts * 0.65
            ix, iy = int(round(sx_s)), int(round(sy_s))
            if 0 <= ix < COLS and 10 <= iy <= 33:
                c.set_cell(ix, iy, sp["ch"], E.lerp_rgb(PAL["orange"], PAL["white"], fade), glow=0.58 * fade)

        # Katana clipping bar x=34 or bar x=69 — tight directional shower trailing behind blade, NOT blocking Zero!
        if 7 <= f <= 10 or 19 <= f <= 22:
            scx = 34.0 if f <= 10 else 69.0
            p_sc = (f - (7 if f <= 10 else 19)) / 3.0
            s_rng = random.Random(f * 55 + 9)
            for _ in range(14):
                ang = s_rng.uniform(0.3, 2.7)  # Showering mostly downward-back
                dist = s_rng.uniform(1.0, 9.0 * (0.4 + p_sc))
                px = int(round(scx + math.cos(ang) * dist))
                py = int(round(27.5 + abs(math.sin(ang)) * dist * 0.55))
                if 0 <= px < COLS and 10 <= py <= 33:
                    col_k = s_rng.choice([PAL["white"], PAL["gold"], PAL["amber"]])
                    c.set_cell(px, py, s_rng.choice(["*", "'", "/"]), col_k, glow=0.65)

        # Concrete drainage floor & crimson puddle reflections
        for x in range(COLS):
            c.set_cell(x, 33, "=", E.lerp_rgb(PAL["steel"], PAL["crimson"], 0.25 + 0.4 * front_flash), bg=(14, 10, 18), glow=0.10)
            if x % 4 in (0, 1):
                c.set_cell(x, 34, "#", (26, 20, 34), bg=(10, 8, 16))
            else:
                c.set_cell(x, 34, ".", E.lerp_rgb((42, 16, 28), PAL["red_neon"], 0.35 + 0.35 * front_flash), bg=(12, 6, 16), glow=0.20)

        # 8. VHS HUD
        c.add_vhs_hud(f, mode="REC", tape_label="PRISON // SECTOR 04", accent=PAL["red_neon"] if flash_on else PAL["amber"], rec_color=PAL["red_neon"])

        if f == 14:
            keyframe_canvas = c.copy()

        frames.append(
            E.render_canvas(
                c,
                font_size=FONT_SIZE,
                scanlines=0.15,
                bloom_strength=0.56,
                bloom_radius=7.5,
                chromatic=1 if (f in (13, 14, 20)) else 0,
                vignette=0.28,
                vhs_tear=0.06 if f in (14, 21) else 0.0,
                frame_seed=f + 400,
                tint_rgb=PAL["red_neon"],
                tint_alpha=0.04 if flash_on else 0.0,
            )
        )

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        "High-tension prison escape lockdown: rotating red emergency siren sweeping crimson cones across heavy steel bars, overhead grated catwalk, crisp flashing LOCKDOWN/BREACH strip, billowing white steam pipe bursts, welding sparks, and Zero darting behind the bars.",
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=112,
        tags=["prison", "factory", "lockdown", "siren", "steam", "zero"],
    )


# ===========================================================================
# QA Strip Generator (4 rows x 3 keyframes per piece)
# ===========================================================================
def build_qa_strip(results: Sequence[dict]) -> str:
    qa_dir = os.path.join(ROOT, "_qa")
    os.makedirs(qa_dir, exist_ok=True)
    out_path = os.path.join(qa_dir, "pack_05.png")

    pick_map = {
        "17_club_neon_electrohead": [0, 10, 24],
        "18_highway_motorcycle": [0, 7, 20],
        "19_chinatown_dragon_lanterns": [0, 8, 22],
        "20_factory_and_prison": [4, 14, 21],
    }

    thumb_w, thumb_h = 416, 285
    pad = 12
    label_h = 22
    sheet_w = pad + 3 * (thumb_w + pad)
    sheet_h = pad + len(results) * (thumb_h + label_h + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 6, 16))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    for row_i, meta in enumerate(results):
        pid = meta["id"]
        gif_path = os.path.join(ROOT, meta["gif"])
        im = Image.open(gif_path)
        idxs = pick_map[pid]
        y_row = pad + row_i * (thumb_h + label_h + pad)
        for col_i, fi in enumerate(idxs):
            im.seek(fi)
            frame_rgb = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            x_col = pad + col_i * (thumb_w + pad)
            draw.text((x_col + 2, y_row), f"{pid}  [frame {fi}/{meta['frames']-1}]", fill=(0, 240, 255), font=font)
            sheet.paste(frame_rgb, (x_col, y_row + label_h))
            draw.rectangle([x_col, y_row + label_h, x_col + thumb_w, y_row + label_h + thumb_h], outline=(72, 84, 112), width=1)

    sheet.save(out_path)
    return out_path


def main() -> None:
    print(f"Building Pack 5 ({COLS}x{ROWS} chars, FONT_SIZE={FONT_SIZE}, ASP={ASP:.3f}, raster={W_PX}x{H_PX})")
    import json
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    all_specs = [
        ("17", "17_club_neon_electrohead", build_club_neon),
        ("18", "18_highway_motorcycle", build_highway_motorcycle),
        ("19", "19_chinatown_dragon_lanterns", build_chinatown_lanterns),
        ("20", "20_factory_and_prison", build_factory_prison),
    ]
    results = []
    for short, pid, fn in all_specs:
        if only is not None and short not in only and pid not in only:
            meta_path = os.path.join(ROOT, "meta", f"{pid}.json")
            with open(meta_path, encoding="utf-8") as mf:
                meta = json.load(mf)
            results.append(meta)
            print(f"  [SKIP] {meta['id']} (kept existing)")
            continue
        meta = fn()
        results.append(meta)
        print(
            f"  [OK] {meta['id']} | {meta['frames']}f | {meta['duration_total_ms']}ms | "
            f"{meta['width']}x{meta['height']} | {meta['size_kb']} KB"
        )
    qa_path = build_qa_strip(results)
    print(f"QA strip written to: {qa_path}")


if __name__ == "__main__":
    main()
