"""Generate unbound Java 1.21.1 Rimeglass Nozzle visual art and editable Blockbench file.

This is not a resource pack and does not include pack.mcmeta, vanilla
selectors, item or CustomModelData dispatch, recipes, or server support.
Requires Pillow, and the generic study exporter beside this script for
shared atlas/raster helpers. No external files except the passed source JSON.
"""
from argparse import ArgumentParser
import base64
from collections import defaultdict
from hashlib import sha256
import itertools
import json
import math
from pathlib import Path
from export_pursuit_horn import atlas, png, uid, face_uv
from PIL import Image

NS='origins_rimeglass_nozzle_review'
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


def raster(source):
    art=source['art']
    if art['canvas']!=[16,16] or len(art['rows'])!=16:raise ValueError('Expected authored 16-pixel rows')
    im=Image.new('RGBA',(16,16))
    painted=set()
    for y,row in enumerate(art['rows']):
        if len(row)!=16:raise ValueError('Malformed literal pixel row')
        for x,k in enumerate(row):
            if k!='.':
                if not (0<x<15 and 0<y<15):raise ValueError('Requires one transparent border texel')
                im.putpixel((x,y),(*art['palette'][k],255))
                painted.add((x,y))
    todo=[min(painted)]; connected=set()
    while todo:
        x,y=todo.pop()
        if (x,y) in connected:continue
        connected.add((x,y));todo.extend(k for k in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if k in painted)
    if painted!=connected or len(painted)!=96 or sha256(im.tobytes()).hexdigest()!=art['rgbaSha256']:
        raise ValueError('Not the reviewed native art')
    return im


def verify(parts,mats):
    if len(parts)!=20 or len({p[0] for p in parts})!=20:raise ValueError('Wrong or duplicate focus parts')
    for name,group,mat,a,b,ang,origin in parts:
        if mat not in mats or ang not in LEGAL or not all(0<=x<X<=16 for x,X in zip(a,b)):
            raise ValueError('Invalid 1.21.1 pivot or extent')
        if not all(math.isfinite(x) and 0<=x<=16 for p in rect((name,group,mat,a,b,ang,origin)) for x in p):
            raise ValueError('Rotated piece extends past nominal footprint')
    seen={0};todo=[0]
    while todo:
        i=todo.pop()
        for j,p in enumerate(parts):
            if j not in seen and intersects(parts[i],p):seen.add(j);todo.append(j)
    if len(seen)!=len(parts):raise ValueError('Magic tool body must remain internally connected')
    groups=list(dict.fromkeys(p[1] for p in parts))
    if groups!=['Ceramic focus grip','Forged clamp and collar','Magical Rimeglass']:
        raise ValueError('Wrong exact materials/identity groups')
    return dict(legalElementAngles=sorted({p[5] for p in parts}),connectedCuboids=len(seen),groups=groups,gameMechanicsVerified=False)

def compile_assets(source):
    parts=source['parts'];mats=list(source['atlasPalette'])
    proof=verify(parts,mats)
    tex=atlas(source);icon=raster(source)
    reference=f'{NS}:item/rimeglass_nozzle_atlas'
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
        identity=uid('rimeglass-nozzle/java/'+name)
        editable.append({'type':'cube','name':name,'uuid':identity,'from':a,'to':b,'origin':p,
                         'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit_face})
        groups[group].append(identity)
    blockbench=dict(meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
                    name='Rimeglass Nozzle (Java cuboid visual study)',resolution=dict(width=64,height=64),
                    elements=editable,
                    outliner=[dict(name=k,uuid=uid('rimeglass-nozzle/java-group/'+k),origin=[8,8,8],rotation=[0,0,0],
                                   children=children,export=True,visibility=True) for k,children in groups.items()],
                    display=display,
                    textures=[dict(id='0',name='rimeglass_nozzle_atlas.png',uuid=uid('rimeglass-nozzle/java-atlas'),width=64,height=64,
                                   uv_width=64,uv_height=64,source=tex_b64,mode='bitmap',saved=True)])
    proof.update(dict(schema='origins/rimeglass-nozzle-java-review/1',mounted=False,gameIssued=False,
                      nativeClientVerified=False,javaParserVerified=False,atlasRGB=sha256(tex.tobytes()).hexdigest(),
                      spriteRGBA=sha256(icon.tobytes()).hexdigest()))
    return runtime,blockbench,tex,icon,proof


def write_outputs(source,out):
    game,edit,tex,icon,proof=compile_assets(source)
    out.mkdir()
    assets=out/'assets'/NS
    model=assets/'models/item/rimeglass_nozzle.json'
    image=assets/'textures/item/rimeglass_nozzle_atlas.png'
    model.parent.mkdir(parents=True);image.parent.mkdir(parents=True)
    model.write_text(json.dumps(game,indent=2)+'\n')
    image.write_bytes(png(tex))
    (image.parent/'rimeglass_nozzle_inventory.png').write_bytes(png(icon))
    (out/'Rimeglass-Nozzle-Java.bbmodel').write_text(json.dumps(edit,indent=2)+'\n')
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    write_outputs(json.loads(a.source.read_text()),a.output)
