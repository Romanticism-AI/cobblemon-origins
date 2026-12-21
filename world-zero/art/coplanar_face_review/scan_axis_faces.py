"""Screen coincident X/Y faces of unrotated cuboids; ray-occlusion includes rotated Z cuboids."""
from argparse import ArgumentParser
from pathlib import Path
from itertools import combinations
from math import cos,sin,radians,ceil,floor,inf
import json
EPS=1e-9
def ray_interval(e,axis,uv):
 """World ray coordinate t along axis; local cuboid slab interval in that coordinate."""
 o=e.get('origin',[8,8,8]);angle=e.get('rotation',[0,0,0])
 if angle[:2]!=[0,0]:raise ValueError('unsupported rotated X/Y cube')
 dims=[i for i in range(3) if i!=axis];v=[0.,0.,0.];d=[0.,0.,0.];d[axis]=1.
 for i,k in enumerate(dims):v[k]=uv[i]
 c,s=cos(radians(angle[2])),sin(radians(angle[2]))
 local=[o[0]+c*(v[0]-o[0])+s*(v[1]-o[1]),o[1]-s*(v[0]-o[0])+c*(v[1]-o[1]),v[2]]
 delta=[c*d[0]+s*d[1],-s*d[0]+c*d[1],d[2]]
 lo,hi=-inf,inf
 for k in range(3):
  a,b=e['from'][k],e['to'][k];x,t=local[k],delta[k]
  if abs(t)<EPS:
   if x<a-EPS or x>b+EPS:return None
  else:
   l,h=sorted(((a-x)/t,(b-x)/t));lo=max(lo,l);hi=min(hi,h)
   if hi<=lo+EPS:return None
 return lo,hi
def scan(root):
 projects=list(sorted(root.rglob('*.bbmodel')));risks=[]
 for path in projects:
  bb=json.loads(path.read_text());els=bb['elements'];unrot=[i for i,e in enumerate(els) if e.get('rotation',[0,0,0])==[0,0,0]]
  for i,j in combinations(unrot,2):
   a,b=els[i],els[j]
   for axis in (0,1):
    dims=[k for k in range(3) if k!=axis];minimum=[max(a['from'][k],b['from'][k]) for k in dims];maximum=[min(a['to'][k],b['to'][k]) for k in dims]
    ext=[y-x for x,y in zip(minimum,maximum)]
    if min(ext)<=0 or ext[0]*ext[1]<.1:continue
    for side in ('from','to'):
     plane=a[side][axis]
     if abs(plane-b[side][axis])>EPS:continue
     total=seen=0
     for u in range(floor(minimum[0]*8),ceil(maximum[0]*8)):
      for v in range(floor(minimum[1]*8),ceil(maximum[1]*8)):
       uv=((u+.5)/8,(v+.5)/8)
       if not all(x<=q<=y for x,q,y in zip(minimum,uv,maximum)):continue
       total+=1;occluded=False
       for k,e in enumerate(els):
        if k in (i,j):continue
        hit=ray_interval(e,axis,uv)
        if hit and (hit[0]<plane-EPS if side=='from' else hit[1]>plane+EPS):
         occluded=True;break
       if not occluded:seen+=1
     if seen:
      ar=ext[0]*ext[1];risks.append({'project':str(path.relative_to(root)),'name':bb['name'],'a':a['name'],'b':b['name'],'ia':i,'ib':j,'axis':'XY'[axis],'side':side,'plane':plane,'overlapArea':round(ar,4),'visibleSamples':seen,'totalSamples':total,'visibleAreaEstimate':round(ar*seen/total,4)})
 risks.sort(key=lambda r:-r['visibleAreaEstimate'])
 return {'reviewOnly':True,'nativeClientObserved':False,'projectsScanned':len(projects),'candidateProjects':len(set(r['project'] for r in risks)),
         'sampleGridModelUnits':.125,'scope':'Candidate only: same-side coincident X/Y planar faces of unrotated cuboids. Sample occlusion uses full inverse Z-rotation ray slabs for all other elements. Arbitrary oblique face coincidences not included.','candidates':risks}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.write_text(json.dumps(scan(a.root),indent=2)+'\n')
