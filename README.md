# ARPG gearing puzzles

Small puzzles about the maths of gearing an action RPG character, made to embed in a Squarespace page.
Each folder is a static page: `index.html` + `assets.js` (+ `gems/`). The resistance puzzle loads three.js from jsDelivr.

| folder | puzzle |
|---|---|
| `gear_resist` | Equip six pieces of gear to cap all four resistances at 75% |
| `gem_sockets` | Rubies, sapphires and emeralds in a sword: maximize average damage |
| `gem_crit` | Sapphires and emeralds only: balance crit chance against crit damage |
| `gem_three` | All three gems with 200 base damage and +25 rubies |
| `shield_block` | Topaz (dodge) and amethyst (block) in a shield: avoid the most attacks |
| `armor_ehp` | Bloodstone (life) and onyx (armor) in a breastplate: maximize effective health |

## Run locally
```
python3 -m http.server 8000
# open http://127.0.0.1:8000/gem_sockets/
```

## Embed in Squarespace
Publish with GitHub Pages, then add a Code block:
```html
<iframe src="https://USER.github.io/REPO/gem_sockets/" style="width:100%;height:620px;border:0" loading="lazy" title="Sword socket puzzle"></iframe>
```

## Assets
The character, gear, sword, shield and breastplate come from the Synty POLYGON Modular Fantasy Hero pack, which is licensed.
They ship only as `<app>/assets.js`: bundled, compressed and XOR-scrambled by `tools/pack_assets.py`, and unpacked in the browser by
the script at the top of each page. This deters casual downloading; it is not real protection. Never commit the Synty sources or
the unpacked files (see `.gitignore`).

The gems in `gems/` are original Blender models (`tools/render_gems.py`, `tools/render_cabochons.py`).

To rebuild a bundle, run the Blender tools in `tools/` against the Synty pack to regenerate the unpacked files in the app folder,
then run `python3 tools/pack_assets.py` from the project root.
