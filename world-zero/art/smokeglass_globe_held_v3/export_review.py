"""Generate unbound Java 1.21.1 Smokeglass Globe visual art and editable Blockbench file.

This is not a resource pack and does not include pack.mcmeta, vanilla
selectors, item or CustomModelData dispatch, recipes, or server support.
Requires Pillow. No external files except the passed source JSON.
"""
from argparse import ArgumentParser
import base64
from collections import defaultdict
from hashlib import sha256
import itertools
import json
import math
from pathlib import Path
from PIL import Image
from io import BytesIO
from uuid import NAMESPACE_URL, uuid5

NS='origins_smokeglass_globe_review_v3'
FACES=('north','east','south','west','up','down')
LEGAL={-45,-22.5,0,22.5,45}


def world_xy(part,v):
    *_,ang,(x,y,z)=part
    c=math.cos(math.radians(ang));s=math.sin(math.radians(ang))
    a,b=v[0]-x,v[1]-y
    return (x+a*c-b*s,y+a*s+b*c)


def rect(part):
    x,y,z=part[3];X,Y,Z=part[4]
    return [world_xy(part,(u,v)) for u,v in ((x,y),(X,y),(X,Y),(x,Y))]


def intersects(a,b):
    if max(a[3][2],b[3][2])>=min(a[4][2],b[4][2]):return False
    A,B=rect(a),rect(b)
    for ring in (A,B):
        for i in range(2):
            x,y=ring[i];X,Y=ring[i+1]
            p=(Y-y,x-X)
            q=[u*p[0]+v*p[1] for u,v in A]
            r=[u*p[0]+v*p[1] for u,v in B]
            if max(min(q),min(r))>=min(max(q),max(r))-1e-7:return False
    return True


def contains(part,point):
    q=list(part)
    q[-2]=-part[-2]
    x,y=world_xy(q,point);z=point[2]
    return all(lo<=c<=hi for c,lo,hi in zip((x,y,z),part[3],part[4]))


def png(im):
    b=BytesIO();im.save(b,'PNG');return b.getvalue()

def uid(label):return str(uuid5(NAMESPACE_URL,'origins-art/'+label))

def face_uv(material,col,mats):
    y=mats.index(material)*8;x=col*8
    return ((x+.125,y+.125),(x+7.875,y+.125),(x+7.875,y+7.875),(x+.125,y+7.875))

def atlas(source):
    im=Image.new('RGB',(64,64),'#302d36')
    shifts=(0,0,-1,-1,-1,0)
    for row,(key,pal) in enumerate(source['atlasPalette'].items()):
        for col,shift in enumerate(shifts):
            for y,pattern in enumerate(source['atlasPatterns'][key]):
                for x,i in enumerate(pattern):
                    im.putpixel((8*col+x,8*row+y),tuple(bytes.fromhex(pal[max(0,min(4,int(i)+shift))].lstrip('#'))))
    return im

def raster(source):
    im=Image.new('RGBA',(16,16));s=source['icon']
    if len(s['rows'])!=16:raise ValueError('Wrong authored icon height')
    for y,row in enumerate(s['rows']):
        if len(row)!=16:raise ValueError('Wrong authored icon width')
        for x,c in enumerate(row):
            if c!='.':
                if x in (0,15) or y in (0,15):raise ValueError('Clipped icon')
                im.putpixel((x,y),tuple(bytes.fromhex(s['palette'][c]))+(255,))
    return im

