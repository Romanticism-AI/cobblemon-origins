"""Exact actual extra native bed footprint, disjoint retreat and 42 route proof."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife','articuno')]
from two_realm_mid_hunt_capacity import PARENT,CAT,SITES,design,bounds,read_world,inherited_witnesses,records,decode,need,collision,stance_graph,walk,first_hit
from verify_emberthorn_southeast_envelope import GatheringSuccessorGraph
from verify_stormlee_stormbird_monument import COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
CANDIDATE='4518276a81a15d1e2618e22c081e871df8308c04a77d02eef5c419d86f4c819d'
def dig(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,catalog):
 need(tuple(map(dig,(base,review,proof,catalog)))==(PARENT,CANDIDATE,PROOF,CAT),'wrong exact inputs')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};local={};packet={};newfeet=set()
 with ZipFile(base) as a,ZipFile(review) as b:
  old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'));inherited=dict(new['composition']);e=inherited.pop('twoRealmMidHuntCapacity')
  need(inherited==old['composition'] and old['regions'].keys()==new['regions'].keys(),'prior composition changed')
  need(old['terrain_chunks']==new['terrain_chunks'] and old['dry_blocks']==new['dry_blocks'],'native occupancy census drift')
  for n in old['regions']:
   if n not in e['regions']:need(a.read(n)==b.read(n) and old['regions'][n]==new['regions'][n],'unrelated region changed')
  for n,s in e['regions'].items():
   p,q=[records(z.read(n)) for z in (a,b)];need(p.keys()==q.keys(),'packet inventory change')
   edits={i for i in p if p[i]!=q[i]};need(sorted(edits)==s['changedPackets'],'packet edit mismatch')
   num=count=0
   for i in edits:
    o,w=decode(n,i,p[i]),decode(n,i,q[i]);need(o.keys()==w.keys(),'actual occupancy altered')
    need(stance_graph(collision({k:m.removeprefix('minecraft:') for k,m in o.items()}))==stance_graph(collision({k:m.removeprefix('minecraft:') for k,m in w.items()})),'actual packet stance changed')
    num+=len(o);count+=sum(o[k]!=w[k] for k in o)
   need((num,count)==(s['oldVoxels'],s['recolored']),'recolor census drift');packet[n]={'oldVoxels':num,'recolored':count}
  priorbeds,priorfeet=inherited_witnesses(old)
  priorbeds.update({(-2004,77,1609),(2005,81,966),(-263,172,2137)})
  priorfeet.update({(-2009,78,1605),(2005,81,958),(-269,170,2140)})
  generated=set()
  for name,(realm,anchor,R,rows) in SITES.items():
   cfg={'bounds':bounds(anchor,R)};o,w=[read_world(z,cfg) for z in (a,b)];delta,rr=design(realm,anchor,R,rows,o,reg,priorbeds,priorfeet,generated)
   need(o.keys()==w.keys() and all(w[p]==m for p,m in delta.items()),'actual capacity delta mismatch')
   site=e['groups'][name];need(site['recolored']==len(delta),'site recolor drift')
   g=stance_graph(collision(w));_,d=walk(collision(w),g,anchor)
   for f in site['beds']:
    x,y,z=f['bed'];obs=tuple(f['observer']);need(all(w.get((X,y-1,Z))==f['bedSupport'] and all((X,y+j,Z) not in w for j in range(4)) for X in range(x-2,x+3) for Z in range(z-2,z+3)),'actual bed floor or clearance drift')
    need((d[tuple(f['bed'])],d[obs])==(f['anchorToBed'],f['anchorToObserver']),'actual observer route changed')
    need(first_hit(w,(obs[0]+.5,obs[1]+1.62,obs[2]+.5),(x+.5,y+.4,z+.5)) is None,'actual bed eye ray obstructed')
    aa,bb=[tuple(map(tuple,f[k])) for k in ('retreatA','retreatB')]
    need(aa[0]==bb[0]==obs and set(aa[1:]).isdisjoint(bb[1:]),'same-slot retreat alias')
    need(not (set(aa)|set(bb))&newfeet and not (set(aa)|set(bb))&priorfeet,'other retreat alias')
    newfeet.update(aa);newfeet.update(bb)
    for path in aa,bb:
     need(all(p in d for p in path) and all(abs(u[0]-v[0])+abs(u[2]-v[2])==1 and abs(u[1]-v[1])<=1 for u,v in zip(path,path[1:])),'actual retreat step mismatch')
    env=[]
    for cx in range((x-8)//16,(x+8)//16+1):
     for cz in range((z-8)//16,(z+8)//16+1):
      n=f'region/r.{cx//32}.{cz//32}.mca';need(cx%32+32*(cz%32) in records(b.read(n)),'actual envelope missing');env.append([cx,cz])
    need(env==f['nativeEnvelopeChunks'],'envelope receipt mismatch')
   local[name]={'realm':realm,'beds':site['beds'],'recolored':len(delta)}
  need(sum(r['recolored'] for r in local.values())==sum(s['recolored'] for s in packet.values()),'unwitnessed material replacement')
  need(all(block(a,p)==block(b,p)=='minecraft:'+m for p,m in (COOK|QUAL).items()),'Cook/commercial guard changed')
 rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoints')
 g=GatheringSuccessorGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
 for realm in ('articuno','zapdos','moltres'):
  signed=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in signed if w['category']=='sanctuary');sites=[r for r in local.values() if r['realm'].lower()==realm]
  targets={tuple(w['feet']) for w in signed}|{tuple(f[k]) for r in sites for f in r['beds'] for k in ('bed','observer')};d=g.distances(home,targets)
  for w in signed:
   f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name'])
  for r in sites:
   r['homeToBeds']={f['slot']:d[tuple(f['bed'])] for f in r['beds']};r['homeToObservers']={f['slot']:d[tuple(f['observer'])] for f in r['beds']}
 return {'candidate':CANDIDATE,'parent':PARENT,'preservedSignedDistances':42,'unchangedRegions':len(old['regions'])-len(packet),'preservedCook':14,'preservedCommercial':7,'groups':local,'regions':packet,'distinctNewRetreatFeet':len(newfeet),'visualApproval':False,'nativePlayer':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof','catalog'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
