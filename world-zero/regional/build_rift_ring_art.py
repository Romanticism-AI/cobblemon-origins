"""Deterministic voxel ring model and separately painted item icon; editable source included."""
import argparse,base64,json,sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from canonical_rift_ring import CARRIER,MODEL

NS='origins_rift_gear'
FACES=('north','south','east','west','up','down')
PALETTE={
    'bronze':('#31211f','#72442b','#a76e3d','#d0a063'),
    'edge':('#4f3424','#946132','#e1b976','#f4d8a3'),
    'socket':('#271a36','#403350','#635273','#91738e'),
    'stone':('#322343','#654990','#ab7bca','#dcbef1'),
    'spark':('#654990','#b88cd9','#eee1ff','#f7eefb'),
}
PARTS=(
    ('band','upper strap',(5,10.25,7),(11,12,9),'bronze'),
    ('band','heel strap',(5,4,7),(11,5.75,9),'bronze'),
    ('band','left arc',(3.5,5.75,7),(5.25,10.25,9),'bronze'),
    ('band','right arc',(10.75,5.75,7),(12.5,10.25,9),'bronze'),
    ('band','left heel elbow',(4.15,4.75,7),(5.5,6.25,9),'bronze'),
    ('band','right heel elbow',(10.5,4.75,7),(11.85,6.25,9),'bronze'),
    ('band','left shoulder',(4.15,9.75,7),(5.65,11.25,9),'bronze'),
    ('band','right shoulder',(10.35,9.75,7),(11.85,11.25,9),'bronze'),
    ('inlay','left etched rim',(3.7,6.25,6.85),(4.3,9.5,7.1),'edge'),
    ('inlay','right etched rim',(11.7,6.25,6.85),(12.3,9.5,7.1),'edge'),
    ('inlay','heel highlight',(6.0,4.25,6.85),(9.95,4.85,7.1),'edge'),
    ('crown','obsidian bezel',(5.55,10.85,6.25),(10.45,13.55,9.75),'socket'),
    ('crown','upper cleat',(6.4,13.05,6.45),(9.6,13.8,9.55),'edge'),
    ('crown','low facet',(6.25,11.25,6.04),(9.75,13.0,9.95),'stone'),
    ('crown','bright facet',(6.8,11.65,5.76),(9.2,12.72,6.12),'spark'),
    ('crown','crooked rift vein',(8.08,11.86,5.64),(8.42,12.69,5.80),'spark'),
)
DISP={
    'thirdperson_righthand':{'rotation':[18,32,-15],'translation':[0,1,1],'scale':[0.62,0.62,0.62]},
    'thirdperson_lefthand':{'rotation':[18,-32,15],'translation':[0,1,1],'scale':[0.62,0.62,0.62]},
    'firstperson_righthand':{'rotation':[16,25,-16],'translation':[1,2,0],'scale':[0.84,0.84,0.84]},
    'firstperson_lefthand':{'rotation':[16,-25,16],'translation':[1,2,0],'scale':[0.84,0.84,0.84]},
    'gui':{'rotation':[13,18,-10],'translation':[0,-0.3,0],'scale':[1.17,1.17,1.17]},
    'ground':{'rotation':[0,0,-10],'translation':[0,1.5,0],'scale':[0.53,0.53,0.53]},
    'fixed':{'rotation':[0,0,0],'translation':[0,0,0],'scale':[0.8,0.8,0.8]},
}

def uid(k):return str(uuid5(NAMESPACE_URL,'origins:rift-ring:'+k))
def png(im):
    out=BytesIO();im.save(out,'PNG');return out.getvalue()
def icon():
    im=Image.new('RGBA',(32,32));p=ImageDraw.Draw(im)
    p.polygon([(3,16),(8,10),(18,7),(26,9),(29,15),(28,21),(23,27),(14,29),(5,24)],fill='#322523')
    p.polygon([(4,16),(9,11),(19,8),(25,10),(27,15),(26,21),(22,25),(14,27),(6,23)],fill='#82502c')
    p.polygon([(4,16),(9,11),(17,8),(19,11),(12,13),(8,17),(8,21),(6,22)],fill='#cb9152')
    p.polygon([(10,17),(15,13),(21,13),(24,16),(23,20),(20,23),(14,24),(10,21)],fill=(0,0,0,0))
    p.line([(7,22),(13,26),(20,25),(25,21)],fill='#b47945',width=1)
    p.polygon([(18,10),(18,6),(22,3),(27,4),(29,8),(27,13),(22,15)],fill='#322338')
    p.polygon([(19,7),(22,4),(26,5),(28,8),(26,12),(22,14),(19,10)],fill='#ad7840')
    p.polygon([(20,7),(23,5),(26,6),(27,9),(25,12),(22,12),(20,10)],fill='#7754a6')
    p.polygon([(20,7),(23,5),(26,6),(24,8),(22,9),(20,9)],fill='#c79ce3')
    p.line([(25,7),(24,9),(24,11)],fill='#fff3ff',width=1)
    p.point((21,7),fill='#ead5f6')
    p.line([(9,13),(6,17),(6,19)],fill='#efd09c',width=1)
    return png(im)

