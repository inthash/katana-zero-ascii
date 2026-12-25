# How to Make *Katana ZERO*-Style Animated ASCII CRT GIFs in Python

A hands-on beginner-to-intermediate guide explaining **exactly how this repository works** — and how you can build your own glowing neon ASCII GIFs from scratch using Python.

---

## 1. Tech Stack

Everything in this repository is built with **Python 3** and just **two libraries**:

| Tool | Role |
|---|---|
| **Python 3.10+** | Animation logic, math, procedural particles, timing |
| **NumPy** | Fast 2D arrays holding ASCII characters, RGB colors, and glow intensity |
| **Pillow (`PIL`)** | Rendering crisp monospace glyphs (`consolab.ttf`), drawing supersampled silhouettes, Gaussian phosphor bloom, and exporting animated GIFs |

Optional (for browsing): plain **HTML / CSS / JS** in `gallery/index.html` (no framework, no server required).

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 2. The Core Mental Model (4-Stage Pipeline)

Every single GIF in `gifs/` follows the exact same 4-stage pipeline:

```text
[1] Paint a scene into a character grid (AsciiCanvas: 104 cols x 38 rows)
      ├── chars[row, col]  -> uint8 ASCII code (32..126, pure printable ASCII)
      ├── fg[row, col]     -> RGB text color
      ├── bg[row, col]     -> RGB cell background tint
      └── glow[row, col]   -> RGB additive bloom energy

[2] Rasterize the grid to a crisp CRT image (render_canvas)
      ├── Paint cell background blocks
      ├── Blur the glow buffer twice (wide + tight Gaussian) for neon phosphor bloom
      ├── Stamp razor-sharp monospace glyphs from cached bitmap masks
      └── Apply CRT post-FX: chromatic aberration, VHS tear, scanlines, vignette

[3] Quantize & save as a looping GIF (save_gif)
      ├── Quantize each frame cleanly with FASTOCTREE and dither=NONE
      │   (keeps tiny ASCII strokes crisp instead of noisy/muddy!)
      └── Use variable durations_ms per frame for snappy hit-stop game-feel

[4] Export .txt keyframe + .json metadata + gallery/index.html
```

---

## 3. The Secret Trick That Makes Silhouettes Look Iconic

Monospace characters are roughly **twice as tall as they are wide**!
In this repo (`Consolas Bold`, `font_size=15`), each rendered cell is **8×15 pixels**:

```python
ASP = E.cell_aspect(15, True)   # 15 / 8 = 1.875
```

If you draw a circle directly in character coordinates `(x, y)`, it stretches into a tall oval.
Instead, we use a **true-proportion supersampled RGBA buffer**:

```python
COLS, ROWS = 104, 38
W_PX, H_PX = COLS * 4, int(round(ROWS * 4 * ASP))  # 416 x 285 square pixels!
```

1. Draw normal square-aspect shapes (heads, kimonos, katana blades, visors, masks, motorcycles) on `Image.new("RGBA", (416, 285), (0,0,0,0))` using Pillow's `ImageDraw`.
2. Call `canvas.composite_raster_ascii(img, ...)`:
   - Resizes `416×285` cleanly down to `104×38`.
   - Computes **Sobel edge gradients** (`gx`, `gy`) so silhouette outlines automatically turn into crisp directional ASCII strokes: `-`, `|`, `/`, `\`.
   - Maps interior brightness to a pure ASCII shading ramp (` .:-=+*#%@`).
   - Preserves original RGB colors and automatically adds neon `glow` to bright pixels!

---

## 4. Minimal Working Example (~40 Lines)

Save this as `my_first_ascii_gif.py` inside `d:\New\katana_zero_ascii` and run `python my_first_ascii_gif.py`:

