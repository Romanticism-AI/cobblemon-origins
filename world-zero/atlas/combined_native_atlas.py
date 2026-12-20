"""Interactive top-down comparison of the exact *native* review geometry.

The map uses block texture averages and hillshade; it is not a simulated
complete world or a native client capture. Unbuilt void stays void.
"""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha1,sha256
from io import BytesIO
import json,math,re,sys
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'qa'),str(ROOT/'continental'),str(ROOT/'platform'),str(ROOT)]
from compare_landscape_routes import BASE,COMBINED,REGION
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
ROUTE='4288f7365d12d83980fb1be67eec7549a95bcefffb1e0d602085d66ed37d62b7'
PASSABLE={'minecraft:fern','minecraft:short_grass','minecraft:air'}
TOP_NAMES={'snow_block':'snow','spruce_log':'spruce_log_top','stripped_spruce_log':'stripped_spruce_log_top',
 'basalt':'basalt_top','blackstone':'blackstone_top','polished_basalt':'polished_basalt_top'}
TINT={'spruce_leaves':(.48,.68,.48)}

def hashfile(p,fun=sha256):return fun(p.read_bytes()).hexdigest()

def palette(client,kinds):
    if hashfile(client,sha1)!=CLIENT:raise ValueError('exact vanilla Java 1.21.1 stock assets required')
    colors={}
    with ZipFile(client) as z:
        for key in sorted(kinds):
            name=key.removeprefix('minecraft:');texture=TOP_NAMES.get(name,name)
            path='assets/minecraft/textures/block/'+texture+'.png'
            data=z.read(path)
            im=Image.open(BytesIO(data)).convert('RGBA')
            if im.width!=16 or im.height%16 or not 16<=im.height<=1024:raise ValueError('unexpected stock texture strip '+name)
            im=im.crop((0,0,16,16)) # first frame for animated native blocks such as sea lantern
            visible=[im.getpixel((x,y)) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]>127]
            if not visible:raise ValueError('empty stock texture '+name)
            tint=TINT.get(name,(1,1,1))
            colors[key]=tuple(round(sum(p[i] for p in visible)/len(visible)*tint[i]) for i in range(3))
    return colors

def surface(path,expected,plants=False):
    if hashfile(path)!=expected:raise ValueError('unreviewed exact map source')
    top={}
    with ZipFile(path) as z:
        for name in z.namelist():
            match=REGION.fullmatch(name)
            if not match:continue
            rx,rz=map(int,match.groups())
            for i,p in records(z.read(name)).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                for (x,y,k),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=plants).items():
                    if m in PASSABLE:continue
                    q=cx*16+x,cz*16+k
                    if q not in top or y>top[q][0]:top[q]=y,m
    return top

def png(top,col,bounds):
    x0,z0,x1,z1=bounds;im=Image.new('RGBA',(x1-x0+1,z1-z0+1))
    for (x,z),(y,m) in top.items():
        gx=(top.get((x+1,z),(y,''))[0]-top.get((x-1,z),(y,''))[0])/2
        gz=(top.get((x,z+1),(y,''))[0]-top.get((x,z-1),(y,''))[0])/2
        shade=max(.57,min(1.25,.93+(-gx-gz)*.055))
        rgb=tuple(min(255,round(v*shade)) for v in col[m])
        im.putpixel((x-x0,z-z0),(*rgb,255))
    f=BytesIO();im.save(f,'PNG',optimize=True);return b64encode(f.getvalue()).decode('ascii')

def build(base,combined,client,routes,out):
    old=surface(base,BASE);new=surface(combined,COMBINED,True)
    raw=routes.read_bytes()
    if sha256(raw).hexdigest()!=ROUTE:raise ValueError('wrong route comparison')
    r=json.loads(raw)
    colors=palette(client,{m for _,m in old.values()}|{m for _,m in new.values()})
    all_coords=old.keys()|new.keys()
    bounds=(min(x for x,z in all_coords)-24,min(z for x,z in all_coords)-24,max(x for x,z in all_coords)+24,max(z for x,z in all_coords)+24)
    payload=dict(bounds=bounds,base=png(old,colors,bounds),combined=png(new,colors,bounds),waypoints=r['candidateWaypoints'],old=r['oldProgression'],progression=r['candidateProgression'])
    template=(Path(__file__).with_name('combined_native_atlas.html')).read_text()
    # Trusted JSON only; no external scripts or remote stock textures.
    if template.count('__ORIGINS_DATA__')!=1:raise ValueError('template changed')
    with out.open('x',encoding='utf-8') as f:f.write(template.replace('__ORIGINS_DATA__',json.dumps(payload,separators=(',',':')).replace('</','<\\/')))
    return {'baseColumns':len(old),'combinedColumns':len(new),'regionBounds':bounds,'nativeGameplayVerified':False,'visualApproval':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','combined','client','routes','out'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