def assets():
    atlas=Image.new('RGBA',(64,64));p=ImageDraw.Draw(atlas)
    tiles={}
    for i,(key,colors) in enumerate(PALETTE.items()):
        x=i*8;y=0;tiles[key]=(x,y,x+8,y+8)
        a,b,c,d=colors
        p.rectangle((x,y,x+7,y+7),fill=a);p.rectangle((x+1,y+1,x+6,y+6),fill=b)
        p.line((x+1,y+2,x+6,y+2),fill=c);p.line((x+2,y+3,x+6,y+3),fill=c)
        p.point((x+2,y+2),fill=d);p.point((x+5,y+2),fill=d)
        p.line((x+3,y+6,x+7,y+6),fill=a);p.point((x+2,y+4),fill=a)
    tex=png(atlas);src=NS+':item/rift_metal'
    game=[];edit=[];groups={}
    for group,name,lower,upper,mat in PARTS:
        eid=uid(name);uv=tiles[mat];groups.setdefault(group,[]).append(eid)
        game.append(dict(name=name,**{'from':lower,'to':upper},
                         faces={f:{'texture':'#0','uv':[n/4 for n in uv]} for f in FACES}))
        edit.append(dict(name=name,uuid=eid,**{'from':lower,'to':upper},
                         faces={f:{'texture':0,'uv':uv} for f in FACES},type='cube'))
    model=dict(gui_light='front',textures={'0':src,'particle':src},display=DISP,elements=game)
    bb=dict(meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            name='Rift Ring',resolution=dict(width=64,height=64),display=DISP,elements=edit,
            outliner=[dict(name=label,uuid=uid(label),children=children) for label,children in groups.items()],
            textures=[dict(id='0',name='rift_metal.png',uuid=uid('texture'),width=64,height=64,
                source='data:image/png;base64,'+base64.b64encode(tex).decode())])
    return model,bb,tex,icon()

def put(z,k,v):
    if not isinstance(v,bytes):v=json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)

def build(out,gear):
    with ZipFile(gear) as z:identity=json.loads(z.read('origins-rift-ring.json'))
    if (identity.get('signature_model_id')!=MODEL or identity.get('family')!='F007'
            or identity.get('gear_issuance_included') is not False or identity.get('player_tested') is not False):
        raise ValueError('Rift Ring asset does not match the dormant equipment contract')
    out.mkdir(parents=True,exist_ok=False);game,bb,tex,ico=assets()
    a=f'assets/{NS}'
    fallback=dict(parent='minecraft:item/generated',textures={'layer0':'minecraft:item/'+CARRIER})
    rc=out/'ORIGINS-Rift-Ring-Resource-Pack.zip'
    with ZipFile(rc,'x') as z:
        put(z,'pack.mcmeta',dict(pack=dict(pack_format=34,description='ORIGINS · Rift Ring model preview')))
        put(z,f'assets/minecraft/models/item/{CARRIER}.json',fallback|{'overrides':[
            dict(predicate={'custom_model_data':MODEL},model=NS+':item/rift_ring'),
            dict(predicate={'custom_model_data':MODEL+1},model=NS+':item/carrier_default')]})
        put(z,a+'/models/item/carrier_default.json',fallback)
        put(z,a+'/models/item/rift_ring.json',game);put(z,a+'/textures/item/rift_metal.png',tex)
        put(z,a+'/textures/item/rift_ring_icon.png',ico)
    source=out/'ORIGINS-Rift-Ring-Blockbench.zip'
    with ZipFile(source,'x') as z:
        for k,v in [('Rift-Ring.bbmodel',bb),('Rift-Ring-Atlas.png',tex),('Rift-Ring-Icon.png',ico)]:put(z,k,v)
    (out/'Rift-Ring-Art-Proof.json').write_text(json.dumps({'gear_sha256':sha256(gear.read_bytes()).hexdigest(),
        'three_d_parts':len(PARTS),'named_groups':3,'resource_sha256':sha256(rc.read_bytes()).hexdigest(),
        'source_sha256':sha256(source.read_bytes()).hexdigest(),'client_tested':False},indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gear',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();build(a.out,a.gear)
