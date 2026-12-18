"""F014 exact-catalog square-handle lantern study; art only, no issued item."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
from zipfile import ZipFile

from PIL import Image, ImageDraw
from inventory_material_sprites import json_bytes, safe_add

PIN='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
NAME='Wickglass Lantern'
ID='wickglass_lantern'
NS='origins_wickglass'
FACES=('north','east','south','west','up','down')
COLORS={
    'iron':('#201e2a','#342e3e','#474458','#606174','#85819b'),
    'bronze':('#32252c','#623934','#935749','#c38058','#e9b878'),
    'wick':('#5e4f72','#8979a0','#c7b5cd','#e9d6de','#fff1df'),
    'flame':('#382b5b','#544185','#7664ba','#ad95de','#ebd7fa'),
    'glass':('#202b3b','#2a3d4e','#40566a','#627583','#97a6ab'),
}
PARTS=[
    ('Lower tray','Hammered base','iron',(2.6,1.4,3.5),(13.4,2.4,12.5)),
    ('Beveled plinth','Hammered base','iron',(3.3,2.36,4.2),(12.7,3.52,11.8)),
    ('Front copper trim','Hammered base','bronze',(3.6,2.42,3.75),(12.4,3.17,4.28)),
    ('Rear copper trim','Hammered base','bronze',(4.15,2.42,11.72),(11.85,3.04,12.18)),
    ('Recessed candle cup','Candle and flame','bronze',(6.3,3.45,6.36),(9.7,4.18,9.64)),
    ('Wax stump','Candle and flame','wick',(6.86,4.08,6.86),(9.12,6.11,9.14)),
    ('Dripped rim','Candle and flame','wick',(8.57,4.3,7.6),(9.26,5.57,8.73)),
    ('Lower flame silhouette','Candle and flame','flame',(7.1,6.03,7.06),(8.9,7.26,8.76)),
    ('Rising flame','Candle and flame','flame',(7.35,7.19,7.32),(8.73,8.64,8.56)),
    ('Lopsided tongue','Candle and flame','flame',(8.03,8.35,7.47),(8.77,9.2,8.2)),
    ('Bright wick center','Candle and flame','wick',(7.68,6.02,7.0),(8.22,6.84,7.27)),
    ('Front left upright','Open inspection cage','iron',(3.69,3.34,4.25),(4.63,10.46,5.14)),
    ('Front right upright','Open inspection cage','iron',(11.33,3.34,4.25),(12.29,10.46,5.14)),
    ('Back left upright','Open inspection cage','iron',(4.04,3.34,10.78),(4.92,10.41,11.65)),
    ('Back right upright','Open inspection cage','iron',(11.08,3.34,10.78),(11.96,10.41,11.65)),
    ('Rear smoky pane rim','Open inspection cage','glass',(4.92,3.58,11.17),(11.08,5.14,11.56)),
    ('West smoky pane rim','Open inspection cage','glass',(4.04,3.58,5.21),(4.49,5.46,10.78)),
    ('East smoky pane rim','Open inspection cage','glass',(11.51,3.58,5.84),(11.96,4.88,10.78)),
    ('Front raised grate lip','Open inspection cage','iron',(4.62,3.54,4.37),(11.33,4.15,4.87)),
    ('Roof lower brim','Tapered roof','iron',(3.26,10.29,4.02),(12.73,11.28,11.98)),
    ('Roof middle ledge','Tapered roof','iron',(4.11,11.25,4.79),(11.9,12.22,11.21)),
    ('Roof copper seam','Tapered roof','bronze',(4.48,11.93,5.15),(11.56,12.55,10.85)),
    ('Roof dark top','Tapered roof','iron',(5.26,12.51,5.85),(10.74,13.26,10.15)),
    ('Square handle left','Handle and shutter','bronze',(5.6,13.24,7.11),(6.49,16.25,8.83)),
    ('Square handle right','Handle and shutter','bronze',(9.51,13.24,7.11),(10.4,16.25,8.83)),
    ('Square handle grip','Handle and shutter','iron',(5.6,15.63,7.04),(10.4,16.62,8.96)),
    ('Shutter hinge','Handle and shutter','bronze',(10.38,8.35,3.85),(11.72,10.1,4.67)),
    ('Shutter angled stair I','Handle and shutter','bronze',(8.27,8.83,4.04),(10.43,9.8,4.55)),
    ('Shutter angled stair II','Handle and shutter','bronze',(9.1,8.15,4.0),(10.88,8.87,4.56)),
    ('Shutter angled stair III','Handle and shutter','bronze',(10.09,7.6,3.96),(11.46,8.28,4.55)),
    ('Shutter pull tab','Handle and shutter','iron',(10.9,7.13,3.56),(11.61,8.18,4.09)),
]
DISPLAY={key:{'rotation':r,'translation':p,'scale':[s]*3} for key,r,p,s in (
   ('gui',[22,-31,-4],[0,.1,0],.86),('fixed',[0,180,0],[0,0,0],.9),
   ('ground',[0,0,0],[0,1.8,0],.55),('firstperson_righthand',[9,-15,5],[1.1,1.8,0],.78),
   ('firstperson_lefthand',[9,15,-5],[1.1,1.8,0],.78),('thirdperson_righthand',[5,-20,0],[0,2.1,0],.66),
   ('thirdperson_lefthand',[5,20,0],[0,2.1,0],.66))}
REF=f'{NS}:item/{ID}'


def png(picture):
    f=BytesIO();picture.save(f,format='PNG');return f.getvalue()


def texture():
    im=Image.new('RGB',(64,64),'#282631')
    d=ImageDraw.Draw(im)
    for y,(key,pal) in enumerate(COLORS.items()):
        for x,face in enumerate(FACES):
            u,v=x*8,y*8
            mid={'north':3,'east':2,'south':2,'west':1,'up':4,'down':1}[face]
            d.rectangle((u,v,u+7,v+7),fill=pal[mid])
            shadow=pal[max(0,mid-1)];shimmer=pal[min(4,mid+1)]
            if key in {'iron','bronze'}:
                d.line((u+1,v+2,u+6,v+2),fill=shimmer)
                d.line((u+2,v+6,u+6,v+6),fill=shadow)
                d.point((u+1,v+4),fill=shadow);d.point((u+6,v+5),fill=shimmer)
            elif key=='glass':
                d.line((u+1,v+4,u+4,v+1),fill=shimmer)
                d.line((u+2,v+6,u+6,v+2),fill=shadow)
            elif key=='flame':
                d.polygon(((u+2,v+6),(u+5,v+2),(u+6,v+4),(u+4,v+7)),fill=shimmer)
            else:
                d.rectangle((u+1,v+1,u+4,v+3),fill=shimmer)
                d.line((u+2,v+5,u+2,v+7),fill=shadow)
    return png(im)


def icons(size):
    im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im)
    strokes={
      16:('P0:2,7 3,5 5,4 5,1 10,1 10,4 12,5 13,7 12,11 14,13 13,14 2,14 1,13 3,11;P2:3,7 5,5 7,4 9,4 11,5 12,7 11,11 13,13 2,13 4,11;C:4,8 4,10 6,10 6,8;C:9,8 9,10 10,10 11,8;C:6,2 6,3 9,3 9,2;L1:3,7 12,7;L4:6,11 8,9 7,8;L5:7,9 7,10;L3:9,6 11,7 11,8;L1:2,13 12,13'),
      32:('P0:3,16 6,11 11,9 11,3 13,2 19,2 22,3 22,9 27,12 29,16 26,24 30,27 29,29 3,29 2,27 6,24;P2:4,16 7,12 12,10 12,4 14,3 19,3 21,4 21,10 26,13 28,16 25,24 29,27 28,28 4,28 3,27 7,24;C:14,5 14,8 19,8 19,5;C:8,17 8,21 13,21 14,17;C:19,17 19,21 23,21 25,17;P1:4,16 8,13 13,11 20,11 26,13 28,16;L2:7,14 12,12 20,12 25,14;P3:19,14 23,14 25,17 25,20 23,19 22,17 20,17;L1:5,27 9,24 23,24 27,27;L3:6,27 26,27;P4:13,23 14,21 15,18 17,16 17,18 19,20 18,23 16,24;P5:15,22 16,20 17,19 18,21 17,23;L6:15,23 17,23;L3:13,4 13,8;D3:20,6 20,7')}
    colors=['#231c2b','#51475b','#746d82','#d39a65','#7959a9','#c69de6','#fff0e0']
    for op in strokes[size].split(';'):
        tag,coords=op.split(':');p=[tuple(map(int,pt.split(','))) for pt in coords.split()]
        if tag=='C':d.polygon(p,fill=(0,0,0,0));continue
        {'P':d.polygon,'L':d.line,'D':d.point}[tag[0]](p,fill=colors[int(tag[1])])
    return png(im)


def uid(s):return str(uuid5(NAMESPACE_URL,'origins/F014/wickglass/'+s))


def build():
    atlas=texture();game=[];editor=[];groups=defaultdict(list)
    for name,group,mat,a,b in PARTS:
        row=list(COLORS).index(mat)*8
        uv={face:[x*8+.125,row+.125,x*8+7.875,row+7.875] for x,face in enumerate(FACES)}
        shape={'from':a,'to':b}
        game.append(dict(shape,faces={f:{'uv':[num/4 for num in coordinates],'texture':'#0'}
                                      for f,coordinates in uv.items()}))
        editor.append(dict(shape,name=name,uuid=uid(name),type='cube',origin=[8,8,8],box_uv=False,
                           faces={f:{'uv':coordinates,'texture':0} for f,coordinates in uv.items()}))
        groups[group].append(uid(name))
    model=dict(gui_light='front',textures={'0':REF,'particle':REF},display=DISPLAY,elements=game)
    bb=dict(name=NAME,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
        resolution={'width':64,'height':64},elements=editor,display=DISPLAY,
        textures=[dict(id='0',uuid=uid('texture'),name=ID+'.png',width=64,height=64,
            uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',internal=True,
            source='data:image/png;base64,'+b64encode(atlas).decode())],
        outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,export=True,visibility=True)
                  for g,ids in groups.items()])
    return atlas,model,bb


def export(catalog,output):
    raw=catalog.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('Require exact Stage II review with F014 item and role')
    c=json.loads(raw)
    row=next(r for r in c['registry'] if r['id']=='F014')
    item=next(r for r in c['batch'] if r['id']=='F014')['equipment'][0]
    if (row['species'],row['class'],row['approval'],item['item'],item['slot'])!=(
            'Litwick','Mage','agent_reviewed',NAME,'Relic'):
        raise ValueError('Not the signed F014 draft identity')
    atlas,model,bb=build()
    proof=dict(schema='origins/wickglass-lantern-art-candidate/1',family='F014',item=NAME,
        draft_role='Litwick Mage Relic',catalog_sha256=PIN,purely_artistic=True,item_issued=False,
        mounted=False,native_visual_verified=False,gameplay_effect_proven=False)
    p='assets/'+NS
    assets={ID+'.bbmodel':json_bytes(bb),f'{p}/models/item/{ID}.json':json_bytes(model),
            f'{p}/textures/item/{ID}.png':atlas,f'{p}/textures/item/{ID}_icon.png':icons(16),
            f'editable/{ID}_icon_32.png':icons(32),'Art-Candidate-Proof.json':json_bytes(proof)}
    with ZipFile(output,'x') as z:
        for n,b in sorted(assets.items()):safe_add(z,n,b)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--catalog',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    print(json.dumps(export(a.catalog,a.output),indent=2))
