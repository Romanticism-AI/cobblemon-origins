"""Embercrust Basalt Dike: re-author existing broad monotone late transit plateau. OFF."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from math import cos,pi
from collections import Counter
import json,sys
from three_realm_mid_hunt_landforms import (need,dig,collision,topmap,read_world,records,decode,
    coords,region_id,chunk_nbt,parse_chunk,OPTS,encode,rebuild,zip_item,stance_graph,walk,D8)
PARENT='3c8d901c3c45a84b3dc85eed9d75e48393153c425db2da2b8d1e697e6a7806c0'
BOUNDS=(-575,-395,2110,2225)
BOX=(-534,-431,2137,2192)
# Profile stations: x, channel center, north ridge offset, north amplitude,
# south ridge offset, south amplitude. One long tilted mineral dike,
# subordinate weathered shoulder, tapered into actual grade at both ends.
STATIONS=((-534,2167,12,0,11,0),(-524,2166,13,4,12,2),(-514,2165,13,9,13,4),
          (-502,2165,14,13,13,5),(-491,2167,15,11,13,7),(-479,2169,15,15,12,6),
          (-467,2170,14,13,11,4),(-455,2171,13,8,10,3),(-443,2170,12,3,11,2),(-432,2169,11,0,10,0))
SOLID={'tuff','basalt','smooth_basalt','andesite','terracotta','blackstone','stone'}
def profile(x):
 for a,b in zip(STATIONS,STATIONS[1:]):
  if a[0]<=x<=b[0]:
   t=(x-a[0])/(b[0]-a[0]);return tuple(a[i]+(b[i]-a[i])*t for i in range(1,6))
 raise ValueError('outside sculpt x')
def dome(d,r):
 return .5*(1+cos(pi*d/r)) if abs(d)<r else 0.
def desired(x,z,h):
 center,north,na,south,sa=profile(x)
 # Both rock ridges taper into a 9+-wide existing dry wind saddle.
 # Their profiles are broad but irregular, not repeated identical piers.
 pass_factor=1-dome(x+500,14)*.95
 n=dome(z-(center-north),10.5)*na*pass_factor*.8
 s=dome(z-(center+south),8.5)*sa*pass_factor
 # Slender shallow exposed orange weathering band on inner shoulder,
 # never more than one cut block; preserve the original middle track.
 cut=dome(z-(center+6),2.4)*dome(x+482,45)*1.5
 if abs(z-center)<4.5: return h,center,0.
 return h+round(max(n,s)-cut),center,max(n,s)
def material(x,y,z,H,h,center,rise):
 side=z-center
 if y==H:
  if abs(side)<=4.5:return 'tuff'
  if rise>=7:return 'blackstone' if (y+(x+534)//9)%9>=6 else 'basalt'
  if rise>=4:return 'smooth_basalt' if (y+(x+534)//12)%6 in (0,1) else 'andesite'
  if abs(side)<9:return 'terracotta' if side>0 else 'andesite'
  return 'andesite' if (x+534)//13%2==0 else 'tuff'
 depth=H-y
 if rise>=6 and depth<=3:return 'basalt' if y+(x+534)//8 & 2 else 'blackstone'
 if depth in (3,4) or rise<5 and depth==1:return 'terracotta' if side>0 else 'smooth_basalt'
 return 'andesite' if depth<=6 else 'basalt'
def local_safety(w,g,origin,check):
 _,d=walk(w,g,origin);bad=set();probes=0
 for X,Y,Z in d:
  if (X,Z) not in check:continue
  for dx,dz in D8:
   u,v=X+dx,Z+dz;probes+=1
   if any((u,Y+i,v) in w for i in (0,1)):continue
   if not any((u,h-1,v) in w for h in range(Y-3,Y+1)):bad.add(((X,Y,Z),(u,v)))
 return d,bad,probes
def design(old):
 wc=collision(old);top=topmap(wc);xa,xb,za,zb=BOX;delta={};removed=set();changedcols=set();saddle=[];relief=[]
 for x in range(xa,xb):
  for z in range(za,zb):
   if (x,z) not in top:continue
   h=top[x,z];H,c,rise=desired(x,z,h)
   if abs(z-c)<=4.5:
    if (h+1) in stance_graph({(x,h,z):'tuff'}).get((x,z),()):saddle.append((x,h+1,z))
    continue
   # Feather edges: never alter the outside old plateau or clipping extent.
   if rise<.6 and H==h:continue
   if not (za+1<=z<zb-1 and xa+1<=x<xb-1):continue
   need(old[(x,h,z)] in SOLID and all(old.get((x,Y,z)) in SOLID for Y in range(min(h,H)-2,h+1)),'non-natural protected material in sculpt')
   need(all((x,Y,z) not in old for Y in range(h+1,max(h,H)+1)),'overhead content in intended rock')
   for Y in range(H+1,h+1):removed.add((x,Y,z))
   for Y in range(max(min(h,H)-2,H-4),H+1):
    if Y>h or (x,Y,z) not in old or old[(x,Y,z)]!=material(x,Y,z,H,h,c,rise):delta[x,Y,z]=material(x,Y,z,H,h,c,rise)
   if H!=h:changedcols.add((x,z));relief.append(H-h)
 w={p:m for p,m in old.items() if p not in removed};w.update(delta)
 C=collision(w);g0,g1=stance_graph(wc),stance_graph(C)
 # Keep existing actual old approach/exit corridor and old resource/wildlife
 # beyond the sculpt. Ordinary travel must remain equal through the saddle.
 starts=(( -541,top[-541,2167]+1,2167),(-430,top[-430,2170]+1,2170),
         (-500,top[-500,2135]+1,2135),(-500,top[-500,2195]+1,2195))
 D=[]
 for st in starts:
  _,a=walk(wc,g0,st);_,b=walk(C,g1,st)
  need(all(p in a and p in b and abs(a[p]-b[p])<=20 for p in starts),'excessive local crossing detour '+str(st))
  if st in starts[:2]:need(all(a[p]==b[p] for p in starts[:2]),'old central saddle crossing changed')
  D.append({str(p):{'old':a[p],'new':b[p]} for p in starts})
 check={(x+dx,z+dz) for x,z in changedcols|{p[::2] for p in delta} for dx,dz in ((0,0),)+D8}
 a,oldbad,oldprobes=local_safety(wc,g0,starts[0],check);b,newbad,newprobes=local_safety(C,g1,starts[0],check)
 need(not (newbad-oldbad),'new unsupported drops '+str(list(sorted(newbad-oldbad))[:8]))
 need(all(p in b for p in saddle),'old dry central saddle interrupted')
 need(all(p in a for p in starts),'old reference missing')
 return delta,removed,{'localCrossings':D,'oldApproach':starts[0],'oldExit':starts[1],'supportColumnsReshaped':len(changedcols),'heightDelta':dict(sorted(Counter(relief).items())),'oldSaddleStancesPreserved':len(saddle),'oldLocalSafetyProbes':oldprobes,'newLocalSafetyProbes':newprobes,'oldUnsupportedEdges':len(oldbad),'newUnsupportedEdges':len(newbad),'addedUnsupportedEdges':len(newbad-oldbad),'oldReachableStances':len(a),'newReachableStances':len(b),'added':sum(p not in old for p in delta),'removed':len(removed),'recolored':sum(p in old and old[p]!=v for p,v in delta.items())}
def export(parent,out,codec,*,parent_pin=PARENT,designer=design,receipt_key="embercrustBasaltDike",bounds=BOUNDS,readme=b"OFF Embercrust Basalt Dike geometry.\n"):
 need(dig(parent.read_bytes())==parent_pin,'wrong exact predecessor')
 with ZipFile(parent) as a:
  old=read_world(a,{'bounds':bounds});delta,removed,review=designer(old);receipt=json.loads(a.read('geometry-receipt.json'));bins={}
  for p in delta.keys()|removed:
   x,y,z=p;n=region_id(x,z);i=x//16%32+32*(z//16%32);bins.setdefault(n,{}).setdefault(i,{})[x%16,y,z%16]=None if p in removed else 'minecraft:'+delta[p]
  regions={};cr={};cm={};meta={}
  for n,patches in sorted(bins.items()):
   raw=a.read(n);prior=records(raw);cand=dict(prior);before=after=0;add=cut=recolor=0
   for i,edits in sorted(patches.items()):
    u=decode(n,i,prior[i]);v=dict(u)
    for p,m in edits.items():
     if m is None:need(p in v,'cut absent cell');v.pop(p);cut+=1
     else:
      if p not in v:add+=1
      elif v[p]!=m:recolor+=1
      v[p]=m
    before+=len(u);after+=len(v)
    data=chunk_nbt(*coords(n,i),v,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True)
    need(parse_chunk(data,*coords(n,i),**OPTS)==v,'native codec drift');cand[i]=encode(data)
   region=rebuild(raw,cand);need(records(region)==cand,'native packet drift');regions[n]=region
   row=receipt['regions'][n];row['sha256']=dig(region);row['dry_blocks']+=after-before;receipt['dry_blocks']+=after-before
   part=rebuild(raw,{i:cand[i] for i in patches});cr[n]=part;cm[n]={'chunks':len(patches),'dry_blocks':after,'sha256':dig(part)}
   meta[n]={'sourceRegion':dig(raw),'changedPackets':sorted(patches),'oldVoxels':before,'newVoxels':after,'added':add,'removed':cut,'recolored':recolor}
  review.update({'source':parent_pin,'regions':meta,'installed':False,'visualApproval':False})
  receipt['composition'][receipt_key]=review
  with ZipFile(out,'x') as z:
   for n in sorted(receipt['regions']):zip_item(z,n,regions[n] if n in regions else a.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',readme)
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':sum(v['chunks'] for v in cm.values()),'dry_blocks':sum(v['dry_blocks'] for v in cm.values()),'regions':cm}
  with ZipFile(codec,'x') as z:
   for n in sorted(cr):zip_item(z,n,cr[n])
   zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
