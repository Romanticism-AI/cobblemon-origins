import json,math
from pathlib import Path
from itertools import combinations
from argparse import ArgumentParser
from hashlib import sha256
def poly(e):
 a,b=e['from'],e['to'];o=e.get('origin',[8]*3);rot=e.get('rotation',[0,0,0]);
 if rot[:2]!=[0,0]:raise ValueError('unsupported X/Y element rotation')
 c=math.cos(math.radians(rot[2]));s=math.sin(math.radians(rot[2]));x0,y0,_=o
 return [(x0+(x-x0)*c-(y-y0)*s,y0+(x-x0)*s+(y-y0)*c) for x,y in ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def meet(s,e,a,b):
 ds=cross(a,b,s);de=cross(a,b,e)
 if abs(ds-de)<1e-12:return s
 t=ds/(ds-de);return s[0]+(e[0]-s[0])*t,s[1]+(e[1]-s[1])*t
def clip(p,q):
 for a,b in zip(q,q[1:]+q[:1]):
  if not p:break
  out=[];s=p[-1]
  for e in p:
   ins=cross(a,b,s)>=-1e-9;ine=cross(a,b,e)>=-1e-9
   if ine:
    if not ins:out.append(meet(s,e,a,b))
    out.append(e)
   elif ins:out.append(meet(s,e,a,b))
   s=e
  p=out
 return p
def area(p):return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))/2 if p else 0
def inside(q,p):return all(cross(a,b,q)>=0 for a,b in zip(p,p[1:]+p[:1]))
def scan(root):
 result=[];projects=list(sorted(root.rglob('*.bbmodel')))
 for path in projects:
  b=json.loads(path.read_text());e=b['elements'];ps=[poly(q) for q in e]
  for i,j in combinations(range(len(e)),2):
   a,b0=e[i],e[j]
   for k,side in [('from','negativeZ'),('to','positiveZ')]:
    z=a[k][2]
    if abs(z-b0[k][2])>1e-8:continue
    inter=clip(ps[i],ps[j]);ar=area(inter)
    if ar<.1:continue
    # Sample actual overlap exposure 0.125 grid, occluding closer projected faces excluded.
    mnx=min(x for x,y in inter);mxx=max(x for x,y in inter);mny=min(y for x,y in inter);mxy=max(y for x,y in inter)
    blockers=[ps[u] for u,x in enumerate(e) if u not in (i,j) and ((k=='from' and x[k][2]<z-1e-8) or (k=='to' and x[k][2]>z+1e-8))]
    visible=total=0
    for xi in range(math.floor(mnx*8),math.ceil(mxx*8)):
     for yi in range(math.floor(mny*8),math.ceil(mxy*8)):
      q=((xi+.5)/8,(yi+.5)/8)
      if inside(q,inter):
       total+=1
       if not any(inside(q,p) for p in blockers):visible+=1
    if visible:
     result.append({'project':str(path.relative_to(root)),'name':b['name'],'a':a['name'],'b':b0['name'],'ia':i,'ib':j,'z':z,'side':side,'overlapArea':round(ar,4),'visibleSamples':visible,'totalSamples':total,'visibleAreaEstimate':round(ar*visible/total,4)})
 result.sort(key=lambda r:-r['visibleAreaEstimate'])
 return {'reviewOnly':True,'nativeClientObserved':False,'sampleGridModelUnits':.125,'projectsScanned':len(projects),'candidateProjects':len(set(x['project'] for x in result)),'candidates':result,'scope':'Only coincident north/south cuboid planes with positive XY overlap and sampled unoccluded exposure; candidate screening, not confirmed z-fighting or native rendering. X/Y coplanar planes not checked.'}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('exports',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.write_text(json.dumps(scan(a.exports),indent=2)+'\n')
