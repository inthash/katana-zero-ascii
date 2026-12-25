# Katana ZERO — Animated ASCII CRT GIF Collection

![Katana ZERO ASCII CRT GIF Collection](CONTACT_SHEET.png)

A complete collection of **24 animated ASCII art GIFs** (`832×570`, `104×38` pure printable ASCII cells with CRT scanlines, phosphor bloom, and VHS styling) covering *Katana ZERO* characters, bosses, iconic levels, nightmares, Chronos mechanics, and all 5 secret swords — **including the full Python source code and a step-by-step tutorial**.

## Quick Links
- **Interactive Gallery**: Open [`gallery/index.html`](gallery/index.html) locally in any browser (filter by category, inspect full GIFs, view & copy raw `.txt` ASCII frames).
- **Learn How It Works**: [`TUTORIAL.md`](TUTORIAL.md) — full step-by-step guide + 40-line minimal example.
- **Core Renderer (Python)**: [`engine.py`](engine.py)
- **Animation Packs (Python)**: [`packs/`](packs/) (6 generator scripts, 4 GIFs each)
- **Gallery Builder (Python)**: [`build_gallery.py`](build_gallery.py)

## Run It Yourself
```bash
pip install -r requirements.txt
python packs/pack_01_title_and_vhs.py   # regenerate any pack
python build_gallery.py                 # rebuild CONTACT_SHEET.png, gallery/index.html & README.md
```

## Complete Collection (24 Animated Tapes)

