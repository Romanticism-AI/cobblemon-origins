"""Build world wayfinding, station facings and RPG quality marks. Java 1.21.1."""
import argparse
from base64 import b64encode,b64decode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
from zipfile import ZipFile
from PIL import Image,ImageDraw

from build_regional_art import FACES,pick,png,pose,stable_write
# Paths are cosmetics. These are never item IDs in a loot table or recipes.
NS='origins_waycraft'
PROFILES={
 'common':('#252728','#41454a','#666d71','#a29c83','#f9dd9e','#bdbb9c'),
 'articuno':('#1f2e3a','#354e61','#547786','#adc7ca','#dcf3eb','#79c8e0'),
 'zapdos':('#262d24','#3b4e3e','#668162','#b0bc79','#f1db8d','#bfb15e'),
 'moltres':('#301f25','#553139','#79504a','#c0876c','#f5c190','#ed8d63'),
}
LABELS={
 'route':'Trail Direction',
 'sanctuary':'Shelter / Sanctuary',
 'dungeon':'Dungeon Threshold',
 'resource':'Resource Area',
 'station':'Crafting Station',
}
QUALITY={
 'quality_i':('Quality I','common',1),
 'quality_ii':('Quality II','common',2),
 'quality_iii':('Quality III','common',3),
}
QUALITY_CMD={'quality_i':423236,'quality_ii':423237,'quality_iii':423238}
# Core symbols are drawn identically across realms. The surround and shape
# family communicate location, never difficulty, rarity, hazard or access.
ASSETS={}
for category,name in LABELS.items():
    ASSETS['common_'+category]=(name,'common',category)
for realm in ('articuno','zapdos','moltres'):
    for category in ('route','dungeon','station'):
        ASSETS[realm+'_'+category]=(realm.title()+' '+LABELS[category],realm,category)
ASSETS.update(QUALITY)
TAGS={'route':'A directional trail sign; rotate in world to point the correct way.',
      'sanctuary':'A recovery/refuge sign, not a teleport.',
      'dungeon':'An activity threshold, not a specific lock or a difficulty badge.',
      'resource':'A public common gathering area, not a rare node marker.',
      'station':'An authored workshop or crafting facade, not a recipe nor an interaction.'}

