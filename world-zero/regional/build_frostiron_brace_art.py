"""Original volumetric Frostiron Brace for Java 1.21.1, no stat or equip changes."""
import argparse
from base64 import b64encode,b64decode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
from zipfile import ZipFile
from PIL import Image,ImageDraw

from build_moraine_field_art import ITEMS,binding,sprite,NS as PREVIOUS
from build_regional_art import FACES,pick,png,pose,stable_write

KEY='frostiron_brace'; LABEL,BASE,CMD=ITEMS[KEY]
NS='origins_frostiron_brace'; REF=NS+':item/'+KEY
FORMATS=34
P={
 'iron':('#253346','#445361','#64778a','#9cb3bc','#d6ebed'),
 'ice':('#294557','#496f87','#6da3bb','#a4d4df','#e9f3ef'),
 'pine':('#332923','#644a3a','#84674b','#aa8355','#d2b280'),
 'copper':('#4b332e','#815744','#ad7454','#df9f64','#f1ce8d'),
}
# Chunky fantasy construction, no real manufacturing parameters. Separate groups
# are the structural reading at 32px: a C-shaped outer cast, dark recessed insert,
# broad wood socket and two tiny stamped nubs. Not a featureless square ingot.
PARTS=[
 ('Lower folded heel','Frostiron crescent','iron',(3.1,3.0,6.2),(6.95,6.5,9.8)),
 ('Outer lower turn','Frostiron crescent','iron',(2.65,5.5,6.05),(6.6,8.8,9.95)),
 ('External vertical facet','Frostiron crescent','iron',(2.3,8.4,6.15),(6.25,11.65,9.85)),
 ('Shoulder crown','Frostiron crescent','iron',(3.35,11.15,6.3),(7.65,13.9,9.7)),
 ('Overhanging crown','Frostiron crescent','iron',(6.88,12.55,6.4),(11.7,14.2,9.6)),
 ('Button-shaped open upper lip','Frostiron crescent','iron',(10.8,11.35,6.55),(13.75,13.8,9.45)),
 ('Bright top seam','Glaze facets','ice',(5.25,13.65,7),(10.4,14.43,9)),
 ('Leading edge fracture','Glaze facets','ice',(2.25,8.1,6.8),(3.3,11.65,9.2)),
 ('Lower inner riser','Glaze facets','ice',(5.8,6.85,6.6),(7.35,9.3,9.4)),
 ('Upper inner riser','Glaze facets','ice',(5.5,9.15,6.6),(7.0,11.35,9.4)),
 ('Pine receiver inset','Frostpine socket','pine',(6.05,3.5,6.35),(10.85,6.45,9.65)),
 ('Pine stepped receiver tip','Frostpine socket','pine',(10.4,3.87,6.7),(13.6,6.0,9.3)),
 ('Dark underside bite','Frostpine socket','pine',(7.1,3.15,6.75),(10.55,4,9.25)),
 ('Warm outer heel tab','Copper stamps','copper',(3.45,3.5,5.98),(5.55,5.4,6.3)),
 ('Warm crown stamp','Copper stamps','copper',(10.8,12.2,5.98),(12.9,13.55,6.8)),
 ('Socket witness on opposite cheek','Copper stamps','copper',(7.28,4.2,9.62),(8.9,5.57,10.03)),
 ('Crown witness on opposite cheek','Copper stamps','copper',(11.0,12.1,9.32),(12.9,13.43,9.7)),
]
def atlas():
    im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
    for row,(name,p) in enumerate(P.items()):
        for i,face in enumerate(FACES):
            x,y=i*9,row*9;mid=(3,1,2,2,4,1)[i]
            d.rectangle((x,y,x+7,y+7),fill=p[mid])
            if name=='pine':
                d.line([(x+1,y+5),(x+3,y+5),(x+5,y+4),(x+6,y+4)],fill=p[0])
                d.line([(x+2,y+1),(x+4,y+1),(x+7,y+2)],fill=p[min(4,mid+1)])
            elif name=='ice':
                d.line([(x+1,y+1),(x+2,y+1),(x+5,y+4)],fill=p[min(4,mid+1)],width=2)
                d.point((x+5,y+6),fill=p[max(0,mid-1)])
            else:
                d.line([(x+1,y+1),(x+3,y+1),(x+6,y+4)],fill=p[min(4,mid+1)])
                d.line([(x+1,y+5),(x+2,y+6),(x+5,y+6)],fill=p[max(0,mid-1)])
            d.line([(x,y+7),(x+7,y+7)],fill=p[max(0,mid-1)])
    return png(im)

