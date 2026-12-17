"""F001 Pebble Guard art candidate: editable source and Minecraft model, no install hooks."""
import argparse
from base64 import b64encode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image

ID = 'pebble_guard'
NS = 'origins_geodude'
SIDES = ('north', 'east', 'south', 'west', 'up', 'down')
SWATCHES = {
    # Lithic colors intentionally avoid frost-blue and polished/enchanted highlights.
    'shale': ('#302c2c', '#433d3b', '#5b514b', '#73655b', '#8a786a'),
    'basalt': ('#342e2b', '#4a4139', '#64564a', '#80705e', '#998672'),
    'flint': ('#3b3835', '#534b42', '#716256', '#8e7e69', '#a6967d'),
    'chalk': ('#635446', '#806e57', '#a58d71', '#c0a581', '#d1bd99'),
    'hide': ('#281e1d', '#3f2c27', '#5b4134', '#7a5a46', '#96745b'),
    'bronze': ('#372d25', '#5b4430', '#836342', '#a58959', '#c6a972'),
    'board': ('#302720', '#473829', '#684c35', '#846449', '#a1815b'),
}
# Each cube was placed for the silhouette: narrow foot, low right shoulder and
# taller left crown. Negative Z is the actual outward/rock face.
PARTS = (
    ('Crown core', 'Stone core', 'basalt', (4, 12, 5.7), (11.5, 14.8, 9.2)),
    ('Chamfered left crown', 'Stone core', 'basalt', (2.8, 10.8, 6.5), (5.6, 13.7, 8.95)),
    ('Broad load-bearing slab', 'Stone core', 'basalt', (2.3, 6.5, 5.15), (13.9, 12.15, 9.45)),
    ('Hammered right shoulder', 'Stone core', 'shale', (12, 7.1, 6.4), (14.85, 10.7, 8.9)),
    ('Recessed taper', 'Stone core', 'shale', (3.5, 3.1, 5.82), (12.7, 6.52, 9.05)),
    ('Jagged keel', 'Stone core', 'basalt', (5.55, 1.7, 6.4), (10.8, 3.28, 8.9)),
    ('Uncut stone foot', 'Stone core', 'shale', (6.55, 1.05, 6.9), (9.4, 1.78, 8.65)),

    ('Fractured crown plate', 'Sedimentary face', 'flint', (4.15, 11.8, 4.98), (10.15, 14.05, 5.98)),
    ('Crown plate crumbled edge', 'Sedimentary face', 'flint', (3.35, 11.16, 5.32), (5.82, 13.03, 6.55)),
    ('Prominent left front plane', 'Sedimentary face', 'flint', (3.06, 8.35, 4.48), (7.7, 11.49, 5.62)),
    ('Inward-stepped hinge-side plane', 'Sedimentary face', 'flint', (8.04, 9.24, 4.82), (12.76, 11.65, 5.73)),
    ('Low right face break', 'Sedimentary face', 'shale', (10.05, 6.71, 4.87), (13.26, 9.03, 5.75)),
    ('Central deep bulk', 'Sedimentary face', 'basalt', (4.38, 5.78, 4.13), (10.17, 8.12, 5.86)),
    ('Lower offset plane', 'Sedimentary face', 'flint', (5.02, 4.01, 4.78), (9.88, 5.55, 6.03)),
    ('Lower broken tip', 'Sedimentary face', 'basalt', (7.22, 2.76, 5.34), (10.24, 4.03, 6.52)),

    ('Lime seam 1 upper split', 'Exposed mineral seam', 'chalk', (4.12, 10.13, 4.31), (6.83, 10.58, 4.57)),
    ('Lime seam 2 descending chip', 'Exposed mineral seam', 'chalk', (6.52, 9.75, 4.32), (7.41, 10.22, 4.59)),
    ('Lime seam 3 raised shelf', 'Exposed mineral seam', 'chalk', (8.51, 9.75, 4.69), (10.56, 10.24, 4.9)),
    ('Lime seam 4 lower shelf', 'Exposed mineral seam', 'chalk', (10.25, 9.43, 4.71), (12.21, 9.93, 4.92)),
    ('Lime seam 5 peripheral fleck', 'Exposed mineral seam', 'chalk', (12.27, 8.6, 4.73), (13.01, 8.94, 4.96)),
    ('Secondary thin mica band', 'Exposed mineral seam', 'chalk', (5.78, 4.82, 4.66), (8.45, 5.13, 4.88)),

    ('Board upper crossbar', 'Reverse and grip', 'board', (3.65, 9.7, 9.4), (12.28, 11.2, 10.25)),
    ('Board lower crossbar', 'Reverse and grip', 'board', (4.15, 5.08, 8.98), (11.93, 6.45, 10.12)),
    ('Left upper grip root', 'Reverse and grip', 'hide', (4.75, 9.17, 10.14), (5.96, 10.47, 11.79)),
    ('Left lower grip root', 'Reverse and grip', 'hide', (4.75, 5.77, 10.03), (5.96, 6.88, 11.75)),
    ('Left raised leather loop', 'Reverse and grip', 'hide', (4.87, 6.77, 11.03), (5.87, 9.3, 12.12)),
    ('Grip leather crossing', 'Reverse and grip', 'hide', (9.27, 6.48, 9.44), (10.98, 9.94, 10.13)),
    ('Upper bronze pin', 'Reverse and grip', 'bronze', (9.43, 10.14, 10.16), (10.51, 10.89, 10.57)),
    ('Lower bronze pin', 'Reverse and grip', 'bronze', (9.42, 5.25, 10.04), (10.48, 5.95, 10.42)),
)