def icon(key, sign_face=False):
    label,realm,category=ASSETS[key]
    outline,dark,side,light,pale,accent=PROFILES[realm]
    image=Image.new('RGBA',(32,32));d=ImageDraw.Draw(image)
    poly=d.polygon; line=d.line; rect=d.rectangle
    if isinstance(category,int):
        poly([(16,2),(27,10),(27,22),(16,30),(5,22),(5,10)],fill=outline)
        poly([(16,4),(25,11),(25,21),(16,28),(7,21),(7,11)],fill=side)
        poly([(16,7),(22,11),(22,22),(16,25),(10,22),(10,11)],fill=dark)
        line([(8,11),(16,5),(24,11)],fill=light,width=2)
        count=category
        for i in range(count):
            x=15+(2*i-count+1)*4
            poly([(x,13),(x+3,16),(x,20),(x-3,16)],fill=pale)
            line([(x-2,16),(x,14),(x+2,16)],fill=accent)
        return image
    if sign_face:
        rect((0,0,31,31),fill=dark)
        rect((1,1,30,30),outline=side,width=2)
        line([(3,28),(28,28),(28,3)],fill=outline,width=2)
        line([(3,3),(28,3)],fill=light)
    elif realm=='articuno':
        poly([(2,11),(8,4),(12,4),(15,2),(22,4),(30,10),(30,22),(24,27),(18,29),(9,28),(2,22)],fill=outline)
        poly([(4,11),(10,6),(15,4),(22,6),(28,11),(28,21),(23,25),(18,27),(10,26),(4,21)],fill=side)
        poly([(6,12),(12,8),(20,8),(26,12),(26,20),(21,24),(11,24),(6,20)],fill=dark)
        line([(5,11),(12,6),(21,6),(27,11)],fill=light)
    elif realm=='zapdos':
        poly([(3,6),(13,6),(16,2),(19,6),(29,6),(29,22),(23,28),(9,28),(3,22)],fill=outline)
        poly([(5,8),(14,8),(16,5),(18,8),(27,8),(27,21),(22,26),(10,26),(5,21)],fill=side)
        poly([(7,10),(25,10),(25,21),(21,24),(11,24),(7,21)],fill=dark)
        line([(6,8),(13,8),(16,5),(19,8),(26,8)],fill=light)
    elif realm=='moltres':
        poly([(2,8),(7,3),(13,3),(16,7),(19,3),(25,3),(30,8),(30,21),(24,27),(16,30),(8,27),(2,21)],fill=outline)
        poly([(4,9),(8,5),(12,5),(16,9),(20,5),(24,5),(28,9),(28,20),(23,25),(16,28),(9,25),(4,20)],fill=side)
        poly([(6,10),(10,8),(14,11),(18,11),(22,8),(26,10),(26,20),(22,23),(16,25),(10,23),(6,20)],fill=dark)
        line([(6,9),(9,6),(12,6),(16,10),(20,6),(23,6),(26,9)],fill=light)
    else:
        poly([(6,3),(25,3),(29,7),(29,24),(24,28),(7,28),(3,24),(3,7)],fill=outline)
        poly([(8,5),(23,5),(27,8),(27,23),(23,26),(8,26),(5,23),(5,8)],fill=side)
        rect((7,8,25,24),fill=dark)
        line([(8,6),(23,6)],fill=light)
    # No text baked into the faces; these shapes are meant to survive 16px.
    if category=='route':
        poly([(8,14),(18,14),(18,9),(25,16),(18,23),(18,18),(8,18)],fill=pale)
        line([(9,18),(17,18),(17,20)],fill=accent,width=1)
    elif category=='sanctuary':
        poly([(8,15),(16,8),(24,15),(22,17),(16,12),(10,17)],fill=pale)
        line([(11,17),(11,22),(21,22),(21,17)],fill=accent,width=2)
        poly([(14,18),(16,16),(18,18),(18,21),(14,21)],fill=pale)
    elif category=='dungeon':
        poly([(8,22),(8,14),(12,9),(20,9),(24,14),(24,22),(21,22),(21,15),(19,13),(13,13),(11,15),(11,22)],fill=pale)
        rect((14,16,18,21),fill=outline)
        line([(14,21),(18,21)],fill=accent,width=2)
    elif category=='resource':
        poly([(16,8),(23,13),(23,20),(17,24),(9,20),(9,14)],fill=pale)
        poly([(16,12),(20,14),(20,18),(16,21),(12,18),(12,15)],fill=side)
        line([(13,16),(16,12),(20,15)],fill=accent,width=2)
    else:
        poly([(8,11),(24,11),(24,14),(20,17),(18,17),(18,20),(22,20),(22,23),(10,23),(10,20),(14,20),(14,17),(10,17),(8,15)],fill=pale)
        line([(10,13),(22,13)],fill=accent)
    return image

def parts(realm,cat):
    # Facing boards, bracket feet and side depth are separate editable cubes.
    # Visual placeholders can be attached to static item displays later.
    if realm=='articuno':
        shape=[('Wing spine','Mount',(2,4,6.45),(14,12,8.0),False),
               ('Cold crown','Wing',(4,12,6.6),(12,13.3,8.05),False),
               ('Left feather tip','Wing',(1,5.5,6.6),(3.2,11.2,8.05),False),
               ('Right feather tip','Wing',(12.8,5.5,6.6),(15,11.2,8.05),False)]
    elif realm=='zapdos':
        shape=[('Copper frame','Mount',(1.8,4.25,6.7),(14.2,11.75,8.25),False),
               ('Gable ridge','Fold',(6.45,11.7,6.5),(9.55,13.75,8.25),False),
               ('West gutter','Fold',(1.2,6.0,6.45),(2.5,10.5,8.4),False),
               ('East gutter','Fold',(13.5,6.0,6.45),(14.8,10.5,8.4),False)]
    elif realm=='moltres':
        shape=[('Fired body','Mount',(1.9,4,6.35),(14.1,11.9,8.05),False),
               ('Split left crest','Inlay',(3,11.45,6.45),(6,13.85,8.15),False),
               ('Split right crest','Inlay',(10,11.45,6.45),(13,13.85,8.15),False),
               ('Sill','Inlay',(4.7,2.5,6.35),(11.3,4.25,8.05),False)]
    else:
        shape=[('Guide plate','Mount',(2.2,3.8,6.35),(13.8,12.3,8.1),False)]
    shape.append(('Legible inset','Face',(3.45,4.5,8.08),(12.55,11.25,8.5),True))
    # No inventory proportions depend on backing; these profiles differ visibly in world.
    if cat=='station':
        shape.extend([('Lower apron','Mount',(2.75,3.35,7.9),(13.25,4.45,9.05),False),
                      ('Left anvil peg','Mount',(3.05,2.4,6.85),(4.28,3.65,8.25),False),
                      ('Right anvil peg','Mount',(11.72,2.4,6.85),(12.95,3.65,8.25),False)])
    return shape

