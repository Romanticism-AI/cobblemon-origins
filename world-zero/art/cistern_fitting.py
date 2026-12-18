"""Art-only Cistern Fitting candidate; no installation/vanilla dispatch."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageDraw

KEY = 'cistern_fitting'
NAME = 'Cistern Fitting'
NS = 'origins_cistern_fitting'
REF = f'{NS}:item/{KEY}'
BASE = 'copper_ingot'
CMD = 423244
FACES = ('north', 'east', 'south', 'west', 'up', 'down')
PALETTE = {
    'copper': ('#422722', '#7d4334', '#b0694a', '#d78e58', '#ffd19a'),
    'gasket': ('#1a2d30', '#265054', '#36706b', '#57948a', '#a6ceae'),
    'basalt': ('#211c23', '#352d38', '#534350', '#775c60', '#a17c78'),
    'rivet': ('#493525', '#815c3d', '#b58855', '#e6bd78', '#ffe0a0'),
}
# Lower receiver and upper shoulder end at different x; real air traverses
# the mouth and its opening. The dark wedge is an inset closure on the back.
PARTS = (
    ('Lower heel', 'Hammered copper jaw', 'copper', (4,3,6.12), (9.65,5.35,9.9)),
    ('Curved lower back', 'Hammered copper jaw', 'copper', (2.65,4.45,6.06), (6.8,6.8,10)),
    ('Back riser', 'Hammered copper jaw', 'copper', (2,6.15,6), (5.7,11.25,10.15)),
    ('Rounded upper back', 'Hammered copper jaw', 'copper', (2.8,10.75,6.15), (7.2,13.1,10)),
    ('Upper shoulder', 'Hammered copper jaw', 'copper', (4.6,12.6,6.2), (10.5,14.25,9.9)),
    ('Upper hooked nose', 'Hammered copper jaw', 'copper', (9.85,11.3,6.35), (13.8,13.55,9.7)),
    ('Nose facet', 'Hammered copper jaw', 'copper', (11.6,10.45,6.65), (14.35,12.45,9.4)),
    ('Upper inner seat', 'Verdigris seat', 'gasket', (6.1,11.66,6.45), (10.4,12.65,9.55)),
    ('Gasket bend', 'Verdigris seat', 'gasket', (4.75,10.4,6.5), (6.7,11.92,9.48)),
    ('Gasket upright', 'Verdigris seat', 'gasket', (4.66,6.9,6.44), (5.85,10.65,9.42)),
    ('Lower inner seat', 'Verdigris seat', 'gasket', (5.8,4.87,6.48), (9.57,5.94,9.62)),
    ('Square locking shoe', 'Basalt lock and rivets', 'basalt', (8.6,2.4,5.55), (12.5,5.5,10.55)),
    ('Lower lock ridge', 'Basalt lock and rivets', 'basalt', (10.4,3.05,5.35), (13.2,5.15,10.75)),
    ('Square pin face', 'Basalt lock and rivets', 'rivet', (9.3,3.3,5.18), (11.45,4.68,5.59)),
    ('Square pin back', 'Basalt lock and rivets', 'rivet', (9.3,3.3,10.48), (11.45,4.68,10.89)),
    ('Witness punch face', 'Basalt lock and rivets', 'rivet', (4.85,12.4,5.93), (6.4,13.42,6.36)),
)
DISPLAY = {
    'gui': ([0,0,0],[0,0,0],1),
    'ground': ([0,0,0],[0,2.1,0],.61),
    'fixed': ([0,180,0],[0,0,0],.84),
    'firstperson_righthand': ([10,-21,18],[.55,1.45,0],.77),
    'firstperson_lefthand': ([10,21,-18],[-.55,1.45,0],.77),
    'thirdperson_righthand': ([7,-22,14],[0,2,0],.70),
    'thirdperson_lefthand': ([7,22,-14],[0,2,0],.70),
}


def png(im):
    b = BytesIO()
    im.save(b, 'PNG')
    return b.getvalue()


def atlas():
    im = Image.new('RGB', (64,64), '#30252a')
    draw = ImageDraw.Draw(im)
    for row, (mat, colors) in enumerate(PALETTE.items()):
        for col, face in enumerate(FACES):
            x, y = col*8, row*8
            mid = (3,2,2,1,4,1)[col]
            draw.rectangle((x,y,x+7,y+7), fill=colors[mid])
            draw.line((x,y+7,x+7,y+7), fill=colors[mid-1])
            if mat == 'gasket':
                draw.line((x+1,y+1,x+6,y+1), fill=colors[min(mid+1,4)])
                draw.line((x+2,y+4,x+6,y+4), fill=colors[mid-1])
            elif mat == 'basalt':
                draw.line([(x+1,y+5),(x+3,y+5),(x+5,y+3),(x+6,y+3)], fill=colors[mid-1])
                draw.point((x+1,y+1), fill=colors[min(mid+1,4)])
            else:
                draw.line([(x+1,y+1),(x+4,y+1),(x+6,y+2)], fill=colors[min(mid+1,4)])
                draw.point((x+2,y+5), fill=colors[mid-1])
    return png(im)


def sprite():
    im = Image.new('RGBA', (32,32))
    d = ImageDraw.Draw(im)
    d.polygon([(8,3),(19,3),(26,6),(29,10),(28,14),(24,14),(23,11),
               (20,10),(15,11),(12,14),(11,18),(13,21),(16,22),(19,21),
               (24,21),(28,24),(28,28),(24,30),(15,30),(9,28),(5,25),
               (3,19),(3,12),(5,7)], fill='#271e25')
    d.polygon([(8,5),(19,4),(25,7),(28,10),(27,12),(25,12),(24,10),(20,8),
               (14,9),(10,12),(9,18),(11,23),(15,25),(18,25),(18,28),
               (11,27),(6,24),(4,19),(4,13),(6,8)], fill='#b96e4b')
    d.polygon([(5,14),(7,17),(7,21),(10,24),(15,26),(18,26),(18,28),
               (11,27),(6,24),(4,19),(4,15)], fill='#8f4a3a')
    d.line([(6,10),(9,6),(18,5),(24,7),(26,9)], fill='#f3b779', width=2)
    d.line([(7,12),(7,15)], fill='#e69e64')
    d.polygon([(10,12),(14,9),(20,8),(23,10),(20,10),(15,11),(12,14),
               (11,18),(13,21),(16,22),(19,21),(20,23),(16,25),(12,23),
               (9,19)], fill='#447e75')
    d.line([(11,13),(14,10),(18,9)], fill='#a3c6a5')
    d.line([(11,19),(13,22),(16,23),(18,23)], fill='#73a78c')
    d.polygon([(17,25),(19,22),(24,22),(27,24),(27,27),(24,29),(18,29)], fill='#4c3c4a')
    d.line([(19,23),(24,23),(26,24)], fill='#806570')
    d.rectangle((21,24,24,26), fill='#cc9d63')
    d.line((21,24,23,24), fill='#f7d48d')
    d.point((11,7), fill='#fff0b5')
    return png(im)


def assets():
    tex = atlas()
    game, cubes, groups = [], [], defaultdict(list)
    uid = lambda label: str(uuid5(NAMESPACE_URL, NS+'/'+label))
    display = {k: {'rotation': r, 'translation': t, 'scale': [s]*3}
               for k,(r,t,s) in DISPLAY.items()}
    for name, group, mat, a, b in PARTS:
        row = list(PALETTE).index(mat)*8
        uv = {f: [c*8+.125,row+.125,c*8+7.875,row+7.875] for c,f in enumerate(FACES)}
        box = {'from': a, 'to': b}
        game.append(dict(box, faces={f: {'uv': [v/4 for v in u], 'texture': '#0'} for f,u in uv.items()}))
        cubes.append(dict(box, name=name, uuid=uid(name), origin=[8,8,8], type='cube', box_uv=False,
                          faces={f: {'uv': u, 'texture': 0} for f,u in uv.items()}))
        groups[group].append(uid(name))
    bb = dict(name=NAME, meta=dict(format_version='4.10', model_format='java_block', box_uv=False),
              resolution=dict(width=64,height=64), elements=cubes, display=display,
              textures=[dict(id='0',uuid=uid('atlas'),name=KEY+'.png',width=64,height=64,
                             uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',
                             internal=True,source='data:image/png;base64,'+b64encode(tex).decode())],
              outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,export=True,
                             visibility=True) for g,ids in groups.items()])
    prefix = 'assets/'+NS
    return {
        KEY+'.bbmodel': bb,
        f'{prefix}/models/item/{KEY}.json': dict(gui_light='front',textures={'0': REF,'particle': REF},
                                                display=display,elements=game),
        f'{prefix}/models/item/{KEY}_icon.json': dict(parent='minecraft:item/generated',
                                                    textures={'layer0': REF+'_icon'}),
        f'{prefix}/textures/item/{KEY}.png': tex,
        f'{prefix}/textures/item/{KEY}_icon.png': sprite(),
    }


def identity(source):
    sys.path.insert(0,str(source.resolve()))
    from profession_chains import compile_graph, result, canonical_pred
    raw = (source/'profession_chains.json').read_bytes()
    graph = compile_graph(json.loads(raw))
    actual = graph['items'][KEY]
    recipe = next(r for r in graph['recipes'] if r['output'] == KEY)
    if (actual['name'],actual['base'],actual['cmd'],recipe['realm'],recipe['profession'],recipe['inputs']) != (
            NAME,BASE,CMD,'moltres','Artisan',{'blackglass_rivet':1,'blackglass_copper':1}):
        raise ValueError('Workshop art identity drifted')
    aliases = [{'quality': q,'crafted_stack': result(graph,KEY,q),
                'exact_selector': canonical_pred(graph,KEY,q)} for q in (1,2,3)]
    return dict(schema='origins/cistern-fitting-art/1', item=NAME, key=KEY,
                carrier='minecraft:'+BASE, cmd=CMD, aliases=aliases,
                recipe_graph_sha256=sha256(raw).hexdigest(), production_mount=False,
                preview_models={'inventory':REF+'_icon','held':REF}, minecraft_visual_review=False)


def export(source, output):
    proof = identity(source)
    data = dict(assets(), **{'Art-Candidate-Proof.json': proof})
    with ZipFile(output, 'x') as archive:
        for path, value in sorted(data.items()):
            raw = value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
            archive.writestr(ZipInfo(path,(2026,1,1,0,0,0)),raw,
                             compress_type=ZIP_DEFLATED,compresslevel=9)
    return proof


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True,help='Read-only world-zero directory')
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args()
    print(json.dumps(export(args.source,args.out),indent=2))
