"""Manually invoked optional COURT > plaque, geometrically flush to Stillwing."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import uuid
from zipfile import ZipFile

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/name) for name in ('','moltres','continental','platform','qa')]
from dove_gully_native_join import pin,records,payload,parse_chunk,stance_graph,walk,need
from stillwing_court import LOOK,PAD
from driftbreak_cornice import first_hit
from verify_with_minecraft import audit
from export_minecraft import make_preset

HOST='7995eb602a155b7ecf3bdf5ece4511f9e153eae31f8728e1dd72bafd1c2b471f'
REGION='region/r.-3.-1.mca'
STANDS=(LOOK,(-1191,116,-487),(-1189,116,-487),(-1190,116,-485))
REGION_SHA='38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40'
CLIENT_SHA='30c73b1c5da787909b2f73340419fdf13b9def88'
FACE=(-1190,117,-492)
AIR=(-1190,117,-491)
WORDS='COURT >'
X,Y,Z=-1189.5,117.32,-490.998
SCALE=.90
UNIT=.025*SCALE
NAMESPACE='origins_stillwing_lookout_private'
TAG='origins.stillwing.lookout.court.v1'
OWNER=uuid.UUID('7356ad21-c16a-47d0-a898-48b25154b0d2')
IDENT='[I;'+','.join(map(str, struct.unpack('>4i',OWNER.bytes)))+']'
PREFIX=f'execute in minecraft:overworld positioned {X} {Y} {Z} if loaded -1190 117 -492'
TARGET=f'@e[type=minecraft:text_display,tag={TAG},distance=..0.01,nbt={{UUID:{IDENT}}}]'
STYLE=json.dumps({'text':WORDS,'color':'#f2e5ce','italic':False},separators=(',',':'))
PLACE=(f'{PREFIX} if block -1190 117 -492 minecraft:polished_tuff if block -1190 117 -491 minecraft:air '
       f'unless entity @e[tag={TAG},distance=..8] run summon minecraft:text_display ~ ~ ~ '
       f'{{UUID:{IDENT},Tags:["{TAG}"],Rotation:[0f,0f],billboard:"fixed",'
       'transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],'
       f'scale:[{SCALE}f,{SCALE}f,{SCALE}f],right_rotation:[0f,0f,0f,1f]}},'
       f'text:{json.dumps(STYLE)},line_width:80,alignment:"center",text_opacity:-1b,'
       'background:-805306368,default_background:0b,shadow:0b,see_through:0b,'
       'view_range:0.35f,shadow_radius:0f,shadow_strength:0f,Invulnerable:1b,NoGravity:1b}')
REMOVE=f'{PREFIX} run kill {TARGET}'


def window(parts):
    blocks={}
    for (rx,rz),packets in parts.items():
        for i,p in packets.items():
            cx,cz=32*rx+i%32,32*rz+i//32
            if -80<=cx<=-69 and -34<=cz<=-29:
                blocks.update({(cx*16+x,y,cz*16+z):m.removeprefix('minecraft:') for (x,y,z),m in
                               parse_chunk(payload(p),cx,cz).items()})
    return blocks


def glyphs(client):
    from PIL import Image
    data=client.read_bytes()
    need(hashlib.sha1(data).hexdigest()==CLIENT_SHA,'expected official stock glyph texture')
    with ZipFile(io.BytesIO(data)) as z:
        img=Image.open(io.BytesIO(z.read('assets/minecraft/textures/font/ascii.png'))).convert('RGBA')
    need(img.size==(128,128),'unexpected stock glyph grid')
    advance=0; pos=[]
    for c in WORDS:
        if c==' ':
            advance+=4
            continue
        ox,oy=ord(c)%16*8,ord(c)//16*8
        p=[(x,y) for x in range(8) for y in range(8) if img.getpixel((ox+x,oy+y))[3]]
        need(bool(p),'required glyph missing')
        pos.extend((advance+x+.5,7-y+.5) for x,y in p)
        advance+=max(x for x,y in p)+2
    return [(u-advance/2,v) for u,v in pos], advance


def inspect(source,client):
    pin(source,HOST)
    with ZipFile(source) as z:
        root='ORIGINS-Private-Rehearsal/'
        raw=z.read(root+REGION)
        need(hashlib.sha256(raw).hexdigest()==REGION_SHA,'exact supporting region drifted')
        chunks={k:records(z.read(root+f'region/r.{k[0]}.{k[1]}.mca')) for k in
                ((-3,-1),(-3,-2),(-2,-2),(-2,-1)) if root+f'region/r.{k[0]}.{k[1]}.mca' in z.namelist()}
    blocks=window(chunks)
    need(blocks.get(FACE)=='polished_tuff' and AIR not in blocks,'plaque backing or air clearance changed')
    g=stance_graph(blocks)
    _,d=walk(blocks,g,LOOK)
    need(d.get(PAD)==42,'exact east return path changed')
    pts,w=glyphs(client)
    need(X-(w/2+2)*UNIT>FACE[0] and X+(w/2+2)*UNIT<FACE[0]+1
         and FACE[1]<Y-2*UNIT<Y+10*UNIT<FACE[1]+1,'plaque exceeds exact backing block')
    rows=[]
    for stand in STANDS:
        x,y,z=stand
        need(y in g.get((x,z),()),'non-native eye position')
        eye=(x+.5,y+1.62,z+.5)
        for u,v in pts:
            x1,y1=X+u*UNIT,Y+v*UNIT
            need(first_hit(blocks,eye,(x1,y1,Z)) is None and
                 first_hit(blocks,eye,(x1,y1,Z-.015))==FACE,'glyph occlusion or no honest backing')
        bearing=math.degrees(math.atan2(X-eye[0],eye[2]-Z))
        pixels=UNIT*1080/(2*math.tan(math.radians(35))*(eye[2]-Z))
        rows.append({'feet':stand,'bearingFromNorthDeg':round(bearing,2),
                     'glyphSamples':len(pts),'projectedStroke1080pAtVFOV70':round(pixels,2)})
    return {'schema':'origins/stillwing-lookout-fixed-plaque/1','hostSHA256':HOST,
            'supportRegionSHA256':REGION_SHA,'backing':FACE,'originalAir':AIR,'position':(X,Y,Z),
            'text':WORDS,'eyes':rows,'lookoutReturnSteps':42,'changedTerrainBlocks':0,
            'autoscheduledFunctions':0,'defaultPlaced':False,'nativeClientVerified':False,
            'serverStarted':False}


def package():
    files={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'Private optional Stillwing wall plaque (manual only)'}})+'\n',
           f'data/{NAMESPACE}/function/place.mcfunction':PLACE+'\n',
           f'data/{NAMESPACE}/function/remove.mcfunction':REMOVE+'\n'}
    f=io.BytesIO()
    with ZipFile(f,'x') as z:
        for name,content in sorted(files.items()):
            import zipfile
            z.writestr(zipfile.ZipInfo(name,(2026,1,1,0,0,0)),content,
                       compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return f.getvalue()


def build(source,client,out,server_jar,java):
    need(not out.exists() and not out.is_symlink(),'choose new output')
    report=inspect(source,client)
    raw=package()
    need(raw==package(),'non-deterministic private pack')
    with TemporaryDirectory(dir=out.parent) as tmp:
        path=Path(tmp)/'Stillwing-Lookout-Court-Plaque-OFF.zip'
        path.write_bytes(raw)
        # The native helper requires a first pack with the canonical preset.
        # Regenerate only its pinned read-only bytes into an audit fixture.
        preset=(json.dumps(make_preset(),ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
        need(hashlib.sha256(preset).hexdigest()=='09ba84a0597789a4ae0ae6ffead3bf0e232c00193ecc6934c59d98883e3e830d',
             'unexpected official-parser fixture preset')
        base=Path(tmp)/'audit-core.zip'
        with ZipFile(base,'x') as z:
            z.writestr('pack.mcmeta','{"pack":{"pack_format":48,"description":"offline reader fixture only"}}')
            z.writestr('data/origins_zero/worldgen/world_preset/void.json',preset)
        audit(base,java,server_jar,addons=(path,))
        report.update(mojangOfflineCommandParserPassed=True,packSHA256=hashlib.sha256(raw).hexdigest())
        out.mkdir()
        (out/path.name).write_bytes(raw)
        (out/'Stillwing-Lookout-Court-Plaque-Proof.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','client','out','server-jar'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(build(a.source,a.client,a.out,a.server_jar,a.java)))