def verify(parts,mats):
    if len(parts)!=21 or len({p[0] for p in parts})!=21:raise ValueError('Wrong or duplicate held elements')
    for name,group,mat,a,b,ang,origin in parts:
        if mat not in mats or ang not in LEGAL or not all(0<=x<X<=16 for x,X in zip(a,b)):
            raise ValueError('Invalid Java model extent')
        if not all(math.isfinite(x) and 0<=x<=16 for p in rect((name,group,mat,a,b,ang,origin)) for x in p):
            raise ValueError('Rotated piece extends beyond common footprint')
    seen={0};todo=[0]
    while todo:
        i=todo.pop()
        for j,p in enumerate(parts):
            if j not in seen and intersects(parts[i],p):seen.add(j);todo.append(j)
    if len(seen)!=len(parts):raise ValueError('Disconnected tool assembly')
    segments={p[0].split()[0]:[] for p in parts if p[1]=='Four freestanding dark cradle ribs'}
    for p in parts:
        if p[1]=='Four freestanding dark cradle ribs':segments[p[0].split()[0]].append(p)
    if set(segments)!={'West','East','Near','Far'} or any(len(ps)!=2 for ps in segments.values()):raise ValueError('Four separately authored dark ribs required')
    plinth=next(p for p in parts if p[0].startswith('Big stepped hidden'))
    if any(not intersects(plinth,ps[0]) or not intersects(*ps) for ps in segments.values()):raise ValueError('Detached rib segments or unattached anchors')
    crest=min(p[4][0]-p[3][0] for p in parts if p[0].startswith('Small cool tapered'))
    belly=max(p[4][0]-p[3][0] for p in parts if p[1]=='Grey segmented smoked-glass vessel')
    if belly-crest<2.75:raise ValueError('Orb crest must taper')
    return dict(componentCuboids=[len(seen)],independentDarkRibs=len(segments),crestWidthReduction=round(belly-crest,5),
                workingEllipticApertureVerified=False)


def compile_assets(source):
    parts=source['parts'];mats=list(source['atlasPalette'])
    proof=verify(parts,mats)
    tex=atlas(source);icon=raster(source)
    reference=f'{NS}:item/smokeglass_globe_atlas'
    tex_b64='data:image/png;base64,'+base64.b64encode(png(tex)).decode()
    display={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in source['display'].items()}
    runtime=dict(gui_light='front',ambientocclusion=False,display=display,
                 textures=dict(atlas=reference,particle=reference),elements=[])
    editable=[]
    groups=defaultdict(list)
    for name,group,material,a,b,angle,p in parts:
        runtime_face={};edit_face={}
        for col,face in enumerate(FACES):
            uv=face_uv(material,col,mats)
            u0,v0=uv[0];u1,v1=uv[2]
            coords=[u0,v0,u1,v1]
            j=[v/4 for v in coords]
            if not all(0<=v<=16 for v in j) or j[0]>=j[2] or j[1]>=j[3]:raise ValueError('Invalid UV')
            runtime_face[face]=dict(uv=j,texture='#atlas')
            edit_face[face]=dict(uv=coords,texture=0)
        element={'from':a,'to':b,'faces':runtime_face}
        if angle:element['rotation']=dict(axis='z',angle=angle,origin=p,rescale=False)
        runtime['elements'].append(element)
        identity=uid('smokeglass-globe/java/'+name)
        editable.append({'type':'cube','name':name,'uuid':identity,'from':a,'to':b,'origin':p,
                         'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit_face})
        groups[group].append(identity)
    blockbench=dict(meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
                    name='Rift Scepter (Java cuboid visual study)',resolution=dict(width=64,height=64),
                    elements=editable,
                    outliner=[dict(name=k,uuid=uid('smokeglass-globe/java-group/'+k),origin=[8,8,8],rotation=[0,0,0],
                                   children=children,export=True,visibility=True) for k,children in groups.items()],
                    display=display,
                    textures=[dict(id='0',name='smokeglass_globe_atlas.png',uuid=uid('smokeglass-globe/java-atlas'),width=64,height=64,
                                   uv_width=64,uv_height=64,source=tex_b64,mode='bitmap',saved=True)])
    proof.update(dict(schema='origins/smokeglass-globe-java-review/1',mounted=False,gameIssued=False,
                      nativeClientVerified=False,javaParserVerified=False,atlasRGB=sha256(tex.tobytes()).hexdigest(),
                      spriteRGBA=sha256(icon.tobytes()).hexdigest()))
    return runtime,blockbench,tex,icon,proof


def write_outputs(source,out):
    game,edit,tex,icon,proof=compile_assets(source)
    out.mkdir()
    assets=out/'assets'/NS
    model=assets/'models/item/smokeglass_globe.json'
    image=assets/'textures/item/smokeglass_globe_atlas.png'
    model.parent.mkdir(parents=True);image.parent.mkdir(parents=True)
    model.write_text(json.dumps(game,indent=2)+'\n')
    image.write_bytes(png(tex))
    (image.parent/'smokeglass_globe_inventory.png').write_bytes(png(icon))
    (out/'Smokeglass Globe-Java.bbmodel').write_text(json.dumps(edit,indent=2)+'\n')
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    write_outputs(json.loads(a.source.read_text()),a.output)
