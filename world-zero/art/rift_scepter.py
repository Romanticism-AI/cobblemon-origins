"""Editable F007 Rift Scepter artwork, with no runtime or installation hooks."""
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

ID='rift_scepter'
NAME='Rift Scepter'
NS='origins_rift_scepter'
FACES=('north','east','south','west','up','down')
# The ring and scepter share metals, not a silhouette: dark wood holds a
# worn bronze split mount, flanking an actual empty gap and floating shard.
MATS={
    'wood':('#252025','#3b2b2c','#57403d','#6e5040','#886548'),
    'wrap':('#231e31','#372b43','#4b3856','#69526f','#856888'),
    'metal':('#332526','#614230','#93613d','#b48351','#d0ad74'),
    'jaw':('#291f32','#3d304b','#554163','#755c82','#927aa1'),
    'shard':('#352448','#63458a','#9772bc','#c49ce5','#ecdcfa'),
    'fracture':('#51336d','#8b62b0','#b78fd6','#dec3ef','#f8f0ff'),
    'pin':('#40302b','#6e5340','#a78054','#c7a578','#eddeaf'),
}
PARTS=(
    ('Shaft','Ash and leather','wood',(7.45,-1.8,7.45),(8.55,13.15,8.55)),
    ('Haft socket','Ash and leather','metal',(7.22,-2.5,7.22),(8.78,-1.65,8.78)),
    ('Worn heel','Ash and leather','jaw',(7.53,-2.92,7.53),(8.47,-2.43,8.47)),
    ('Hand grip','Ash and leather','wrap',(7.11,1.4,7.10),(8.9,6.65,8.9)),
    ('Lower binding','Ash and leather','metal',(6.98,1.34,7.04),(9.02,1.78,8.96)),
    ('Upper binding','Ash and leather','metal',(7.04,6.35,7.01),(8.96,6.77,8.99)),
    ('Grip seam','Ash and leather','jaw',(7.28,2.29,7.032),(7.54,5.84,7.12)),
    ('Mount throat','Split aperture','metal',(6.8,12.08,6.64),(9.2,13.65,9.36)),
    ('Octagonal mounting crossbar','Split aperture','jaw',(5.55,13.15,6.72),(10.45,14.3,9.16)),
    ('North jaw elbow','Split aperture','jaw',(4.6,13.7,6.45),(6.05,15.5,8.42)),
    ('North jaw riser','Split aperture','metal',(4.36,15.25,6.32),(5.48,18.15,8.16)),
    ('North inward lip','Split aperture','metal',(4.8,17.85,6.3),(6.4,18.52,8.03)),
    ('North cap','Split aperture','pin',(5.23,18.4,6.56),(6.23,18.81,7.66)),
    ('Set-back elbow','Split aperture','jaw',(9.86,13.72,7.5),(11.42,15.43,9.29)),
    ('Set-back riser','Split aperture','metal',(10.42,15.22,7.62),(11.58,17.72,9.39)),
    ('Set-back inward lip','Split aperture','metal',(9.62,17.48,7.67),(11.18,18.04,9.37)),
    ('Rear brace bracket','Split aperture','jaw',(9.10,14.2,8.63),(10.18,16.64,9.48)),
    ('Face fastener','Split aperture','pin',(7.68,13.34,6.33),(8.27,13.92,6.75)),
    ('Rear fastener','Split aperture','pin',(7.63,13.37,9.07),(8.28,13.98,9.58)),
    ('Core midsection','Suspended prism','shard',(7.08,16.48,7.03),(8.92,19.56,8.92)),
    ('Narrow crown facet','Suspended prism','shard',(7.38,19.5,7.34),(8.64,20.23,8.59)),
    ('Pointed base facet','Suspended prism','shard',(7.52,15.75,7.45),(8.57,16.55,8.52)),
    ('Break in the near face','Suspended prism','fracture',(7.31,17.42,6.91),(8.54,18.01,7.04)),
    ('Upper glint','Suspended prism','fracture',(7.91,18.92,6.95),(8.52,19.5,7.05)),
)
# Controlled diagonal inventory pose; hand views keep the head high without
# depicting combat, motion or any real equipment effects.
DISPLAY={
    'gui':([12,26,-34],[.2,-.25,0],.57),
    'ground':([0,0,-74],[0,2.7,0],.42),
    'fixed':([0,0,0],[0,-.6,0],.62),
    'firstperson_righthand':([9,-22,-23],[1.8,1.8,0],.72),
    'firstperson_lefthand':([9,22,23],[1.8,1.8,0],.72),
    'thirdperson_righthand':([0,-8,-13],[0,1.8,1],.67),
    'thirdperson_lefthand':([0,8,13],[0,1.8,1],.67),
}
GRAIN={
    'wood': ('22232222','22232212','22332222','22342212','22232212','22233212','22332222','22232212'),
    'wrap': ('32323232','22222222','32323232','22222222','32323232','22222222','32323232','22222222'),
    'metal': ('23333332','22233432','22222332','22222232','22122222','22222222','22212122','12222221'),
    'jaw': ('22333222','22233222','21122221','22211222','22222221','21122222','22222221','32222222'),
    'shard': ('34433332','34433322','34333222','33333222','33332221','33322211','33222111','32221111'),
    'fracture': ('33222222','34322222','34432222','33343222','22234322','22223432','22222343','22222233'),
    'pin': ('33333333','34444432','34333322','34322222','33222222','32222222','32222222','22222222'),
}


