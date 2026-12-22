"""OFF disjoint region composition: exact 72+Rimewood and nursery groundworks."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from verify_capture_nursery_groundworks import GEOMETRY,CANDIDATE,CHANGED,h,need
RIMEWOOD='e56e586c893360f3008653ddf42cd964f43aefd5d36e1dd6b3c5fc35c674388e'
def build(ancestor,rimewood,nursery):
 need(tuple(map(h,(ancestor,rimewood,nursery)))==(GEOMETRY,RIMEWOOD,CANDIDATE),'exact three geometry archives')
 with ZipFile(BytesIO(ancestor)) as a,ZipFile(BytesIO(rimewood)) as b,ZipFile(BytesIO(nursery)) as c:
  am,bm,cm=(json.loads(z.read('geometry-receipt.json')) for z in (a,b,c))
  need(am['regions'].keys()==bm['regions'].keys()==cm['regions'].keys() and len(am['regions'])==55,'native region roster')
  need({n for n in am['regions'] if a.read(n)!=c.read(n)}==CHANGED,'unexpected nursery region delta')
  need(all(a.read(n)==b.read(n) and am['regions'][n]==bm['regions'][n] for n in CHANGED),'nursery and other review region overlap')
  old=dict(cm['composition']);groundworks=old.pop('captureNurseryGroundworks')
  need(old==am['composition'] and 'captureNurseryGroundworks' not in bm['composition'],'unexpected old lineage changes')
  regions={n:(c.read(n) if n in CHANGED else b.read(n)) for n in bm['regions']}
  for n in CHANGED:bm['regions'][n]=cm['regions'][n]
  need(cm['dry_blocks']-am['dry_blocks']==26 and bm['terrain_chunks']==16909 and bm['source_water']==113 and bm['dry_blocks']==49139719,'exact source volume changed')
  bm['dry_blocks']+=26
  bm['composition']['captureNurseryGroundworks']=groundworks
  bm['composition']['captureNurseryCombinedReview']={'parent':RIMEWOOD,'groundworksParent':GEOMETRY,'groundworks':CANDIDATE,'threeDisjointRegions':sorted(CHANGED),'runtimeActivated':False,'stage33AuthorityRepinned':False}
  need(all(h(regions[n])==bm['regions'][n]['sha256'] for n in regions),'composed region checksum')
 result=BytesIO()
 with ZipFile(result,'w') as z:
  def put(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
  for k,v in sorted(regions.items()):put(k,v)
  put('geometry-receipt.json',json.dumps(bm,sort_keys=True).encode());put('README.txt',b'OFF exact 72+Rimewood plus three disjoint nursery groundworks; no crop/stock/payout/activation.')
 return result.getvalue(),{'schema':'origins/capture-nursery-rimewood-composition/1','archive':h(result.getvalue()),'ancestor':GEOMETRY,'rimewood':RIMEWOOD,'nursery':CANDIDATE,'disjointChangedRegions':sorted(CHANGED),'otherUnchangedRegions':52,'dryBlocks':bm['dry_blocks'],'waterSources':113,'nativeChunks':16909,'nativeApricornBlocksPlaced':0,'creditAuthorized':False,'runtimeActivated':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('ancestor','rimewood','nursery','out','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();raw,proof=build(a.ancestor.read_bytes(),a.rimewood.read_bytes(),a.nursery.read_bytes())
 with a.out.open('xb') as f:f.write(raw)
 with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True)
 print(json.dumps(proof,sort_keys=True))