def texture(key,realm):
    im=Image.new('RGBA',(64,64)); d=ImageDraw.Draw(im)
    im.paste(icon(key,True),(0,0))
    _,dark,side,light,_,accent=PROFILES[realm]
    d.rectangle((32,0,63,31),fill=side)
    d.rectangle((32,0,63,31),outline=dark,width=2)
    d.line((33,2,62,2),fill=light,width=2)
    d.line((35,29,61,28),fill=accent)
    d.rectangle((32,32,63,63),fill=dark)
    d.line((34,35,34,60),fill=light)
    d.line((38,33,61,33),fill=side)
    return png(im)

def models(key):
    label,realm,cat=ASSETS[key]
    t=texture(key,realm)
    uid=lambda k:str(uuid5(NAMESPACE_URL,NS+'/'+key+'/'+str(k)))
    els=[];ed=[];groups=defaultdict(list)
    for i,(name,group,a,b,symbol) in enumerate(parts(realm,cat)):
        eid=uid(i);groups[group].append(eid)
        face={}
        for side in FACES:
            if side=='south' and symbol:u=[.1,.1,7.9,7.9]
            elif side in ('south','up'):u=[8.1,.1,15.9,7.9]
            else:u=[8.1,8.1,15.9,15.9]
            face[side]={'texture':'#0','uv':u}
        xyz={'from':a,'to':b}
        els.append(dict(xyz,faces=face))
        ed.append(dict(xyz,name=name,origin=[8,8,8],uuid=eid,type='cube',box_uv=False,
                       faces={s:dict(texture=0,uv=[v*4 for v in d['uv']]) for s,d in face.items()}))
    disp=dict(gui=pose([8,22,0],[0,0,0],1.0),ground=pose([0,0,0],[0,2.5,0],.55),
              fixed=pose([0,0,0],[0,0,0],1))
    for hand in ('righthand','lefthand'):
        disp['firstperson_'+hand]=pose([5,22,6],[0,1.7,0],.63)
        disp['thirdperson_'+hand]=pose([0,6,8],[0,2.5,0],.75)
    tex=NS+':item/plate_'+key
    m=dict(gui_light='front',textures={'0':tex,'particle':tex},elements=els,display=disp)
    bb=dict(name=label,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            credit='ORIGINS original waycraft art',resolution=dict(width=64,height=64),
            elements=ed,display=disp,
            outliner=[dict(name=n,uuid=uid(n),origin=[8,8,8],children=ids,export=True,visibility=True)
                      for n,ids in groups.items()],
            textures=[dict(name='plate_'+key+'.png',id='0',uuid=uid('texture'),internal=True,
                           mode='bitmap',width=64,height=64,uv_width=64,uv_height=64,
                           source='data:image/png;base64,'+b64encode(t).decode())])
    return m,bb,t

def bind_quality(original):
    old=original.get('overrides',[])
    values=set(QUALITY_CMD.values())
    if any(r['predicate'].get('custom_model_data') in values for r in old):
        raise ValueError('A reserved quality CMD is already in use')
    low,high=min(values),max(values)
    start=[r for r in old if r['predicate'].get('custom_model_data',0)<low]
    end=[r for r in old if r['predicate'].get('custom_model_data',0)>high]
    if start+end!=old:raise ValueError('Paper overrides are not in threshold order')
    base={k:v for k,v in original.items() if k!='overrides'}
    restore=NS+':item/quality_base_paper'
    new=[dict(predicate={'custom_model_data':n},model=NS+':item/'+key) for key,n in QUALITY_CMD.items()]
    new.append(dict(predicate={'custom_model_data':high+1},model=restore))
    new.extend(dict(r,predicate=dict(r['predicate'],custom_model_data=high+1)) for r in start)
    candidate=dict(base,overrides=start+new+end)
    for key,n in QUALITY_CMD.items():assert pick(candidate,n)==NS+':item/'+key
    for n in (None,0,*range(421750,423251),424000,500000):
        if n in values:continue
        a,b=pick(original,n),pick(candidate,n)
        assert a==b or (a is None and b==restore),(n,a,b)
    return candidate,base