```python
import math
from PIL import Image, ImageDraw
import engine as E

COLS, ROWS, FONT_SIZE = 104, 38, 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX, H_PX = COLS * 4, int(round(ROWS * 4 * ASP))  # 416 x 285

frames = []
durs = []
n_frames = 24

for i in range(n_frames):
    t = i / n_frames
    c = E.AsciiCanvas(COLS, ROWS, bg=E.PAL["void"], aspect=ASP)

    # 1. Background gradient + rain + glowing backlight
    c.fill_gradient_v((10, 4, 24), (26, 8, 42))
    c.add_rain(i, count=70, color=E.PAL["cyan_soft"], wind=0.35, speed=2.2)
    c.add_glow_radial(52, 18, 28, E.PAL["magenta"], strength=0.45, tint_bg=0.22)

    # 2. Draw a square-aspect glowing circle/emblem on Pillow & convert to ASCII
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    r = 62 + int(8 * math.sin(t * math.tau))
    cx, cy = W_PX // 2, H_PX // 2
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 240, 255, 255), width=8)
    dr.polygon([(cx - 10, cy + 50), (cx + 12, cy - 55), (cx + 24, cy - 48), (cx - 2, cy + 54)],
               fill=(255, 240, 255, 255))
    c.composite_raster_ascii(img, ramp=E.RAMP_SIMPLE, edge_chars=True, bg_mix=0.25)

    # 3. Animated Katana slash arc across the middle
    prog = min(1.0, max(0.0, (t - 0.25) / 0.30))
    tail = min(1.0, max(0.0, (t - 0.42) / 0.30))
    if prog > tail:
        c.draw_bezier_slash((16, 26), (52, 15), (88, 10),
                            E.PAL["crimson"], E.PAL["white"],
                            max_width=2.0, progress=prog, tail=tail, glow=0.95)

    # 4. Crisp HUD & title
    c.put_text_center(32, "MY FIRST KATANA ZERO ASCII GIF", E.PAL["gold"], glow=0.35)
    c.add_vhs_hud(i, "PLAY", "DEMO // NEW MECCA")

    # 5. CRT render with phosphor bloom, scanlines & chromatic hit-stop flash
    is_hit = 0.42 <= t <= 0.50
    im = E.render_canvas(
        c,
        font_size=FONT_SIZE,
        scanlines=0.14,
        bloom_strength=0.72 if not is_hit else 0.95,
        chromatic=3 if is_hit else 1,
        vignette=0.28,
        frame_seed=i,
    )
    frames.append(im)
    durs.append(140 if is_hit else 75)  # Snappy hit-stop freeze!

E.save_gif(frames, "my_first_ascii.gif", durations_ms=durs, colors=160)
print("Saved my_first_ascii.gif")
```

---

## 5. Key Techniques for *Katana ZERO* Game-Feel

1. **Variable frame timing (`durations_ms`)**:
   - Fast motion frames: `50–70 ms`
   - Anticipation hold: `100–130 ms`
   - **Hit-stop freeze on sword impact**: `140–220 ms` + `chromatic=3` + bright radial flash!
2. **Color contrast recipe**:
   - Keep backgrounds dark (`void`, `night`, `plum_dark`, `slate_dark`) so neon accents (`cyan`, `magenta`, `crimson`, `gold`) pop immediately.
   - Rim-light dark characters (e.g., Zero's black kimono) with thin cyan/gold outlines.
3. **Keeping GIF file sizes lean (under ~2.5 MB)**:
   - Avoid heavy per-pixel random `grain` (it ruins GIF LZW compression and doubles file sizes!).
   - Use `colors=160` (or `96`–`128` for busy scenes) with `dither=Image.Dither.NONE`.
   - Use crisp horizontal glitch bands (`vhs_tear`) instead of full-frame static noise.
4. **Always inspect a QA contact sheet**:
   Render 3 keyframes per GIF side-by-side in a PNG, look for clipped text, muddied bloom, or unreadable silhouettes, tune, and re-run.

---

## 6. Repository Map

```text
katana_zero_ascii/
├── engine.py                        # Shared ASCII canvas, drawing primitives & CRT GIF renderer
├── build_gallery.py                 # Builds CONTACT_SHEET.png, gallery/index.html & README.md
├── requirements.txt                 # Pillow + NumPy
├── TUTORIAL.md                      # This guide
├── packs/
│   ├── pack_01_title_and_vhs.py     # Title Screen, Chronos, VHS Rewind, Apartment
│   ├── pack_02_protagonists.py      # Zero, Fifteen, Little Girl & Dinos, Psychiatrist
│   ├── pack_03_bosses_and_foes.py   # V, Headhunter, Mr. Kissyface, Snow
│   ├── pack_04_hallucinations_and_secrets.py  # Comedy & Tragedy, Secret Boss, Leon, Cromag War
│   ├── pack_05_stages_and_action.py # Club Neon, Highway, Chinatown, Factory/Prison
│   └── pack_06_secret_swords_and_icons.py     # 5 Secret Swords, Chronos Vial, VHS Shelf, Victory
├── gifs/                            # 24 finished animated CRT ASCII GIFs (832x570)
├── ascii/                           # 24 raw pure-ASCII .txt keyframes (104x38)
├── meta/                            # 24 JSON metadata manifests
├── gallery/index.html               # Offline interactive VHS gallery + raw ASCII copy modal
└── CONTACT_SHEET.png                # 4x6 overview poster of all 24 pieces
```

To regenerate any single pack:

```bash
python packs/pack_01_title_and_vhs.py
python build_gallery.py
```

And to open the gallery, just double-click `gallery/index.html` in any browser!
