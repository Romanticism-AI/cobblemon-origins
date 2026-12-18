"""F015 Hushbead Choker necklace review. Exact source; no bindings or equip hooks."""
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
NS='origins_hushbead'
KEY='hushbead_choker'
SIDES=('north','east','south','west','up','down')
PALETTES={
 'graphite':'272635 383748 4c4a5e 625e72 797083 8d8393',
 'liner':'2c2b39 3c3e4e 535566 686c7b 858795 9b9ca4',
 'metal':'37333f 514b59 6a6373 8a8391 aaa1aa c0b6bc',
 'bead_ash':'29283a 40394f 574764 765e79 937791 a58ba3',
 'bead_wine':'322635 493044 653d55 83516a a36b84 b9859b',
 'bead_ink':'292a3c 3a3d54 4f5070 666280 887c99 a293ab',
}
# A stout graphite collar, not a string of spheres. The opening is the
# primary graphic; the clasp spans the rear break only, out of the throat void.
BAND=(
 ('Left short rear tab','graphite',(5.05,12.36,8.1),(7.16,13.36,9.08)),
 ('Left upper roll','graphite',(3.84,11.55,7.89),(5.69,12.97,8.92)),
 ('Left shoulder bevel','graphite',(3.1,10.64,7.67),(4.58,12.09,8.77)),
 ('Left upright side','graphite',(2.58,8.5,7.37),(3.95,11.15,8.63)),
 ('Left lower side','graphite',(2.82,6.62,7.07),(4.25,8.81,8.52)),
 ('Left jaw bend','graphite',(3.63,5.08,6.77),(5.12,6.95,8.32)),
 ('Left foremost cradle','graphite',(4.66,4.29,6.42),(6.7,5.71,7.94)),
 ('Front keel left','graphite',(6.19,3.91,6.23),(8.58,5.23,7.76)),
 ('Front keel right','graphite',(8.39,3.99,6.27),(10.84,5.34,7.79)),
 ('Right lower cradle','graphite',(10.37,4.56,6.57),(12.18,6.11,8.03)),
 ('Right jaw bend','graphite',(11.59,5.57,6.85),(13.1,7.33,8.31)),
 ('Right outer side','graphite',(12.33,6.92,7.1),(13.65,9.15,8.51)),
 ('Right taller roll','graphite',(12.27,8.89,7.43),(13.61,11.27,8.65)),
 ('Right shoulder bevel','graphite',(11.36,10.71,7.7),(12.83,12.22,8.81)),
 ('Right upper roll','graphite',(10.21,11.85,7.97),(12.05,13.33,8.96)),
 ('Right short rear tab','graphite',(8.8,12.62,8.2),(10.82,13.56,9.16)),
 ('Left inner lining','liner',(3.53,8.76,8.03),(4.07,10.82,8.78)),
 ('Right inner lining','liner',(11.98,8.93,8.07),(12.46,11.02,8.82)),
 ('Front inner lining','liner',(6.3,4.91,7.17),(10.59,5.43,7.76)),
)
FASTENING=(
 ('Left clasp tongue','metal',(6.64,12.54,8.74),(8.55,13.2,9.26)),
 ('Right clasp outer plate','metal',(8.25,12.41,8.94),(9.48,13.49,9.58)),
 ('Front spring groove','liner',(8.36,12.46,8.78),(9.12,12.9,9.06)),
 ('Raised catch over spring','metal',(8.49,12.62,9.52),(9.23,13.27,9.86)),
 ('Left inset pin','metal',(6.73,12.82,9.2),(7.18,13.1,9.44)),
)
# Three compact beads in separate retainers. Middle is low, toward the right.
BEADS=(
 ('Left bead carrier','metal',(4.6,4.26,6.16),(5.81,5.79,6.93)),
 ('Left ash bead inner seat','bead_ash',(4.43,4.26,5.58),(5.99,5.7,6.56)),
 ('Left ash bead exposed prism','bead_ash',(4.54,4.15,5.15),(5.99,5.48,5.77)),
 ('Left ash bead chamfer','bead_ash',(4.89,4.39,4.93),(5.79,5.25,5.25)),
 ('Center bead carrier','metal',(7.03,3.5,5.92),(8.99,5.1,6.72)),
 ('Center wine bead undercut','bead_wine',(6.96,3.29,5.25),(9.12,4.98,6.13)),
 ('Center wine wide shoulder','bead_wine',(7.06,3.17,4.84),(9.23,4.88,5.43)),
 ('Center wine forward facet','bead_wine',(7.35,3.51,4.54),(8.99,4.73,5.05)),
 ('Center wine low tip','bead_wine',(7.55,2.98,4.95),(8.74,3.51,5.76)),
 ('Right bead carrier','metal',(10.72,4.85,6.4),(11.8,6.03,7.18)),
 ('Right ink bead seat','bead_ink',(10.63,4.89,5.86),(11.9,6.12,6.65)),
 ('Right ink forward bead','bead_ink',(10.91,5.03,5.54),(11.83,5.99,5.99)),
)
PARTS=tuple((n,'Graphite horseshoe',m,a,b) for n,m,a,b in BAND)+tuple(
 (n,'Rear fastening',m,a,b) for n,m,a,b in FASTENING)+tuple(
 (n,('Ash bead' if n.startswith('Left') else 'Wine bead' if n.startswith('Center') else 'Ink bead'),m,a,b) for n,m,a,b in BEADS)
