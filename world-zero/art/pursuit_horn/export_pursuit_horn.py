"""Generate an editable, unbound Pursuit Horn Blockbench mesh and original UV atlas.

Usage: python export_horn.py SOURCE.json NEW_OUTPUT_DIR
Requires Pillow. Generic Blockbench format intentionally does not dispatch
as a Minecraft Java item. No recipe, item alias, or release pack is emitted.
"""
from argparse import ArgumentParser
import base64
from collections import Counter
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image


def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def scale(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    length=math.sqrt(dot(a,a))
    if length<=1e-9:raise ValueError('Singular sweep direction')
    return scale(a,1/length)


def loop(center,tangent,rx,ry,sides):
    """Octagonal cross-section in the plane perpendicular to local axis."""
    right=unit(cross(tangent,(0,0,1)))
    up=cross(tangent,right)
    return [add(center,add(scale(right,rx*math.cos(math.tau*j/sides)),scale(up,ry*math.sin(math.tau*j/sides))))
            for j in range(sides)]


def axis(points,i,closed=False):
    if closed:return unit(sub(points[(i+1)%len(points)],points[(i-1)%len(points)]))
    return unit(sub(points[min(len(points)-1,i+1)],points[max(0,i-1)]))


def barrel(rings):
    """Outer and bore shells meet at annular rings, not solid end caps."""
    sides=8
    points=[tuple(r[:3]) for r in rings]
    vs={}
    for i,(x,y,z,r1,r2,w) in enumerate(rings):
        if not (.16<=w<min(r1,r2)-.18):raise ValueError('Invalid fired ceramic wall thickness')
        for typ,wall in [('o',0),('i',w)]:
            vs.update({f'{typ}{i}_{j}':v for j,v in enumerate(loop((x,y,z),axis(points,i),r1-wall,r2-wall,sides))})
    faces=[]
    for i in range(len(rings)-1):
        outer='rim' if i in (0,1,len(rings)-3,len(rings)-2) else 'clay'
        for j in range(sides):
            n=(j+1)%sides
            faces.append((outer,j,(f'o{i}_{j}',f'o{i}_{n}',f'o{i+1}_{n}',f'o{i+1}_{j}')))
            faces.append(('bore',j,(f'i{i}_{n}',f'i{i}_{j}',f'i{i+1}_{j}',f'i{i+1}_{n}')))
    for end in [0,len(rings)-1]:
        for j in range(sides):
            n=(j+1)%sides
            face=(f'o{end}_{n}',f'o{end}_{j}',f'i{end}_{j}',f'i{end}_{n}')
            faces.append(('rim',j,face if end==0 else face[::-1]))
    return ('Hollow smoked ceramic body and iron rims',vs,faces)


def lanyard(points):
    points=points[:-1]  # the last keyed control point duplicates the first
    vertices={};faces=[];sides=6
    for i,p in enumerate(points):
        r=.175 if i in (0,len(points)-1) else .13
        vertices.update({f'r{i}_{j}':v for j,v in enumerate(loop(tuple(p),axis(points,i,True),r,r,sides))})
    for i in range(len(points)):
        nxt=(i+1)%len(points)
        for j in range(sides):
            n=(j+1)%sides
            faces.append(('cord',j,(f'r{i}_{j}',f'r{i}_{n}',f'r{nxt}_{n}',f'r{nxt}_{j}')))
    return ('Closed brick-red cord around the attachment',vertices,faces)


def validate(mesh):
    name,vs,faces=mesh
    edges=Counter();directed=Counter()
    for mat,col,ids in faces:
        if len(set(ids))!=4 or any(v not in vs for v in ids):raise ValueError('Invalid quad')
        a,b,c,d=(vs[v] for v in ids)
        for x,y,z in ((a,b,c),(a,c,d)):
            n=cross(sub(y,x),sub(z,x))
            if dot(n,n)<1e-7:raise ValueError('Degenerate face')
        for x,y in zip(ids,(*ids[1:],ids[0])):
            edges[tuple(sorted((x,y)))]+=1;directed[x,y]+=1
    if any(count!=2 or directed[x,y]!=1 or directed[y,x]!=1 for (x,y),count in edges.items()):
        raise ValueError('Open or inconsistently-wound mesh')
    return {'name':name,'vertices':len(vs),'quads':len(faces),'manifoldEdges':len(edges)}


def raster(source):
    art=source['art'];im=Image.new('RGBA',(32,32))
    if art['canvas']!=[32,32] or len(art['runs'])!=32:raise ValueError('Incorrect inventory dimensions')
    for y,(offset,row) in enumerate(art['runs']):
        if not (0<=offset<=32 and offset+len(row)<=32):raise ValueError('Inventory paint off canvas')
        for x,key in enumerate(row,offset):
            if key!='.':im.putpixel((x,y),(*art['palette'][key],255))
    if hashlib.sha256(im.tobytes()).hexdigest()!=art['rgbaSha256']:raise ValueError('Unexpected reviewed inventory art')
    return im


def atlas(source):
    tex=Image.new('RGB',(64,64),'#29222c')
    for row,(mat,ramp) in enumerate(source['atlasPalette'].items()):
        tile=source['atlasTiles'][mat]
        for col in range(8):
            shift=(0,0,-1,-1,-1,0,1,0)[col]
            for y,run in enumerate(tile):
                for x,key in enumerate(run):
                    shade=max(0,min(len(ramp)-1,int(key)+shift))
                    tex.putpixel((8*col+x,8*row+y),tuple(bytes.fromhex(ramp[shade][1:])))
    return tex


def face_uv(material,facet,materials):
    x=8*facet;y=8*materials.index(material)
    return ((x+.125,y+.125),(x+7.875,y+.125),(x+7.875,y+7.875),(x+.125,y+7.875))


def png(im):
    b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()


def uid(name):
    return str(uuid5(NAMESPACE_URL,'origins/review/pursuit-horn/'+name))


def compile_source(source):
    meshes=[barrel(source['rings']),lanyard(source['cord'])]
    evidence=[validate(m) for m in meshes]
    tex=atlas(source);art=raster(source)
    tex_data='data:image/png;base64,'+base64.b64encode(png(tex)).decode()
    mats=list(source['atlasPalette'])
    elements=[]
    for name,vertices,faces in meshes:
        elements.append(dict(type='mesh',name=name,uuid=uid(name),origin=[8,8,8],rotation=[0,0,0],
            color=1,export=True,visibility=True,
            vertices={k:[round(v-8,6) for v in p] for k,p in vertices.items()},
            faces={f'f{i:04d}':dict(vertices=ids,uv=dict(zip(ids,face_uv(mat,col,mats))),texture=0)
                   for i,(mat,col,ids) in enumerate(faces)}))
    bb=dict(meta=dict(format_version='4.10',model_format='free',box_uv=False),name='Pursuit Horn (editable visual study)',
            resolution=dict(width=64,height=64),elements=elements,
            outliner=[e['uuid'] for e in elements],
            textures=[dict(id='0',name='pursuit_horn_atlas.png',uuid=uid('atlas'),width=64,height=64,
                           uv_width=64,uv_height=64,source=tex_data,mode='bitmap',saved=True)],
            animations=[])
    return bb,tex,art,evidence,meshes


def write_outputs(source,out):
    bb,tex,art,checks,meshes=compile_source(source)
    out.mkdir()
    (out/'Pursuit-Horn.bbmodel').write_text(json.dumps(bb,indent=2)+'\n')
    (out/'pursuit_horn_atlas.png').write_bytes(png(tex))
    (out/'pursuit_horn_inventory.png').write_bytes(png(art))
    proof={'schema':'origins/pursuit-horn-model-study/1','artOnly':True,'mounted':False,
           'nativeJavaItemModel':False,'blockbenchGuiOpened':False,'meshChecks':checks,
           'modelFormat':'free','atlasRawSha256':hashlib.sha256(tex.tobytes()).hexdigest(),
           'spriteRawSha256':hashlib.sha256(art.tobytes()).hexdigest(),
           'previewTransforms':source['previewTransforms']}
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    a=parser.parse_args()
    write_outputs(json.loads(a.source.read_text()),a.output)