def paint():
    sheet = Image.new('RGB', (64, 64))
    # Eight-pixel tiles with padded edges, stratified by short discontinuous bands;
    # flank and undersides stay dark. No noise generator or rim recolor.
    relief = ('22244222', '22333322', '33322122', '11122233',
              '22233221', '23442222', '33221222', '22112222')
    for row, (mat, palette) in enumerate(SWATCHES.items()):
        for col, side in enumerate(SIDES):
            bias = {'north': 0, 'east': -1, 'south': 0, 'west': -1, 'up': 1, 'down': -2}[side]
            for y in range(8):
                for x in range(8):
                    u, v = (y, x) if mat in ('hide', 'board') else (x, y)
                    index = int(relief[v][u])+bias
                    if mat == 'bronze':
                        index += 1 if v in (2, 3) else -1
                    h = palette[max(0, min(4, index))].lstrip('#')
                    sheet.putpixel((8*col+x, 8*row+y), tuple(bytes.fromhex(h)))
    out = BytesIO()
    sheet.save(out, format='PNG')
    return out.getvalue()


def uid(s):
    return str(uuid5(NAMESPACE_URL, f'origins/F001/{ID}/{s}'))


def pose(rotation, translation, scale):
    return dict(rotation=rotation, translation=translation, scale=[scale]*3)


def build():
    png = paint()
    editor, java, groups = [], [], defaultdict(list)
    ref = f'{NS}:item/{ID}'
    for name, group, mat, a, b in PARTS:
        r = list(SWATCHES).index(mat)*8
        uvs = {face: [8*i+.1, r+.1, 8*i+7.9, r+7.9] for i, face in enumerate(SIDES)}
        bounds = {'from': list(a), 'to': list(b)}
        java.append(dict(bounds, faces={k: dict(uv=[round(x/4, 6) for x in u], texture='#0') for k,u in uvs.items()}))
        editor.append(dict(bounds, name=name, type='cube', uuid=uid(name), box_uv=False, origin=[8,8,8],
                           faces={k: dict(uv=u, texture=0) for k,u in uvs.items()}))
        groups[group].append(uid(name))
    display = {
        'gui': pose([10, 155, -8], [0, 0, 0], .9),
        'ground': pose([0, 180, 0], [0, 2, 0], .5),
        'fixed': pose([0, 180, 0], [0, 0, 0], .95),
        'firstperson_righthand': pose([0, -104, -8], [2, 1.3, .5], .72),
        'firstperson_lefthand': pose([0, 104, 8], [2, 1.3, .5], .72),
        'thirdperson_righthand': pose([0, 90, 9], [-.3, 1.95, 0], .88),
        'thirdperson_lefthand': pose([0, -90, -9], [-.3, 1.95, 0], .88),
    }
    tex = dict(id='0', uuid=uid('atlas'), name=ID+'.png', internal=True, mode='bitmap',
               namespace=NS, folder='item', width=64, height=64, uv_width=64, uv_height=64,
               source='data:image/png;base64,'+b64encode(png).decode())
    bb = dict(name='Pebble Guard', meta=dict(format_version='4.10', model_format='java_block', box_uv=False),
              resolution=dict(width=64, height=64), display=display, elements=editor, textures=[tex],
              outliner=[dict(name=g, uuid=uid(g), origin=[8,8,8], children=items,
                             export=True, visibility=True) for g,items in groups.items()])
    model = dict(gui_light='front', textures={'0':ref,'particle':ref}, elements=java, display=display)
    return bb, model, png


def export(root):
    root.mkdir(parents=True, exist_ok=False)
    bb, model, png = build()
    paths = {f'{ID}.bbmodel': bb, f'assets/{NS}/models/item/{ID}.json': model}
    for name, data in paths.items():
        dest = root/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')
    texture = root/f'assets/{NS}/textures/item/{ID}.png'
    texture.parent.mkdir(parents=True)
    texture.write_bytes(png)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, required=True)
    export(cli.parse_args().out)
