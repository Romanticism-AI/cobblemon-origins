"""Unbound F018 Concord Prism art with matched Java and Blockbench per-face UV."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
NS='origins_concord'
KEY='concord_prism'
SIDES=('north','east','south','west','up','down')
PALETTES={
 'jade':'486b65 5a8278 74a18d 8db9a1 b6ccaf d2dbbc',
 'facet':'52776c 72998b 9bbc9e bfcaad dce3c5 e9e4c8',
 'edge':'456457 5d7f68 78967f 9baf93 b5c0a2 cbccae',
 'metal':'313e4b 485961 5c6f74 7c8c88 9da795 b7baaa',
 'joint':'433e47 61565b 80716d 9f8c79 b4a18a c6b198',
 'seam':'643d52 8b5064 a56473 bf7d82 cd9190 dda9a0',
}
# Negative Z outward. Frame is mirrored on x=8; jade is deliberately unequal.
# The free inner slot separates the two pieces. Only the low carrier joins them.
FRAME_SIDE=(
 ('Prong basal bend','metal',(3.85,3.34,7.07),(5.87,4.71,9.16)),
 ('Prong lowest diagonal','metal',(3.11,4.61,7.12),(4.83,5.82,9.16)),
 ('Prong middle shoulder','metal',(2.7,5.66,7.25),(4.02,7.18,9.04)),
 ('Prong outside riser','metal',(2.39,7.0,7.34),(3.56,9.0,8.84)),
 ('Prong tapered hook','metal',(2.54,8.76,7.45),(3.75,10.42,8.84)),
 ('Prong inward claw','metal',(3.08,10.14,7.49),(4.22,11.29,8.88)),
 ('Prong pale outer finish','facet',(2.54,7.38,7.26),(2.9,8.46,7.43)),
 ('Prong shoe rivet','joint',(3.66,5.23,6.97),(4.36,5.83,7.24)),
 ('Prism basal shoe','joint',(5.08,4.27,7.14),(6.83,5.13,8.88)),
 ('Prism root cushion','metal',(5.49,4.65,7.15),(6.91,5.44,8.84)),
)
FRAME_CENTRE=(
 ('Low cradle tie','metal',(5.63,3.02,6.94),(10.37,4.36,9.32)),
 ('Underside notch flare','metal',(6.92,2.62,7.28),(9.08,3.28,8.92)),
 ('Front quiet ochre index','joint',(7.54,3.27,6.83),(8.46,3.85,7.07)),
 ('Rear cradle rivet','joint',(7.38,3.25,9.26),(8.62,3.88,9.47)),
)
JADE_LEFT=(
 ('Left narrow root','edge',(5.66,5.0,7.03),(6.99,6.32,8.75)),
 ('Left base basal facet','jade',(5.16,6.16,6.78),(7.48,7.67,9.06)),
 ('Left tall broad facet','jade',(4.91,7.43,6.36),(7.47,10.42,9.31)),
 ('Left forward rind','facet',(4.9,7.73,6.18),(5.66,10.35,6.55)),
 ('Left bevel ledge','facet',(5.64,8.49,6.12),(6.28,11.29,6.54)),
 ('Left upper slope','jade',(5.16,10.26,6.58),(7.15,12.49,9.09)),
 ('Left cap shoulder','facet',(5.55,11.91,6.86),(6.99,13.57,8.91)),
 ('Left narrow cap','edge',(5.87,13.38,7.13),(6.8,14.24,8.46)),
 ('Left high red seam','seam',(7.00,9.42,6.4),(7.5,10.91,7.66)),
 ('Left low red seam','seam',(7.09,7.63,6.25),(7.47,9.6,7.53)),
 ('Left basal red return','seam',(6.95,6.48,6.71),(7.37,7.88,7.71)),
)
JADE_RIGHT=(
 ('Right narrow root','edge',(9.05,5.0,7.15),(10.25,6.52,8.71)),
 ('Right feet facet','jade',(8.96,6.32,6.76),(10.68,7.61,9.03)),
 ('Right wide slope','jade',(8.78,7.41,6.37),(11.13,9.48,9.26)),
 ('Right forward rind','facet',(10.18,7.68,6.13),(11.07,9.38,6.62)),
 ('Right middle bevel','facet',(9.72,8.41,6.19),(10.26,10.18,6.63)),
 ('Right upper shoulder','jade',(8.95,9.15,6.58),(10.98,10.69,9.01)),
 ('Right lopsided cap','facet',(9.44,10.31,6.87),(10.93,11.63,8.62)),
 ('Right downcut bevel','edge',(10.13,11.43,7.17),(11.14,12.01,8.31)),
 ('Right mid red seam','seam',(8.70,8.28,6.25),(9.16,9.92,7.48)),
 ('Right basal red seam','seam',(8.93,6.91,6.62),(9.29,8.45,7.56)),
)
PARTS=tuple((side+' '+name,'Protective metal fork',m,a,b) for side in ('Left','Right') for name,m,x,y in FRAME_SIDE
            for a,b in [(x,y) if side=='Left' else ((16-y[0],x[1],x[2]),(16-x[0],y[1],y[2]))])+tuple(
 (n,'Protective metal fork',m,a,b) for n,m,a,b in FRAME_CENTRE)+tuple(
 (n,'Tall jade fragment',m,a,b) for n,m,a,b in JADE_LEFT)+tuple((n,'Short jade fragment',m,a,b) for n,m,a,b in JADE_RIGHT)
def certify(path):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=CAT:raise ValueError('Wrong exact Stage II catalog for preview')
    items=json.loads(data)
    species=next(x for x in items['registry'] if x['id']=='F018')
    bond=next(x for x in items['batch'] if x['id']=='F018')
    eq=next(x for x in bond['equipment'] if x['item']=='Concord Prism')
    assert species['species']=='Ralts' and species['class']=='Priest'
    assert eq['slot']=='Relic' and eq['interaction']=='Transfer Attunement'
    return {'stageII_sha256':CAT,'species_id':'F018','species':'Ralts','class':'Priest',
            'equipment':eq['item'],'slot':eq['slot'],'design_interaction':eq['interaction'],
            'design_status':species['approval'],'original_art_direction':eq['art'],'implemented':False}

def png(im):
    f=BytesIO();im.save(f,format='PNG');return f.getvalue()

def atlas():
    im=Image.new('RGB',(64,64),'#332d2e')
    rows={
      'jade':('23444443','23443543','33444542','23334442','22334433','33444432','23334432','22233432'),
      'facet':('12444432','23444332','23343332','23433332','33434332','23323332','33222332','22322322'),
      'edge':('23455432','23455432','23444432','23454432','23455432','23454432','23444432','23455432'),
      'metal':('23233323','23343222','33343223','33332223','34232234','33232324','23232223','23332433'),
      'joint':('23333332','24222242','23233232','23323332','23323332','23233232','24222242','23333332'),
      'seam':('22333222','23444432','34555432','34444332','34433332','33333332','22333322','22222222'),
    }
    for r,(mat,colors) in enumerate(PALETTES.items()):
        pal=[tuple(bytes.fromhex(x)) for x in colors.split()]
        for c,face in enumerate(SIDES):
            for y in range(8):
                for x in range(8):
                    u,v=(y,x) if mat=='metal' and face in ('north','south') else (x,y)
                    s={'north':0,'south':0,'east':-1,'west':-1,'up':0,'down':-2}[face]
                    im.putpixel((c*8+x,r*8+y),pal[max(0,min(5,int(rows[mat][v][u])+s))])
    return png(im)
# Each grid intentionally keeps the exact two stems and two dark upturned arms.
FLAT={
16:('0 2,6 3,5 4,6 4,10 5,11 6,11 6,10 5,8 5,5 6,2 7,1 8,2 8,4 8,8 7,10 8,11 9,10 9,7 10,5 11,4 12,5 12,8 11,10 11,11 12,10 12,7 13,5 14,6 14,9 13,12 11,13 10,14 6,14 4,13 2,11;'
    '1 3,6 3,10 5,12 7,12 8,13 10,12 12,11 13,9 13,6 13,9 12,12 10,13 6,13 4,12 3,11;'
    '2 6,4 7,2 7,3 8,5 8,7 7,9 7,11 6,10 6,8 5,7 5,5;'
    '3 6,4 7,2 7,4 7,6 6,7 6,9 5,7 5,5;'
    '4 6,4 7,2 7,4 6,6 6,7 5,6;'
    '2 10,6 11,5 12,5 12,7 11,9 10,11 9,11 9,9;'
    '3 10,6 11,5 11,7 10,8 10,10 9,10 9,8;'
    '4 10,6 11,5 11,6 10,8 10,7;'
    '5 7,7 8,6 8,8 7,10;5 9,8 9,10 10,9 9,9;6 7,13 9,13 8,14'),
32:('0 4,13 5,11 7,11 8,14 8,19 10,22 12,23 13,22 12,19 10,16 10,11 11,8 12,3 14,2 16,4 17,8 17,13 16,16 15,20 15,23 17,24 18,22 18,17 19,13 21,10 23,8 25,9 26,13 25,17 24,20 22,23 23,24 25,22 26,19 26,14 27,11 29,11 30,14 30,20 28,24 25,27 21,28 18,30 13,30 9,28 6,26 4,23 3,19 3,15;'
    '1 5,13 6,12 7,12 7,15 7,20 9,23 12,25 16,25 17,26 20,25 24,24 26,22 27,18 27,14 28,12 29,14 29,20 27,23 24,26 20,27 18,29 13,29 9,27 6,25 4,22 4,19 4,15;'
    '2 11,11 12,8 13,4 14,3 16,5 16,9 17,12 16,16 15,20 14,23 12,22 12,19 11,16;'
    '3 12,9 13,5 14,3 15,5 15,8 16,12 15,15 14,17 13,20 12,18 11,15 11,12;'
    '4 12,10 13,6 14,4 15,5 14,8 14,11 13,13 12,16 11,14 11,12;'
    '2 18,17 19,13 21,11 23,9 25,10 25,13 24,17 23,20 21,23 19,24 18,22;'
    '3 19,16 20,13 23,10 24,10 24,13 23,16 21,19 20,22 19,22 18,20;'
    '4 20,14 22,11 23,10 24,11 23,13 21,15 20,17 19,17;'
    '5 16,12 17,11 17,13 16,15 15,17 15,20 14,22 14,19 15,16;'
    '5 18,17 19,14 19,17 18,20 18,23 17,23 17,20;'
    '6 14,27 18,27 19,28 16,29 13,29'),
}
def flat(n):
    im=Image.new('RGBA',(n,n)); d=ImageDraw.Draw(im)
    pal=['#'+x for x in '2f3c49 5c7478 7f9f8a aabd9e dfe0bf b57483 b7a184'.split()]
    for op in FLAT[n].split(';'):
        c,*points=op.split()
        d.polygon([tuple(map(int,p.split(','))) for p in points],fill=pal[int(c)])
    # Selected transparent witnesses keep the cleft open at literal size instead
    # of letting the shared bounding silhouette accidentally fill it.
    if n==16:
        d.polygon([(8,1),(9,1),(10,4),(9,6),(8,6),(8,4)],fill=(0,0,0,0))
        d.line([(8,8),(8,10)],fill=(0,0,0,0),width=1)
        d.line([(4,6),(4,8)],fill=(0,0,0,0),width=1)
        d.line([(12,7),(12,9)],fill=(0,0,0,0),width=1)
    else:
        d.polygon([(15,2),(18,2),(21,8),(20,11),(18,13),(17,11),(17,7)],fill=(0,0,0,0))
        d.polygon([(17,14),(18,14),(18,18),(17,22),(16,23),(15,22),(16,18)],fill=(0,0,0,0))
        d.polygon([(8,12),(10,12),(10,16),(11,19),(11,21),(10,20),(8,17)],fill=(0,0,0,0))
        d.polygon([(26,14),(26,17),(25,20),(23,23),(22,23),(23,21),(24,18)],fill=(0,0,0,0))
    return png(im)
def uid(s):return str(uuid5(NAMESPACE_URL,'origins/F018/'+KEY+'/'+s))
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
    # Review-only handling orientation; no default item model dispatch exists.
    disp={'gui':pose([10,156,-10],[0,0,0],1.15),'ground':pose([0,180,0],[0,2,0],.52),
           'fixed':pose([0,180,0],[0,0,0],1.0)}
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
    files['Art-Proof.json']=j({'schema':'origins/concord-prism-art/1',**info,'binding':None,'active':False,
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
