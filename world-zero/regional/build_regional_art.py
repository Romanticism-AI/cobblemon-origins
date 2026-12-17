"""Optional 1.21.1 art for dormant Zapdos and Moltres profession gear."""
import argparse
from base64 import b64encode,b64decode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
import sys
from uuid import uuid5,NAMESPACE_URL
from zipfile import ZipFile
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'articuno'))
try:
    from build_starter_art import stable_write, png, FACES, pose, pick
finally:
    sys.path.pop(0)

NS='origins_regional'
ITEMS={
    'stormkeeper_shears':('Stormkeeper Shears','shears',423230),
    'stormfern_fiber':('Stormfern Fiber','string',423231),
    'ashford_pick':('Ashford Pick','wooden_pickaxe',423232),
    'blackglass_copper':('Blackglass Copper','raw_copper',423233),
}
PAL={
    'reed':('#2b4437','#547454','#839d61','#b6bf73','#e9d998'),
    'patina':('#253d39','#37635a','#587f6f','#81ab92','#b6d8ac'),
    'brass':('#54402a','#896937','#b99150','#dbb867','#f2d98b'),
    'forge':('#362529','#684039','#a05439','#ca784c','#f6b572'),
    'ash':('#28262e','#42323b','#63474c','#896066','#c49389'),
    'wood':('#302322','#55332b','#794934','#a66840','#d29152'),
}
D='#23232a'

def sprite(key):
    im=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(im)
    def p(mat,n,pts): d.polygon(pts,fill=PAL[mat][n])
    def line(mat,n,pts,w=1): d.line(pts,fill=PAL[mat][n],width=w)
    def edge(pts):d.polygon(pts,fill=D)
    if key=='stormkeeper_shears':
        # Open jaws read as a two-finger aperture even at vanilla hotbar scale.
        edge([(3,24),(5,19),(9,18),(12,20),(14,17),(13,14),(18,9),(27,4),(25,9),(20,16),(24,16),
              (28,13),(29,15),(27,19),(21,22),(17,21),(16,24),(16,28),(13,30),(10,27),(7,29),(3,28)])
        p('patina',2,[(4,24),(6,20),(10,20),(11,23),(9,27),(5,27)])
        p('patina',2,[(12,23),(15,21),(15,26),(13,28),(11,26)])
        d.polygon([(6,23),(8,22),(9,23),(8,25),(6,26)],fill=(0,0,0,0))
        p('patina',3,[(15,14),(19,10),(26,6),(22,11),(18,17)])
        p('patina',2,[(19,18),(24,18),(27,15),(26,18),(22,20),(19,20)])
        line('patina',4,[(18,12),(22,9),(25,7)])
        line('patina',4,[(20,18),(24,18),(26,16)])
        p('brass',2,[(12,17),(15,15),(18,16),(20,18),(17,21),(13,21)])
        p('brass',4,[(13,17),(16,16),(17,17),(16,18),(13,18)])
        d.point((16,19),fill=D)
    elif key=='stormfern_fiber':
        # One spring curl and a tail bound in silt-gold; not a re-textured string.
        edge([(4,24),(8,19),(9,13),(12,7),(17,3),(23,4),(28,8),(29,13),(25,18),(20,19),(17,16),
              (18,12),(23,10),(25,12),(23,15),(21,15),(20,16),(24,16),(26,12),(25,9),(21,7),(16,8),
              (13,12),(14,17),(17,19),(22,21),(21,25),(16,26),(12,24),(7,29),(3,28)])
        p('reed',2,[(5,26),(9,20),(10,13),(13,8),(17,5),(22,5),(27,9),(28,13),(24,17),(20,18),
                    (18,15),(19,13),(23,11),(24,12),(22,14),(20,14),(19,16),(23,17),(26,14),(27,11),
                    (24,8),(21,7),(17,7),(14,10),(12,14),(13,18),(17,21),(20,22),(19,24),(15,24),
                    (11,22),(7,27)])
        line('reed',4,[(10,16),(12,11),(15,8),(18,6),(22,6)])
        line('reed',3,[(8,21),(10,18),(13,18),(15,20),(20,22)])
        line('brass',3,[(10,21),(13,24)],2)
        line('brass',4,[(11,21),(13,23)])
    elif key=='ashford_pick':
        # Broad and low chisel-like crown; visible orange-swaged ferrule.
        edge([(3,25),(16,13),(13,11),(8,13),(5,11),(7,7),(12,4),(20,3),(25,6),(29,11),(29,15),
              (26,17),(22,15),(20,16),(7,29),(4,29)])
        p('wood',2,[(5,25),(17,13),(21,15),(6,27),(4,27)])
        line('wood',4,[(6,25),(13,19),(16,16)])
        p('ash',2,[(6,10),(8,8),(13,5),(20,4),(24,7),(28,11),(28,14),(26,15),(24,13),
                  (22,10),(17,8),(13,8),(9,11)])
        p('ash',3,[(7,9),(13,6),(19,5),(23,7),(22,8),(19,7),(13,7),(9,9)])
        p('ash',1,[(22,9),(26,10),(28,13),(27,15),(24,13)])
        p('forge',2,[(16,10),(19,9),(23,12),(22,15),(20,16),(16,14)])
        line('forge',4,[(17,10),(20,10),(22,12)])
        d.point((19,14),fill=PAL['forge'][0])
    else:
        # Warm copper is confined to sheared ore seams, not loose flame.
        edge([(3,24),(4,18),(8,15),(9,10),(15,6),(20,7),(24,11),(27,11),(29,16),(28,24),(23,28),(11,29),(6,27)])
        p('ash',2,[(4,23),(6,18),(10,15),(11,10),(15,8),(20,8),(23,12),(27,13),(28,17),(27,23),(22,26),(11,27),(7,25)])
        p('ash',3,[(6,18),(10,16),(12,11),(16,9),(20,10),(21,12),(17,16),(13,16),(10,20),(8,20)])
        p('ash',1,[(9,23),(12,21),(18,22),(22,18),(26,15),(27,18),(25,23),(22,25),(11,26)])
        p('forge',2,[(7,21),(11,18),(14,18),(17,14),(20,14),(23,11),(25,13),(23,16),(19,17),
                    (17,21),(13,22),(11,24),(8,24)])
        line('forge',4,[(8,22),(12,19),(15,19),(18,15),(20,15),(24,12)])
        line('forge',2,[(17,24),(20,22),(23,22),(25,20)])
        d.point((20,22),fill=PAL['forge'][4])
    return im

