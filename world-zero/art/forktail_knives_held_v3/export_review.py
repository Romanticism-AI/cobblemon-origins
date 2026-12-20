"""Generate unbound Java 1.21.1 Forktail Knives visual art and editable Blockbench file.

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

NS='origins_forktail_knives_review_v3'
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
    if len(parts) not in (12,24) or len({p[0] for p in parts})!=len(parts):
        raise ValueError('Wrong set of editable Forktail knife parts')
    for name,group,mat,a,b,ang,origin in parts:
        if mat not in mats or ang not in LEGAL or not all(0<=x<X<=16 for x,X in zip(a,b)):
            raise ValueError('Invalid Java model extent')
        if not all(math.isfinite(x) and 0<=x<=16 for p in rect((name,group,mat,a,b,ang,origin)) for x in p):
            raise ValueError('Rotated piece crosses item envelope')
    seen=set();components=[]
    for k in range(len(parts)):
        if k in seen:continue
        seen.add(k);component={k};todo=[k]
        while todo:
            u=todo.pop()
            for v,p in enumerate(parts):
                if v not in seen and intersects(parts[u],p):seen.add(v);component.add(v);todo.append(v)
        components.append(component)
    if [len(c) for c in components] != [12]*(len(parts)//12):
        raise ValueError('Knife detached or fused to its pair')
    if any(len({parts[k][1] for k in c})!=1 for c in components):
        raise ValueError('Physical bodies do not match separate authoring groups')
    clearance=None
    if len(components)==2:
        near=min(parts[i][3][2] for i in components[0])
        far=max(parts[i][4][2] for i in components[1])
        clearance=round(near-far,5)
        if clearance<.04:raise ValueError('Crossed presentation depth clearance collapsed')
    projectionCrossings=0;tipCenterSeparation=None
    if len(components)==2:
        def project(p):return [*p[:3], [*p[3][:2],0], [*p[4][:2],1], p[5], p[6]]
        projectionCrossings=sum(intersects(project(parts[i]),project(parts[j])) for i in components[0] for j in components[1])
        tips=[p for p in parts if 'Fine bright nib' in p[0]]
        tipCenterSeparation=abs(sum(x for x,y in rect(tips[0]))-sum(x for x,y in rect(tips[1])))/4
        if projectionCrossings<1 or tipCenterSeparation<3.4:raise ValueError('Canonical forked-tail crossing or separated tips missing')
    return dict(componentCuboids=[len(c) for c in components], pairDepthClearance=clearance,projectionCrossings=projectionCrossings,tipCenterSeparation=tipCenterSeparation,
                workingSecondFeatherVerified=False)

def compile_assets(source,kind='pair'):
    parts=source[{'pair':'parts','left':'lhs','right':'rhs'}[kind]];mats=list(source['atlasPalette'])
    proof=verify(parts,mats)
    tex=atlas(source);icon=raster(source)
    reference=f'{NS}:item/forktail_knives_atlas'
    tex_b64='data:image/png;base64,'+base64.b64encode(png(tex)).decode()
    pose=dict(source['display'])
    if kind=='pair':pose['gui']=source['pairGui']
    display={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in pose.items() if kind!='pair' or k in ('gui','fixed','ground')}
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
        identity=uid('forktail-knives/java/'+name)
        editable.append({'type':'cube','name':name,'uuid':identity,'from':a,'to':b,'origin':p,
                         'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit_face})
        groups[group].append(identity)
    blockbench=dict(meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
                    name='Rift Scepter (Java cuboid visual study)',resolution=dict(width=64,height=64),
                    elements=editable,
                    outliner=[dict(name=k,uuid=uid('forktail-knives/java-group/'+k),origin=[8,8,8],rotation=[0,0,0],
                                   children=children,export=True,visibility=True) for k,children in groups.items()],
                    display=display,
                    textures=[dict(id='0',name='forktail_knives_atlas.png',uuid=uid('forktail-knives/java-atlas'),width=64,height=64,
                                   uv_width=64,uv_height=64,source=tex_b64,mode='bitmap',saved=True)])
    proof.update(dict(schema='origins/forktail-knives-java-review/1',mounted=False,gameIssued=False,
                      nativeClientVerified=False,javaParserVerified=False,atlasRGB=sha256(tex.tobytes()).hexdigest(),
                      spriteRGBA=sha256(icon.tobytes()).hexdigest()))
    return runtime,blockbench,tex,icon,proof


def write_outputs(source,out):
    out.mkdir()
    assets=out/'assets'/NS
    root=assets/'models/item';texes=assets/'textures/item'
    root.mkdir(parents=True);texes.mkdir(parents=True)
    proofs={}
    for kind in ('pair','left','right'):
        game,edit,tex,icon,proof=compile_assets(source,kind)
        (root/('forktail_knives_'+kind+'.json')).write_text(json.dumps(game,indent=2)+'\n')
        (out/('Forktail-Knives-'+kind.title()+'.bbmodel')).write_text(json.dumps(edit,indent=2)+'\n')
        proofs[kind]=proof
    (texes/'forktail_knives_atlas.png').write_bytes(png(tex))
    (texes/'forktail_knives_inventory.png').write_bytes(png(icon))
    (out/'Proof.json').write_text(json.dumps(proofs,indent=2)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    write_outputs(json.loads(a.source.read_text()),a.output)