def png(im):
    out=BytesIO()
    im.save(out,'PNG')
    return out.getvalue()


def texture():
    im=Image.new('RGB',(64,64),'#252025')
    for row,(material,colors) in enumerate(MATS.items()):
        for col,face in enumerate(FACES):
            light={'north':0,'east':-1,'south':-1,'west':0,'up':1,'down':-2}[face]
            for v,line in enumerate(GRAIN[material]):
                for u,pixel in enumerate(line):
                    im.putpixel((col*8+u,row*8+v),tuple(bytes.fromhex(colors[max(0,min(4,int(pixel)+light))][1:])))
    return png(im)


def icon():
    im=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(im)
    # Hand-picked single pixels and polygons. Keep a visible window around
    # the prism; inventory icon is not a screenshot or a vanilla stick tint.
    d.polygon([(3,27),(5,24),(13,15),(16,15),(17,17),(8,29),(6,31)],fill='#27202f')
    d.polygon([(5,27),(14,16),(16,16),(7,29)],fill='#805b47')
    d.line([(6,26),(14,18)],fill='#b99169',width=1)
    d.line([(6,24),(10,26)],fill='#493951',width=2)
    d.line([(8,22),(11,24)],fill='#624a66',width=2)
    d.line([(5,27),(8,29)],fill='#d1aa73',width=1)
    d.polygon([(12,16),(11,10),(14,6),(16,4),(18,4),(18,7),(14,11),(14,15),
               (16,17),(22,17),(26,14),(28,10),(30,10),(30,14),(27,18),(23,20),(16,20)],fill='#30233e')
    d.line([(13,15),(13,10),(17,5)],fill='#c29b68',width=2)
    d.line([(16,18),(22,18),(26,15),(29,10)],fill='#a87a4e',width=2)
    d.line([(18,18),(22,18),(25,16)],fill='#72506b',width=1)
    d.polygon([(18,11),(20,6),(23,4),(26,6),(25,10),(22,14),(19,15)],fill='#352548')
    d.polygon([(19,11),(21,7),(23,5),(25,6),(24,10),(22,13),(19,14)],fill='#9370bd')
    d.polygon([(20,9),(22,6),(24,6),(23,8),(22,10),(20,11)],fill='#c89fe8')
    d.point((23,6),fill='#f1e4ff')
    d.point((21,11),fill='#eacbfa')
    d.point((25,8),fill='#7553a2')
    d.point((14,16),fill='#edd3a4')
    return png(im)


def identifier(name):
    return str(uuid5(NAMESPACE_URL,'origins/F007/rift_scepter/'+name))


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
    base=[(r.get('species'),r.get('class'),r.get('approval')) for r in source['registry'] if r.get('id')=='F007']
    if base!=[('Abra','Mage','user_approved')] or not any(
            n.startswith('F007:') and 'Rift Scepter / Spatial Anchor' in n for n in source['approvedNotes']):
        raise ValueError('Require the reviewed F007 name, item and role; no art allowance implies game authority')
    atlas,sprite,bb,model,icon_model=build()
    a='assets/'+NS
    proof={'schema':'origins/rift-scepter-art-candidate/1','family':'F007','item':NAME,
           'catalog_sha256':sha256(raw).hexdigest(),'editor_model':True,'inventory_sprite':True,
           'purely_artistic':True,'resource_pack_mount':False,'item_issued':False,
           'gameplay_effect':False,'native_held_pose_reviewed':False}
    assets={f'{ID}.bbmodel':bb,f'{a}/models/item/{ID}.json':model,f'{a}/models/item/{ID}_icon.json':icon_model,
            f'{a}/textures/item/{ID}.png':atlas,f'{a}/textures/item/{ID}_icon.png':sprite,
            'Art-Candidate-Proof.json':proof,
            'README.txt':b'Editable Rift Scepter candidate. Open the .bbmodel in Blockbench. No installed item, recipe, effects, or resource pack mounting. Held poses require actual Minecraft review.\n'}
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
