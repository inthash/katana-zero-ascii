"""
Builds the standalone Katana ZERO ASCII Gallery (index.html), CONTACT_SHEET.png,
manifest.json, and README.md from all exported metadata in meta/*.json.
Embeds raw ASCII text directly in index.html so file:// browsing has zero CORS issues.
"""
from __future__ import annotations

import html
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"d:\New\katana_zero_ascii")
META_DIR = ROOT / "meta"
GALLERY_DIR = ROOT / "gallery"
OUT_HTML = GALLERY_DIR / "index.html"
OUT_SHEET = ROOT / "CONTACT_SHEET.png"
OUT_MANIFEST = ROOT / "manifest.json"
OUT_README = ROOT / "README.md"


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_contact_sheet(items: list[dict]) -> None:
    if not items:
        return
    cols = 4
    rows = (len(items) + cols - 1) // cols
    tw, th = 416, 285
    pad = 16
    cap_h = 34
    sheet_w = pad + cols * (tw + pad)
    sheet_h = 74 + rows * (th + cap_h + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 5, 18))
    dr = ImageDraw.Draw(sheet)
    f_title = load_font(28)
    f_cap = load_font(14)

    dr.text((pad, 18), "KATANA ZERO // ASCII CRT GIF COLLECTION", fill=(0, 240, 255), font=f_title)
    dr.text((sheet_w - 300, 26), f"{len(items)} ANIMATED TAPES  //  832x570", fill=(255, 36, 142), font=f_cap)

    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        x = pad + c * (tw + pad)
        y = 74 + r * (th + cap_h + pad)
        gif_path = ROOT / item["gif"]
        if gif_path.exists():
            with Image.open(gif_path) as im:
                # Pick a dramatic peak frame (override transition frames for iconic thumbnails)
                n_frames = getattr(im, "n_frames", 1)
                frac_map = {
                    "24_yes_that_should_work": 0.88,
                    "03_vhs_rewind": 0.88,
                    "01_title_screen": 0.54,
                    "05_subject_zero_slash": 0.39,
                    "06_fifteen_dragon_dash": 0.61,
                    "10_headhunter_laser": 0.54,
                }
                frac = frac_map.get(item["id"], 0.55)
                pick = min(n_frames - 1, max(0, int(n_frames * frac)))
                im.seek(pick)
                frame = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                sheet.paste(frame, (x, y))
        dr.rectangle([x - 1, y - 1, x + tw, y + th], outline=(0, 240, 255), width=1)
        dr.rectangle([x, y + th, x + tw, y + th + cap_h - 4], fill=(16, 10, 32))
        label = f"{idx+1:02d}  {item['title']}"
        if len(label) > 46:
            label = label[:43] + "..."
        dr.text((x + 8, y + th + 6), label, fill=(240, 245, 255), font=f_cap)

    sheet.save(OUT_SHEET)
    print(f"Saved {OUT_SHEET} ({sheet.size})")