def certify(path):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=CAT:raise ValueError('Wrong exact Stage II catalog for preview')
    items=json.loads(data)
    species=next(x for x in items['registry'] if x['id']=='F015')
    bond=next(x for x in items['batch'] if x['id']=='F015')
    eq=next(x for x in bond['equipment'] if x['item']=='Hushbead Choker')
    assert species['species']=='Misdreavus' and species['class']=='Rogue'
    assert eq['slot']=='Necklace' and eq['interaction']=='Hushed Arming'
    return {'stageII_sha256':CAT,'species_id':'F015','species':'Misdreavus','class':'Rogue',
            'equipment':eq['item'],'slot':eq['slot'],'design_interaction':eq['interaction'],
            'design_status':species['approval'],'original_art_direction':eq['art'],'implemented':False}

def png(im):
    f=BytesIO();im.save(f,format='PNG');return f.getvalue()

def atlas():
    im=Image.new('RGB',(64,64),'#332d2e')
    rows={
      'graphite':('23444443','23443543','33444542','23334442','22334433','33444432','23334432','22233432'),
      'liner':('12444432','23444332','23343332','23433332','33434332','23323332','33222332','22322322'),
      'metal':('23455432','23455432','23444432','23454432','23455432','23454432','23444432','23455432'),
      'bead_ash':('23233323','23343222','33343223','33332223','34232234','33232324','23232223','23332433'),
      'bead_wine':('23333332','24222242','23233232','23323332','23323332','23233232','24222242','23333332'),
      'bead_ink':('22333222','23444432','34555432','34444332','34433332','33333332','22333322','22222222'),
    }
    for r,(mat,colors) in enumerate(PALETTES.items()):
        pal=[tuple(bytes.fromhex(x)) for x in colors.split()]
        for c,face in enumerate(SIDES):
            for y in range(8):
                for x in range(8):
                    u,v=(y,x) if mat=='graphite' and face in ('north','south') else (x,y)
                    s={'north':0,'south':0,'east':-1,'west':-1,'up':0,'down':-2}[face]
                    im.putpixel((c*8+x,r*8+y),pal[max(0,min(5,int(rows[mat][v][u])+s))])
    return png(im)
# Presence, shape and size of every bead are intentional down to one pixel.
FLAT={
16:('0 2,6 3,4 5,2 8,2 9,1 11,2 13,4 14,6 14,9 13,11 11,12 10,13 8,14 6,13 4,12 2,10 1,8;'
    '1 3,6 4,4 6,3 8,3 9,2 11,3 12,4 13,6 13,9 12,10 11,11 10,12 8,13 6,12 4,11 3,10 2,8;'
    '2 4,5 5,4 7,3 8,3 7,4 5,5 4,7 3,8 3,7;'
    '2 11,4 12,5 13,7 13,9 12,10 12,8 12,6;'
    '4 4,10 5,9 6,10 6,11 5,12 4,11;'
    '5 7,11 8,10 9,10 10,11 10,13 9,14 8,14 7,13;'
    '6 11,9 12,9 13,10 12,11 11,11;'
    '7 5,10 6,10 5,11;7 8,11 9,11 9,12 8,12;7 12,9 13,10 12,10;'
    '3 8,3 9,2 10,2 10,3 9,4 8,4'),
32:('0 3,15 4,12 5,9 9,6 12,4 17,4 19,3 22,4 27,7 29,10 30,15 30,19 28,23 25,25 23,25 21,27 18,29 14,30 11,28 7,26 4,22 2,17;'
    '1 4,15 5,12 6,9 10,7 13,5 17,5 19,4 22,5 26,8 28,10 29,15 29,19 27,22 24,24 22,24 20,26 18,28 14,29 11,27 7,25 5,22 3,17;'
    '2 6,10 10,8 13,6 16,6 15,7 11,9 8,11 6,14 5,18 4,17 5,14;'
    '2 23,7 26,9 28,12 29,16 29,18 27,21 26,21 27,18 28,16 27,13 26,11 24,9;'
    '4 7,22 9,19 11,19 13,21 13,23 11,25 8,25 6,24;'
    '5 14,23 17,21 20,21 22,24 22,27 20,29 17,30 14,29 13,27;'
    '6 23,20 25,18 27,19 28,21 27,23 24,24 22,22;'
    '7 8,22 9,20 11,20 12,21 10,22 9,23;7 16,24 18,22 20,23 20,25 18,26 16,25;7 24,21 25,19 26,20 26,21 25,22;'
    '3 16,5 18,4 20,4 22,5 21,7 19,8 17,7'),
}
def flat(n):
    im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
    pal=['#'+x for x in '292938 484559 6c6577 a39ba6 60506c 925b75 595779 b78c9e'.split()]
    for op in FLAT[n].split(';'):
        i,*pts=op.split();d.polygon([tuple(map(int,p.split(','))) for p in pts],fill=pal[int(i)])
    hole={16:[(5,6),(7,5),(10,4),(11,5),(12,7),(11,9),(9,10),(7,9),(6,9),(4,8)],
          32:[(8,13),(11,10),(16,8),(19,8),(23,9),(25,12),(27,16),(26,18),(24,19),(21,20),(18,21),(15,21),(13,20),(11,18),(8,18),(7,16)]}[n]
    d.polygon(hole,fill=(0,0,0,0))
    return png(im)
def uid(s):return str(uuid5(NAMESPACE_URL,'origins/F015/'+KEY+'/'+s))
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
    files['Art-Proof.json']=j({'schema':'origins/hushbead-choker-art/1',**info,'binding':None,'active':False,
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