G={
'stormkeeper_shears':[
 ('Pivot seal','Verdigris hinge','brass',(6.4,7.5,6.72),(9.85,10.3,9.28)),
 ('Pivot inset','Verdigris hinge','patina',(7.25,8.15,6.5),(9.1,9.7,9.5)),
 ('Left return','Reed grip','patina',(4.3,4.0,7),(5.55,8.0,9)),
 ('Right return','Reed grip','patina',(10.25,4.0,7),(11.6,7.9,9)),
 ('Left toe','Reed grip','reed',(5.25,3.6,7),(7.5,4.85,9)),
 ('Right toe','Reed grip','reed',(8.6,3.65,7),(10.4,4.75,9)),
 ('Left inner','Reed grip','patina',(7.0,4.3,7),(8.05,7.7,9)),
 ('Right inner','Reed grip','patina',(8.3,4.4,7),(9.3,7.85,9)),
 ('Lower jaw heel','Open jaw','patina',(5.8,9.6,7),(7.85,11.85,8.9)),
 ('Lower jaw face','Open jaw','patina',(4.75,11.1,7.15),(6.55,13.5,8.8)),
 ('Lower jaw tip','Open jaw','patina',(4.1,12.1,7.3),(5.25,14.55,8.6)),
 ('Upper jaw heel','Open jaw','patina',(8.75,9.8,7.15),(10.6,11.6,8.8)),
 ('Upper jaw face','Open jaw','patina',(9.8,11.15,7.15),(11.65,13.75,8.8)),
 ('Upper jaw tip','Open jaw','patina',(10.9,13.25,7.3),(12.75,15.2,8.55)),
],
'stormfern_fiber':[
 ('Stalk bend','Split stalk','reed',(4.6,3.25,7.45),(6.35,6.15,8.6)),
 ('Stalk middle','Split stalk','reed',(5.8,5.85,7.3),(7.2,8.85,8.8)),
 ('Curl rise','Fiddle curl','reed',(6.6,8.65,7.05),(8.35,11.25,8.95)),
 ('Curl shoulder','Fiddle curl','reed',(7.85,10.85,6.8),(11.8,12.4,9.2)),
 ('Curl outer turn','Fiddle curl','reed',(11.3,8.15,6.85),(12.85,11.65,9.15)),
 ('Curl lower lip','Fiddle curl','reed',(9.3,7.85,7.1),(12.2,9.1,8.9)),
 ('Curl inward end','Fiddle curl','patina',(9.1,8.65,7.2),(10.6,10.15,8.8)),
 ('Side blade tang','Split stalk','reed',(6.9,6.15,7.3),(9.4,7.4,8.75)),
 ('Trailing leaf tip','Split stalk','reed',(8.9,5.45,7.5),(10.8,6.6,8.45)),
 ('Silt thread','Binding','brass',(5.65,5.4,7.15),(7.3,6.25,9.0)),
],
'ashford_pick':[
 ('Baked ashwood haft','Hand grip','wood',(7.2,1.9,7.2),(8.8,11.05,8.8)),
 ('Soot wrap','Hand grip','ash',(7.1,2.15,7.1),(8.9,4.65,8.9)),
 ('Hot collar','Forged socket','forge',(6.5,9.7,6.6),(9.5,12.85,9.4)),
 ('Wear pin','Forged socket','brass',(7.45,10.45,6.4),(8.55,11.55,9.55)),
 ('Dull poll','Ashglass crown','ash',(5.05,10.35,6.8),(7.0,12.65,9.15)),
 ('Square backing','Ashglass crown','ash',(4.05,9.95,6.85),(5.25,12.45,9.15)),
 ('Upper stepped slate','Ashglass crown','ash',(8.65,11.45,6.65),(11.15,13.35,9.35)),
 ('Sloping front slate','Ashglass crown','ash',(10.75,10.65,6.8),(13.05,12.55,9.2)),
 ('Broad flattened bill','Ashglass crown','ash',(12.5,9.45,7.0),(14.45,11.35,9.0)),
 ('Copper-backed tip','Ashglass crown','forge',(13.95,9.45,7.15),(14.65,10.45,8.85)),
],
'blackglass_copper':[
 ('Basalt rind','Core mass','ash',(4.25,4.4,5.3),(11.85,8.25,11.55)),
 ('Broad shear plane','Core mass','ash',(5.0,7.95,5.65),(11.15,10.55,10.85)),
 ('High angular portion','Core mass','ash',(7.05,10.2,6.9),(10.4,11.35,9.65)),
 ('Cracked front flake','Core mass','ash',(4.95,5.35,4.5),(7.55,8.95,5.5)),
 ('Uneven lower spur','Core mass','ash',(10.4,4.7,5.8),(12.65,6.85,9.4)),
 ('Copper seam deep','Exposed metallic seam','forge',(5.85,5.35,5.02),(8.75,6.4,5.52)),
 ('Copper seam step','Exposed metallic seam','forge',(7.95,6.25,5.08),(9.45,8,5.62)),
 ('Sheared seam face','Exposed metallic seam','forge',(8.8,7.7,5.25),(11.5,8.8,5.72)),
 ('Edge deposit','Exposed metallic seam','forge',(11.02,7.65,5.5),(11.95,8.7,7.4)),
 ('Faint secondary glint','Exposed metallic seam','forge',(9.1,5.3,5.19),(11.7,5.85,5.44)),
 ('Opposed cleft heel','Exposed metallic seam','forge',(4.8,6.2,11.43),(8.25,7.05,11.72)),
 ('Opposed cleft climb','Exposed metallic seam','forge',(7.6,6.85,11.48),(9.1,8.24,11.72)),
 ('Center cleft continuation','Exposed metallic seam','forge',(8.45,8.15,10.75),(9.9,9.09,11.15)),
 ('Center cleft flick','Exposed metallic seam','forge',(9.55,8.84,10.68),(10.95,9.44,11.03)),
],
}

