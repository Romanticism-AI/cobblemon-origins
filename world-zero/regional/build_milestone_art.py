"""Visual-only art for the three verified 4–6 lab districts; never deploys."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from math import floor
from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageDraw
from build_regional_art import png,stable_write

NS='origins_milestone_art'
# Sign copy is directional wayfinding only. Encounter clues remain in authored controls.
# (position, outward facing, dry reader feet, copy)
SITES={
 'iceglass_relay':dict(file='Articuno-Hangingwater-Pass.json',name='Iceglass Relay',
     entry=(214,79,553),first=(214,79,554),style='spruce',color='white',
     signs=[((211,80,550),'east',(214,79,553),('ICEGLASS','RELAY','Level 6','')),
            ((211,82,561),'south',(214,81,565),('WAY OUT','HANGINGWATER','',''))]),
 'fulgar_runworks':dict(file='Zapdos-Stormlee-to-Galescar.json',name='Fulgar Runworks',
     entry=(108,84,550),first=(107,84,550),style='mangrove',color='white',
     signs=[((110,85,547),'south',(108,84,550),('FULGAR','RUNWORKS','Level 6','')),
            ((101,85,547),'west',(97,84,550),('WAY OUT','GALESCAR','',''))]),
 'blackglass_hoist':dict(file='Moltres-Emberwell-to-Blackglass.json',name='Blackglass Hoist',
     entry=(73,55,421),first=(73,55,422),style='dark_oak',color='yellow',
     signs=[((76,56,420),'west',(73,55,421),('BLACKGLASS','HOIST','Level 6','')),
            ((70,56,428),'south',(73,55,431),('WAY OUT','ASHFORD','',''))]),
}
DIRECTIONS={'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}
DRY={'stone','tuff','andesite','tuff_bricks','polished_blackstone','grass_block','coarse_dirt','dirt_path',
     'calcite','polished_basalt','spruce_planks','packed_ice','blackstone','stone_bricks',
     'polished_andesite','basalt','cobbled_deepslate','gravel','deepslate','polished_deepslate','snow_block',
     'copper_block','waxed_copper_block','stripped_spruce_log','smooth_basalt'}
AIR={'air','cave_air','void_air'}

def sprite(key):
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im);p=d.polygon;l=d.line
    if key=='iceglass_relay':
        # Ice jaws around a visible relay void, not a generic mountain.
        p([(2,22),(4,8),(10,4),(14,6),(15,3),(19,5),(22,3),(28,7),(30,21),
           (27,27),(19,30),(16,27),(12,30),(5,27)],fill='#25323d')
        p([(4,22),(6,9),(10,6),(13,8),(12,15),(9,18),(10,23),(14,24),
           (13,27),(8,27),(5,24)],fill='#638ea4')
        p([(19,7),(22,5),(26,8),(28,21),(26,25),(21,27),(18,26),(20,22),
           (23,20),(22,15),(19,13)],fill='#729aab')
        p([(6,10),(10,7),(11,9),(9,15),(7,18),(6,17)],fill='#d5f0e8')
        p([(21,10),(23,7),(26,9),(27,14),(25,15),(24,12)],fill='#d5f0e8')
        p([(15,11),(18,11),(18,15),(21,17),(21,20),(17,19),(16,23),(14,22),(14,19),(11,19),(11,16),(15,15)],fill='#e7be79')
        l([(15,12),(15,16),(12,17)],fill='#fff1ac')
    elif key=='fulgar_runworks':
        # Three live conduits converging on a stone bus; ragged copper gantry.
        p([(3,25),(3,11),(6,11),(6,5),(12,5),(12,2),(20,2),(20,5),(25,5),
           (25,10),(29,10),(29,25),(24,29),(8,29)],fill='#282f27')
        p([(5,24),(5,13),(8,13),(8,7),(14,7),(14,4),(18,4),(18,7),(23,7),
           (23,12),(27,12),(27,24),(23,27),(9,27)],fill='#65856a')
        p([(7,23),(7,15),(11,15),(11,9),(21,9),(21,15),(25,15),(25,23),
           (21,25),(11,25)],fill='#3a4a3a')
        for x,y in ((9,14),(16,8),(23,14)):
            l([(x,y),(x,y+6),(16,23)],fill='#e7c77d',width=2)
            d.rectangle((x-1,y-1,x+1,y+1),fill='#f7dfa1')
        d.rectangle((14,21,18,24),fill='#e2ddae')
        l([(8,8),(13,8),(15,5),(17,5)],fill='#adc991')
    else:
        # Short crane shoulders and a chain-supported rock counterweight.
        p([(3,12),(8,7),(9,3),(22,3),(24,7),(29,10),(29,24),(25,29),
           (18,29),(15,31),(9,28),(5,26)],fill='#2c222a')
        p([(5,13),(10,8),(11,5),(21,5),(22,8),(27,11),(27,23),(24,27),
           (18,27),(15,29),(10,26),(7,25)],fill='#785254')
        p([(7,12),(12,9),(12,7),(20,7),(21,10),(25,12),(24,15),(8,15)],fill='#b36b55')
        l([(8,12),(12,10),(13,8),(19,8),(24,12)],fill='#e5a37c',width=2)
        p([(8,17),(23,17),(23,24),(18,25),(14,27),(11,24),(8,23)],fill='#5a4048')
        l([(16,12),(16,19)],fill='#f3c782',width=2)
        p([(12,19),(18,18),(21,21),(20,24),(15,25),(11,23)],fill='#a56b5a')
        l([(13,21),(16,20),(18,20)],fill='#f4b57d')
    return im

def offset_guard(g,key,cfg):
    start=cfg['entry']
    if key=='iceglass_relay':
        assert tuple(g['articuno_upper_pass']['entrance']['feet'])==start
    elif key=='fulgar_runworks':
        assert tuple(g['zapdos_galescar']['dungeon']['entrance'])==start
    else:
        site=g['sites']['blackglass_hoist']
        assert (site['x'],site['feet_y'],site['z'])==start

def signs(key,cfg,raw):
    g=json.loads(raw)
    offset_guard(g,key,cfg)
    applied={(x,y,z):m.split('[',1)[0].removeprefix('minecraft:') for x,y,z,m in g['blocks']}
    route={(x,z) for path in g['routes'].values() if isinstance(path,list) for x,z,y in path}
    def voxel(x,y,z):
        if (x,y,z) in applied:return applied[x,y,z]
        h,m,w=g['terrain'][z][x]
        if y<h:return 'stone'
        if y==h:return m
        return 'water' if w is not None and y<=w else 'air'
    def stand(p):
        x,y,z=p
        return voxel(x,y-1,z) in DRY and voxel(x,y,z) in AIR and voxel(x,y+1,z) in AIR
    assert stand(cfg['entry']) and stand(cfg['first']),key
    made=[]; report=[]
    pos=lambda p:' '.join(map(str,p))
    for at,facing,feet,txt in cfg['signs']:
        x,y,z=at;dx,dz=DIRECTIONS[facing]
        support=(x-dx,y,z-dz); block=voxel(*support)
        assert block in DRY and voxel(*at)=='air' and stand(feet) and (x,z) not in route,(key,at,support,block)
        front=(feet[0]-x)*dx+(feet[2]-z)*dz
        assert 1<=front<=5 and sum((p-q)**2 for p,q in zip(at,feet))<=36,(key,at,feet,front)
        eye=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
        target=(x+.5-.33*dx,y+.57,z+.5-.33*dz)
        for k in range(101):
            point=tuple(floor(a+(b-a)*k/100) for a,b in zip(eye,target))
            assert voxel(*point) in AIR,(key,at,point,voxel(*point))
        assert len(txt)==4 and max(map(len,txt))<=13
        frames=[json.dumps({'text':s},ensure_ascii=False) for s in txt]
        packed=','.join(json.dumps(s,ensure_ascii=False) for s in frames)
        nbt='{"is_waxed":1b,"front_text":{"color":"'+cfg['color']+'","has_glowing_text":0b,"messages":['+packed+']}}'
        line=(f'execute in minecraft:overworld positioned {pos(at)} if block ~ ~ ~ minecraft:air '
              f'if block {pos(support)} minecraft:{block} run setblock ~ ~ ~ '
              f'minecraft:{cfg["style"]}_wall_sign[facing={facing}]{nbt} keep')
        made.append(line)
        report.append(dict(position=list(at),facing=facing,reader_feet=list(feet),mounted_on=block,copy=list(txt)))
    return made,report

def build(source,out):
    out.mkdir(parents=True,exist_ok=True)
    rp=out/'ORIGINS-Milestone-Sigils.zip'
    result={'independent_local_geometry_only':True,'client_verified':False,'item_aliases':{},'sites':{}}
    with ZipFile(rp,'w') as z:
        stable_write(z,'pack.mcmeta',dict(pack=dict(pack_format=34,description='ORIGINS | Level 6 milestone sigils')))
        for key,cfg in SITES.items():
            source_bytes=(source/cfg['file']).read_bytes()
            commands,proof=signs(key,cfg,source_bytes)
            trace=dict(local_source_sha256=sha256(source_bytes).hexdigest(),manual_function='origins_milestone_'+key+':place',
                       title=cfg['name'],style=cfg['style'],signs=proof,
                       sigil=f'{NS}:item/{key}')
            result['sites'][key]=trace
            p=png(sprite(key))
            assert Image.open(BytesIO(p)).size==(32,32)
            assert Image.open(BytesIO(p)).getextrema()[3]==(0,255)
            art=f'assets/{NS}/'
            stable_write(z,art+f'textures/item/{key}.png',p)
            stable_write(z,art+f'models/item/{key}.json',dict(parent='minecraft:item/generated',textures={'layer0':trace['sigil']}))
            with ZipFile(out/f'ORIGINS-Signs-{key}.zip','w') as s:
                stable_write(s,'pack.mcmeta',dict(pack=dict(pack_format=48,description=f'ORIGINS | {cfg["name"]} local signs')))
                stable_write(s,f'data/origins_milestone_{key}/function/place.mcfunction','\n'.join(commands)+'\n')
        assert all(n=='pack.mcmeta' or n.startswith(f'assets/{NS}/') for n in z.namelist())
    with ZipFile(rp) as z:assert z.testzip() is None
    (out/'Milestone-Art-Verification.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--independent-lab',required=True,type=Path)
    p.add_argument('--output',type=Path,default=Path('build/milestone-art'))
    a=p.parse_args();build(a.independent_lab,a.output)
    print('PASS: 3 site sigils, 6 dry mounted wall signs with exact rays; no live or client changes.')
