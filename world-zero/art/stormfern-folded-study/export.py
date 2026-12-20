"""Non-installable Stormfern Wrap study."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from pixel_studio_seed import glyph
from pixel_studio_components import COMPONENT_STUDIES
from issued_material_sprite_batch import wrap_16


def sprite():
    data = json.loads((HERE / 'pixels.json').read_text())
    rows = data['rows']
    if data['canvas'] != [16, 16] or len(rows) != 16 or any(len(row) != 16 for row in rows):
        raise ValueError('Expected an exact hand-keyed 16×16 grid')
    im = Image.new('RGBA', (16, 16))
    painted = set()
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key == '.':
                continue
            if not (0 < x < 15 and 0 < y < 15):
                raise ValueError('Every edge needs a transparent margin')
            rgb = ImageColor.getrgb(data['palette'][key])
            if len(rgb) != 3:
                raise ValueError('Palette entries must be opaque RGB')
            painted.add((x, y))
            im.putpixel((x, y), (*rgb, 255))
    seen, remaining = set(), [min(painted)]
    while remaining:
        p = remaining.pop()
        if p in seen:
            continue
        seen.add(p)
        x, y = p
        remaining.extend(p for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if p in painted)
    if seen != painted or len(painted) != 103:
        raise ValueError('Expected one connected 103-pixel cloth silhouette')
    if sha256(im.tobytes()).hexdigest() != 'd8f3983ad2c75c63d04bae30ee4f3dbe99e702c55121f4509d87df298f2ff1c5':
        raise ValueError('Sprite is not the exact reviewed raster')
    return im


def export(out):
    candidate = sprite()
    previous = next(glyph(row[2], row[3]) for row in COMPONENT_STUDIES if row[0] == 'stormfern_wrap')
    plate = Image.new('RGB', (545, 198), '#202829')
    d = ImageDraw.Draw(plate)
    d.text((18, 13), 'STORMFERN WRAP  /  FOLDED TEXTILE STUDY', fill='#eace9b')
    d.text((18, 34), 'Neutral slots at 1x  |  silhouette  |  4x pixel inspection', fill='#b4c8cb')
    out.mkdir()
    for i, (label, source) in enumerate((('Prior Component', previous),
                                           ('Prior Issued Art Source', wrap_16()),
                                           ('New Fold Study', candidate))):
        x = 18 + 176 * i
        d.text((x, 60), label, fill='#dde4db')
        for j, bg in enumerate(('#8b8b8b', '#383842', '#383842', '#383842')):
            tile = Image.new('RGBA', (18, 18), bg)
            image = source
            if j == 2:
                image = Image.new('RGBA', (16, 16), '#e1d2b7')
                image.putalpha(source.getchannel('A'))
            tile.alpha_composite(image, (1, 1))
            if j == 3:
                tile = tile.resize((72, 72), Image.Resampling.NEAREST)
            plate.paste(tile.convert('RGB'), (x + 24*j if j < 3 else x, 79 if j < 3 else 103))
    d.text((18, 180), 'Art only. No installation, item identity, or gameplay claim.', fill='#abc1c4')
    candidate.save(out / 'stormfern-folded-study.png')
    plate.save(out / 'Stormfern-Folded-Study.png')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    export(parser.parse_args().output)
