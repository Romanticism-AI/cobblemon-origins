"""Offline native region-tile atlas of the exact three access review comparison."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from combined_native_atlas import PASSABLE, REGION, palette, parse_chunk, payload, records
from extended_native_atlas import reserve_layer
from realm_footprint import bounded_read, owners

OLD='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NEW='9c92ff138be8f53ef6c458b08ecd61a4ead00ec43067d2c323bfe422029fa5ee'
ROUTES='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
EXPECTED={
    'old':{'articuno':360275,'zapdos':359698,'moltres':331396,'neutral':17946},
    'new':{'articuno':1236286,'zapdos':1167097,'moltres':1186925,'neutral':17946},
}
ACCESS=(
    {'realm':'articuno','name':'Iceglass Moraine Sill','feet':[-1609,136,-1854],
     'detail':'15 pasos en la travesía central · 656.837 columnas nuevas alcanzables desde el enlace'},
    {'realm':'zapdos','name':'Galespine Tie-In','feet':[2197,125,-597],
     'detail':'57 pasos desde Galespine · 806.933 columnas nuevas alcanzables desde el enlace'},
    {'realm':'moltres','name':'Rhyolite Saddle','feet':[-667,145,2253],
     'detail':'9 pasos entre orillas · 855.477 columnas nuevas alcanzables desde el enlace'},
)

def verify(path, expected):
    if sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError('Unreviewed exact atlas input: '+path.name)

def surface(raw, rx, rz):
    top={}
    for i,packet in records(raw).items():
        ix,iz=i%32,i//32
        cx,cz=32*rx+ix,32*rz+iz
        for (x,y,z),material in parse_chunk(payload(packet),cx,cz,persistent_spruce=True,
                                           wetland_plants=True,extra_dry={'moss_block'}).items():
            if material in PASSABLE:continue
            p=(16*ix+x,16*iz+z)
            if p not in top or y>top[p][0]:top[p]=(y,material)
    return top

def raster(top, colors, rx, rz, ownership):
    image=Image.new('RGBA',(512,512));pixels=image.load()
    counts=Counter();terrain={}
    for (x,z),(y,m) in top.items():
        gx=(top.get((x+1,z),(y,''))[0]-top.get((x-1,z),(y,''))[0])/2
        gz=(top.get((x,z+1),(y,''))[0]-top.get((x,z-1),(y,''))[0])/2
        shade=max(.57,min(1.25,.93+(-gx-gz)*.055))
        pixels[x,z]=(*[min(255,round(v*shade)) for v in colors[m]],255)
        ck=(x//16+rx*32,z//16+rz*32)
        if ck not in terrain:terrain[ck]=ownership.get(ck,{})
        realm=next((k for k,mask in terrain[ck].items() if mask[z%16]&(1<<(x%16))), 'neutral')
        counts[realm]+=1
    f=BytesIO();image.save(f,'PNG',compress_level=6)
    return b64encode(f.getvalue()).decode('ascii'),counts

def build(old,new,client,routes,mask,out):
    for p,h in ((old,OLD),(new,NEW),(routes,ROUTES),(mask,MASK)):verify(p,h)
    rows=json.loads(routes.read_bytes())['candidateWaypoints']
    if len(rows)!=21:raise ValueError('Expected all signed destinations')
    mask_cells,_=owners(bounded_read(mask))
    plan_bounds,plan,totals=reserve_layer(mask)
    textures={}
    with ZipFile(old) as past,ZipFile(new) as review:
        manifests={k:json.loads(z.read('geometry-receipt.json'))['regions'] for k,z in (('old',past),('new',review))}
        if len(manifests['old'])!=42 or len(manifests['new'])!=55:raise ValueError('Unexpected region inventory')
        tiles=[];counts={k:Counter() for k in manifests};max_tile=0
        for name in sorted(manifests['new']):
            rx,rz=map(int,REGION.fullmatch(name).groups())
            modes={}
            for k,z in (('new',review),('old',past)):
                if name not in manifests[k]:continue
                raw=z.read(name)
                if sha256(raw).hexdigest()!=manifests[k][name]['sha256']:raise ValueError('Region digest changed')
                if k=='old' and manifests[k][name]['sha256']==manifests['new'][name]['sha256']:
                    modes['old']='new';counts['old'].update(tile_counts);continue
                top=surface(raw,rx,rz);max_tile=max(max_tile,len(top))
                need={m for _,m in top.values()}-textures.keys()
                if need:textures.update(palette(client,need))
                modes[k],tile_counts=raster(top,textures,rx,rz,mask_cells)
                counts[k].update(tile_counts)
                if k=='new':
                    for marker in ACCESS:
                        x,y,z0=marker['feet']
                        if (x//512,z0//512)==(rx,rz) and top.get((x%512,z0%512),(None,))[0]!=y-1:
                            raise ValueError('Access marker does not match exact top support: '+marker['name'])
            tiles.append({'tile':[rx*512,rz*512],**modes})
    if any(dict(counts[k])!=EXPECTED[k] for k in counts):raise ValueError('Atlas census mismatch: '+str(counts))
    x0,z0,x1,z1=plan_bounds
    bounds=[min([x0]+[t['tile'][0] for t in tiles]),min([z0]+[t['tile'][1] for t in tiles]),
            max([x1]+[t['tile'][0]+511 for t in tiles]),max([z1]+[t['tile'][1]+511 for t in tiles])]
    data=dict(bounds=bounds,tiles=tiles,counts=counts,totals=totals,plan=plan,planBounds=plan_bounds,
              waypoints=rows,access=ACCESS,sources={'old':OLD,'new':NEW})
    template=Path(__file__).with_suffix('.html').read_text()
    if template.count('__ORIGINS_DATA__')!=1:raise ValueError('Wrong atlas template')
    with out.open('x',encoding='utf-8') as f:
        f.write(template.replace('__ORIGINS_DATA__',json.dumps(data,separators=(',',':')).replace('</','<\\/')))
    return {'modeColumns':{k:sum(v.values()) for k,v in counts.items()},'regionTiles':len(tiles),'waypoints':len(rows),
            'accessMarkers':len(ACCESS),'maxTileColumns':max_tile,'nativeVisualApproval':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','client','routes','mask','out'):p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
