"""Approved F002 Topknot Pendant: offline art only, no carrier or CMD binding."""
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

KEY='topknot_pendant'
NAME='Topknot Pendant'
NS='origins_topknot'
REF=NS+':item/'+KEY
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
FACES=('north','east','south','west','up','down')
PALETTE={
 'chain':('#47302b','#78543a','#aa7e48','#d8a864','#f5d598'),
 'seat':('#32252c','#594037','#8d6246','#bc9362','#e5c995'),
 'enamel':('#431f36','#6e3453','#9e5272','#ca7d92','#edacb6'),
 'curl':('#5b2a45','#954f69','#bd7690','#e5a4ad','#ffe1cf'),
 'reverse':('#271b2b','#503044','#734a61','#a37282','#ceaaaf'),
}
# Anchor and stepped drape leave a genuine through opening. The piece has
# a low set stone, a raised lock of enamel (not a painted decal) and retainer
# fingers. Rear seat has a built-in dark backing and staggered pin rather than
# a duplicate copy of its face.
PARTS=(
 ('Upper jump loop','Open gold chain','chain',(7.24,16.54,7.21),(9.33,17.48,8.79)),
 ('L shoulder link','Open gold chain','chain',(5.56,15.71,7.05),(7.48,16.95,8.71)),
 ('L outer elbow','Open gold chain','chain',(4.13,14.34,6.91),(5.94,16.01,8.57)),
 ('L falling link','Open gold chain','chain',(3.69,12.49,6.89),(4.94,14.72,8.39)),
 ('L turned link','Open gold chain','chain',(4.02,11.29,7.02),(5.38,12.81,8.50)),
 ('L return link','Open gold chain','chain',(4.78,10.24,6.89),(7.18,11.66,8.44)),
 ('R shoulder link','Open gold chain','chain',(9.15,15.93,7.42),(10.83,17,8.94)),
 ('R outer elbow','Open gold chain','chain',(10.65,14.65,7.54),(12.19,16.22,9.11)),
 ('R falling link','Open gold chain','chain',(11.76,12.45,7.60),(12.84,14.9,9.16)),
 ('R turned link','Open gold chain','chain',(11.23,11.11,7.57),(12.69,12.75,9.22)),
 ('R return link','Open gold chain','chain',(9.33,10.21,7.39),(11.74,11.48,9.04)),
 ('Double bail','Open gold chain','seat',(7.00,9.04,6.81),(9.48,10.88,9.28)),
 ('Setting keel','Hand closed cradle','seat',(6.17,2.81,6.68),(10.36,4.39,9.43)),
 ('Left setting wing','Hand closed cradle','seat',(4.05,4.92,6.43),(6.37,8.33,9.59)),
 ('Right setting wing','Hand closed cradle','seat',(9.52,4.87,6.51),(12.08,8.57,9.61)),
 ('Tapered lower seat','Hand closed cradle','seat',(5.14,3.71,6.31),(11.28,5.32,9.68)),
 ('Upper collar','Hand closed cradle','chain',(5.05,7.98,6.34),(11.33,9.17,9.76)),
 ('Backing plate','Hand closed cradle','reverse',(5.31,4.16,8.81),(11.48,8.80,10.22)),
 ('Raised hallmark crossbar','Hand closed cradle','chain',(7.00,5.72,10.11),(9.35,6.38,10.56)),
 ('Left enamel retaining tab','Hand closed cradle','chain',(4.10,5.60,5.83),(5.43,6.58,6.82)),
 ('Right enamel retaining tab','Hand closed cradle','chain',(10.92,5.91,5.71),(12.13,6.64,6.87)),
 ('Rose low-set heart','Turned enamel topknot','enamel',(5.27,4.43,6.06),(11.08,8.47,8.98)),
 ('Rose center face','Turned enamel topknot','enamel',(5.56,4.73,5.39),(10.78,7.94,6.39)),
 ('Curl lower fold','Turned enamel topknot','curl',(6.13,5.48,5.00),(9.77,6.32,5.63)),
 ('Curl turned flank','Turned enamel topknot','curl',(8.74,6.17,4.96),(10.25,7.85,5.62)),
 ('Curl bright crown','Turned enamel topknot','curl',(7.25,7.61,5.08),(9.71,9.21,5.93)),
 ('Curl tucked tip','Turned enamel topknot','curl',(6.40,6.94,5.18),(7.75,8.24,5.89)),
 ('Gold drop tab','Hand closed cradle','chain',(7.41,2.07,7.22),(9.20,2.94,8.98)),
)
POSE={
 'gui':([11,26,-13],[0,-.4,0],.96),
 'ground':([0,0,-9],[0,2.0,0],.52),
 'fixed':([0,180,0],[0,0,0],.84),
 'firstperson_righthand':([9,-16,15],[.65,1.4,0],.74),
 'firstperson_lefthand':([9,16,-15],[-.65,1.4,0],.74),
 'thirdperson_righthand':([0,-12,13],[0,2.1,0],.66),
 'thirdperson_lefthand':([0,12,-13],[0,2.1,0],.66),
}


def approval(path):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=CATALOG:
        raise ValueError('Require the exact reviewed Stage II v0.22 catalog')
    doc=json.loads(raw)
    if not any(n.startswith('F002:') and NAME in n for n in doc['approvedNotes']):
        raise ValueError('No exact name approval')
    if not any(r['id']=='F002' and r['species']=='Igglybuff' and
               r['class']=='Priest' and r['approval']=='user_approved' for r in doc['registry']):
        raise ValueError('No exact approved F002 species/class')


