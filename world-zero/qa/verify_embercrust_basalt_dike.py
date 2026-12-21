"""Exact native authored relief proof, all old 42 signed routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife','articuno')]
from embercrust_basalt_dike import PARENT,BOUNDS,BOX,design,read_world,records,decode,need,coords
from verify_emberthorn_southeast_envelope import GatheringSuccessorGraph
from verify_stormlee_stormbird_monument import COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
CANDIDATE='613659cac24bfb29fca4ce9f4bb6f4a657c3262ef5c1d9a634e54e83378a2861'
def dig(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,*,parent_pin=PARENT,candidate_pin=CANDIDATE,designer=design,receipt_key="embercrustBasaltDike",bounds=BOUNDS):
 need(tuple(map(dig,(base,review,proof)))==(parent_pin,candidate_pin,PROOF),'wrong exact inputs')
 with ZipFile(base) as a,ZipFile(review) as b:
  old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'));inherited=dict(new['composition']);e=inherited.pop(receipt_key)
  need(inherited==old['composition'] and old['regions'].keys()==new['regions'].keys(),'prior lineage drift')
  o,w=[read_world(z,{'bounds':bounds}) for z in (a,b)];delta,removed,r=designer(o)
  need(w==({p:m for p,m in o.items() if p not in removed}|delta),'actual sculpt does not reproduce')
  need(all(e[k]==v for k,v in json.loads(json.dumps(r)).items()),'native sculpt receipt differs')
  for n in old['regions']:
   if n not in e['regions']:need(a.read(n)==b.read(n) and old['regions'][n]==new['regions'][n],'unrelated native region changed')
  counts={}
  for n,s in e['regions'].items():
   p,q=[records(z.read(n)) for z in (a,b)];need(p.keys()==q.keys(),'native packet inventory changed')
   edits={i for i in p if p[i]!=q[i]};need(sorted(edits)==s['changedPackets'],'packet edit mismatch')
   add=cut=recolor=0;oldn=newn=0
   for i in edits:
    u,v=decode(n,i,p[i]),decode(n,i,q[i]);oldn+=len(u);newn+=len(v);cx,cz=coords(n,i)
    add+=len(v.keys()-u.keys());cut+=len(u.keys()-v.keys());recolor+=sum(u[k]!=v[k] for k in u.keys()&v.keys())
    for x,y,z in set(u)^set(v)|{k for k in u.keys()&v.keys() if u[k]!=v[k]}:
     pt=(16*cx+x,y,16*cz+z);need(pt in delta or pt in removed,'unwitnessed native edit')
   now={'added':add,'removed':cut,'recolored':recolor,'oldVoxels':oldn,'newVoxels':newn}
   need(all(s[k]==v for k,v in now.items()),'native replacement census mismatch');counts[n]=now
  need(all(block(a,p)==block(b,p)=='minecraft:'+m for p,m in (COOK|QUAL).items()),'Cook/commercial physical guards changed')
 rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoint inventory')
 g=GatheringSuccessorGraph(review,candidate_pin);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
 for realm in ('articuno','zapdos','moltres'):
  signed=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in signed if w['category']=='sanctuary')
  d=g.distances(home,{tuple(w['feet']) for w in signed})
  for w in signed:
   f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name'])
 return {'candidate':candidate_pin,'parent':parent_pin,'regions':counts,'unchangedRegions':len(old['regions'])-len(counts),'preservedSignedDistances':42,'preservedCook':14,'preservedCommercial':7,'local':r,'visualApproval':False,'nativePlayer':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