def build_html(items: list[dict]) -> None:
    GALLERY_DIR.mkdir(parents=True, exist_ok=True)
    categories = ["ALL"] + sorted(list({it["category"] for it in items}))
    payload = []
    for idx, it in enumerate(items, 1):
        txt_path = ROOT / it["ascii"]
        raw_ascii = txt_path.read_text(encoding="utf-8") if txt_path.exists() else ""
        payload.append({
            **it,
            "num": f"{idx:02d}",
            "gif_rel": "../" + it["gif"].replace("\\", "/"),
            "ascii_rel": "../" + it["ascii"].replace("\\", "/"),
            "raw_ascii": raw_ascii,
        })

    data_json = json.dumps(payload, ensure_ascii=True).replace("</", "<\\/")
    tabs_html = "\n".join(
        f'<button class="tab{" active" if i == 0 else ""}" data-cat="{html.escape(cat)}">{html.escape(cat)}</button>'
        for i, cat in enumerate(categories)
    )
    total_kb = sum(float(it.get("size_kb", 0)) for it in items)
    total_frames = sum(int(it.get("frames", 0)) for it in items)

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Katana ZERO // ASCII CRT GIF Archive</title>
<style>
  :root {{
    --bg: #06040e;
    --panel: #0e0920;
    --panel-2: #140c2b;
    --cyan: #00f0ff;
    --magenta: #ff248e;
    --gold: #ffd040;
    --crimson: #ff3044;
    --ink: #ecf2ff;
    --muted: #8b93b8;
    --border: rgba(0,240,255,0.28);
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0;
    background: radial-gradient(circle at 20% 0%, #1c0834 0%, var(--bg) 48%, #04020a 100%);
    color: var(--ink);
    font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
    min-height: 100vh;
  }}
  body::after {{
    content: "";
    position: fixed; inset: 0; pointer-events: none; z-index: 999;
    background: repeating-linear-gradient(
      to bottom,
      rgba(255,255,255,0.0) 0px,
      rgba(255,255,255,0.0) 2px,
      rgba(0,0,0,0.16) 3px
    );
    opacity: 0.45;
  }}
  header {{
    max-width: 1480px; margin: 0 auto; padding: 34px 28px 18px;
    border-bottom: 1px solid var(--border);
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 18px;
  }}
  .brand h1 {{
    margin: 0; font-size: clamp(1.8rem, 3.4vw, 2.9rem); letter-spacing: 0.08em;
    color: #fff;
    text-shadow: 0 0 12px rgba(0,240,255,0.65), 3px 0 0 rgba(255,36,142,0.75);
  }}
  .brand h1 span {{
    color: var(--magenta);
    text-shadow: 0 0 14px rgba(255,36,142,0.85), -2px 0 0 rgba(0,240,255,0.75);
  }}
  .brand p {{
    margin: 8px 0 0; color: var(--cyan); font-size: 0.88rem; letter-spacing: 0.14em;
    text-transform: uppercase;
  }}
  .stats {{
    display: flex; gap: 14px; flex-wrap: wrap; font-size: 0.8rem; color: var(--muted);
  }}
  .stat {{
    background: rgba(20,12,43,0.85); border: 1px solid rgba(255,36,142,0.4);
    padding: 8px 12px; letter-spacing: 0.08em;
  }}
  .stat strong {{ color: var(--gold); }}
  nav.tabs {{
    max-width: 1480px; margin: 18px auto 0; padding: 0 28px;
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  }}
  .tab {{
    background: var(--panel); color: var(--muted);
    border: 1px solid rgba(139,147,184,0.28);
    padding: 7px 14px; cursor: pointer; font: inherit; font-size: 0.8rem;
    letter-spacing: 0.08em; text-transform: uppercase; transition: all .15s ease;
  }}
  .tab:hover {{ color: #fff; border-color: var(--cyan); }}
  .tab.active {{
    color: #06040e; background: var(--cyan); border-color: var(--cyan);
    font-weight: bold; box-shadow: 0 0 16px rgba(0,240,255,0.55);
  }}
  .search-wrap {{ margin-left: auto; }}
  #search {{
    background: var(--panel); color: #fff; border: 1px solid var(--border);
    padding: 7px 12px; font: inherit; font-size: 0.82rem; width: 220px; outline: none;
  }}
  #search:focus {{ border-color: var(--magenta); box-shadow: 0 0 10px rgba(255,36,142,0.4); }}
  main {{
    max-width: 1480px; margin: 22px auto 64px; padding: 0 28px;
    display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px;
  }}
  .card {{
    background: var(--panel); border: 1px solid rgba(0,240,255,0.24);
    overflow: hidden; cursor: pointer; position: relative;
    transition: transform .16s ease, border-color .16s ease, box-shadow .16s ease;
    display: flex; flex-direction: column;
  }}
  .card:hover {{
    transform: translateY(-4px); border-color: var(--magenta);
    box-shadow: 0 0 24px rgba(255,36,142,0.28), 0 0 12px rgba(0,240,255,0.25);
  }}
  .thumb-box {{
    background: #04020a; position: relative; aspect-ratio: 832 / 570; overflow: hidden;
    border-bottom: 1px solid rgba(0,240,255,0.18);
  }}
  .thumb-box img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .tape-badge {{
    position: absolute; top: 8px; left: 8px;
    background: rgba(6,4,14,0.86); border: 1px solid var(--cyan);
    color: var(--cyan); font-size: 0.7rem; padding: 2px 7px; letter-spacing: 0.1em;
  }}
  .cat-badge {{
    position: absolute; top: 8px; right: 8px;
    background: rgba(255,36,142,0.18); border: 1px solid rgba(255,36,142,0.65);
    color: #ffd6ea; font-size: 0.66rem; padding: 2px 6px; letter-spacing: 0.06em; text-transform: uppercase;
  }}
  .meta {{ padding: 12px 14px 14px; display: flex; flex-direction: column; gap: 6px; flex: 1; }}
  .meta h3 {{ margin: 0; font-size: 0.94rem; color: #fff; line-height: 1.3; }}
  .meta p {{ margin: 0; font-size: 0.76rem; color: var(--muted); line-height: 1.45; flex: 1; }}
  .meta-row {{
    display: flex; justify-content: space-between; font-size: 0.7rem;
    color: var(--gold); border-top: 1px dashed rgba(255,255,255,0.12); padding-top: 7px; margin-top: 4px;
  }}
  .modal-back {{
    position: fixed; inset: 0; background: rgba(4,2,10,0.92); backdrop-filter: blur(6px);
    display: none; align-items: center; justify-content: center; z-index: 1000; padding: 20px;
  }}
  .modal-back.open {{ display: flex; }}
  .modal {{
    width: min(1060px, 100%); max-height: 94vh; overflow: auto;
    background: var(--panel-2); border: 1px solid var(--cyan);
    box-shadow: 0 0 40px rgba(0,240,255,0.28), 0 0 18px rgba(255,36,142,0.28);
    padding: 18px 20px 22px;
  }}
  .modal-head {{
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
    border-bottom: 1px solid rgba(255,255,255,0.14); padding-bottom: 12px; margin-bottom: 14px;
  }}
  .modal-head h2 {{ margin: 0; font-size: 1.15rem; color: #fff; }}
  .modal-head .sub {{ font-size: 0.75rem; color: var(--cyan); margin-top: 3px; }}
  .btn {{
    background: var(--panel); color: var(--ink); border: 1px solid var(--cyan);
    padding: 6px 12px; font: inherit; font-size: 0.78rem; cursor: pointer;
    text-decoration: none; display: inline-flex; align-items: center; gap: 6px;
  }}
  .btn:hover {{ background: var(--cyan); color: #06040e; font-weight: bold; }}
  .btn.pink {{ border-color: var(--magenta); }}
  .btn.pink:hover {{ background: var(--magenta); color: #fff; }}
  .view-tabs {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; align-items: center; }}
  .stage-img {{ width: 100%; border: 1px solid rgba(255,36,142,0.45); display: block; background: #000; }}
  pre.ascii-dump {{
    display: none; margin: 0; padding: 14px; background: #04020a;
    border: 1px solid rgba(0,240,255,0.45); color: #9ff7ff;
    font-size: 10.5px; line-height: 1.18; overflow-x: auto; white-space: pre;
  }}
  .modal-desc {{ margin: 12px 0 0; font-size: 0.82rem; color: #cbd4f2; line-height: 1.5; }}
  .nav-arrows {{ display: flex; justify-content: space-between; margin-top: 14px; }}
  .empty {{ grid-column: 1 / -1; text-align: center; padding: 60px 20px; color: var(--muted); }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>KATANA <span>ZERO</span> // ASCII ARCHIVE</h1>
    <p>&gt; PLAY &nbsp;//&nbsp; NEW MECCA VHS TELEMETRY &nbsp;//&nbsp; PURE ASCII CRT GIFs</p>
  </div>
  <div class="stats">
    <div class="stat">TAPES: <strong>{len(items)}</strong></div>
    <div class="stat">FRAMES: <strong>{total_frames}</strong></div>
    <div class="stat">RESOLUTION: <strong>832&times;570</strong></div>
    <div class="stat">TOTAL: <strong>{total_kb/1024:.1f} MB</strong></div>
  </div>
</header>
<nav class="tabs">
  {tabs_html}
  <div class="search-wrap"><input id="search" placeholder="Search tapes, bosses, swords..." /></div>
</nav>
<main id="grid"></main>

<div class="modal-back" id="modalBack">
  <div class="modal">
    <div class="modal-head">
      <div>
        <h2 id="mTitle"></h2>
        <div class="sub" id="mSub"></div>
      </div>
      <div style="display:flex;gap:8px;">
        <a class="btn pink" id="mDownload" download>DOWNLOAD GIF</a>
        <button class="btn" id="mClose">ESC [X]</button>
      </div>
    </div>
    <div class="view-tabs">
      <button class="btn" id="vGif">&gt; ANIMATED GIF</button>
      <button class="btn" id="vAscii"># RAW ASCII (.TXT)</button>
      <button class="btn pink" id="vCopy" style="display:none;">COPY ASCII</button>
    </div>
    <img id="mImg" class="stage-img" alt=""/>
    <pre id="mAscii" class="ascii-dump"></pre>
    <p id="mDesc" class="modal-desc"></p>
    <div class="nav-arrows">
      <button class="btn" id="mPrev">&lt;&lt; PREV TAPE</button>
      <button class="btn" id="mNext">NEXT TAPE &gt;&gt;</button>
    </div>
  </div>
</div>

<script>
const ITEMS = {data_json};
let activeCat = "ALL";
let filtered = [...ITEMS];
let currentIdx = 0;

const grid = document.getElementById("grid");
const search = document.getElementById("search");
const modalBack = document.getElementById("modalBack");
const mImg = document.getElementById("mImg");
const mAscii = document.getElementById("mAscii");
const vCopy = document.getElementById("vCopy");

function renderGrid() {{
  const q = search.value.trim().toLowerCase();
  filtered = ITEMS.filter(it => {{
    if (activeCat !== "ALL" && it.category !== activeCat) return false;
    if (!q) return true;
    const hay = (it.title + " " + it.description + " " + it.category + " " + (it.tags||[]).join(" ")).toLowerCase();
    return hay.includes(q);
  }});
  if (!filtered.length) {{
    grid.innerHTML = '<div class="empty">NO MATCHING TAPES FOUND.</div>';
    return;
  }}
  grid.innerHTML = filtered.map((it, i) => `
    <article class="card" data-i="${{i}}">
      <div class="thumb-box">
        <img src="${{it.gif_rel}}" alt="${{it.title}}" loading="lazy"/>
        <span class="tape-badge">TAPE ${{it.num}}</span>
        <span class="cat-badge">${{it.category}}</span>
      </div>
      <div class="meta">
        <h3>${{it.title}}</h3>
        <p>${{it.description}}</p>
        <div class="meta-row">
          <span>${{it.frames}}f &bull; ${{(it.duration_total_ms/1000).toFixed(1)}}s</span>
          <span>${{it.size_kb}} KB</span>
        </div>
      </div>
    </article>
  `).join("");
  grid.querySelectorAll(".card").forEach(el => {{
    el.addEventListener("click", () => openModal(Number(el.dataset.i)));
  }});
}}

function showMode(mode) {{
  if (mode === "ascii") {{
    mImg.style.display = "none";
    mAscii.style.display = "block";
    vCopy.style.display = "inline-flex";
  }} else {{
    mImg.style.display = "block";
    mAscii.style.display = "none";
    vCopy.style.display = "none";
  }}
}}

function openModal(idx) {{
  currentIdx = (idx + filtered.length) % filtered.length;
  const it = filtered[currentIdx];
  document.getElementById("mTitle").textContent = `TAPE ${{it.num}} // ${{it.title}}`;
  document.getElementById("mSub").textContent = `${{it.category.toUpperCase()}}  |  ${{it.cols}}x${{it.rows}} ASCII  |  ${{it.frames}} FRAMES  |  ${{(it.duration_total_ms/1000).toFixed(2)}}s  |  ${{it.size_kb}} KB`;
  document.getElementById("mDesc").textContent = it.description;
  mImg.src = it.gif_rel;
  mAscii.textContent = it.raw_ascii;
  document.getElementById("mDownload").href = it.gif_rel;
  document.getElementById("mDownload").setAttribute("download", it.id + ".gif");
  showMode("gif");
  modalBack.classList.add("open");
}}

document.querySelectorAll(".tab").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeCat = btn.dataset.cat;
    renderGrid();
  }});
}});
search.addEventListener("input", renderGrid);
document.getElementById("mClose").addEventListener("click", () => modalBack.classList.remove("open"));
modalBack.addEventListener("click", e => {{ if (e.target === modalBack) modalBack.classList.remove("open"); }});
document.getElementById("vGif").addEventListener("click", () => showMode("gif"));
document.getElementById("vAscii").addEventListener("click", () => showMode("ascii"));
document.getElementById("mPrev").addEventListener("click", () => openModal(currentIdx - 1));
document.getElementById("mNext").addEventListener("click", () => openModal(currentIdx + 1));
vCopy.addEventListener("click", async () => {{
  const text = mAscii.textContent;
  try {{ await navigator.clipboard.writeText(text); vCopy.textContent = "COPIED!"; }}
  catch {{ vCopy.textContent = "SELECT & COPY"; }}
  setTimeout(() => vCopy.textContent = "COPY ASCII", 1400);
}});
document.addEventListener("keydown", e => {{
  if (!modalBack.classList.contains("open")) return;
  if (e.key === "Escape") modalBack.classList.remove("open");
  if (e.key === "ArrowLeft") openModal(currentIdx - 1);
  if (e.key === "ArrowRight") openModal(currentIdx + 1);
}});
renderGrid();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"Saved {OUT_HTML} ({len(items)} items)")


def build_readme(items: list[dict]) -> None:
    lines = [
        "# Katana ZERO — Animated ASCII CRT GIF Collection",
        "",
        "![Katana ZERO ASCII CRT GIF Collection](CONTACT_SHEET.png)",
        "",
        f"A complete collection of **{len(items)} animated ASCII art GIFs** (`832×570`, `104×38` pure printable ASCII cells with CRT scanlines, phosphor bloom, and VHS styling) covering *Katana ZERO* characters, bosses, iconic levels, nightmares, Chronos mechanics, and all 5 secret swords — **including the full Python source code and a step-by-step tutorial**.",
        "",
        "## Quick Links",
        "- **Interactive Gallery**: Open [`gallery/index.html`](gallery/index.html) locally in any browser (filter by category, inspect full GIFs, view & copy raw `.txt` ASCII frames).",
        "- **Learn How It Works**: [`TUTORIAL.md`](TUTORIAL.md) — full step-by-step guide + 40-line minimal example.",
        "- **Core Renderer (Python)**: [`engine.py`](engine.py)",
        "- **Animation Packs (Python)**: [`packs/`](packs/) (6 generator scripts, 4 GIFs each)",
        "- **Gallery Builder (Python)**: [`build_gallery.py`](build_gallery.py)",
        "",
        "## Run It Yourself",
        "```bash",
        "pip install -r requirements.txt",
        "python packs/pack_01_title_and_vhs.py   # regenerate any pack",
        "python build_gallery.py                 # rebuild CONTACT_SHEET.png, gallery/index.html & README.md",
        "```",
        "",
        "## Complete Collection (24 Animated Tapes)",
        "",
        "| # | Title | Category | Frames | Duration | Size | GIF | ASCII |",
        "|---:|---|---|---:|---:|---:|---|---|",
    ]
    for i, it in enumerate(items, 1):
        lines.append(
            f"| {i:02d} | {it['title']} | {it['category']} | {it['frames']} | {it['duration_total_ms']/1000:.2f}s | {it['size_kb']} KB | [`{it['id']}.gif`]({it['gif']}) | [`{it['id']}.txt`]({it['ascii']}) |"
        )
    lines.append("")
    lines.append("---")
    lines.append("*Fan-made tribute art inspired by Katana ZERO (Askiisoft). Built with Python, NumPy, and Pillow.*")
    lines.append("")
    OUT_README.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved {OUT_README}")


def main() -> None:
    metas = []
    for p in sorted(META_DIR.glob("*.json")):
        metas.append(json.loads(p.read_text(encoding="utf-8")))
    metas.sort(key=lambda x: x["id"])
    OUT_MANIFEST.write_text(json.dumps(metas, indent=2), encoding="utf-8")
    build_contact_sheet(metas)
    build_html(metas)
    build_readme(metas)
    print(f"DONE: {len(metas)} pieces indexed.")


if __name__ == "__main__":
    main()