def png(im):
    b=BytesIO();im.save(b,'PNG');return b.getvalue()


def atlas():
    im=Image.new('RGB',(64,64),'#31232e')
    d=ImageDraw.Draw(im)
    for row,(key,ramp) in enumerate(PALETTE.items()):
        for col in range(6):
            x,y=col*8,row*8
            mid=(3,2,2,2,4,1)[col]
            d.rectangle((x,y,x+7,y+7),fill=ramp[mid])
            d.line((x,y+7,x+7,y+7),fill=ramp[mid-1])
            d.line([(x+1,y+1),(x+4,y+1),(x+6,y+2)],fill=ramp[min(mid+1,4)])
            if key in ('chain','seat'):
                d.line([(x+2,y+5),(x+5,y+5)],fill=ramp[mid-1])
                d.point((x+6,y+3),fill=ramp[min(mid+1,4)])
            else:
                d.line([(x+1,y+6),(x+2,y+6),(x+5,y+4),(x+6,y+4)],fill=ramp[mid-1])
    return png(im)


def icon():
    im=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(im)
    p=d.polygon;l=d.line
    p([(9,3),(14,1),(20,1),(24,3),(27,6),(28,10),(26,14),(23,17),(24,20),
       (23,25),(21,28),(18,29),(16,31),(14,30),(13,28),(9,27),(7,24),(7,20),
       (9,17),(5,14),(3,10),(3,7),(5,5)],fill='#342533')
    p([(9,4),(14,2),(20,2),(24,4),(26,6),(27,10),(24,14),(20,17),(10,17),(6,14),
       (4,10),(4,8),(6,6)],fill='#a68153')
    p([(10,6),(14,4),(20,4),(23,6),(24,8),(24,10),(22,13),(19,14),(12,14),
       (8,12),(7,10),(7,8)],fill=(0,0,0,0))
    l([(5,8),(8,5),(14,3),(18,3)],fill='#ead39b')
    l([(21,3),(24,5),(26,7)],fill='#ebc886')
    l([(6,12),(8,14),(11,15),(19,15),(22,13)],fill='#d5a66b')
    p([(10,16),(14,15),(19,15),(22,17),(23,21),(22,25),(20,27),(17,28),(16,30),
       (14,28),(10,26),(8,24),(8,20)],fill='#b88956')
    p([(12,17),(18,16),(21,18),(22,21),(21,24),(18,26),(14,27),(10,25),(9,22),(10,20)],
       fill='#a45875')
    p([(14,18),(18,17),(20,18),(21,20),(20,23),(18,25),(15,25),(13,23),
       (14,22),(16,23),(18,23),(19,21),(18,19),(16,19),(15,21),(13,20)],fill='#e998a9')
    l([(15,18),(18,18),(20,20)],fill='#f9c3bd')
    l([(9,23),(10,25),(13,26),(15,27)],fill='#794252')
    l([(10,17),(13,16),(17,16)],fill='#f6d29a')
    l([(21,24),(20,26),(17,27)],fill='#d6a26e')
    d.point((16,28),fill='#f3c486')
    return png(im)


def data():
    material=atlas()
    uid=lambda label:str(uuid5(NAMESPACE_URL,NS+'/'+label))
    groups=defaultdict(list);editor=[];java=[]
    display={p:dict(rotation=r,translation=t,scale=[s]*3) for p,(r,t,s) in POSE.items()}
    for n,g,m,a,b in PARTS:
        row=list(PALETTE).index(m)*8
        uvs={f:[i*8+.125,row+.125,i*8+7.875,row+7.875] for i,f in enumerate(FACES)}
        shape={'from':a,'to':b}
        java.append(dict(shape,faces={f:{'uv':[x/4 for x in uv],'texture':'#0'} for f,uv in uvs.items()}))
        editor.append(dict(shape,name=n,uuid=uid(n),origin=[8,8,8],type='cube',box_uv=False,
                           faces={f:{'uv':uv,'texture':0} for f,uv in uvs.items()}))
        groups[g].append(uid(n))
    bb=dict(name=NAME,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            resolution=dict(width=64,height=64),elements=editor,display=display,
            textures=[dict(id='0',uuid=uid('atlas'),name=KEY+'.png',width=64,height=64,
                           uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',
                           internal=True,source='data:image/png;base64,'+b64encode(material).decode())],
            outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,
                           export=True,visibility=True) for g,ids in groups.items()])
    root='assets/'+NS
    return {KEY+'.bbmodel':bb,
        root+f'/textures/item/{KEY}.png':material,
        root+f'/textures/item/{KEY}_icon.png':icon(),
        root+f'/models/item/{KEY}.json':dict(gui_light='front',textures={'0':REF,'particle':REF},
                                            display=display,elements=java),
        root+f'/models/item/{KEY}_icon.json':dict(parent='minecraft:item/generated',textures={'layer0':REF+'_icon'})}


def export(catalog,out):
    approval(catalog)
    proof=dict(schema='origins/topknot-pendant-art/1',family='F002',item=NAME,species='Igglybuff',
               class_name='Priest',slot='Necklace',namespace=NS,model=REF,icon=REF+'_icon',
               catalog_sha256=CATALOG,production_mount=False,item_issued=False,cmd=None)
    with ZipFile(out,'x') as z:
        for name,v in sorted({'Art-Candidate-Proof.json':proof,**data()}.items()):
            raw=v if isinstance(v,bytes) else (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),raw,compress_type=ZIP_DEFLATED,compresslevel=9)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(export(a.catalog,a.out),indent=2))
