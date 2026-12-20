"""Measure all detached Moltres top-ground components and a native saddle join."""
from argparse import ArgumentParser
from collections import deque
from pathlib import Path
from zipfile import ZipFile
import json,sys
from rhyolite_saddle import *
LOCAL='50c1570c8e064bcf18d9bd6272a3baa91e812661cba50d15ffcea7b6f21b1ac7'

def read_components(siblings,host):
 pinned(siblings.read_bytes(),SIBLINGS);pinned(host.read_bytes(),PARENT)
 with ZipFile(siblings) as s,ZipFile(host) as o:
  report=json.loads(s.read('substrate-receipt.json'))['realms']['moltres']
  columns={}
  for name in report['regions']:
   rx,rz=map(int,name.split('/')[1].split('.')[1:3])
   new=records(s.read(name));old=records(o.read(name)) if name in o.namelist() else {}
   for i,data in new.items():
    if i in old:continue
    cx,cz=rx*32+i%32,rz*32+i//32
    height={}
    for x,y,z in parse_chunk(payload(data),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'}):
     k=x,z;height[k]=max(y,height.get(k,-64))
    columns.update({(cx*16+x,cz*16+z):y for (x,z),y in height.items()})
  return report,columns
def connected(cols,start,pending):
 q=deque([start]);pending.discard(start); out=[start]
 while q:
  x,z=q.popleft();h=cols[x,z]
  for nxt in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
   if nxt in pending and abs(cols[nxt]-h)<=1:
    pending.remove(nxt);q.append(nxt);out.append(nxt)
 return out
def survey(siblings,host,saddle):
 from rimecross_valley import distances
 report,cols=read_components(siblings,host)
 req(len(cols)==report['newColumns'],'Detached substrate census differs')
 pinned(saddle.read_bytes(),LOCAL)
 with ZipFile(saddle) as z:
  proof=json.loads(z.read('Rhyolite-Saddle-Proof.json'))
  blocks=surface_window(records(pinned(z.read(REGION),proof['candidateRegion'])))
 st={key:{y+1} for key,y in top(blocks).items()}
 dry=distances(blocks,st,tuple(proof['centerOld']))
 seeds={p[::2] for p in dry if cols.get(p[::2])==p[1]-1}
 req(seeds and tuple(proof['centerNew'])[::2] in seeds,'No native saddle contact reached')
 pending=set(cols); comps=[];activated=[];samples=[]
 while pending:
  member=connected(cols,next(iter(pending)),pending)
  bounds=[min(x for x,z in member),min(z for x,z in member),max(x for x,z in member),max(z for x,z in member)]
  size=len(member)
  row=dict(topColumns=size,boundsXZ=bounds)
  comps.append(row)
  seedset=seeds.intersection(member)
  if seedset:
   activated.append(row)
   samples.append(min(seedset))
 rank=lambda u:(u['topColumns'],u['boundsXZ'])
 comps.sort(key=rank,reverse=True)
 activated.sort(key=rank,reverse=True)
 return {'schema':'origins/rhyolite-complete-substrate-top-components/1','substrate':SIBLINGS,
         'parent':PARENT,'saddle':LOCAL,'detachedColumns':len(cols),'componentCount':len(comps),
         'largestComponents':comps[:20],'activatedComponents':activated,'sampleContacts':sorted(samples),
         'reachableViaSaddle':sum(c['topColumns'] for c in activated),
         'includesLargest':comps[0] in activated,'nativePlayer':False}


if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('siblings','host','saddle'):p.add_argument(n,type=Path)
 print(json.dumps(survey(**vars(p.parse_args())),indent=2))
