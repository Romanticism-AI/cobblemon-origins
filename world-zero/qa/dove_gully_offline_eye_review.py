"""Exact read-only offline eye-ray review of the dry Dove Gully passage."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,math
from hashlib import sha256
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife'))
from ten_field_coverage import exact_graph, coords, records, payload, parse_chunk
from collections import Counter
from itertools import product
cli=ArgumentParser(description=__doc__)
cli.add_argument('geometry',type=Path)
cli.add_argument('route_receipt',type=Path)
cli.add_argument('output',type=Path)
args=cli.parse_args()
p=args.geometry
def pinned(file, expected):
 raw=file.read_bytes()
 if sha256(raw).hexdigest()!=expected:
  raise ValueError(f"Wrong exact {file.name} input")
 return raw
pinned(p,'e6f8fa5190d14b1cb7ec2577ba34fb3ee741570f5cc65c26a65de511342d6eae')
doc=json.loads(pinned(args.route_receipt,'accb8a11330ad05c3afcb207263fa34109f144886d063d9bc0e1048c103fd606'))
path=list(map(tuple,doc['main_route'])); n=path.index((-1555,98,839))
indices=(n-22,n-10,n,n+10,n+22)
stands={i:path[i] for i in indices}
with ZipFile(p) as z:
 regions=json.loads(z.read('geometry-receipt.json'))['regions']
 graph,_=exact_graph(z,regions,(-1790,-1310,600,1080),set(stands.values()))
 B={}
 for name,entry in regions.items():
  rx,rz=coords(name)
  if 512*rx> -1310 or 512*rx+511< -1790 or 512*rz>1080 or 512*rz+511<600:continue
  raw=z.read(name);assert sha256(raw).hexdigest()==entry['sha256'],name
  for key,pkt in records(raw).items():
   cx,cz=rx*32+key%32,rz*32+key//32
   if 16*cx> -1310 or 16*cx+15< -1790 or 16*cz>1080 or 16*cz+15<600:continue
   D=parse_chunk(payload(pkt),cx,cz,extra_dry={'moss_block'},persistent_spruce=True)
   B.update(((cx*16+dx,y,cz*16+dz),mat.removeprefix('minecraft:')) for (dx,y,dz),mat in D.items() if -1790 <= cx*16+dx <= -1310 and 600 <= cz*16+dz <=1080)
Y={}
for x,y,z in B:Y[x,z]=max(Y.get((x,z),-65),y)
def ray(s,v,limit=140):
 m=math.sqrt(sum(a*a for a in v));v=[a/m for a in v]
 Q=list(map(math.floor,s))
 step=[1 if a>0 else -1 for a in v]
 delta=[abs(1/a) if a else math.inf for a in v]
 t=[((q+(a>0))-b)/a if a else math.inf for q,a,b in zip(Q,v,s)]
 at=0; touched=[]
 while at<=limit:
  q=tuple(Q)
  if q[:1]+q[2:] not in Y:touched.append(q[:1]+q[2:])
  if q in B:return dict(hit=q,material=B[q],distance=round(at,3),crossedUnauthored=len(set(touched)))
  d=min(range(3),key=t.__getitem__)
  at=t[d];Q[d]+=step[d];t[d]+=delta[d]
 return dict(hit=None,material=None,distance=limit,crossedUnauthored=len(set(touched)),firstUnauthored=touched[0] if touched else None)
home=[(-1552.5,100.6,836.5),(-1550.5,101.8,839.5),(-1548.5,103.1,842.5),(-1546.5,104.1,839.5),(-1544.5,106.0,839.5)]
cases={}
for i,(x,y,z) in stands.items():
 assert graph[(x,z)]&(1<<(y+64)),(i,x,y,z)
 eye=(x+.5,y+1.62,z+.5)
 far={}
 target=(-1548.5,102,839.5)
 az=math.atan2(target[2]-eye[2],target[0]-eye[0])
 for label,bearing in [('inward',az),('opposite',az+math.pi)]:
  for yaw,pitch in product((-15,0,15),(-6,0,6)):
   a=bearing+math.radians(yaw);t=math.radians(pitch)
   far[label+f' yaw {yaw:+} pitch {pitch:+}']=ray(eye,(math.cos(a)*math.cos(t),math.sin(t),math.sin(a)*math.cos(t)))
 cases[str(i-n)]=dict(stand=(x,y,z),eye=eye,targets=[dict(target=q,**ray(eye,[a-b for a,b in zip(q,eye)])) for q in home],far=far)
ev=dict(source=p.name,sha256=sha256(p.read_bytes()).hexdigest(),index=n,method='first opaque parsed native voxel via exact grid DDA; 140-block cutoff; not client; unauthored columns are absent in archive',center=path[n],cases=cases)
with args.output.open('x') as f:
 f.write(json.dumps(ev,indent=2)+'\n')
for kk,x in cases.items():
 print(kk,x['stand'],'target',[(a['hit'],a['material'],a['distance']) for a in x['targets']])
 for l in ['inward','opposite']:
  y={k:v for k,v in x['far'].items() if k.startswith(l)}
  print(' ',l,Counter(a['material'] for a in y.values()),'cross no cover',[(k,v['crossedUnauthored']) for k,v in y.items() if v['hit'] is None], 'center',y[l+' yaw +0 pitch +0'])
