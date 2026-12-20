"""Generate unbound Java 1.21.1 Trackplate Greaves visual art and editable Blockbench file.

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
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pursuit_horn'))
from export_pursuit_horn import atlas, raster, png, uid, face_uv

NS='origins_trackplate_greaves_review'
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
    if len(parts)!=52 or len({p[0] for p in parts})!=52:raise ValueError('Wrong or duplicate greave parts')
    for name,group,mat,a,b,ang,origin in parts:
        if mat not in mats or ang!=0 or not all(0<=x<X<=16 for x,X in zip(a,b)):
            raise ValueError('Not an axis-aligned Java 1.21.1 cuboid in the nominal footprint')
    seen=set()
    components=[]
    for k in range(len(parts)):
        if k in seen:continue
        component={k};todo=[k];seen.add(k)
        while todo:
            i=todo.pop()
            for j,p in enumerate(parts):
                if j not in seen and intersects(parts[i],p):seen.add(j);component.add(j);todo.append(j)
        components.append(component)
    if [len(c) for c in components]!=[26,26]:
        raise ValueError('Require two individually connected legs without geometrically joining them')
    top=list(itertools.product((3.95,4.76,5.60),(12.32,12.66,12.97),(6.30,7.1,8.00)))
    heel=list(itertools.product((3.73,4.74,5.91),(2.75,3.49,4.15),(5.72,5.96,6.02)))
    def mirrored(q):
        x,y,z=q
        return 13.10-(x-2.50)*.89,.55+.93*y,z-1.94
    gap=top+heel+[mirrored(q) for q in top+heel]
    if any(contains(p,v) for v in gap for p in parts):
        raise ValueError('Cuff or heel opening was filled')
    return dict(legalElementAngles=[0],componentCuboidCounts=[26,26],openCuffWitnessPoints=54,
                openHeelWitnessPoints=54,wearableArmorGeometry=False)

def compile_assets(source):
    parts=source['parts'];mats=list(source['atlasPalette'])
    proof=verify(parts,mats)
    tex=atlas(source);icon=raster(source)
    reference=f'{NS}:item/trackplate_greaves_atlas'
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
        identity=uid('trackplate/java/'+name)
        editable.append({'type':'cube','name':name,'uuid':identity,'from':a,'to':b,'origin':p,
                         'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit_face})
        groups[group].append(identity)
    blockbench=dict(meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
                    name='Trackplate Greaves (Java cuboid visual study)',resolution=dict(width=64,height=64),
                    elements=editable,
                    outliner=[dict(name=k,uuid=uid('trackplate/java-group/'+k),origin=[8,8,8],rotation=[0,0,0],
                                   children=children,export=True,visibility=True) for k,children in groups.items()],
                    display=display,
                    textures=[dict(id='0',name='trackplate_greaves_atlas.png',uuid=uid('trackplate/java-atlas'),width=64,height=64,
                                   uv_width=64,uv_height=64,source=tex_b64,mode='bitmap',saved=True)])
    proof.update(dict(schema='origins/trackplate-greaves-java-review/1',mounted=False,gameIssued=False,
                      nativeClientVerified=False,javaParserVerified=False,atlasRGB=sha256(tex.tobytes()).hexdigest(),
                      spriteRGBA=sha256(icon.tobytes()).hexdigest()))
    return runtime,blockbench,tex,icon,proof


def write_outputs(source,out):
    game,edit,tex,icon,proof=compile_assets(source)
    out.mkdir()
    assets=out/'assets'/NS
    model=assets/'models/item/trackplate_greaves.json'
    image=assets/'textures/item/trackplate_greaves_atlas.png'
    model.parent.mkdir(parents=True);image.parent.mkdir(parents=True)
    model.write_text(json.dumps(game,indent=2)+'\n')
    image.write_bytes(png(tex))
    (image.parent/'trackplate_greaves_inventory.png').write_bytes(png(icon))
    (out/'Trackplate-Greaves-Java.bbmodel').write_text(json.dumps(edit,indent=2)+'\n')
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    write_outputs(json.loads(a.source.read_text()),a.output)
