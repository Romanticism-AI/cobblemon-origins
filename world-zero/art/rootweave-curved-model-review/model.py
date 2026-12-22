"""Hand-authored curved Rootweave model, separate closed visual candidate."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from math import cos,sin,radians
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
import json
from PIL import Image

HERE=Path(__file__).resolve().parent
NS='origins_rootweave_curved_review'
REF=NS+':item/rootweave_curved'
MATS=('steel','edge','slate','bronze','root','bark')
FACES=('north','east','south','west','up','down')
# Original literal 8×8 material swatches. Side faces use separate dark/light value ramps,
# not generated noise. The cutting bevel is intentionally pale and low-volume.
PAL={
 'steel':('#4d6668','#7f9997','#a9bcb7','#d2d8c9'),
 'edge':('#657a7d','#a9bdbb','#d9e0ce','#f0ebcf'),
 'slate':('#34464a','#53686b','#748d8a','#a5af9e'),
 'bronze':('#6c513c','#a07849','#c8a26a','#e0c389'),
 'root':('#6b503d','#9b7956','#b79261','#dbbb83'),
 'bark':('#423a35','#655044','#876e53','#a78962'),
}
PATTERN={
 'steel':('22222222','22222222','22222221','22222221','22222211','22222111','22221111','22111111'),
 'edge':('33333333','33333333','33333332','33333332','33333222','33332222','33222222','32222222'),
 'slate':('22222221','22222211','22221111','22111110','21111100','11111000','11110000','11100000'),
 'bronze':('33333333','33222222','32222221','22221111','22221111','21111110','11111100','00000000'),
 'root':('22233322','22123321','12212221','11211221','22111122','22221122','11222211','11122211'),
 'bark':('22222221','22122211','21112111','11111100','22221111','22111100','11111100','11110000'),
}

def need(v,msg):
 if not v:raise ValueError(msg)
def bounds(part):
 _,_,_,c,s,_=part
 return tuple([round(a-b/2,5) for a,b in zip(c,s)]),tuple([round(a+b/2,5) for a,b in zip(c,s)])
def corners(part):
 _,_,_,(cx,cy,_),_,angle=part;a,b=bounds(part);c,s=cos(radians(angle)),sin(radians(angle))
 return tuple((cx+c*(x-cx)-s*(y-cy),cy+s*(x-cx)+c*(y-cy)) for x,y in ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1])))

def overlaps(p,q):
 a,b=bounds(p);c,d=bounds(q)
 if min(b[2],d[2])-max(a[2],c[2])<=1e-7:return False
 a,b=corners(p),corners(q)
 for poly in (a,b):
  for i in (0,1):
   u,v=poly[i],poly[i+1];axis=(u[1]-v[1],v[0]-u[0])
   l=[x*axis[0]+y*axis[1] for x,y in a];r=[x*axis[0]+y*axis[1] for x,y in b]
   if min(max(l),max(r))-max(min(l),min(r))<=1e-7:return False
 return True

def validate(parts):
 need(len(parts)==32 and len({p[0] for p in parts})==32,'exact named geometry')
 for part in parts:
  name,group,mat,center,extent,angle=part
  a,b=bounds(part)
  need(mat in MATS and angle in (-45,-22.5,0,22.5,45) and all(0<x<y<16 for x,y in zip(a,b)),'invalid cuboid '+name)
  need(all(0<x<16 and 0<y<16 for x,y in corners(part)),'rotated cuboid outside bounds '+name)
 # For overlapping oriented front-facing boxes, reject coincident z planes:
 # earlier render exposed black z-fighting triangles at exactly such pairs.
 for i,p in enumerate(parts):
  for q in parts[i+1:]:
   if overlaps(p,q):
    a,b=bounds(p);c,d=bounds(q)
    need(min(abs(a[2]-c[2]),abs(b[2]-d[2]))>1e-4,'coplanar overlapping front/rear face')
 # Graph includes actual positive-volume 3D intersections, not merely touching.
 seen={0};stack=[0]
 for i in stack:
  for j in range(len(parts)):
   if j not in seen and overlaps(parts[i],parts[j]):
    seen.add(j);stack.append(j)
 need(len(seen)==len(parts),'disconnected solid pieces: '+str([p[0] for i,p in enumerate(parts) if i not in seen]))
 return seen

def atlas():
 im=Image.new('RGB',(64,64),'#30343b')
 # Six faces each use purposeful side/back light directions and the exact original family pattern.
 for j,mat in enumerate(MATS):
  palette=PAL[mat];pattern=PATTERN[mat]
  shifts=(0,-1,-1,0,1,-1)
  for i,shift in enumerate(shifts):
   for y,row in enumerate(pattern):
    for x,v in enumerate(row):
     color=palette[min(3,max(0,int(v)+shift))]
     im.putpixel((i*8+x,j*8+y),tuple(bytes.fromhex(color[1:])))
 b=BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()

def build(spec):
 need(spec['identity']['cmd']==423274 and spec['identity']['qualificationOnly'],'exact OFF identity only')
 parts=spec['parts'];validate(parts);texture=atlas()
 ds={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in spec['poses'].items()}
 uu=lambda n:str(uuid5(NAMESPACE_URL,NS+'/'+n))
 game=[];editor=[];groups=defaultdict(list)
 for name,group,mat,c,s,angle in parts:
  lo,hi=bounds((name,group,mat,c,s,angle));y=MATS.index(mat)*8
  uv={face:[8*i+0.125,y+0.125,8*i+7.875,y+7.875] for i,face in enumerate(FACES)}
  game.append({'from':lo,'to':hi,'rotation':{'origin':c,'axis':'z','angle':angle,'rescale':False},
     'faces':{f:{'uv':[v/4 for v in uv[f]],'texture':'#0'} for f in FACES}})
  editor.append({'name':name,'type':'cube','uuid':uu(name),'from':lo,'to':hi,'origin':c,'rotation':[0,0,angle],
                 'box_uv':False,'faces':{f:{'uv':uv[f],'texture':0} for f in FACES}})
  groups[group].append(uu(name))
 bb={'name':'Rootweave Shears · curved bypass candidate','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},
   'resolution':{'width':64,'height':64},'elements':editor,'display':ds,
   'textures':[{'id':'0','uuid':uu('texture'),'name':'rootweave_curved.png','width':64,'height':64,'uv_width':64,'uv_height':64,
                'namespace':NS,'folder':'item','mode':'bitmap','internal':True,'source':'data:image/png;base64,'+b64encode(texture).decode()}],
   'outliner':[{'name':g,'uuid':uu(g),'origin':[8,8,8],'children':ids,'export':True,'visibility':True} for g,ids in groups.items()]}
 return bb,{'gui_light':'front','textures':{'0':REF,'particle':REF},'display':ds,'elements':game},texture

def render(out):
 spec=json.loads((HERE/'geometry.json').read_text());bb,game,t=build(spec)
 out.mkdir(parents=True,exist_ok=False)
 (out/'Rootweave-Curved-Review.bbmodel').write_text(json.dumps(bb,indent=2)+'\n')
 (out/'rootweave_curved.json').write_text(json.dumps(game,indent=2)+'\n')
 (out/'rootweave_curved.png').write_bytes(t)
 return {'identity':spec['identity'],'parts':len(game['elements']),'geometrySHA256':sha256((HERE/'geometry.json').read_bytes()).hexdigest(),
   'files':{p.name:sha256(p.read_bytes()).hexdigest() for p in out.iterdir()},
   'reviewOnly':True,'mounted':False,'nativeClientVerified':False}

if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(render(a.out),indent=2))
