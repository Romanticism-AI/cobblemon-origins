"""Capstone map sigils and opt-in native waymarks, both local and provenance-checked."""
import argparse
import json
from hashlib import sha256
from math import floor
from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageDraw
from build_regional_art import stable_write,png
from build_milestone_art import AIR,DRY,DIRECTIONS
NS='origins_capstone_art'
SITES={
 'whiteout_roost':('Articuno-Stillwing-to-Whiteout-Roost.json','Whiteout Roost','articuno','spruce','white',
        (95,122,744),(94,122,744),[
          ((95,123,740),'south',(95,122,744),('WHITEOUT','ROOST','Level 10','')),
          ((95,123,741),'west',(91,122,744),('WAY OUT','FROSTWAKE','',''))]),
 'thunderhead_array':('Zapdos-Stormlee-to-Thunderhead.json','Thunderhead Array','stormlee','mangrove','white',
        (203,100,725),(204,100,725),[
          ((205,101,722),'south',(203,100,725),('THUNDERHEAD','ARRAY','Level 10','')),
          ((211,101,727),'north',(213,100,725),('WAY OUT','THUNDERHEAD','SPAN',''))]),
 'ashen_crown':('Moltres-Emberwell-to-Ashen-Crown.json','Ashen Crown','emberwell','dark_oak','yellow',
        (76,68,566),None,[
          ((72,69,566),'east',(76,68,566),('ASHEN','CROWN','Level 10','')),
          ((71,69,567),'south',(68,68,571),('WAY OUT','ASHFORD','','')),
          ((83,69,568),'south',(84,68,572),('WAY OUT','ASHFORD','',''))]),
}
# Ashen Crown opens into two ledges instead of a single one-block tunnel.
CROWN_FIRST=((68,68,571),(84,68,572))
SUPPORT=DRY|{'smooth_basalt','deepslate_bricks','terracotta','snow_block'}
def sigil(key):
    im=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(im);p=d.polygon;l=d.line
    if key=='whiteout_roost':
        # Sheltered nest in a torn cliff wing, clear notch above the ridge.
        p([(2,22),(4,13),(10,6),(14,4),(15,10),(17,10),(20,3),(27,6),(30,13),(28,23),
           (22,27),(16,29),(9,27),(5,25)],fill='#273c51')
        p([(4,22),(6,13),(11,8),(14,7),(14,12),(17,14),(20,10),(21,6),(26,8),(28,13),
           (26,22),(22,25),(16,27),(10,25),(6,24)],fill='#547c96')
        p([(5,14),(10,9),(13,7),(13,10),(10,12),(7,17),(5,18)],fill='#e4f4f1')
        p([(20,10),(22,6),(26,8),(28,12),(26,15),(24,10),(21,13)],fill='#c0dce5')
        p([(9,20),(13,18),(20,18),(24,19),(21,23),(16,25),(11,23)],fill='#314558')
        p([(14,20),(15,16),(18,15),(20,17),(20,21),(18,22),(15,22)],fill='#f1dca0')
        l([(11,22),(16,24),(21,22)],fill='#7db5c5',width=2)
    elif key=='thunderhead_array':
        # One weather-eye between an elevated pair of counter-swept masts.
        p([(2,25),(3,17),(7,12),(8,6),(13,2),(16,6),(19,2),(24,6),
           (25,12),(29,17),(30,25),(23,29),(9,29)],fill='#26352c')
        p([(4,25),(5,17),(9,12),(10,7),(13,5),(16,8),(19,5),(22,7),
           (23,12),(27,17),(28,25),(22,27),(10,27)],fill='#537768')
        p([(8,22),(10,16),(13,14),(15,10),(17,10),(19,14),(22,16),(24,22),
           (22,24),(10,24)],fill='#789b75')
        p([(9,19),(12,16),(16,14),(20,16),(23,19),(20,22),(16,23),(12,22)],fill='#29382e')
        p([(12,19),(16,17),(20,19),(16,21)],fill='#fae396')
        l([(5,24),(9,23),(12,24)],fill='#b7be80')
        l([(20,24),(23,23),(27,24)],fill='#b7be80')
        l([(10,8),(13,5),(15,7)],fill='#c7ad69')
        l([(17,7),(19,5),(22,8)],fill='#c7ad69')
    else:
        # Two archival terraces flanking the eye-height dormant crown recess.
        p([(3,22),(4,15),(8,11),(8,6),(11,3),(15,6),(16,10),(18,5),(22,3),
           (25,7),(25,12),(29,15),(30,23),(25,28),(7,28)],fill='#33252b')
        p([(5,22),(6,16),(10,13),(10,7),(12,6),(14,8),(15,13),(17,13),(19,8),
           (22,5),(23,8),(23,14),(27,16),(28,22),(24,26),(8,26)],fill='#8f564d')
        p([(7,20),(10,17),(12,16),(12,9),(14,12),(14,16),(17,18),
           (20,16),(20,10),(22,7),(22,16),(25,18),(26,20),(22,24),(10,24)],fill='#b16c58')
        p([(11,21),(14,18),(18,18),(22,21),(20,24),(13,24)],fill='#4a3438')
        p([(14,21),(16,19),(19,21),(17,23),(15,23)],fill='#f2ad77')
        l([(7,19),(10,16),(12,15)],fill='#e89a64',width=2)
        l([(21,14),(24,17),(26,18)],fill='#e89a64',width=2)
    return im