| # | Title | Category | Frames | Duration | Size | GIF | ASCII |
|---:|---|---|---:|---:|---:|---|---|
| 01 | Katana ZERO — Title Screen | Title & Chronos | 32 | 2.80s | 3305.2 KB | [`01_title_screen.gif`](gifs/01_title_screen.gif) | [`01_title_screen.txt`](ascii/01_title_screen.txt) |
| 02 | Chronos — Bullet Time | Title & Chronos | 30 | 2.60s | 1951.0 KB | [`02_chronos_bullet_time.gif`](gifs/02_chronos_bullet_time.gif) | [`02_chronos_bullet_time.txt`](ascii/02_chronos_bullet_time.txt) |
| 03 | VHS Rewind — No, That Won't Work | Title & Chronos | 32 | 2.81s | 1737.4 KB | [`03_vhs_rewind.gif`](gifs/03_vhs_rewind.gif) | [`03_vhs_rewind.txt`](ascii/03_vhs_rewind.txt) |
| 04 | Third District Apartment | Title & Chronos | 32 | 3.20s | 2525.1 KB | [`04_zero_apartment_rain.gif`](gifs/04_zero_apartment_rain.gif) | [`04_zero_apartment_rain.txt`](ascii/04_zero_apartment_rain.txt) |
| 05 | Subject Zero — Iaijutsu Dash | Characters | 32 | 2.53s | 2474.6 KB | [`05_subject_zero_slash.gif`](gifs/05_subject_zero_slash.gif) | [`05_subject_zero_slash.txt`](ascii/05_subject_zero_slash.txt) |
| 06 | Fifteen — The Dragon Dash | Characters | 32 | 2.45s | 1974.7 KB | [`06_fifteen_dragon_dash.gif`](gifs/06_fifteen_dragon_dash.gif) | [`06_fifteen_dragon_dash.txt`](ascii/06_fifteen_dragon_dash.txt) |
| 07 | The Little Girl — Behemoth & Leviathan | Characters | 30 | 3.00s | 1907.5 KB | [`07_little_girl_dinos.gif`](gifs/07_little_girl_dinos.gif) | [`07_little_girl_dinos.txt`](ascii/07_little_girl_dinos.txt) |
| 08 | The Psychiatrist — Session | Characters | 32 | 3.08s | 2294.6 KB | [`08_psychiatrist_office.gif`](gifs/08_psychiatrist_office.gif) | [`08_psychiatrist_office.txt`](ascii/08_psychiatrist_office.txt) |
| 09 | V — Limo & Purple Tracksuit | Bosses & Foes | 30 | 2.35s | 2390.9 KB | [`09_v_limo_chase.gif`](gifs/09_v_limo_chase.gif) | [`09_v_limo_chase.txt`](ascii/09_v_limo_chase.txt) |
| 10 | Headhunter — Bunker Showdown | Bosses & Foes | 32 | 2.54s | 1808.7 KB | [`10_headhunter_laser.gif`](gifs/10_headhunter_laser.gif) | [`10_headhunter_laser.txt`](ascii/10_headhunter_laser.txt) |
| 11 | Mr. Kissyface — Mansion Execution | Bosses & Foes | 32 | 2.69s | 2495.7 KB | [`11_mr_kissyface_axe.gif`](gifs/11_mr_kissyface_axe.gif) | [`11_mr_kissyface_axe.txt`](ascii/11_mr_kissyface_axe.txt) |
| 12 | Snow — Sakura Teleport | Bosses & Foes | 32 | 2.58s | 2017.2 KB | [`12_snow_petals.gif`](gifs/12_snow_petals.gif) | [`12_snow_petals.txt`](ascii/12_snow_petals.txt) |
| 13 | Comedy & Tragedy — The Masked Men | Nightmares & Lore | 32 | 2.95s | 2139.6 KB | [`13_comedy_and_tragedy.gif`](gifs/13_comedy_and_tragedy.gif) | [`13_comedy_and_tragedy.txt`](ascii/13_comedy_and_tragedy.txt) |
| 14 | Secret Boss — Chronos Withdrawal | Nightmares & Lore | 30 | 2.44s | 2469.7 KB | [`14_psychiatrist_boss_form.gif`](gifs/14_psychiatrist_boss_form.gif) | [`14_psychiatrist_boss_form.txt`](ascii/14_psychiatrist_boss_form.txt) |
| 15 | Leon von Alvensleben — Slaughterhouse | Nightmares & Lore | 32 | 2.79s | 2656.5 KB | [`15_leon_slaughterhouse.gif`](gifs/15_leon_slaughterhouse.gif) | [`15_leon_slaughterhouse.txt`](ascii/15_leon_slaughterhouse.txt) |
| 16 | Cromag War — Flashback Reel | Nightmares & Lore | 32 | 3.00s | 1874.2 KB | [`16_cromag_war_flashback.gif`](gifs/16_cromag_war_flashback.gif) | [`16_cromag_war_flashback.txt`](ascii/16_cromag_war_flashback.txt) |
| 17 | Club Neon — DJ Electrohead | Levels & Action | 32 | 2.37s | 2770.1 KB | [`17_club_neon_electrohead.gif`](gifs/17_club_neon_electrohead.gif) | [`17_club_neon_electrohead.txt`](ascii/17_club_neon_electrohead.txt) |
| 18 | Highway — Midnight Escape | Levels & Action | 30 | 2.10s | 2102.4 KB | [`18_highway_motorcycle.gif`](gifs/18_highway_motorcycle.gif) | [`18_highway_motorcycle.txt`](ascii/18_highway_motorcycle.txt) |
| 19 | Chinatown — Red Lanterns | Levels & Action | 32 | 3.02s | 2165.3 KB | [`19_chinatown_dragon_lanterns.gif`](gifs/19_chinatown_dragon_lanterns.gif) | [`19_chinatown_dragon_lanterns.txt`](ascii/19_chinatown_dragon_lanterns.txt) |
| 20 | Factory & Prison — Lockdown Alert | Levels & Action | 32 | 2.62s | 2458.2 KB | [`20_factory_and_prison.gif`](gifs/20_factory_and_prison.gif) | [`20_factory_and_prison.txt`](ascii/20_factory_and_prison.txt) |
| 21 | The 5 Secret Swords | Weapons & Icons | 35 | 3.50s | 2439.6 KB | [`21_katana_secret_swords.gif`](gifs/21_katana_secret_swords.gif) | [`21_katana_secret_swords.txt`](ascii/21_katana_secret_swords.txt) |
| 22 | Chronos — Vial & Pulse | Weapons & Icons | 32 | 2.71s | 2045.2 KB | [`22_chronos_syringe_vial.gif`](gifs/22_chronos_syringe_vial.gif) | [`22_chronos_syringe_vial.txt`](ascii/22_chronos_syringe_vial.txt) |
| 23 | Mission Tapes — VHS Shelf | Weapons & Icons | 32 | 2.98s | 2454.6 KB | [`23_vhs_tapes_stack.gif`](gifs/23_vhs_tapes_stack.gif) | [`23_vhs_tapes_stack.txt`](ascii/23_vhs_tapes_stack.txt) |
| 24 | Yes, That Should Work. | Weapons & Icons | 32 | 2.73s | 2246.0 KB | [`24_yes_that_should_work.gif`](gifs/24_yes_that_should_work.gif) | [`24_yes_that_should_work.txt`](ascii/24_yes_that_should_work.txt) |

---
*Fan-made tribute art inspired by Katana ZERO (Askiisoft). Built with Python, NumPy, and Pillow.*
