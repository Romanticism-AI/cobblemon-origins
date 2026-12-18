"""F016 Shield shape from exact Stage II. Independent 16/32 inventory art; no pack."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image,ImageDraw

CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
NS='origins_ribshell'
KEY='ribshell_buckler'
SIDES=('north','east','south','west','up','down')
PALETTES={
 'shell':'725b4d a58a6f c9ad88 e2c59e f0dab5 f7e8c5',
 'rim':'745b50 9c7a63 b99a7e d0ad89 e2c6a2 f3d5a4',
 'rib':'a38368 c8a17b ddbb91 f0d1a6 f6dfb7 fdeccb',
 'wood':'332d2e 4a3930 675041 81654c a68260 b99269',
 'strap':'352d34 4b3941 614750 7d5c59 9a7566 b09176',
 'peg':'524846 675950 8b7658 a38b68 bea681 d3bb92',
}
# Shell outward -Z. Main body stands proud only 0.36 model units relative to upper lip.
# Side walls, tabs and sectional shoulders follow the shell lobes, not a round disk.
SHELL=(
 ('Left lobe lip','rim',(3.15,11.9,6.82),(7.3,13.25,7.62)),
 ('Main fan lip','rim',(5.25,12.65,6.9),(11.65,13.85,7.62)),
 ('High right lobe','shell',(9.45,12.8,6.93),(12.8,14.05,7.67)),
 ('Right fall lip','rim',(11.4,11.65,6.82),(13.65,12.95,7.69)),
 ('Sheltered lip seam','rim',(4.35,11.85,6.91),(12.79,12.86,7.76)),
 ('Upper five-lobe fan','shell',(2.9,10.1,6.48),(14.1,12.16,7.9)),
 ('Left lobe step','shell',(2.35,9.85,6.67),(4.1,11.17,7.83)),
 ('Right short shoulder','rim',(12.85,8.98,6.7),(14.45,10.72,7.84)),
 ('Main belly','shell',(3.12,8.38,6.18),(13.4,10.32,7.95)),
 ('Lower fan','shell',(4.38,6.52,6.03),(12.46,8.55,7.9)),
 ('Upper root step','shell',(5.39,5.12,6.24),(11.29,6.73,7.88)),
 ('Root lock','rim',(6.53,4.15,6.61),(10.12,5.32,7.92)),
 ('Offset hinge tooth','rim',(7.19,3.65,6.73),(9.64,4.31,7.83)),
)
# Three little stair ribs converge toward the root without hardware on the face.
RIBS=(
 ('Left rib heel',(6.5,5.38,5.99),(7.2,6.75,6.36)),
 ('Left rib bend',(5.46,6.52,5.78),(6.75,8.27,6.08)),
 ('Left rib flare',(4.58,8.03,5.91),(5.73,9.82,6.3)),
 ('Left rib shoulder',(3.88,9.57,6.17),(4.94,11.29,6.54)),
 ('Left rib cap',(3.69,11.08,6.42),(4.29,12.04,6.91)),
 ('Middle rib heel',(7.84,5.06,6.05),(8.48,6.85,6.37)),
 ('Middle rib belly',(7.72,6.66,5.68),(8.63,8.64,6.24)),
 ('Middle rib pitch',(7.64,8.45,5.86),(8.68,10.53,6.28)),
 ('Middle rib upper',(7.48,10.34,6.13),(8.55,12.31,6.62)),
 ('Middle rib cap',(7.48,12.17,6.55),(8.24,13.47,7.02)),
 ('Right rib heel',(9.31,5.18,6.0),(9.92,6.72,6.34)),
 ('Right rib bend',(9.71,6.53,5.73),(10.62,8.56,6.14)),
 ('Right rib flare',(10.36,8.38,5.87),(11.39,10.5,6.26)),
 ('Right rib shoulder',(11.17,10.3,6.16),(12.19,12.35,6.56)),
 ('Right rib cap',(11.94,12.18,6.51),(12.62,13.53,6.96)),
)
REVERSE=(
 ('Upper backing shell seam','rim',(4.31,11.91,7.56),(12.68,13.17,8.11)),
 ('Top inset board','wood',(4.2,10.8,7.75),(12.63,12.36,8.19)),
 ('Center inset plank','wood',(4.18,8.68,7.83),(12.77,10.88,8.54)),
 ('Lower inset plank','wood',(5,6.55,7.79),(11.68,8.79,8.42)),
 ('Root wood stay','wood',(6.42,5.25,7.82),(10.2,6.75,8.19)),
 ('Upper backing brace','wood',(4.55,9.75,8.48),(12.23,10.52,8.85)),
 ('Lower backing brace','wood',(5.52,7.02,8.35),(11.85,7.8,8.81)),
 ('Grip top shoe','strap',(5.68,9.84,8.76),(6.87,10.61,9.58)),
 ('Grip bottom shoe','strap',(5.69,7.35,8.65),(6.86,8.18,9.59)),
 ('Grip raised bridge','strap',(5.85,8.05,9.34),(6.68,9.99,9.77)),
 ('Arm loop top shoe','strap',(9.32,9.79,8.77),(10.87,10.65,9.74)),
 ('Arm loop bottom shoe','strap',(9.35,7.35,8.68),(10.9,8.2,9.72)),
 ('Arm loop raised bridge','strap',(9.49,7.99,9.53),(10.77,10.09,10.05)),
 ('Grip peg','peg',(5.72,10.01,9.51),(6.22,10.45,9.72)),
 ('Loop peg','peg',(10.24,7.52,9.64),(10.73,7.96,9.85)),
)
PARTS=tuple((name,'Scalchop body',m,a,b) for name,m,a,b in SHELL)+tuple(
 (n,'Raised ribs', 'rib',a,b) for n,a,b in RIBS)+tuple((n,'Wood and leather reverse',m,a,b) for n,m,a,b in REVERSE)

def certify(path):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=CAT:raise ValueError('Wrong exact Stage II catalog for preview')
    items=json.loads(data)
    species=next(x for x in items['registry'] if x['id']=='F016')
    bond=next(x for x in items['batch'] if x['id']=='F016')
    eq=next(x for x in bond['equipment'] if x['item']=='Ribshell Buckler')
    assert species['species']=='Oshawott' and species['class']=='Warrior'
    assert eq['slot']=='Shield' and eq['interaction']=='Broad Reversal'
    return {'stageII_sha256':CAT,'species_id':'F016','species':'Oshawott','class':'Warrior',
            'equipment':eq['item'],'slot':eq['slot'],'design_interaction':eq['interaction'],
            'design_status':species['approval'],'original_art_direction':eq['art'],'implemented':False}

def png(im):
    f=BytesIO();im.save(f,format='PNG');return f.getvalue()

def atlas():
    im=Image.new('RGB',(64,64),'#332d2e')
    rows={
      'shell':('23444443','23443543','33444542','23334442','22334433','33444432','23334432','22233432'),
      'rim':('12444432','23444332','23343332','23433332','33434332','23323332','33222332','22322322'),
      'rib':('23455432','23455432','23444432','23454432','23455432','23454432','23444432','23455432'),
      'wood':('23233323','23343222','33343223','33332223','34232234','33232324','23232223','23332433'),
      'strap':('23333332','24222242','23233232','23323332','23323332','23233232','24222242','23333332'),
      'peg':('22333222','23444432','34555432','34444332','34433332','33333332','22333322','22222222'),
    }
    for r,(mat,colors) in enumerate(PALETTES.items()):
        pal=[tuple(bytes.fromhex(x)) for x in colors.split()]
        for c,face in enumerate(SIDES):
            for y in range(8):
                for x in range(8):
                    u,v=(y,x) if mat=='wood' and face in ('north','south') else (x,y)
                    s={'north':0,'south':0,'east':-1,'west':-1,'up':0,'down':-2}[face]
                    im.putpixel((c*8+x,r*8+y),pal[max(0,min(5,int(rows[mat][v][u])+s))])
    return png(im)
FLAT={
16:('0 2,5 4,4 6,4 7,3 9,3 11,2 13,3 14,6 14,8 12,10 10,11 9,13 7,14 6,13 5,11 3,10 2,8 1,7;'
    '1 2,5 5,5 7,4 9,4 11,3 13,4 13,6 13,8 11,10 9,11 8,13 7,13 6,12 5,10 3,9 2,8;'
    '3 2,6 4,5 6,5 7,4 9,4 11,3 12,4 13,6 12,8 10,10 8,11 7,12 6,11 5,9 3,8;'
    '4 3,6 4,5 5,5 5,6 6,8 7,9 7,11 6,11 5,9 4,8;'
    '5 7,5 8,4 9,4 8,6 8,8 8,10 7,11 7,8;'
    '4 11,4 12,4 12,5 11,6 10,8 9,9 8,11 8,9 9,8 10,6;'
    '2 3,8 5,8 6,9 5,10 3,9;2 10,9 11,9 10,10 8,12 7,12 8,11'),
32:('0 3,10 6,8 10,8 13,6 17,6 23,4 27,6 29,10 30,13 29,17 26,20 23,22 21,23 18,26 16,29 13,29 11,27 10,23 7,21 4,18 3,15 2,13;'
    '1 4,10 7,9 10,9 14,7 17,7 23,5 26,6 28,10 29,13 28,17 25,19 22,21 20,22 17,26 15,28 13,28 12,26 11,23 8,20 5,18 4,15 3,13;'
    '3 4,11 8,10 11,10 14,8 18,8 23,6 26,7 28,10 28,13 27,16 23,19 19,21 17,24 15,26 13,26 12,23 9,20 6,17 5,15;'
    '2 5,14 8,15 11,17 13,21 16,23 15,26 13,26 12,23 9,20 6,18 5,16;'
    '2 19,21 22,18 25,16 27,15 26,18 23,21 20,22 17,25 16,25 17,23;'
    '5 6,11 8,10 9,11 10,14 11,16 12,18 13,21 14,22 14,24 12,23 11,20 9,18 8,15 7,13;'
    '5 14,9 16,8 17,8 16,11 16,15 16,18 15,21 15,24 14,24 14,21 14,18 14,14;'
    '5 23,7 25,7 25,9 23,11 22,14 20,17 18,19 17,22 15,24 16,21 17,18 19,16 21,12 22,9;'
    '4 8,12 9,12 10,14 10,16 9,15;4 22,12 23,10 24,9 24,10 23,12 22,13;4 11,23 14,24 18,23 17,25 16,26 13,26'),
}
def flat(n):
    im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
    pal=['#'+x for x in '594747 9f846e c0a282 d8b991 eaceaa f6dfb7'.split()]
    for op in FLAT[n].split(';'):
        key,*points=op.split()
        d.polygon([tuple(map(int,k.split(','))) for k in points],fill=pal[int(key)])
    return png(im)

def uid(s):return str(uuid5(NAMESPACE_URL,'origins/F016/'+KEY+'/'+s))
def j(data):return (json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
def pose(rotation,translation,scale):return dict(rotation=rotation,translation=translation,scale=[scale]*3)

def build(catalog):
    info=certify(catalog)
    tex=atlas()
    bb,mc,groups=[],[],defaultdict(list)
    names=list(PALETTES)
    for name,g,mat,a,b in PARTS:
        r=names.index(mat)
        uv={f:[8*i+.1,8*r+.1,8*i+7.9,8*r+7.9] for i,f in enumerate(SIDES)}
        bounds={'from':list(a),'to':list(b)}
        mc.append(dict(bounds,faces={f:{'uv':[round(u/4,6) for u in q],'texture':'#0'} for f,q in uv.items()}))
        bb.append(dict(bounds,name=name,type='cube',uuid=uid(name),origin=[8,8,8],box_uv=False,
                       faces={f:{'uv':q,'texture':0} for f,q in uv.items()}))
        groups[g].append(uid(name))
    disp={'gui':pose([11,162,-9],[0,-1,0],1.05),'ground':pose([0,180,0],[0,2,0],.55),
           'fixed':pose([0,180,0],[0,-.65,0],1.0)}
    for hand,sign in [('righthand',1),('lefthand',-1)]:
        disp['firstperson_'+hand]=pose([0,103*sign,-9*sign],[.4,1.6,.4],.73)
        disp['thirdperson_'+hand]=pose([0,90*sign,9*sign],[.1,1.8,.3],.86)
    ref=f'{NS}:item/{KEY}'
    texture=dict(id='0',uuid=uid('atlas'),name=KEY+'.png',internal=True,mode='bitmap',
                 namespace=NS,folder='item',width=64,height=64,uv_width=64,uv_height=64,
                 source='data:image/png;base64,'+b64encode(tex).decode())
    files={KEY+'.bbmodel':j(dict(name=info['equipment'],meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
           resolution=dict(width=64,height=64),display=disp,elements=bb,textures=[texture],
           outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,export=True,visibility=True) for g,ids in groups.items()])),
           f'assets/{NS}/models/item/{KEY}.json':j(dict(gui_light='front',textures={'0':ref,'particle':ref},elements=mc,display=disp)),
           f'assets/{NS}/textures/item/{KEY}.png':tex,
           f'icons/{KEY}_16.png':flat(16),
           f'icons/{KEY}_32.png':flat(32)}
    files['Art-Proof.json']=j({'schema':'origins/ribshell-buckler-art/1',**info,'binding':None,'active':False,
        'icon_exports_are_not_bound':True,'all_export_sha256':{k:sha256(v).hexdigest() for k,v in files.items()}})
    return files

def export(catalog,out):
    files=build(catalog)
    with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            zi=ZipInfo(k,(1980,1,1,0,0,0));zi.compress_type=ZIP_DEFLATED;z.writestr(zi,v)

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('catalog',type=Path);cli.add_argument('output',type=Path);a=cli.parse_args();export(a.catalog,a.output)