def atlas():
    im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
    for row,(material,ramp) in enumerate(PAL.items()):
        for idx,face in enumerate(FACES):
            x,y=idx*9,row*9
            shade=(3,1,2,2,4,1)[idx]
            d.rectangle((x,y,x+7,y+7),fill=ramp[shade])
            for k in (0,2,6):
                col = ramp[max(0,shade-1)] if k!=2 else ramp[min(4,shade+1)]
                if material in ('reed','wood'):
                    d.line((x+k,y+1,x+max(0,k-1),y+6),fill=col)
                else:
                    d.line((x+1,y+k,x+6,y+min(7,k+1)),fill=col)
            d.point((x+6,y+2),fill=ramp[0]);d.point((x+1,y+6),fill=ramp[min(4,shade+1)])
    return png(im)

def models(key,tex):
    elements,editor,groups=[],[],defaultdict(list)
    uuid=lambda k:str(uuid5(NAMESPACE_URL,NS+'/'+key+'/'+str(k)))
    for i,(name,group,mat,a,z) in enumerate(G[key]):
        assert all(0<=l<h<=16 for l,h in zip(a,z))
        r=list(PAL).index(mat); x=r*9
        uv={f:[j*9+.12,x+.12,j*9+7.85,x+7.85] for j,f in enumerate(FACES)}
        coord={'from':list(a),'to':list(z)}
        elements.append(dict(coord,faces={f:dict(texture='#0',uv=[k/4 for k in u]) for f,u in uv.items()}))
        eid=uuid(i);groups[group].append(eid)
        editor.append(dict(coord,name=name,uuid=eid,origin=[8,8,8],box_uv=False,type='cube',
                           faces={f:dict(texture=0,uv=u) for f,u in uv.items()}))
    tool=key in ('stormkeeper_shears','ashford_pick')
    display={'gui':pose([12,-22,-26] if tool else [22,-31,-4],[0,0,0],.9),
             'ground':pose([0,0,0],[0,2.5,0],.57),'fixed':pose([0,180,0],[0,0,0],.92)}
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand]=pose([6,-48,15],[.7,1.9,0],.91 if tool else .68)
        display['thirdperson_'+hand]=pose([0,86,10],[0,3.1,0],.96 if tool else .72)
    loc=NS+':item/regional_materials'
    m=dict(gui_light='front',textures={'0':loc,'particle':loc},elements=elements,display=display)
    bb=dict(name=ITEMS[key][0],meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            credit='ORIGINS original regional profession art',resolution={'width':64,'height':64},
            elements=editor,display=display,
            outliner=[dict(name=name,uuid=uuid(name),origin=[8,8,8],children=ids,export=True,visibility=True)
                      for name,ids in groups.items()],
            textures=[dict(id='0',name='Regional Materials.png',namespace=NS,folder='item',internal=True,
                           source='data:image/png;base64,'+b64encode(tex).decode(),mode='bitmap',
                           uuid=uuid('atlas'),width=64,height=64,uv_width=64,uv_height=64)])
    return m,bb