def exact_checks(key,c,raw):
    f,name,district,wood,color,entry,next_,opts=c
    w=json.loads(raw)
    row=w['sites'][key]
    assert (row['name'],row['x'],row['feet_y'],row['z'])==(name,*entry)
    layers={(x,y,z):m.split('[',1)[0].removeprefix('minecraft:') for x,y,z,m in w['blocks']}
    routes={(x,z) for path in w['routes'].values() if isinstance(path,list) for x,z,y in path}
    def get(x,y,z):
        if (x,y,z) in layers:return layers[x,y,z]
        h,m,water=w['terrain'][z][x]
        return 'stone' if y<h else m if y==h else 'water' if water is not None and y<=water else 'air'
    def is_dry(v):
        x,y,z=v
        return get(x,y-1,z) in SUPPORT and get(x,y,z) in AIR and get(x,y+1,z) in AIR
    assert is_dry(entry) and all(is_dry(x) for x in ((next_,) if next_ else CROWN_FIRST))
    # At this stage all readers are within the true entrance or sheltered return.
    # No hint sign is planted beside the guardian, egg, traps or puzzle controls.
    found=[]
    for at,face,reader,txt in opts:
        dx,dz=DIRECTIONS[face]
        x,y,z=at
        mount=(x-dx,y,z-dz);m=get(*mount)
        assert m in SUPPORT and get(*at)=='air' and is_dry(reader) and (x,z) not in routes,(key,at,m,get(*at))
        assert 1<=(reader[0]-x)*dx+(reader[2]-z)*dz and sum((p-q)**2 for p,q in zip(at,reader))<31
        eye=(reader[0]+.5,reader[1]+1.62,reader[2]+.5)
        target=(x+.5-.33*dx,y+.57,z+.5-.33*dz)
        for k in range(101):
            p=tuple(floor(v+(u-v)*k/100) for v,u in zip(eye,target))
            assert get(*p) in AIR,(key,at,p,get(*p))
        assert max(map(len,txt))<=13 and len(txt)==4
        found.append(dict(at=at,mount=mount,mount_block=m,face=face,reader_feet=reader,messages=txt))
    return w,found

def translate(p,origin):return [p[0]+origin[0],p[1],p[2]+origin[1]]

def commands(found,origin,wood,color):
    data=[]
    for s in found:
        at=' '.join(map(str,translate(s['at'],origin)))
        mount=' '.join(map(str,translate(s['mount'],origin)))
        text=','.join(json.dumps(json.dumps({'text':v})) for v in s['messages'])
        tag='{"is_waxed":1b,"front_text":{"color":"'+color+'","has_glowing_text":0b,"messages":['+text+']}}'
        data.append(f'execute in minecraft:overworld positioned {at} if block ~ ~ ~ minecraft:air if block {mount} minecraft:{s["mount_block"]} run setblock ~ ~ ~ minecraft:{wood}_wall_sign[facing={s["face"]}]{tag} keep')
    return '\n'.join(data)+'\n'

def verify_transform(key,world,composition,district,source,found):
    assert composition['schema']=='origins.world-zero.compose.report.v1' and composition['realms_activated']==[]
    row=next(s for s in composition['districts'] if s['id']==district)
    assert row['size']==[world['width'],world['depth']]
    ox,oz=row['origin']; bounds=row['world_bounds']
    if district=='articuno':
        assert row['status']=='existing' and [ox,oz]==[0,0]
        return dict(status='identity_existing_not_hash_bound',origin=[ox,oz],translated_pack_emitted=False)
    assert row['status']=='preview' and row['source_sha256']==sha256(source).hexdigest()
    src=world['sites'][key];dst=row['world_sites'][key]
    assert dst['name']==src['name'] and [dst['x'],dst['feet_y'],dst['z']]==translate([src['x'],src['feet_y'],src['z']],[ox,oz])
    for s in found:
        for name in ('at','mount','reader_feet'):
            x,y,z=translate(s[name],[ox,oz])
            assert bounds[0]<=x<=bounds[2] and bounds[1]<=z<=bounds[3],(key,name,bounds)
        at,mount=translate(s['at'],[ox,oz]),translate(s['mount'],[ox,oz])
        assert [v-u for u,v in zip(at,mount)]==[v-u for u,v in zip(s['at'],s['mount'])]
    return dict(status='source_hash_and_world_site_verified',origin=[ox,oz],translated_pack_emitted=True,
                translated_signs=[{n:translate(s[n],[ox,oz]) for n in ('at','mount','reader_feet')} for s in found])

