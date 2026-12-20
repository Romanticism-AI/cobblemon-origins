"""Generate unbound Java 1.21.1 Rift Scepter visual art and editable Blockbench file.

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
from export_pursuit_horn import atlas, raster, png, uid, face_uv

NS='origins_rift_scepter_review'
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


def verify(parts,mats):
    if len(parts)!=30 or len({p[0] for p in parts})!=30:raise ValueError('Wrong or duplicate scepter parts')
    for name,group,mat,a,b,ang,origin in parts:
        if mat not in mats or ang not in LEGAL or not all(0<=x<X<=16 for x,X in zip(a,b)):
            raise ValueError('Not a 1.21.1-valid pivot or extent')
        if not all(math.isfinite(x) and 0<=x<=16 for p in rect((name,group,mat,a,b,ang,origin)) for x in p):
            raise ValueError('Rotated piece extends beyond 16-unit footprint')
    seen=set();components=[]
    for k in range(len(parts)):
        if k in seen:continue
        component={k};todo=[k];seen.add(k)
        while todo:
            i=todo.pop()
            for j,p in enumerate(parts):
                if j not in seen and intersects(parts[i],p):seen.add(j);component.add(j);todo.append(j)
        components.append(component)
    if [len(c) for c in components]!=[25,5]:
        raise ValueError('The stone must float as a separate connected object')
    if any(parts[k][1]!='Suspended core' for k in components[1]):
        raise ValueError('Only crystal geometry may levitate')
    a=list(itertools.product((6.38,6.63,6.88),(12.31,13.12,14.1),(6.95,8.0,9.0)))
    b=list(itertools.product((9.22,9.57,9.93),(12.31,13.12,14.1),(6.95,8.0,9.0)))
    c=list(itertools.product((7.85,8.55,9.10),(15.03,15.31,15.55),(6.95,8.0,9.0)))
    if any(contains(p,v) for v in a+b+c for p in parts):
        raise ValueError('Open epicycle must retain negative space beside and over crystal')
    return dict(legalElementAngles=sorted({p[5] for p in parts}),componentCuboids=[25,5],
                nearApertureWitnessPoints=27,rearApertureWitnessPoints=27,crownOpeningWitnessPoints=27,
                workingSpatialAnchorVerified=False)

def compile_assets(source):
    parts=source['parts'];mats=list(source['atlasPalette'])
    proof=verify(parts,mats)
    tex=atlas(source);icon=raster(source)
    reference=f'{NS}:item/rift_scepter_atlas'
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
        identity=uid('rift-scepter/java/'+name)
        editable.append({'type':'cube','name':name,'uuid':identity,'from':a,'to':b,'origin':p,
                         'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit_face})
        groups[group].append(identity)
    blockbench=dict(meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
                    name='Rift Scepter (Java cuboid visual study)',resolution=dict(width=64,height=64),
                    elements=editable,
                    outliner=[dict(name=k,uuid=uid('rift-scepter/java-group/'+k),origin=[8,8,8],rotation=[0,0,0],
                                   children=children,export=True,visibility=True) for k,children in groups.items()],
                    display=display,
                    textures=[dict(id='0',name='rift_scepter_atlas.png',uuid=uid('rift-scepter/java-atlas'),width=64,height=64,
                                   uv_width=64,uv_height=64,source=tex_b64,mode='bitmap',saved=True)])
    proof.update(dict(schema='origins/rift-scepter-java-review/1',mounted=False,gameIssued=False,
                      nativeClientVerified=False,javaParserVerified=False,atlasRGB=sha256(tex.tobytes()).hexdigest(),
                      spriteRGBA=sha256(icon.tobytes()).hexdigest()))
    return runtime,blockbench,tex,icon,proof


def write_outputs(source,out):
    game,edit,tex,icon,proof=compile_assets(source)
    out.mkdir()
    assets=out/'assets'/NS
    model=assets/'models/item/rift_scepter.json'
    image=assets/'textures/item/rift_scepter_atlas.png'
    model.parent.mkdir(parents=True);image.parent.mkdir(parents=True)
    model.write_text(json.dumps(game,indent=2)+'\n')
    image.write_bytes(png(tex))
    (image.parent/'rift_scepter_inventory.png').write_bytes(png(icon))
    (out/'Rift-Scepter-Java.bbmodel').write_text(json.dumps(edit,indent=2)+'\n')
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    write_outputs(json.loads(a.source.read_text()),a.output)
