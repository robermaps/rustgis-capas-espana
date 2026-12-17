#!/usr/bin/env python3
"""Adds every layer of the catalog through the built plugin and renders it, to see each service still answers.

Each layer runs its own command in rustgis-cli over a blank basemap, framed on the place
`scripts/layers.json` gives it, and is rendered to a picture. A layer whose picture is all but
blank is reported: its service moved, stopped drawing that layer, or draws it only closer in.
The pictures and a contact sheet of them go to target/check/.

    uv run --with pillow scripts/check_layers.py [--cli PATH] [--jobs N] [id ...]

Build the plugin first (scripts/package.py): it loads dist/capas-espana/.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "dist" / "capas-espana"
OUT = ROOT / "target" / "check"
WIDTH, HEIGHT = 640, 420
# The share of the picture that must differ from the blank map for the layer to count as drawn:
# a few contour lines or boundaries are enough (5% or so); the blank map's own scale bar and
# credits are 0.13%.
DRAWN = 0.006


def run(cli: str, layer: dict) -> dict:
    """Adds and renders one layer; returns its id, title, picture and drawn share (or error)."""
    out = {"id": layer["id"], "title": layer["title"], "png": OUT / f"{layer['id']}.png"}
    project = OUT / f"{layer['id']}.rgis"
    w, s, e, n = layer["view"]
    with tempfile.TemporaryDirectory() as plugins:
        env = dict(os.environ, RUSTGIS_PLUGINS_DIR=plugins)
        add = subprocess.run(
            [cli, "run", "--no-plugins", "--plugin", str(PLUGIN),
             "--cmd", 'map.basemap={"name": "blank"}',
             "--cmd", f"plugin:capas-espana/{layer['id']}",
             "--cmd", f'map.zoomToExtent={{"extent": [{w}, {s}, {e}, {n}]}}',
             "--save", str(project)],
            capture_output=True, text=True, env=env, timeout=300, check=False,
        )
        if add.returncode != 0:
            out["error"] = (add.stderr or add.stdout).strip().splitlines()[-1:] or ["failed"]
            return out
        render = subprocess.run(
            [cli, "render", str(project), str(out["png"]), "--width", str(WIDTH), "--height", str(HEIGHT)],
            capture_output=True, text=True, env=env, timeout=300, check=False,
        )
        if render.returncode != 0 or not out["png"].exists():
            out["error"] = (render.stderr or render.stdout).strip().splitlines()[-1:] or ["render failed"]
            return out
    out["drawn"] = drawn_share(out["png"])
    return out


def drawn_share(png: Path) -> float:
    """The share of pixels that aren't the blank map's white."""
    r, g, b = Image.open(png).convert("RGB").split()
    darkest = ImageChops.darker(r, ImageChops.darker(g, b)).histogram()
    return sum(darkest[:240]) / sum(darkest)


def sheet(results: list[dict], path: Path) -> None:
    """A contact sheet of the pictures, each under its title, a failed one framed in red."""
    cols, tw, th, caption = 6, 320, 210, 30
    rows = (len(results) + cols - 1) // cols
    img = Image.new("RGB", (cols * tw, rows * (th + caption)), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=13)  # Latin-1 only past ASCII on some Pillows: a system font when there is one
    for ttf in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "C:/Windows/Fonts/arial.ttf"):
        if Path(ttf).exists():
            font = ImageFont.truetype(ttf, 13)
            break
    for i, r in enumerate(results):
        x, y = (i % cols) * tw, (i // cols) * (th + caption)
        if r.get("png") and r["png"].exists():
            img.paste(Image.open(r["png"]).convert("RGB").resize((tw - 4, th - 4)), (x + 2, y + 2))
        ok = "error" not in r and r.get("drawn", 0) >= DRAWN
        draw.rectangle([x + 1, y + 1, x + tw - 2, y + th - 2], outline="#2a7" if ok else "#d22", width=2)
        draw.text((x + 6, y + th + 6), r["title"][:44], fill="black", font=font)
    img.save(path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cli", default=shutil.which("rustgis-cli") or "rustgis-cli")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("ids", nargs="*", help="only these layers")
    args = ap.parse_args()
    if not (PLUGIN / "plugin.wasm").exists():
        sys.exit("build the plugin first: scripts/package.py")
    layers = json.loads((ROOT / "scripts" / "layers.json").read_text(encoding="utf-8"))
    if args.ids:
        layers = [l for l in layers if l["id"] in args.ids]
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda l: run(args.cli, l), layers))
    failures = 0
    for r in results:
        if "error" in r:
            failures += 1
            print(f"FAIL  {r['id']}: {' '.join(r['error'])}")
        elif r["drawn"] < DRAWN:
            failures += 1
            print(f"BLANK {r['id']}: {r['drawn']:.2%} drawn")
        else:
            print(f"ok    {r['id']}: {r['drawn']:.1%} drawn")
    sheet(results, OUT / "sheet.png")
    print(f"{len(results) - failures} of {len(results)} drawn; contact sheet: {OUT / 'sheet.png'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