def audit_composed_pack(path,district,found,origin):
    """Replay only actual emitter fill/setblock writes that can touch sign checks."""
    import re
    prefix=f'data/origins_compose/function/district/{district}/'
    fill=re.compile(r'^execute in minecraft:overworld run fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) minecraft:([^\s\[]+)')
    setblock=re.compile(r'^execute in minecraft:overworld run setblock (-?\d+) (-?\d+) (-?\d+) minecraft:([^\s\[]+)')
    expected={}
    for s in found:
        expected[tuple(translate(s['at'],origin))]=('air',)
        expected[tuple(translate(s['mount'],origin))]=(s['mount_block'],)
        x,y,z=translate(s['reader_feet'],origin)
        expected[x,y,z]=tuple(AIR)
        expected[x,y+1,z]=tuple(AIR)
        expected[x,y-1,z]=tuple(SUPPORT)
    replay={pt:'air' for pt in expected}
    with ZipFile(path) as z:
        for phase in ('base','water','solid','detail'):
            names=[n for n in z.namelist() if n.startswith(prefix+phase+'/') and '/chunk/' in n]
            assert names,(district,phase)
            for n in names:
                for line in z.read(n).decode().splitlines():
                    if (hit:=setblock.match(line)):
                        x,y,z_=map(int,hit.groups()[:3]);pt=(x,y,z_)
                        if pt in replay:replay[pt]=hit[4]
                    elif (hit:=fill.match(line)):
                        a,b,c,d,e,f=map(int,hit.groups()[:6])
                        for x,y,z_ in expected:
                            if a<=x<=d and b<=y<=e and c<=z_<=f:
                                replay[x,y,z_]=hit[7]
    assert all(replay[p] in v for p,v in expected.items()),(district,[(p,replay[p],v) for p,v in expected.items() if replay[p] not in v])
    return len(expected)

def emit_pack(path,key,source,c,found,origin):
    _,name,_,wood,color,*_=c
    with ZipFile(path,'w') as z:
        stable_write(z,'pack.mcmeta',dict(pack=dict(pack_format=48,description=f'ORIGINS | {name} {source} signs')))
        stable_write(z,f'data/origins_capstone_{key}_{source}/function/place.mcfunction',commands(found,origin,wood,color))
        assert z.namelist()==['pack.mcmeta',f'data/origins_capstone_{key}_{source}/function/place.mcfunction']

def build(lab,out,compose,composition_pack=None):
    out.mkdir(parents=True,exist_ok=True)
    if composition_pack and not compose:raise ValueError('--composition-pack requires --composition')
    stage=json.loads(compose.read_bytes()) if compose else None
    proof=dict(client_verified=False,realm_activation=False,loot_models={},sites={})
    with ZipFile(out/'ORIGINS-Capstone-Sigils.zip','w') as z:
        stable_write(z,'pack.mcmeta',dict(pack=dict(pack_format=34,description='ORIGINS | Capstone site sigils')))
        for key,c in SITES.items():
            f,name,district,*_=c
            raw=(lab/f).read_bytes()
            world,found=exact_checks(key,c,raw)
            p=sigil(key)
            assert p.size==(32,32) and p.mode=='RGBA' and p.getextrema()[3]==(0,255)
            icon=NS+':item/'+key
            stable_write(z,f'assets/{NS}/textures/item/{key}.png',png(p))
            stable_write(z,f'assets/{NS}/models/item/{key}.json',dict(parent='minecraft:item/generated',textures={'layer0':icon}))
            emit_pack(out/f'ORIGINS-Capstone-Signs-{key}-local.zip',key,'local',c,found,(0,0))
            report=dict(site=name,source_sha256=sha256(raw).hexdigest(),sigil=icon,waymarks=found,manual_local_function=f'origins_capstone_{key}_local:place')
            if stage:
                t=verify_transform(key,world,stage,district,raw,found)
                if t['translated_pack_emitted']:
                    emit_pack(out/f'ORIGINS-Capstone-Signs-{key}-composed.zip',key,'composed',c,found,t['origin'])
                    t['manual_function']=f'origins_capstone_{key}_composed:place'
                    if composition_pack:
                        t['composed_export_checked_cells']=audit_composed_pack(composition_pack,district,found,t['origin'])
                report['composition']=t
            proof['sites'][key]=report
        assert all(n=='pack.mcmeta' or n.startswith(f'assets/{NS}/') for n in z.namelist())
    for p in out.glob('*.zip'):
        with ZipFile(p) as z:assert z.testzip() is None
    (out/'Capstone-Art-Verification.json').write_text(json.dumps(proof,indent=2)+'\n')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--independent-lab',type=Path,required=True)
    cli.add_argument('--composition',type=Path)
    cli.add_argument('--composition-pack',type=Path)
    cli.add_argument('--output',type=Path,default=Path('build/capstone-art'))
    a=cli.parse_args();build(a.independent_lab,a.output,a.composition,a.composition_pack)
    print('PASS: 3 original capstone sigils, 7 threshold/return mounts, source-verified composition if supplied.')
