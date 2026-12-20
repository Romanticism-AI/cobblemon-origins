"""Non-installable 16×16 Trail Cake and Squirtle Hull studies."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from pixel_studio_seed import glyph, STUDIES
from pixel_studio_drops import DROP_STUDIES


def mask(image):
    return {(x, y) for x in range(image.width) for y in range(image.height)
            if image.getpixel((x, y))[3] == 255}


def connected(points):
    seen, remaining = set(), [min(points)]
    while remaining:
        point = remaining.pop()
        if point in seen:
            continue
        seen.add(point)
        x, y = point
        remaining.extend(p for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                         if p in points)
    return seen == points


def previous(key):
    study_set = STUDIES if key == 'trail_cake' else DROP_STUDIES
    _, _, grid, colors, _ = next(item for item in study_set if item[0] == key)
    return glyph(grid, colors)


def draw_candidate(pixels):
    rows, palette = pixels['rows'], pixels['palette']
    if len(rows) != 16 or any(len(row) != 16 for row in rows):
        raise ValueError('Expected a literal 16×16 pixel grid')
    im = Image.new('RGBA', (16, 16))
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key == '.':
                continue
            if x in (0, 15) or y in (0, 15):
                raise ValueError('Paint crosses the one-texel transparent margin')
            rgb = ImageColor.getrgb(palette[key])
            if len(rgb) != 3:
                raise ValueError('Use RGB palette swatches, not partial transparency')
            im.putpixel((x, y), (*rgb, 255))
    pts = mask(im)
    if not pts or not connected(pts):
        raise ValueError('The authored silhouette must be connected')
    return im


def overlap(a, b):
    a, b = mask(a), mask(b)
    return len(a & b), len(a | b)


def export(out):
    design = json.loads((HERE / 'pixels.json').read_text())
    entries = ('trail_cake', 'squirtle_hull')
    if design['canvas'] != [16, 16] or set(design['sprites']) != set(entries):
        raise ValueError('Only the two specified 16-pixel studies are supported')
    old = [previous(key) for key in entries]
    new = [draw_candidate(design['sprites'][key]) for key in entries]
    before, after = overlap(*old), overlap(*new)
    if before != (100, 140) or after != (86, 141):
        raise ValueError('Visual comparison inputs changed')
    out.mkdir()
    page = Image.new('RGB', (543, 204), '#202829')
    d = ImageDraw.Draw(page)
    d.text((18, 13), 'TRAIL CAKE + SQUIRTLE HULL  /  OPTIONAL PIXEL STUDY', fill='#efcf9a')
    d.text((18, 34), 'Literal 1x light and dark slots  |  alpha shape  |  4x inspection', fill='#b4c7c4')
    for i, (label, im) in enumerate(zip(('Prior Cake', 'New Cake', 'Prior Hull', 'New Hull'),
                                         (old[0], new[0], old[1], new[1]))):
        x = 18 + 132 * i
        d.text((x, 62), label, fill='#e6e2d7')
        for j, slot in enumerate(('#8b8b8b', '#383842', '#383842', '#383842')):
            bg = Image.new('RGBA', (18, 18), slot)
            fore = im
            if j == 2:
                fore = Image.new('RGBA', (16, 16), '#e1d2b7')
                fore.putalpha(im.getchannel('A'))
            bg.alpha_composite(fore, (1, 1))
            if j == 3:
                bg = bg.resize((72, 72), Image.Resampling.NEAREST)
                page.paste(bg.convert('RGB'), (x, 106))
            else:
                page.paste(bg.convert('RGB'), (x + 23 * j, 83))
    d.text((18, 185), 'Art studies only. Not a resource pack or gameplay screenshot.', fill='#a6babe')
    page.save(out / 'Cake-Hull-Review.png')
    raw_hash = {}
    for key, im in zip(entries, new):
        im.save(out / f'{key}.png')
        raw_hash[key] = sha256(im.tobytes()).hexdigest()
    (out / 'Evidence.json').write_text(json.dumps({
        'schema': 'origins/cake-hull-pixel-study/1',
        'artOnly': True, 'mounted': False, 'actualClientReview': False,
        'baseRevision': '4318f9033619de3178870701f0e75a22f87a8133',
        'baselineIsPreviouslyAuthoredOptionalSource': True,
        'opaqueIntersectionAndUnionPrevious': before,
        'opaqueIntersectionAndUnionNew': after,
        'rgbaSha256': raw_hash,
    }, indent=2) + '\n')
    print('Opaque silhouette intersection/union:', before, '->', after)


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path)
    export(cli.parse_args().output)