def models():
    tex=atlas();components=[];editable=[];groups=defaultdict(list)
    stable_id=lambda v:str(uuid5(NAMESPACE_URL,NS+'/'+str(v)))
    for i,(name,group,p,a,b) in enumerate(PARTS):
        assert all(0<=x<y<=16 for x,y in zip(a,b))
        y=list(P).index(p)*9
        refs={}
        for k,f in enumerate(FACES):
            x=k*9
            refs[f]={'texture':'#0','uv':[(x+.125)/4,(y+.125)/4,(x+7.875)/4,(y+7.875)/4]}
        coords={'from':list(a),'to':list(b)}
        components.append(dict(coords,faces=refs))
        eid=stable_id(i);groups[group].append(eid)
        editable.append(dict(coords,name=name,uuid=eid,origin=[8,8,8],type='cube',box_uv=False,
            faces={f:dict(texture=0,uv=[v*4 for v in q['uv']]) for f,q in refs.items()}))
    aim=dict(gui=pose([16,-26,-27],[0,0,0],1.02),
             ground=pose([0,0,-14],[0,2.6,0],.55),
             fixed=pose([0,180,0],[0,0,0],.91))
    for hand in ('righthand','lefthand'):
        aim['firstperson_'+hand]=pose([9,17,12],[.45,1.75,.20],.80)
        aim['thirdperson_'+hand]=pose([0,80,10],[0,3,0],.78)
    src=NS+':item/materials'
    model=dict(gui_light='front',textures={'0':src,'particle':src},display=aim,elements=components)
    bb=dict(name=LABEL,credit='ORIGINS — original Frostiron Brace',
            meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            resolution=dict(width=64,height=64),display=aim,elements=editable,
            outliner=[dict(name=g,uuid=stable_id('group:'+g),origin=[8,8,8],children=ids,export=True,visibility=True)
                      for g,ids in groups.items()],
            textures=[dict(id='0',name='Frostiron Brace Materials.png',uuid=stable_id('atlas'),internal=True,
                           mode='bitmap',width=64,height=64,uv_width=64,uv_height=64,
                           source='data:image/png;base64,'+b64encode(tex).decode())])
    return model,bb,tex

def integrate(original):
    old=original.get('overrides',[])
    known=PREVIOUS+':item/'+KEY
    exact=[r for r in old if r['predicate'].get('custom_model_data')==CMD]
    if exact:
        if len(exact)!=1 or exact[0]['predicate']!={'custom_model_data':CMD} or exact[0]['model']!=known:
            raise ValueError('Unknown iron_ingot 423240 owner; refusing to overwrite it')
        new=dict(original,overrides=[dict(r,model=REF) if r is exact[0] else r for r in old])
        extra={}
    else:
        reference,base=binding(KEY,BASE,CMD,original)
        new=dict(reference,overrides=[
            dict(r,model=REF) if r['model']==known and r['predicate']=={'custom_model_data':CMD} else
            dict(r,model=NS+':item/base_'+BASE) if r['model']==PREVIOUS+':item/base_'+BASE and r not in old else r
            for r in reference['overrides']])
        extra={f'assets/{NS}/models/item/base_{BASE}.json':base}
    for v in (None,0,*range(421800,423253),424000,500000):
        if v==CMD:assert pick(new,v)==REF
        else:
            a,b=pick(original,v),pick(new,v)
            assert a==b or (a is None and b==NS+':item/base_'+BASE),(v,a,b)
    return new,extra