def override(key,base,cmd,original):
    old=original.get('overrides',[])
    if any(rule['predicate'].get('custom_model_data')==cmd for rule in old):
        raise ValueError(f'{base} CMD {cmd} is already in use')
    idx=next((i for i,r in enumerate(old) if r['predicate'].get('custom_model_data',0)>cmd),len(old))
    plain={k:v for k,v in original.items() if k!='overrides'}
    fix=NS+':item/base_'+base
    extra=[dict(predicate={'custom_model_data':cmd},model=NS+':item/'+key),
           dict(predicate={'custom_model_data':cmd+1},model=fix)]
    for r in old[:idx]:
        extra.append(dict(r,predicate=dict(r['predicate'],custom_model_data=cmd+1)))
    return dict(plain,overrides=old[:idx]+extra+old[idx:]),plain

def build(path,underlay=None):
    path.mkdir(parents=True,exist_ok=True)
    packpath=path/'ORIGINS-Regional-Professions-Art.zip'
    bbpath=path/'ORIGINS-Regional-Professions-Blockbench.zip'
    tex=atlas(); prefix=f'assets/{NS}/'
    rules={}
    meta={'pack':{'pack_format':34,'description':'ORIGINS · Regional Professions (optional)'}}
    old={}
    if underlay:
        with ZipFile(underlay) as f:
            old={n:f.read(n) for n in f.namelist() if not n.endswith('/')}
        if json.loads(old['pack.mcmeta'])['pack']['pack_format']!=34:
            raise ValueError('Only the ORIGINS Java 1.21.1 resource format is supported.')
    over={}
    over[prefix+'textures/item/regional_materials.png']=tex
    with ZipFile(bbpath,'w') as b:
        stable_write(b,'Regional Materials.png',tex)
        for key,(name,base,cmd) in ITEMS.items():
            loc=f'assets/minecraft/models/item/{base}.json'
            plain={'parent':'minecraft:item/'+('handheld' if base=='wooden_pickaxe' else 'generated'),
                   'textures':{'layer0':'minecraft:item/'+base}}
            original=json.loads(old[loc]) if loc in old else plain
            over[loc],fallback=override(key,base,cmd,original)
            over[prefix+'models/item/base_'+base+'.json']=fallback
            m,bb=models(key,tex); icon=png(sprite(key))
            over[prefix+f'models/item/{key}.json']=m
            over[prefix+f'textures/item/{key}.png']=icon
            stable_write(b,key+'.bbmodel',bb)
            stable_write(b,key+'.png',icon)
            rules[key]=(loc,base,cmd,original)
        stable_write(b,'README.txt','Minecraft Java 1.21.1 • Separate original pixel icons and four editable BB models with embedded textures. No mechanics or realm activation.')
    with ZipFile(packpath,'w') as p:
        stable_write(p,'pack.mcmeta',meta)
        for key,v in sorted(over.items()): stable_write(p,key,v)
    if underlay:
        combined=path/'ORIGINS-Regional-Professions-Combined.zip'
        with ZipFile(combined,'w') as o:
            for key,v in sorted((old|over).items()): stable_write(o,key,v)
        with ZipFile(combined) as c:
            assert c.testzip() is None
            assert all(c.read(k)==old[k] for k in old.keys()-over.keys())
    with ZipFile(packpath) as p,ZipFile(bbpath) as b:
        assert p.testzip() is None and b.testzip() is None
        for key,(loc,base,cmd,original) in rules.items():
            m=json.loads(p.read(prefix+f'models/item/{key}.json'))
            bb=json.loads(b.read(key+'.bbmodel'))
            pi=p.read(prefix+f'textures/item/{key}.png')
            assert pi==b.read(key+'.png')
            im=Image.open(BytesIO(pi))
            assert im.size==(32,32) and im.mode=='RGBA' and im.getextrema()[3]==(0,255)
            assert bb['name']==ITEMS[key][0] and bb['display']==m['display']
            assert b64decode(bb['textures'][0]['source'].split(',')[1])==tex
            assert [e['uuid'] for e in bb['elements']]==list(dict.fromkeys(e['uuid'] for e in bb['elements']))
            assert set(sum((g['children'] for g in bb['outliner']),[]))=={e['uuid'] for e in bb['elements']}
            for left,right in zip(m['elements'],bb['elements'],strict=True):
                assert all(left[k]==right[k] for k in ('from','to'))
                assert all(left['faces'][f]['uv']==[v/4 for v in right['faces'][f]['uv']] for f in FACES)
            patched=json.loads(p.read(loc))
            assert pick(patched,cmd)==NS+':item/'+key
            for n in (None,0,*range(421750,423260),424000,500000):
                if n==cmd: continue
                before=pick(original,n);after=pick(patched,n)
                assert before==after or (before is None and after==NS+':item/base_'+base),(base,n,before,after)
    print('PASS: Four independent 32px icons, editable textured models, adjacent model IDs and underlay preservation.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',type=Path,default=Path('build/regional-art'))
    cli.add_argument('--underlay',type=Path)
    args=cli.parse_args()
    build(args.output,args.underlay)
