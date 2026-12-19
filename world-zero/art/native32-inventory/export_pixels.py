"""Serialize explicitly drawn 32 px rows; no shape generation or interpolation."""
from pathlib import Path
import argparse
import json
from PIL import Image

ROOT = Path(__file__).resolve().parent
LIGHT = '#8b8580'
DARK = '#2d2b33'
ORDER = ('ashford_pick', 'blackglass_copper', 'lullaby_microphone', 'stillwing_repair_kit',
         'thermal_mantle', 'glacial_shard', 'raven_down', 'rift_ring')

def image_of(design):
    rows, palette = design["grid"], design["palette"]
    if len(rows) != 32 or any(len(row) != 32 for row in rows):
        raise ValueError("Expected exactly 32 authored rows and columns")
    im = Image.new("RGBA", (32,32))
    im.putdata([(0,0,0,0) if c == '.' else tuple(
        bytes.fromhex(palette[c]))+(255,) for row in rows for c in row])
    bounds = im.getbbox()
    if not bounds or min(bounds[:2]) < 1 or max(bounds[2:]) > 31:
        raise ValueError("Missing sprite or unsafe edge contact")
    return im

def check_component(im):
    pts = {(x,y) for x in range(32) for y in range(32) if im.getpixel((x,y))[3]}
    pending = [next(iter(pts))]
    swept = set()
    while pending:
        x,y = p = pending.pop()
        if p in swept:
            continue
        swept.add(p)
        pending += [(x+i,y+j) for i in (-1,0,1) for j in (-1,0,1)
                    if (i or j) and (x+i,y+j) in pts and (x+i,y+j) not in swept]
    if swept != pts:
        raise ValueError(f"Detached pixels: {sorted(pts-swept)}")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    designs=json.loads((ROOT/'pixels.json').read_text())
    if set(designs)!=set(ORDER):
        raise ValueError('Unknown art identity')
    a.output.mkdir(parents=True,exist_ok=True)
    for key in ORDER:
        im=image_of(designs[key])
        check_component(im)
        im.save(a.output/(key+'.png'))

if __name__ == '__main__':
    main()
