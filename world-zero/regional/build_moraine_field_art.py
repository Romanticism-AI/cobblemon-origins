"""Two real Articuno craft-output icons and a manually applied Moraine sign overlay."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageDraw
from build_regional_art import pick, png, stable_write

NS='origins_moraine_art'
ITEMS={
 'frostiron_brace':('Frostiron Brace','iron_ingot',423240),
 'meltwater_cake':('Meltwater Trail Cake','bread',423245),
}
# Three bounded margins, not a sign for every turn or an artificial item drop.
SIGNS=(
 ('hollow',(114,77,301),'south',(112,76,304),('FROSTPINE','HOLLOW','Hunt Lv. 1','')),
 ('intake',(133,76,375),'north',(132,75,371),('MORAINE','INTAKE','Dungeon Lv. 3','')),
 ('return',(143,74,391),'east',(145,73,393),('WAY OUT','SHELTERWOOD','','')),
)
DIR={'south':(0,0,1),'north':(0,0,-1),'east':(1,0,0)}
ATTACHABLE={'stone','tuff','andesite','stone_bricks','spruce_planks','polished_andesite'}
DRY_FLOOR={'stone','tuff','andesite','stone_bricks','grass_block','coarse_dirt','dirt_path','gravel','polished_andesite','spruce_planks','snow_block','packed_ice'}

def sprite(key):
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    P=d.polygon; L=d.line
    if key=='frostiron_brace':
        # Thick open elbow, two pins, split material edges, readable at 16 px.
        P([(3,14),(14,4),(22,3),(26,5),(28,10),(23,15),(19,14),(13,20),
           (13,25),(8,29),(3,26),(2,21)],fill='#23292d')
        P([(4,15),(15,6),(22,5),(25,6),(26,10),(22,13),(18,12),(11,19),
           (11,24),(8,27),(5,25),(4,21)],fill='#556873')
        P([(5,15),(15,7),(22,6),(24,7),(22,10),(17,10),(9,17),(9,22),(6,24),(5,22)],fill='#9ab9b9')
        P([(15,11),(17,11),(13,15),(11,20),(9,21),(9,17)],fill='#d4e8da')
        P([(8,21),(12,18),(12,25),(8,27),(6,25)],fill='#815139')
        P([(19,9),(24,7),(25,10),(22,13),(19,12)],fill='#815139')
        L([(7,23),(10,21),(10,23),(8,25)],fill='#c98d53',width=2)
        L([(21,10),(23,8),(24,9)],fill='#edbf7e',width=2)
        L([(8,25),(10,23)],fill='#e5ad67')
        d.point((20,11),fill='#e5ad67')
    else:
        # Dense travel ration tied in a fold, with one exposed torn corner.
        P([(3,16),(6,10),(12,7),(20,6),(25,8),(29,13),(28,20),(24,25),
           (18,28),(9,27),(4,23)],fill='#332820')
        P([(4,16),(7,11),(13,8),(20,7),(24,9),(27,14),(26,19),(23,24),
           (18,26),(10,25),(6,23)],fill='#aa683b')
        P([(5,15),(9,10),(15,8),(21,8),(25,11),(24,15),(19,17),(12,17),
           (8,16)],fill='#dfa960')
        P([(8,13),(12,10),(17,9),(22,10),(20,12),(15,12),(10,14)],fill='#f4cb7e')
        P([(6,20),(9,21),(14,23),(19,21),(23,18),(26,16),(25,20),(22,24),
           (17,26),(11,25),(7,23)],fill='#666047')
        P([(8,17),(12,18),(16,20),(17,22),(13,23),(10,21),(7,20)],fill='#b29c67')
        P([(18,20),(22,17),(24,16),(24,19),(21,22),(18,24),(15,24)],fill='#8a8156')
        L([(7,20),(12,22),(15,23),(20,22),(24,18)],fill='#e6d18e')
        L([(17,18),(16,21),(17,24)],fill='#ecd498')
        for xy in ((12,12),(16,10),(17,14),(22,13),(11,15)):
            d.point(xy,fill='#a87349')
    return im

def binding(key,base,cmd,original):
    old=original.get('overrides',[])
    def threshold(rule):return rule['predicate'].get('custom_model_data',0)
    if any(threshold(r)==cmd for r in old):
        raise ValueError(f'{base} already has a model selector at {cmd}')
    before=[r for r in old if threshold(r)<cmd]; after=[r for r in old if threshold(r)>cmd]
    if before+after!=old:raise ValueError(f'Unexpected predicate order in {base}')
    plain={k:v for k,v in original.items() if k!='overrides'}
    restore=NS+':item/base_'+base
    overrides=[dict(predicate={'custom_model_data':cmd},model=NS+':item/'+key),
               dict(predicate={'custom_model_data':cmd+1},model=restore)]
    for r in before:
        overrides.append(dict(r,predicate=dict(r['predicate'],custom_model_data=cmd+1)))
    merged=dict(plain,overrides=before+overrides+after)
    for v in (None,0,*range(421800,423252),424000,500000):
        a,b=pick(original,v),pick(merged,v)
        if v==cmd:assert b==NS+':item/'+key
        else:assert a==b or (a is None and b==restore),(base,v,a,b)
    return merged,plain

def verify_contract(path):
    data=json.loads(path.read_bytes())['items']
    for key, expected in ITEMS.items():
        d=data[key]
        assert (d['name'],d['base'],d['cmd'])==expected,(key,d,expected)
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build_art(output,contract,underlay=None):
    recipe_sha=verify_contract(contract)
    prefix=f'assets/{NS}/'
    art={}
    old={}
    if underlay:
        with ZipFile(underlay) as z:old={k:z.read(k) for k in z.namelist() if not k.endswith('/')}
        assert json.loads(old['pack.mcmeta'])['pack']['pack_format']==34
    for key,(name,base,cmd) in ITEMS.items():
        loc=f'assets/minecraft/models/item/{base}.json'
        fallback=dict(parent='minecraft:item/generated',textures={'layer0':'minecraft:item/'+base})
        original=json.loads(old[loc]) if loc in old else fallback
        art[loc],art[prefix+f'models/item/base_{base}.json']=binding(key,base,cmd,original)
        art[prefix+f'models/item/{key}.json']=dict(parent='minecraft:item/generated',textures={'layer0':NS+':item/'+key})
        p=png(sprite(key))
        im=Image.open(BytesIO(p))
        assert im.size==(32,32) and im.mode=='RGBA' and im.getextrema()[3]==(0,255)
        art[prefix+f'textures/item/{key}.png']=p
    meta={'pack':{'pack_format':34,'description':'ORIGINS | Moraine Field Art'}}
    overlay=output/'ORIGINS-Moraine-Field-Art.zip'
    with ZipFile(overlay,'w') as z:
        for k,v in sorted(art.items()):stable_write(z,k,v)
        stable_write(z,'pack.mcmeta',meta)
    if old:
        combined=output/'ORIGINS-Moraine-Field-Art-Combined.zip'
        with ZipFile(combined,'w') as z:
            for k,v in sorted((old|art).items()):stable_write(z,k,v)
        with ZipFile(combined) as z:
            assert z.testzip() is None and all(z.read(k)==old[k] for k in old.keys()-art.keys())
    with ZipFile(overlay) as z:assert z.testzip() is None
    return recipe_sha

def build_signs(output,world):
    from math import floor,hypot
    exact=world.read_bytes(); world_sha=hashlib.sha256(exact).hexdigest()
    g=json.loads(exact)
    assert g['dungeon_status']=='authored_volume'
    labels={h['id']:h['label'] for h in g['articuno_sector']['hunts']}
    assert labels.get('frostpine_hollow')=='Frostpine Hollow'
    assert tuple(g['articuno_sector']['entrance']['feet'])==(145,73,385)
    block={(x,y,z):m.split('[',1)[0] for x,y,z,m in g['blocks']}
    paths={(x,z) for vs in g['routes'].values() for x,z,_ in vs}
    hunts={tuple(v) for h in g['articuno_sector']['hunts'] for v in h['cells']}
    protected={tuple(t['use_from']) for t in g['articuno_sector'].get('resources',[])}
    def voxel(x,y,z):
        if (x,y,z) in block:return block[x,y,z]
        h,m,w=g['terrain'][z][x]
        if y<h:return 'stone'
        if y==h:return m
        return 'water' if w is not None and y<=w else 'air'
    manifest=[];commands=[]
    def xyz(p):return ' '.join(map(str,p))
    for key,position,facing,feet,messages in SIGNS:
        x,y,z=position;dx,dy,dz=DIR[facing]
        support=(x-dx,y,z-dz)
        support_id=voxel(*support)
        assert support_id in ATTACHABLE,(key,support_id)
        assert voxel(*position)=='air' and (x,z) not in paths and position not in hunts and position not in protected
        assert (feet[0]-x)*dx+(feet[2]-z)*dz>=1 and hypot(feet[0]-x,feet[2]-z)<=5
        a,b,c=feet
        assert voxel(a,b-1,c) in DRY_FLOOR and voxel(a,b,c)==voxel(a,b+1,c)=='air'
        eye=(a+.5,b+1.62,c+.5); aim=(x+.5-.34*dx,y+.57,z+.5-.34*dz)
        for i in range(100):
            t=i/100
            v=tuple(floor(a+(b-a)*t) for a,b in zip(eye,aim))
            assert voxel(*v)=='air',(key,v,voxel(*v))
        msg=lambda a:json.dumps({'text':a},ensure_ascii=False)
        nbt='{"is_waxed":1b,"front_text":{"color":"white","has_glowing_text":0b,"messages":['+','.join(json.dumps(msg(a),ensure_ascii=False) for a in messages)+']}}'
        op=f'execute in minecraft:overworld positioned {xyz(position)} if block ~ ~ ~ minecraft:air if block {xyz(support)} minecraft:{support_id} run setblock ~ ~ ~ minecraft:spruce_wall_sign[facing={facing}]{nbt} keep'
        assert len(max(messages,key=len))<=14
        commands.append(op)
        manifest.append(dict(id=key,position=position,face=facing,review_feet=feet,support=support,messages=messages))
    file=output/'ORIGINS-Moraine-Native-Signs.zip'
    with ZipFile(file,'w') as z:
        stable_write(z,'pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS | Optional Moraine Field Signs'}})
        p='data/origins_moraine_signs/function/place.mcfunction'
        stable_write(z,p,'\n'.join(commands)+'\n')
        assert z.namelist()==['pack.mcmeta',p]
    return dict(world_sha256=world_sha,signs=manifest,manual_function='origins_moraine_signs:place')

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',type=Path,default=Path('build/moraine-field-art'))
    cli.add_argument('--recipe-contract',type=Path,default=Path(__file__).resolve().parents[1]/'profession_chains.json')
    cli.add_argument('--underlay',type=Path)
    cli.add_argument('--authored-shelterwood',type=Path)
    a=cli.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    result=dict(recipe_sha256=build_art(a.output,a.recipe_contract,a.underlay),
                items=ITEMS,minecraft_client_checked=False,dungeon_reward_changed=False)
    if a.authored_shelterwood: result.update(build_signs(a.output,a.authored_shelterwood))
    (a.output/'Moraine-Field-Art-Verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('PASS: both recipe IDs, transparent icons, exact model routing, unchanged prior models; optional sign coordinates checked.')
if __name__=='__main__':main()