def build(out,contract,underlay):
    expected=json.loads(contract.read_bytes())['items'][KEY]
    assert (expected['name'],expected['base'],expected['cmd'])==(LABEL,BASE,CMD) and expected['producer']=='Artisan'
    out.mkdir(parents=True,exist_ok=True)
    under={}
    if underlay:
        with ZipFile(underlay) as z:under={k:z.read(k) for k in z.namelist() if not k.endswith('/')}
        assert json.loads(under['pack.mcmeta'])['pack']['pack_format']==FORMATS
    m,bb,t=models(); icon=png(sprite(KEY))
    ap=f'assets/{NS}/'
    target=f'assets/minecraft/models/item/{BASE}.json'
    default=dict(parent='minecraft:item/generated',textures=dict(layer0='minecraft:item/'+BASE))
    classic=json.loads(under[target]) if target in under else default
    root,extra=integrate(classic)
    payload={target:root,ap+'textures/item/materials.png':t,ap+f'textures/item/{KEY}.png':icon,
             ap+f'models/item/{KEY}.json':m,**extra}
    art=out/'ORIGINS-Frostiron-Brace-Art.zip'
    source=out/'ORIGINS-Frostiron-Brace-Blockbench.zip'
    with ZipFile(art,'w') as z:
        stable_write(z,'pack.mcmeta',dict(pack=dict(pack_format=FORMATS,description='ORIGINS | Frostiron Brace held model')))
        for k,v in sorted(payload.items()):stable_write(z,k,v)
    with ZipFile(source,'w') as z:
        stable_write(z,KEY+'.bbmodel',bb)
        stable_write(z,KEY+'.png',icon)
        stable_write(z,'Frostiron Brace Materials.png',t)
    if under:
        combined=out/'ORIGINS-Frostiron-Brace-Combined.zip'
        assert not any(k.startswith(ap) for k in under), 'Prior same-model pack already present'
        with ZipFile(combined,'w') as z:
            for k,v in sorted((under|payload).items()):stable_write(z,k,v)
        with ZipFile(combined) as z:
            assert z.testzip() is None and all(z.read(k)==v for k,v in under.items() if k!=target)
    with ZipFile(art) as p,ZipFile(source) as z:
        assert p.testzip() is None and z.testzip() is None
        file_bb=json.loads(z.read(KEY+'.bbmodel'))
        file_mc=json.loads(p.read(ap+f'models/item/{KEY}.json'))
        assert file_bb['meta']['model_format']=='java_block' and file_bb['display']==file_mc['display']
        assert len(file_bb['outliner'])==4 and len(file_bb['elements'])==17
        group_items=sum((g['children'] for g in file_bb['outliner']),[])
        assert len(group_items)==len(set(group_items)) and set(group_items)=={e['uuid'] for e in file_bb['elements']}
        assert b64decode(file_bb['textures'][0]['source'].split(',')[1])==p.read(ap+'textures/item/materials.png')
        for u,v in zip(file_bb['elements'],file_mc['elements'],strict=True):
            assert all(u[k]==v[k] for k in ('from','to'))
            for f in FACES:assert u['faces'][f]['uv']==[q*4 for q in v['faces'][f]['uv']]
        i=Image.open(BytesIO(z.read(KEY+'.png')))
        assert i.size==(32,32) and i.mode=='RGBA' and i.getextrema()[3]==(0,255)
    (out/'Frostiron-Brace-Verification.json').write_text(json.dumps(dict(name=LABEL,vanilla_base=BASE,
        cmd=CMD,profession_output_sha256=sha256(contract.read_bytes()).hexdigest(),
        verified_editable_named_parts=len(PARTS),prior_model_replaced=any(p['predicate'].get('custom_model_data')==CMD for p in classic.get('overrides',[])),
        physical_client_verified=False,new_equipment_slot=False,mechanics_changed=False),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=Path('build/frostiron-brace'))
    p.add_argument('--recipe-contract',type=Path,default=Path(__file__).resolve().parents[1]/'profession_chains.json')
    p.add_argument('--underlay',type=Path)
    a=p.parse_args();build(a.out,a.recipe_contract,a.underlay)
    print('PASS: 17 named parts, 4 groups, six editable per-face UVs per part, exact held/display routing and preserved neighboring IDs.')
