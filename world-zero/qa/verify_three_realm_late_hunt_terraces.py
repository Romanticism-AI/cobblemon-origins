"""Actual decoded native material-only candidate checks, all 42 signed routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife','articuno')]
from three_realm_late_hunt_terraces import PARENT,CAT,GROUPS,design,bounds,read_world,records,decode,need,collision,stance_graph,walk,first_hit
from verify_emberthorn_southeast_envelope import GatheringSuccessorGraph
from verify_stormlee_stormbird_monument import COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
def dig(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,catalog,candidate,*,parent_pin=PARENT,groups=GROUPS,designer=design,receipt_key="threeRealmLateHuntTerraces"):
 need((dig(base),dig(review),dig(proof),dig(catalog))==(parent_pin,candidate,PROOF,CAT),'wrong exact input')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']}
 local={};meta={}
 with ZipFile(base) as a,ZipFile(review) as b:
  old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'));inherited=dict(new['composition']);e=inherited.pop(receipt_key)
  need(inherited==old['composition'] and old['regions'].keys()==new['regions'].keys(),'prior lineage mismatch')
  need(old['terrain_chunks']==new['terrain_chunks'] and old['dry_blocks']==new['dry_blocks'],'occupancy census drift')
  for n in old['regions']:
   if n not in e['regions']:need(old['regions'][n]==new['regions'][n] and a.read(n)==b.read(n),'unrelated region mismatch')
  for n,s in e['regions'].items():
   x,y=a.read(n),b.read(n);p,q=records(x),records(y);need(p.keys()==q.keys() and x[4096:8192]==y[4096:8192],'packet inventory/timestamp change')
   edits={i for i,v in q.items() if p[i]!=v};need(sorted(edits)==s['changedPackets'],'packet edit mismatch')
   count=0;oldcount=0
   for i in edits:
    u,v=decode(n,i,p[i]),decode(n,i,q[i]);need(u.keys()==v.keys(),'occupancy mismatch')
    need(stance_graph(collision({k:m.removeprefix('minecraft:') for k,m in u.items()}))==stance_graph(collision({k:m.removeprefix('minecraft:') for k,m in v.items()})),'native local stance change')
    count+=sum(u[k]!=v[k] for k in u);oldcount+=len(u)
   need((count,oldcount)==(s['recolored'],s['oldVoxels']),'recolor census mismatch');meta[n]={'recolored':count,'oldVoxels':oldcount}
  for name,(realm,anchor,R,rows) in groups.items():
   cfg={'bounds':bounds(anchor,R)};o,w=read_world(a,cfg),read_world(b,cfg);delta,reconstructed=designer(realm,anchor,R,rows,o,reg)
   # Multiple groups may share a broad crop; exact delta generated separately.
   need(all(w[p]==v for p,v in delta.items()) and o.keys()==w.keys(),'native group delta mismatch')
   g=stance_graph(collision(w));_,d=walk(collision(w),g,anchor)
   rr=e['groups'][name];need(rr['recolored']==len(delta),'group census drift')
   for f in rr['beds']:
    x,y,z=f['bed'];obs=tuple(f['observer']);r=f['bedRadius'];need(all(w.get((X,y-1,Z))==f['bedSupport'] and all((X,y+j,Z) not in w for j in range(4)) for X in range(x-r,x+r+1) for Z in range(z-r,z+r+1)),'actual bed changed')
    need(d[tuple(f['bed'])]==f['anchorToBed'] and d[obs]==f['anchorToObserver'],'old path drift')
    need(first_hit(w,(obs[0]+.5,obs[1]+1.62,obs[2]+.5),(x+.5,y+.4,z+.5)) is None,'actual ray obstructed')
    ra,rb=[tuple(map(tuple,f[k])) for k in ('retreatA','retreatB')]
    need(ra[0]==rb[0]==obs and set(ra[1:]).isdisjoint(rb[1:]),'retreat alias')
    for path in (ra,rb):
     need(all(p in d for p in path) and all(abs(u[0]-v[0])+abs(u[2]-v[2])==1 and abs(u[1]-v[1])<=1 for u,v in zip(path,path[1:])),'retreat path changed')
    expected=[]
    for cx in range((x-8)//16,(x+8)//16+1):
     for cz in range((z-8)//16,(z+8)//16+1):
      n=f'region/r.{cx//32}.{cz//32}.mca';need(cx%32+32*(cz%32) in records(b.read(n)),'native envelope missing');expected.append([cx,cz])
    need(expected==f['nativeEnvelopeChunks'],'native envelope receipt mismatch')
   local[name]={'realm':realm,'beds':rr['beds'],'recolored':len(delta)}
  need(sum(r['recolored'] for r in local.values())==sum(s['recolored'] for s in meta.values()),'unwitnessed replacement')
  need(all(block(a,p)==block(b,p)=='minecraft:'+v for p,v in (COOK|QUAL).items()),'Cook/shelf changed')
 rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong waypoints')
 graph=GatheringSuccessorGraph(review,candidate);central=graph.distances(CENTRAL,{tuple(w['feet']) for w in rows})
 for realm in ('articuno','zapdos','moltres'):
  signed=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in signed if w['category']=='sanctuary')
  sites=[r for r in local.values() if r['realm'].lower()==realm]
  targets={tuple(w['feet']) for w in signed}|{tuple(f[k]) for r in sites for f in r['beds'] for k in ('bed','observer')};d=graph.distances(home,targets)
  for w in signed:
   f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name'])
  for r in sites:
   r['homeToBeds']={f['family']:d[tuple(f['bed'])] for f in r['beds']};r['homeToObservers']={f['family']:d[tuple(f['observer'])] for f in r['beds']}
 return {'candidate':candidate,'parent':parent_pin,'preservedSignedDistances':42,'unchangedRegions':len(old['regions'])-len(meta),'preservedCook':14,'preservedCommercial':7,'groups':local,'regions':meta,'visualApproval':False,'nativePlayer':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof','catalog'):p.add_argument(k,type=Path)
 p.add_argument('--candidate',required=True)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
