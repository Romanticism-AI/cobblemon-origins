"""Actual corrected starter Wrap/Rivet/Fitting native detached paid outputs."""
from corrected_starter_harvest import h,canonical,Plan
from corrected_workshop_paid import Book,Gate,profile_sha,intent,verify,Wire,fields
from corrected_starter_acquisition import tool_text
from test_corrected_starter_harvest import fixture as harvest_fixture,U
from test_workshop_native_cas import eligibility
import workshop_native_cas as w
from pathlib import Path
from dataclasses import asdict,replace
from argparse import ArgumentParser
import os,json,unittest
WORLD=Path(__file__).resolve().parents[1]
def fixture():
 out=[]
 for (b,t,scope,*_) in harvest_fixture():
  realm=t.site.realm
  if realm==1 or t.after.uses!=(3 if realm==2 else 0):continue
  stage=b.sources.stage;terrain=Path(os.environ['ORIGINS_CORRECTED_PITH' if stage.startswith('444eb') else 'ORIGINS_CORRECTED_WOODLAND']).read_bytes();book=Book(stage,terrain,Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),(WORLD/'profession_chains.json').read_bytes())
  cells=tuple(None if c is None else w.Cell(c.digest,c.key,c.grade,None if c.key is None else book.catalog[c.key,c.grade],c.count) for c in t.inventoryAfter);state=w.Snapshot(scope.owner,scope.world,scope.session,0,None,7,cells,w.Progress((0,)*3,(0,)*9,(0,)*3,()))
  basic=h(b'origins/corrected-basic-craft-xp-contribution/1\0'+canonical(dict(stage=book.stage,geometry=book.geometry,packset=book.packset,owner=scope.owner,world=scope.world,deployment=scope.deployment,released=[])))
  for i,key in enumerate(('stormfern_wrap',) if realm==2 else ('blackglass_rivet','cistern_fitting'),1):
   r=w.Request(U(200+i),scope.owner,scope.world,scope.session,5000+100*i,key,1);e=eligibility(book,r,state,issued_herbal_tool=realm==2,herbal_wear=t.after.uses,ordinary_herbal_tool=realm==2,issued_mining_tool=realm==3,mining_wear=t.after.uses)
   p=book.project(r,state,e);s=Plan(book.stage,book.geometry,book.packset,scope.world,scope.deployment,scope.owner,scope.session,r.nonce,'WORKSHOP',scope.revision+i,r.tick,r.tick+60,'d'*64);g=Gate(scope.owner,scope.world,scope.deployment,scope.session,r.nonce,key,1,p.recipe.realm,profile_sha(s,p,basic),(0,0,0),basic,'e'*64,'f'*64,True,True,True);s=replace(s,intent=intent(book,p,e,g));out.append((book,p,e,g,s,t.after.serial,realm));state=p.after
 return out
def generate(path):
 Path(path).write_bytes(canonical([dict(plan=asdict(p),gate=asdict(g),scope=s.body(),correctedSource=b.identity,xpSource=b.xp_sources[p.recipe.profession],tick=p.request.tick+1,toolSerial=serial,realm=realm) for b,p,e,g,s,serial,realm in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_actual_starter_workshop_native_output(self):
  path=os.getenv('ORIGINS_CORRECTED_STARTER_WORKSHOP_GOLDEN')
  if not path:self.skipTest('actual native detached Workshop source required')
  rows=[json.loads(x.split('CORRECTED_STARTER_WORKSHOP_GOLDEN ',1)[1]) for x in Path(path).read_text().splitlines() if 'CORRECTED_STARTER_WORKSHOP_GOLDEN ' in x];self.assertEqual(len(rows),6)
  for (b,p,e,g,s,*_),r in zip(fixture(),rows):
   v=verify(b,p,e,g,s,p.request.tick+1,Wire(r['raw'].encode(),bytes.fromhex(r['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(r['raw'])['nativeFileSha'])
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
