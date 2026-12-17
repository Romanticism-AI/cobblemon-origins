"""Renders an offline browsing atlas from the same authored cells used by World Zero."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

TEMPLATE = Path(__file__).resolve().with_name('atlas.html')
AIR = {'air','cave_air','void_air'}
IGNORE = {'short_grass','fern','large_fern','sugar_cane','tall_grass','snow','torch','wall_torch','lantern','soul_lantern'}
BASE_COLORS = {
    'water': (57,143,162), 'powder_snow': (210,229,234),
    'stone': (119,129,144), 'tuff': (134,139,136), 'andesite': (147,154,154),
    'grass_block': (100,126,92), 'moss_block': (95,133,95), 'podzol': (143,118,84),
    'gravel': (182,173,149), 'dirt_path': (187,158,107), 'coarse_dirt': (139,111,82),
    'sand': (222,193,143), 'mud': (104,106,99),
}


def material_rgb(m):
    if m in BASE_COLORS:
        return BASE_COLORS[m]
    terms = (
        ('copper',(178,119,84)), ('lantern',(238,171,97)), ('ice',(138,199,221)),
        ('leaves',(55,91,73)), ('log',(100,89,72)), ('wood',(111,89,66)),
        ('spruce',(123,92,62)), ('blackstone',(70,74,86)), ('basalt',(84,87,98)),
        ('blue_stained',(106,182,204)), ('snow',(230,238,230)), ('calcite',(215,207,184)),
        ('terracotta',(155,110,85)), ('sandstone',(197,171,125)), ('lava',(226,112,59)),
        ('deepslate',(97,106,119)), ('brick',(161,165,165)), ('clay',(128,159,165)),
    )
    return next((color for term,color in terms if term in m), (149,153,151))


def bare(m):
    return m.partition('[')[0].removeprefix('minecraft:')


def heights_and_blocks(data):
    edits = defaultdict(dict)
    for x,y,z,material in data['blocks']:
        edits[x,z][y] = bare(material)
    heights, materials = [], []
    for z,row in enumerate(data['terrain']):
        hrow,mrow = [],[]
        for x,(height,material,water) in enumerate(row):
            edits_here=edits.get((x,z),{})
            for y in range(max(height,water or height,max(edits_here,default=height)), data['base_y']-1,-1):
                initial = bare(material) if y==height else 'stone' if y<height else ('water' if water is not None and y<=water else 'air')
                item = edits_here.get(y,initial)
                if item not in AIR|IGNORE:
                    hrow.append(y);mrow.append(item);break
            else:
                hrow.append(data['base_y']-1);mrow.append('air')
        heights.append(hrow);materials.append(mrow)
    return heights,materials


def render(data):
    w,d = data['width'],data['depth']
    heights,materials = heights_and_blocks(data)
    pix = []
    for z in range(d):
        for x in range(w):
            h,m=heights[z][x],materials[z][x]
            dx=heights[z][min(x+1,w-1)]-heights[z][max(0,x-1)]
            dz=heights[min(z+1,d-1)][x]-heights[max(0,z-1)][x]
            # One fixed NW light. Restrict relief variation so waterways and trails remain legible.
            slope = max(-.24,min(.21,(dx+dz)*.017))
            contour = (-.085 if (h%8<=1 and dx*dx+dz*dz>6 and m!='water') else 0)
            tone = 1+slope+contour
            pix.append(tuple(max(0,min(255,round(c*tone))) for c in material_rgb(m)))
    img=Image.new('RGB',(w,d));img.putdata(pix)
    stream=BytesIO();img.save(stream,format='PNG',optimize=True)
    return b64encode(stream.getvalue()).decode()


def district(path, title, state):
    raw=path.read_bytes()
    data=json.loads(raw)
    w,d=data['width'],data['depth']
    markers=[]
    for key,s in data.get('sites',{}).items():
        kind=s.get('kind','trail')
        markers.append({'id':key,'name':s['name'],'kind':kind,'x':s['x'],'z':s['z'],
                        'y':s.get('feet_y',data['terrain'][s['z']][s['x']][0]+1)})
    # Resources are gameplay coordinates, not stylized marks over guessed positions.
    for resource in data.get('articuno_sector',{}).get('resources',[]):
        x,y,z=resource['use_from']
        markers.append({'id':resource['id'],'name':resource['name'],'kind':'resource','x':x,'y':y,'z':z})
    spawn=tuple(data['spawn'])
    x,z=(spawn[0],spawn[-1])
    markers.append({'id':'arrival_preview','name':title,'kind':'arrival','x':x,'z':z,'y':data['spawn_y']})
    return {'title':title,'state':state,'width':w,'depth':d,'source':sha256(raw).hexdigest(),
            'image':render(data),'markers':markers}


def build(inputs,output):
    data = {'maps':[district(*entry) for entry in inputs]}
    plain=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    text=TEMPLATE.read_text(encoding='utf-8')
    if text.count('ATLAS_PAYLOAD')!=1:
        raise ValueError('Atlas template payload tag must be unique')
    output.write_text(text.replace('ATLAS_PAYLOAD',plain),encoding='utf-8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('lab_folder',type=Path)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args()
    primary = a.lab_folder/'Articuno-Stillwing-to-Whiteout-Roost.json'
    if not primary.is_file(): primary = a.lab_folder/'Articuno-Hangingwater-Pass.json'
    if not primary.is_file(): primary = a.lab_folder/'Shelterwood-Basin.json'
    zapdos=a.lab_folder/'Zapdos-Stormlee-to-Thunderhead.json'
    if not zapdos.is_file(): zapdos=a.lab_folder/'Zapdos-Stormlee-to-Reedglass.json'
    if not zapdos.is_file(): zapdos=a.lab_folder/'Stormlee-Sanctuary.json'
    moltres=a.lab_folder/'Moltres-Emberwell-to-Ashen-Crown.json'
    if not moltres.is_file(): moltres=a.lab_folder/'Moltres-Emberwell-to-Blackglass.json'
    if not moltres.is_file(): moltres=a.lab_folder/'Moltres-Emberwell-to-Cinderline.json'
    if not moltres.is_file(): moltres=a.lab_folder/'Emberwell-Ashford.json'
    build([
        (primary,'Stillwing Sanctuary','Articuno • integrated test build'),
        (zapdos,'Stormlee Sanctuary','Zapdos • inactive district'),
        (moltres,'Emberwell Sanctuary','Moltres • inactive district'),
    ],a.output)
