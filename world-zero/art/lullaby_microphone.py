"""Original F002 held art and optional isolated Java 1.21.1 preview binding."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from PIL import Image,ImageDraw

KEY='lullaby_microphone'
NAME='Lullaby Microphone'
NS='origins_lullaby'
REF=NS+':item/'+KEY
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
CMD=923202  # off-by-default, preview only; not a gameplay item identity
SIDES=('north','east','south','west','up','down')
MATS={
 'rose':('#442333','#783e58','#ab5b75','#d989a0','#f6b9c2'),
 'ebon':('#211b2b','#32243b','#49344f','#725570','#aa8695'),
 'mesh':('#2a202b','#473444','#8e6175','#bc8695','#dec2b7'),
 'ivory':('#665257','#938074','#c8b8a0','#e7d9b9','#fff1d2'),
 'brass':('#513229','#876042','#af7c4b','#d9ac71','#ffe2a6'),
}
# Capsule hangs between physically open swept side mounts. Lower body and
# head taper in two axes; the resonating mesh is lit independently from enamel.
PARTS=(
 ('Core grip','Hand grip','ebon',(7.01,1.5,7.04),(8.96,10.04,8.91)),
 ('Leather sleeve','Hand grip','ebon',(6.87,2.3,6.88),(9.09,7.92,9.13)),
 ('Lower ferrule','Hand grip','brass',(6.78,1.63,6.76),(9.18,2.56,9.21)),
 ('Upper ferrule','Hand grip','brass',(6.8,7.71,6.79),(9.19,8.56,9.25)),
 ('Removable heel cap','Hand grip','rose',(6.94,.91,6.98),(9.08,1.82,9.12)),
 ('Enamel heel button','Hand grip','ivory',(7.4,.69,7.43),(8.62,1.05,8.61)),
 ('Flared resonance cradle','Swept yoke','rose',(5.81,9.14,6.45),(10.24,11.35,9.58)),
 ('Seat underside','Swept yoke','brass',(6.39,8.48,6.64),(9.61,9.42,9.39)),
 ('Left lower sweep','Swept yoke','rose',(4.55,9.65,6.85),(6.17,11.42,9.09)),
 ('Left rising ribbon','Swept yoke','rose',(3.79,10.8,6.98),(5.02,14.15,9.22)),
 ('Left open ear tip','Swept yoke','ivory',(4.01,13.72,7.12),(5.18,14.65,9.09)),
 ('Right lower sweep','Swept yoke','rose',(9.93,9.67,6.91),(11.42,11.58,9.16)),
 ('Right rising ribbon','Swept yoke','rose',(10.94,10.96,6.85),(12.18,15.23,9.25)),
 ('Right open ear tip','Swept yoke','ivory',(10.73,14.96,7.01),(11.99,15.84,9.10)),
 ('Left inner mount','Swept yoke','brass',(4.86,11.01,7.03),(6.02,12.08,8.96)),
 ('Right inner mount','Swept yoke','brass',(9.94,11.13,7.12),(11.27,12.19,8.88)),
 ('Capsule foot','Resonant capsule','brass',(5.95,10.87,6.48),(10.05,12.13,9.62)),
 ('Rounded capsule cage','Resonant capsule','rose',(5.34,11.75,6.06),(10.68,16.27,9.94)),
 ('Mesh face','Resonant capsule','mesh',(5.89,12.22,5.78),(10.14,15.52,6.24)),
 ('Reverse acoustic mesh','Resonant capsule','mesh',(5.91,12.2,9.77),(10.06,15.44,10.27)),
 ('Cream capsule cap','Resonant capsule','ivory',(5.75,15.53,6.02),(10.28,16.98,9.99)),
 ('Cream crown step','Resonant capsule','ivory',(6.42,16.83,6.62),(9.65,17.51,9.51)),
 ('Crown glass bead','Resonant capsule','rose',(7.24,17.39,7.33),(8.82,17.98,8.86)),
 ('Front capsule lower edge','Resonant capsule','brass',(5.97,11.97,5.70),(10.06,12.35,6.12)),
 ('Back capsule lower lip','Resonant capsule','brass',(6.04,11.95,9.91),(9.99,12.32,10.32)),
)
POSE={
 'gui':([12,28,-31],[0,-.7,0],.85),
 'ground':([0,0,0],[0,2.2,0],.52),
 'fixed':([0,180,-5],[0,-.5,0],.80),
 'firstperson_righthand':([13,-20,18],[.9,2.25,.35],.76),
 'firstperson_lefthand':([13,20,-18],[-.9,2.25,.35],.76),
 'thirdperson_righthand':([0,-12,18],[0,2.6,0],.74),
 'thirdperson_lefthand':([0,12,-18],[0,2.6,0],.74),
}


def approval(path):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=CATALOG:
        raise ValueError('Require exact reviewed Stage II catalog v0.22')
    a=json.loads(raw)
    if not any(n.startswith('F002:') and NAME in n for n in a['approvedNotes']):
        raise ValueError('Missing named approval')
    if not any(f['id']=='F002' and f['species']=='Igglybuff' and f['class']=='Priest'
               and f['approval']=='user_approved' for f in a['registry']):
        raise ValueError('Missing exact approved F002 identity')


def png(im):
    out=BytesIO()
    im.save(out,'PNG')
    return out.getvalue()


def atlas():
    im=Image.new('RGB',(64,64),'#2c2430')
    d=ImageDraw.Draw(im)
    for row,(mat,ramp) in enumerate(MATS.items()):
        for col in range(6):
            x,y=8*col,8*row
            mid=(3,2,2,2,4,1)[col]
            d.rectangle((x,y,x+7,y+7),fill=ramp[mid])
            if mat=='mesh':
                d.rectangle((x+1,y+1,x+6,y+6),fill=ramp[1])
                for level in (2,4,6):
                    d.line((x+1,y+level,x+6,y+level),fill=ramp[2 if col in (0,2) else 1])
                    d.point((x+2,y+level),fill=ramp[3])
                    d.point((x+5,y+level),fill=ramp[3])
            elif mat=='ebon':
                for level in (2,5):
                    d.line([(x+1,y+level),(x+6,y+level)],fill=ramp[mid-1])
                    d.point((x+5,y+level+1),fill=ramp[min(mid+1,4)])
            else:
                d.line([(x+1,y+1),(x+4,y+1),(x+6,y+2)],fill=ramp[min(mid+1,4)])
                d.line([(x,y+7),(x+7,y+7)],fill=ramp[mid-1])
                d.point((x+2,y+5),fill=ramp[mid-1])
    return png(im)


def icon():
    im=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(im)
    p=d.polygon;l=d.line
    p([(4,25),(7,20),(12,16),(15,12),(18,13),(20,15),(18,19),(13,23),(10,28),
       (7,30),(4,29),(3,27)],fill='#261e2e')
    p([(5,25),(8,21),(12,17),(15,16),(17,18),(12,23),(9,28),(6,29),(4,27)],fill='#6c4a62')
    for x,y in ((7,23),(9,21),(11,19)):
        l([(x,y),(x+2,y+2)],fill='#39293e')
    p([(4,26),(6,24),(9,26),(7,29),(5,29)],fill='#b06880')
    l([(6,26),(8,27)],fill='#efadba')
    p([(12,16),(10,13),(10,9),(12,7),(14,8),(14,12),(16,14),(18,15),(22,13),
       (25,8),(26,4),(28,3),(30,5),(29,11),(27,16),(24,19),(18,20),(14,19)],
       fill='#3c2539')
    l([(11,10),(11,13),(15,17),(19,18),(24,17),(27,14),(29,7)],fill='#bc708b',width=2)
    l([(11,9),(12,8)],fill='#f3d9b7',width=2)
    l([(28,4),(29,5)],fill='#f4dfbd',width=2)
    p([(15,6),(18,3),(23,2),(26,4),(27,7),(25,11),(22,14),(17,15),(14,12),(13,9)],
       fill='#412938')
    p([(15,7),(18,4),(23,3),(25,5),(25,8),(23,11),(20,13),(16,13),(14,10)],
       fill='#b77086')
    p([(18,5),(21,4),(23,4),(25,6),(23,8),(20,9),(17,8),(16,7)],fill='#e8d2b0')
    l([(18,5),(22,4),(24,5)],fill='#fff0cf')
    p([(17,8),(20,9),(24,8),(22,11),(20,13),(17,12),(15,10)],fill='#67465c')
    for px in ((17,10),(19,10),(21,10),(18,11),(20,11),(20,12)):
        d.point(px,fill='#d59bac')
    l([(14,14),(15,16),(18,16)],fill='#dcae79')
    d.point((23,3),fill='#f3aabd')
    return png(im)


def data():
    pixel=atlas()
    display={n:dict(rotation=r,translation=t,scale=[s]*3) for n,(r,t,s) in POSE.items()}
    groups=defaultdict(list);parts=[];native=[]
    uid=lambda n:str(uuid5(NAMESPACE_URL,NS+'/'+n))
    for n,g,m,lo,hi in PARTS:
        row=list(MATS).index(m)*8
        uv={f:[c*8+.125,row+.125,c*8+7.875,row+7.875] for c,f in enumerate(SIDES)}
        common={'from':lo,'to':hi}
        parts.append(dict(common,name=n,uuid=uid(n),type='cube',origin=[8,8,8],box_uv=False,
                          faces={f:dict(uv=u,texture=0) for f,u in uv.items()}))
        native.append(dict(common,faces={f:dict(uv=[v/4 for v in u],texture='#0') for f,u in uv.items()}))
        groups[g].append(uid(n))
    bb=dict(name=NAME,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            resolution=dict(width=64,height=64),elements=parts,display=display,
            outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ls,export=True,
                           visibility=True) for g,ls in groups.items()],
            textures=[dict(id='0',uuid=uid('atlas'),name=KEY+'.png',width=64,height=64,
                           uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',
                           internal=True,source='data:image/png;base64,'+b64encode(pixel).decode())])
    prefix='assets/'+NS
    model=dict(gui_light='front',textures={'0':REF,'particle':REF},display=display,elements=native)
    return bb,{
        f'{prefix}/models/item/{KEY}.json':model,
        f'{prefix}/textures/item/{KEY}.png':pixel,
        f'{prefix}/textures/item/{KEY}_icon.png':icon(),
        f'{prefix}/models/item/{KEY}_icon.json':dict(parent='minecraft:item/generated',
                                                    textures={'layer0':REF+'_icon'}),
    }


def dispatch():
    vanilla=dict(parent='minecraft:item/generated',textures={'layer0':'minecraft:item/stick'})
    fallback=NS+':item/preview_vanilla_stick'
    root=dict(vanilla,overrides=[
        dict(predicate={'custom_model_data':CMD},model=REF),
        dict(predicate={'custom_model_data':CMD+1},model=fallback),
    ])
    return root,vanilla


def encoded(item):
    return item if isinstance(item,bytes) else (json.dumps(item,sort_keys=True,indent=2)+'\n').encode()


def write_new(path,assets):
    with ZipFile(path,'x') as z:
        for name,v in sorted(assets.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),encoded(v),
                       compress_type=ZIP_DEFLATED,compresslevel=9)


def export(path,editor,preview):
    approval(path)
    if editor.resolve()==preview.resolve() or editor.exists() or preview.exists():
        raise ValueError('Outputs must be distinct new paths')
    bb,assets=data()
    proof={'schema':'origins/lullaby-microphone-art/1','species':'Igglybuff',
           'family':'F002','item':NAME,'catalog_sha256':CATALOG,'class':'Priest',
           'preview_only_carrier':'minecraft:stick','preview_only_cmd':CMD,
           'production_mount':False,'item_issued':False,'minecraft_visual_review':False}
    write_new(editor,{KEY+'.bbmodel':bb,**assets,'Art-Candidate-Proof.json':proof})
    root,base=dispatch()
    write_new(preview,{**assets,'pack.mcmeta':{'pack':{'pack_format':34,
        'description':'ORIGINS | Lullaby Microphone (isolated 1.21.1 review only)'}},
        'assets/minecraft/models/item/stick.json':root,
        f'assets/{NS}/models/item/preview_vanilla_stick.json':base})
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','editor','preview'):
        p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(export(a.catalog,a.editor,a.preview),indent=2))
