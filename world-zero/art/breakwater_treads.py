"""Original F017 Feet review art, not a worn model replacement or resource pack."""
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
NS='origins_breakwater'
KEY='breakwater_treads'
SIDES=('north','east','south','west','up','down')
PALETTES={
 'wax':'26384a 365268 466a81 5e889a 79a4ab 9db5b0',
 'binding':'26323e 394755 525b69 647280 8d9195 a7ada7',
 'lining':'333d47 4d5659 666e6c 82877b a1a293 bcb6a5',
 'wedge':'4d3d3a 77593f a07c4e c5a06a dcb581 e8c499',
 'sole':'262a32 353847 484954 605a59 78706a 8b7e6e',
 'stud':'433a38 69523f 96704d b08b58 d2ad76 e7bc81',
}
# Left-foot geometry. Mirrored right preserves recessed interior and outer brake wedges.
# Broad heel, chamfered raft toe and short collars are intentionally not classic knight boots.
FORM=(
 ('Toe underside chamfer','sole',(2.3,4.0,3.02),(6.22,4.58,5.15)),
 ('Forefoot sole plate','sole',(1.96,4.0,4.15),(6.53,4.85,7.6)),
 ('Shallow heel base','sole',(2.37,4.0,7.35),(6.30,4.88,11.48)),
 ('Rear heel chamfer','sole',(2.75,4.1,10.89),(6.14,4.85,12.0)),
 ('Sealed toe face','wax',(2.63,4.51,3.2),(5.92,5.75,5.1)),
 ('Flex toe cap','wax',(2.27,4.7,4.0),(6.16,6.05,6.2)),
 ('Low instep shape','wax',(2.22,4.73,5.5),(6.31,6.48,7.55)),
 ('Foundation ankle cup','wax',(2.52,4.82,7.29),(6.23,6.64,11.3)),
 ('Recessed inner footbed','lining',(2.85,6.25,7.72),(5.93,6.72,10.82)),
 ('Exterior ankle turn','wax',(2.18,5.61,7.05),(3.16,8.72,11.17)),
 ('Interior ankle turn','wax',(5.62,5.9,7.46),(6.30,8.6,11.17)),
 ('Rear heel wall','wax',(2.63,6.05,10.83),(6.02,8.77,11.55)),
 ('Tongue under fold','binding',(2.91,6.48,6.62),(5.97,8.36,7.66)),
 ('Waxed cuff front tab','wax',(3.03,7.72,6.43),(5.66,8.62,7.54)),
 ('Cuffed heel bar','binding',(2.49,8.39,10.82),(6.27,8.96,11.72)),
 ('Cuffed outer bar','binding',(2.12,8.29,7.21),(3.25,8.94,11.06)),
 ('Cuffed inner bar','binding',(5.57,8.21,7.49),(6.32,8.87,11.24)),
 ('Inner seam stripe','binding',(5.86,5.17,5.7),(6.32,5.51,9.63)),
 ('Raised heel pull','binding',(3.57,8.87,11.16),(4.7,9.61,11.69)),
)
TRACTION=(
 ('Outer brake wedge broad heel','wedge',(1.6,4.19,8.52),(2.96,5.16,11.33)),
 ('Outer brake wedge low mid plate','wedge',(1.73,4.1,7.14),(2.92,4.75,8.74)),
 ('Outer brake wedge high tail','wedge',(1.83,4.97,9.55),(2.58,5.6,11.54)),
 ('Heel exposed ochre heel lip','wedge',(2.65,4.23,11.35),(5.91,4.82,12.04)),
 ('Toe protection bar','wedge',(2.7,4.23,3.03),(5.86,4.69,3.49)),
 ('Hip-side wet grip lug','stud',(4.39,3.68,4.02),(6.16,4.12,4.96)),
 ('Outer forefoot wet grip lug','stud',(2.18,3.64,4.76),(3.9,4.12,5.82)),
 ('Inner forefoot wet grip lug','stud',(4.36,3.63,5.64),(6.24,4.13,6.69)),
 ('Outer mid wet grip lug','stud',(2.2,3.65,6.51),(3.92,4.12,7.51)),
 ('Inner heel toe-off lug','stud',(4.46,3.69,8.62),(6.2,4.13,9.73)),
 ('Outer heel contact lug','stud',(2.02,3.62,9.36),(3.96,4.11,10.81)),
 ('Inner rear heel lug','stud',(4.45,3.7,10.58),(6.12,4.17,11.38)),
)

def pair():
    for side in ('Left','Right'):
        for layer,parts in [('Waxed uppers',FORM),('Brake and tread',TRACTION)]:
            for name,m,a,b in parts:
                if side=='Right':
                    # The far/right boot uses half a voxel of rear stagger in presentation.
                    a,b=((16-b[0],a[1],a[2]+.68),(16-a[0],b[1],b[2]+.68))
                yield f'{side} · {name}',f'{side} {layer}',m,a,b
PARTS=tuple(pair())
def certify(path):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=CAT:raise ValueError('Wrong exact Stage II catalog for preview')
    items=json.loads(data)
    species=next(x for x in items['registry'] if x['id']=='F017')
    bond=next(x for x in items['batch'] if x['id']=='F017')
    eq=next(x for x in bond['equipment'] if x['item']=='Breakwater Treads')
    assert species['species']=='Piplup' and species['class']=='Hunter'
    assert eq['slot']=='Feet' and eq['interaction']=='Shore Brake'
    return {'stageII_sha256':CAT,'species_id':'F017','species':'Piplup','class':'Hunter',
            'equipment':eq['item'],'slot':eq['slot'],'design_interaction':eq['interaction'],
            'design_status':species['approval'],'original_art_direction':eq['art'],'implemented':False}