def build(output,underlay=None,quality_ids=False):
    output.mkdir(parents=True,exist_ok=True)
    kit=output/'ORIGINS-Waycraft-Art.zip'
    editor=output/'ORIGINS-Waycraft-Blockbench.zip'
    user_meta=dict(pack=dict(pack_format=34,description='ORIGINS · Wayfinding and craft facings'))
    under={}
    if underlay:
        with ZipFile(underlay) as z:under={k:z.read(k) for k in z.namelist() if not k.endswith('/')}
        if json.loads(under['pack.mcmeta'])['pack']['pack_format']!=34: raise ValueError('Only Java 1.21.1 is supported')
    if quality_ids and not underlay: raise ValueError('Bind reserved paper IDs only over an explicit complete underlay.')
    payload={}
    path='assets/'+NS+'/'
    with ZipFile(editor,'w') as b:
        for key,(label,realm,cat) in ASSETS.items():
            p=png(icon(key))
            payload[path+'textures/item/'+key+'.png']=p
            payload[path+'models/item/'+key+'.json']=dict(parent='minecraft:item/generated',textures={'layer0':NS+':item/'+key})
            stable_write(b,'sprites/'+key+'.png',p)
            if not isinstance(cat,int):
                m,bb,t=models(key)
                payload[path+'textures/item/plate_'+key+'.png']=t
                payload[path+'models/item/plate_'+key+'.json']=m
                stable_write(b,'plates/'+key+'.bbmodel',bb)
        contract=dict(version=1,default_gameplay_changed=False,reserved_paper_predicates=QUALITY_CMD,
                      paper_bound_only_in_combined=quality_ids,
                      usage=TAGS,assets={k:dict(name=v[0],owner=v[1],kind=v[2],
                      inventory=NS+':item/'+k,
                      facing=NS+':item/plate_'+k if not isinstance(v[2],int) else None)
                                  for k,v in ASSETS.items()})
        stable_write(b,'Waycraft-Contracts.json',contract)
    # Namespaced-only source by default: no vanilla file, atlas or prior art touched.
    assert all(k.startswith(path) for k in payload)
    with ZipFile(kit,'w') as z:
        for key,v in sorted(payload.items()):stable_write(z,key,v)
        stable_write(z,'pack.mcmeta',user_meta)
    (output/'Waycraft-Contracts.json').write_text(json.dumps(contract,indent=2)+'\n')
    if under:
        affected=set(under)&set(payload)
        if affected:raise ValueError('Namespaced collision; remove older Waycraft before bundling: '+str(sorted(affected)))
        ok_to_patch=set()
        layer=dict(payload)
        if quality_ids:
            paper='assets/minecraft/models/item/paper.json'
            original=json.loads(under[paper]) if paper in under else {
                'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/paper'}}
            layer[paper],layer[path+'models/item/quality_base_paper.json']=bind_quality(original)
            ok_to_patch.add(paper)
        with ZipFile(output/'ORIGINS-Waycraft-Combined.zip','w') as z:
            for key,v in sorted((under|layer).items()):stable_write(z,key,v)
        with ZipFile(output/'ORIGINS-Waycraft-Combined.zip') as z:
            assert z.testzip() is None and all(z.read(k)==v for k,v in under.items() if k not in ok_to_patch)
    with ZipFile(kit) as z, ZipFile(editor) as b:
        assert z.testzip() is None and b.testzip() is None
        assert len(ASSETS)==17 and len(QUALITY)==3
        seen=set()
        for k,(_,_,cat) in ASSETS.items():
            sprite=b.read('sprites/'+k+'.png')
            assert sprite==z.read(path+'textures/item/'+k+'.png') and sprite not in seen
            seen.add(sprite)
            im=Image.open(BytesIO(sprite))
            assert im.size==(32,32) and im.mode=='RGBA' and im.getextrema()[3]==(0,255)
            if isinstance(cat,int):continue
            e=json.loads(b.read('plates/'+k+'.bbmodel'))
            m=json.loads(z.read(path+'models/item/plate_'+k+'.json'))
            t=z.read(path+'textures/item/plate_'+k+'.png')
            assert b64decode(e['textures'][0]['source'].split(',')[1])==t
            assert e['display']==m['display']
            assert len(e['elements'])==len(m['elements'])
            for a,c in zip(e['elements'],m['elements']):
                assert list(a['from'])==list(c['from']) and list(a['to'])==list(c['to'])
                assert all(a['faces'][f]['uv']==[v*4 for v in c['faces'][f]['uv']] for f in FACES)
        assert all(n=='pack.mcmeta' or n.startswith(path) for n in z.namelist())
    print('PASS: 17 transparent sprites, 14 editable plate models, namespace-only default pack.' +
          (' Verified exact reserved paper routes and preserved the prior 423212 repair kit.' if quality_ids else ''))

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',type=Path,default=Path('build/waycraft'))
    cli.add_argument('--underlay',type=Path)
    cli.add_argument('--bind-quality-paper',action='store_true')
    a=cli.parse_args();build(a.output,a.underlay,a.bind_quality_paper)
if __name__=='__main__':main()
