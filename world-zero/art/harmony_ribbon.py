"""Editable F010 Harmony Ribbon artwork, with no runtime or installation hooks."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageDraw

ID='harmony_ribbon'
NAME='Harmony Ribbon'
NS='origins_harmony_ribbon'
FACES=('north','east','south','west','up','down')

# Saffron hammered ring over vermilion grosgrain. The folded cloth has its
# own reverse face and a genuine open loop, not a flat bow sprite in hand.
MATS={
 'cloth':('#391826','#651e34','#9a3348','#cb5765','#ee8790'),
 'hem':('#3d2526','#713c39','#a66252','#d6976e','#f1bc85'),
 'reverse':('#302333','#513243','#744759','#966475','#c38b91'),
 'gold':('#4a2e22','#795136','#ac7c49','#d9a963','#f6dc99'),
 'glint':('#5a4932','#8a784f','#b69f67','#dcc88d','#fcf0ac'),
}
PARTS=(
 ('Upper loop bridge','Open resonance frame','gold',(6.1,16.2,7.2),(9.9,17.2,8.9)),
 ('Loop left facet','Open resonance frame','gold',(5.5,15.1,7.1),(6.7,16.42,8.85)),
 ('Loop left upright','Open resonance frame','gold',(5.25,12.7,7.0),(6.5,15.4,8.9)),
 ('Loop right facet','Open resonance frame','gold',(9.4,15.0,7.08),(10.6,16.36,8.87)),
 ('Loop right upright','Open resonance frame','gold',(9.5,12.9,7.0),(10.8,15.3,8.9)),
 ('Lower loop bridge','Open resonance frame','gold',(6.1,12.1,7.12),(10.0,13.15,8.87)),
 ('Bridge crown stitch','Open resonance frame','glint',(6.5,16.9,7.54),(9.5,17.27,8.37)),
 ('Central folded knot','Folded satin','cloth',(6.37,11.1,6.23),(9.65,13.15,9.52)),
 ('Left bow collar','Folded satin','cloth',(4.05,11.67,7.02),(6.53,13.98,8.77)),
 ('Left wrapped shoulder','Folded satin','cloth',(2.4,12.42,6.9),(4.22,14.69,8.71)),
 ('Left shoulder piping','Folded satin','hem',(2.15,12.15,6.76),(2.6,14.79,8.75)),
 ('Right bow collar','Folded satin','cloth',(9.43,11.62,7.55),(12.1,14,9.23)),
 ('Right twisted shoulder','Folded satin','reverse',(11.9,12.3,8.1),(14.06,14.52,9.57)),
 ('Right shoulder piping','Folded satin','hem',(13.88,12.43,8.21),(14.47,14.66,9.66)),
 ('Crosswise strap','Folded satin','hem',(7.45,11.07,6.1),(8.39,13.27,9.65)),
 ('Left tail binding','Loose ribbons','cloth',(5.99,8.7,6.95),(7.48,11.75,8.55)),
 ('Left tail turn','Loose ribbons','cloth',(4.94,6.21,7.23),(6.62,9.15,8.57)),
 ('Left tail fall','Loose ribbons','cloth',(3.96,3.56,7.45),(5.79,6.64,8.48)),
 ('Left frayed end','Loose ribbons','hem',(3.67,2.04,7.52),(5.34,4.15,8.46)),
 ('Right folded drop','Loose ribbons','reverse',(8.64,8.25,8.23),(10.12,11.57,9.45)),
 ('Right bent fall','Loose ribbons','cloth',(9.41,6.13,8.32),(11.08,8.89,9.69)),
 ('Right backed end','Loose ribbons','reverse',(10.1,4.42,8.65),(12.05,6.71,9.59)),
 ('Right stitched hem','Loose ribbons','hem',(10.22,4.02,8.61),(11.99,4.64,9.64)),
)
DISPLAY={
 'gui':([10,19,-14],[0,0,0],.83),
 'ground':([0,0,-12],[0,1.9,0],.53),
 'fixed':([0,180,0],[0,0,0],.78),
 'firstperson_righthand':([8,-16,19],[1.15,1.7,0],.77),
 'firstperson_lefthand':([8,16,-19],[1.15,1.7,0],.77),
 'thirdperson_righthand':([0,-20,13],[0,2.1,0],.71),
 'thirdperson_lefthand':([0,20,-13],[0,2.1,0],.71),
}

def png(im):
    out=BytesIO();im.save(out,'PNG');return out.getvalue()

def texture():
    im=Image.new('RGB',(64,64),'#39262d')
    d=ImageDraw.Draw(im)
    for row,(name,ramp) in enumerate(MATS.items()):
        for col,face in enumerate(FACES):
            x,y=col*8,row*8
            mid={'north':3,'east':2,'south':2,'west':2,'up':4,'down':1}[face]
            d.rectangle((x,y,x+7,y+7),fill=ramp[mid])
            if name in ('cloth','reverse'):
                for v in (1,4,7):
                    d.line((x+1,y+v,x+6,y+v),fill=ramp[max(0,mid-1)])
                d.line((x+3,y+1,x+3,y+5),fill=ramp[min(4,mid+1)])
            else:
                d.line((x+1,y+2,x+6,y+2),fill=ramp[min(4,mid+1)])
                d.line((x+2,y+6,x+6,y+6),fill=ramp[max(0,mid-1)])
            d.point((x+6,y+1),fill=ramp[min(4,mid+1)])
    return png(im)

def icon():
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    P=d.polygon;L=d.line
    # A transparent golden oval aperture above two unexpected asymmetric falls.
    P([(10,8),(11,4),(15,2),(20,2),(23,5),(23,9),(26,9),(30,6),(30,14),
       (25,17),(21,16),(20,19),(24,23),(27,25),(25,28),(22,27),(18,24),
       (16,20),(13,24),(10,28),(6,30),(4,28),(6,26),(9,23),(10,18),(7,18),
       (3,16),(2,12),(2,8),(6,9),(9,10)],fill='#321e2b')
    P([(11,8),(12,5),(16,3),(20,3),(22,5),(22,9),(19,12),(14,11)],fill='#ad7950')
    P([(14,6),(16,5),(19,5),(20,7),(19,9),(15,9)],fill=(0,0,0,0))
    L([(12,7),(13,5),(16,4),(19,4)],fill='#f9dc98')
    P([(3,9),(8,11),(15,11),(16,14),(13,16),(8,17),(4,15)],fill='#9a3348')
    P([(17,13),(22,11),(26,11),(29,8),(29,13),(25,16),(20,15)],fill='#b64c5d')
    P([(13,12),(17,11),(20,13),(19,16),(16,17),(13,15)],fill='#dc7176')
    P([(12,16),(15,17),(15,20),(12,24),(9,27),(6,29),(6,27),(9,24),(10,20)],fill='#ad394e')
    P([(16,17),(19,16),(19,20),(24,24),(26,25),(25,27),(22,26),(18,23)],fill='#744759')
    L([(4,11),(8,13),(12,13)],fill='#ee8790')
    L([(21,13),(25,13),(28,10)],fill='#ee8790')
    L([(13,18),(12,22),(8,26)],fill='#df6a72')
    L([(20,21),(23,24),(25,25)],fill='#ae7480')
    L([(6,28),(8,27)],fill='#e4ac77')
    L([(23,26),(25,27)],fill='#dda778')
    d.point((17,13),fill='#f4a197')
    return png(im)

def identifier(name):
    return str(uuid5(NAMESPACE_URL,'origins/F010/harmony_ribbon/'+name))


def build():
    atlas=texture()
    game=[];editable=[];sections=defaultdict(list)
    display={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in DISPLAY.items()}
    for name,group,material,a,b in PARTS:
        row=list(MATS).index(material)*8
        uv={face:[col*8+.125,row+.125,col*8+7.875,row+7.875] for col,face in enumerate(FACES)}
        vox={'from':list(a),'to':list(b)}
        game.append(dict(vox,faces={f:{'uv':[n/4 for n in coords],'texture':'#0'} for f,coords in uv.items()}))
        eid=identifier(name)
        editable.append(dict(vox,name=name,uuid=eid,type='cube',origin=[8,8,8],box_uv=False,
                             faces={f:{'uv':coords,'texture':0} for f,coords in uv.items()}))
        sections[group].append(eid)
    ref=NS+':item/'+ID
    bb=dict(name=NAME,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            resolution=dict(width=64,height=64),elements=editable,display=display,
            textures=[dict(id='0',uuid=identifier('texture'),name=ID+'.png',width=64,height=64,
                           uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',
                           internal=True,source='data:image/png;base64,'+b64encode(atlas).decode())],
            outliner=[dict(name=group,uuid=identifier(group),origin=[8,8,8],children=ids,
                           export=True,visibility=True) for group,ids in sections.items()])
    model=dict(gui_light='front',textures={'0':ref,'particle':ref},display=display,elements=game)
    sprite=dict(parent='minecraft:item/generated',textures={'layer0':ref+'_icon'})
    return atlas,icon(),bb,model,sprite


def export(catalog,out):
    raw=catalog.read_bytes()
    source=json.loads(raw)
    base=[(r.get('species'),r.get('class'),r.get('approval')) for r in source['registry'] if r.get('id')=='F010']
    if base!=[('Chingling','Priest','user_approved')] or not any(
            n.startswith('F010:') and 'Harmony Ribbon / Harmonic Ward' in n for n in source['approvedNotes']):
        raise ValueError('Require the reviewed F010 name, item and role; no art allowance implies game authority')
    atlas,sprite,bb,model,icon_model=build()
    a='assets/'+NS
    proof={'schema':'origins/harmony-ribbon-art-candidate/1','family':'F010','item':NAME,
           'catalog_sha256':sha256(raw).hexdigest(),'editor_model':True,'inventory_sprite':True,
           'purely_artistic':True,'resource_pack_mount':False,'item_issued':False,
           'gameplay_effect':False,'native_held_pose_reviewed':False}
    assets={f'{ID}.bbmodel':bb,f'{a}/models/item/{ID}.json':model,f'{a}/models/item/{ID}_icon.json':icon_model,
            f'{a}/textures/item/{ID}.png':atlas,f'{a}/textures/item/{ID}_icon.png':sprite,
            'Art-Candidate-Proof.json':proof,
            'README.txt':b'Editable Harmony Ribbon candidate. Open the .bbmodel in Blockbench. No installed item, recipe, effects, or resource pack mounting. Held poses require actual Minecraft review.\n'}
    with ZipFile(out,'x') as z:
        for path,value in sorted(assets.items()):
            raw_value=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),raw_value,compress_type=ZIP_DEFLATED,compresslevel=9)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    print(json.dumps(export(args.catalog,args.out),indent=2))