def png(im):
    f=BytesIO();im.save(f,format='PNG');return f.getvalue()

def atlas():
    im=Image.new('RGB',(64,64),'#332d2e')
    rows={
      'wax':('23444443','23443543','33444542','23334442','22334433','33444432','23334432','22233432'),
      'binding':('12444432','23444332','23343332','23433332','33434332','23323332','33222332','22322322'),
      'lining':('23455432','23455432','23444432','23454432','23455432','23454432','23444432','23455432'),
      'wedge':('23233323','23343222','33343223','33332223','34232234','33232324','23232223','23332433'),
      'sole':('23333332','24222242','23233232','23323332','23323332','23233232','24222242','23333332'),
      'stud':('22333222','23444432','34555432','34444332','34433332','33333332','22333322','22222222'),
    }
    for r,(mat,colors) in enumerate(PALETTES.items()):
        pal=[tuple(bytes.fromhex(x)) for x in colors.split()]
        for c,face in enumerate(SIDES):
            for y in range(8):
                for x in range(8):
                    u,v=(y,x) if mat=='sole' and face in ('north','south') else (x,y)
                    s={'north':0,'south':0,'east':-1,'west':-1,'up':0,'down':-2}[face]
                    im.putpixel((c*8+x,r*8+y),pal[max(0,min(5,int(rows[mat][v][u])+s))])
    return png(im)
# Separate native drawings: lake-blue low boots and ochre traction heels, not an outfit.
FLAT={
16:('0 2,5 4,3 7,3 8,4 7,7 8,10 7,12 3,12 1,11 1,9 2,8;'
    '1 2,6 5,4 7,4 6,7 7,9 7,11 3,11 2,10;'
    '3 3,6 5,5 6,5 5,7 5,8 3,9 2,9;'
    '4 4,4 7,4 7,5 5,5 3,6 3,5;'
    '6 2,10 4,10 6,9 7,9 7,10 5,11 2,11;'
    '0 9,7 12,6 14,7 14,9 13,11 14,12 14,14 9,14 7,13 7,11 9,10;'
    '1 10,8 12,7 13,8 12,11 13,12 13,13 9,13 8,12 9,11;'
    '3 10,8 12,8 12,9 11,10 10,11 9,11;'
    '4 10,8 12,7 13,8 12,9 10,9;'
    '6 8,12 10,12 11,11 12,11 13,12 13,13 9,13;'
    '5 9,12 11,12 12,11 12,12 11,13 9,13'),
32:('0 3,9 7,5 13,4 17,6 16,10 14,13 15,16 17,19 16,22 12,24 5,24 2,22 2,18 4,16;'
    '1 4,9 8,6 13,5 16,6 15,10 13,13 14,17 16,19 15,22 11,23 5,23 3,22 3,18 5,16;'
    '2 5,11 8,8 13,7 15,7 14,10 12,12 12,16 10,18 5,19 4,17;'
    '3 6,11 8,9 12,8 13,8 12,10 10,12 10,15 8,16 5,17;'
    '4 7,8 9,6 13,5 15,6 14,8 11,8 8,10 6,11 5,10;'
    '6 4,20 8,20 12,19 15,18 16,19 15,21 11,22 7,22 3,22 3,21;'
    '5 5,20 8,20 12,19 14,19 13,20 9,21 5,21;'
    '0 18,14 22,11 27,11 30,13 30,17 28,21 28,23 30,25 30,28 26,30 18,30 15,28 14,25 16,22 18,20;'
    '1 19,14 23,12 27,12 29,13 29,17 27,21 27,24 29,25 29,28 25,29 18,29 16,27 15,25 17,22 19,20;'
    '2 20,16 23,14 27,13 29,14 28,17 26,20 26,22 23,24 18,24 17,23 19,20;'
    '3 21,16 24,14 27,14 27,16 25,18 23,20 21,22 18,23 19,21;'
    '4 21,14 24,12 27,12 28,13 27,14 23,15 22,16 20,16;'
    '6 16,26 21,26 24,25 27,24 29,25 29,27 25,28 20,28 17,28;'
    '5 19,26 23,25 27,24 28,25 26,26 23,27 19,27'),
}
def flat(n):
    im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
    pal=['#'+x for x in '273241 3d566b 4e7489 75a0aa a8b3a7 d2a977 9d794d'.split()]
    for op in FLAT[n].split(';'):
        key,*points=op.split();d.polygon([tuple(map(int,k.split(','))) for k in points],fill=pal[int(key)])
    return png(im)
def uid(s):return str(uuid5(NAMESPACE_URL,'origins/F017/'+KEY+'/'+s))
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
    # These are loose display poses, never equipped armor geometry.
    disp={'gui':pose([23,136,-8],[0,-.5,0],1.02),'ground':pose([0,180,0],[0,2,0],.55),
           'fixed':pose([15,180,0],[0,0,0],.9)}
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
    files['Art-Proof.json']=j({'schema':'origins/breakwater-treads-art/1',**info,'binding':None,'active':False,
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
