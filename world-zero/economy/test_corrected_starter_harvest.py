from corrected_starter_harvest import *
from corrected_starter_harvest_source import Book
from test_corrected_starter_acquisition import fixture as issues,U,FH,Host as IssueHost
from corrected_owner_fence import LANES,DOMAIN as FENCE
from corrected_starter_acquisition import Journal as IssueJournal,Wire as IssueWire,fields as issue_fields
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
import unittest
from stage33_cook_paid import fingerprint
from test_corrected_resource_markers import marker_row,fixture_journal
def fixture():
 path=Path(os.environ['ORIGINS_CORRECTED_STARTER_TOOL_GOLDEN']);rows=[json.loads(x.split('CORRECTED_STARTER_TOOL_GOLDEN ',1)[1]) for x in path.read_text().splitlines() if 'CORRECTED_STARTER_TOOL_GOLDEN ' in x];out=[]
 for (ib,issue,ip),row in zip(issues(),rows):
  iq=issue.request;ibdoc=json.loads(row['raw']);stage=ib.sources.stage;terrain=Path(os.environ['ORIGINS_CORRECTED_PITH' if stage.startswith('444eb') else 'ORIGINS_CORRECTED_WOODLAND']).read_bytes();book=Book(stage,terrain,Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())
  proof=h(row['raw'].encode());head=Head(iq.owner,iq.realm,iq.serial,issue.tool.nativeUnitSha,proof);cells=[Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None)]*41
  for x in (17,18,19,20):cells[x]=None
  cells[7]=Cell(head.toolSha,1,None,None);cells=tuple(cells);site=next(v for v in book.sites.values() if v.realm==iq.realm);seat,mr=marker_row(book.sources.stage,"STARTER",site.key);node=Node()
  for i in range(1,5 if iq.realm==3 else 4):
   for tick in (1000*i,1000*i+9,1000*i+18):
    q=Hit(iq.owner,iq.world,iq.deployment,iq.session,U(99),site.key,seat.marker,h(mr['raw'].encode()),iq.serial,proof,head.toolSha,7,head.uses,tick,0);q=replace(q,event=event_id(book,q));sha=h(canonical(hit_fields(book,q)));t=transition(book,q,head,node,cells,sha)
    if type(t) is Node:node=t
   s=Plan(book.sources.stage,book.sources.geometry,book.sources.packset,q.world,q.deployment,q.owner,q.session,q.event,'HARVEST',i+1,q.tick,q.tick+60,h(canonical(asdict(t))));out.append((book,t,s,ibdoc,row,issue,ip,ib));head=t.after;node=t.nextNode;cells=t.inventoryAfter
 return out
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(b,t,s,t.hit.tick+1),issue=doc,before=[asdict(c) if c else None for c in t.inventoryBefore],after=[asdict(c) if c else None for c in t.inventoryAfter]) for b,t,s,doc,*_ in fixture()])+b'\n')
class Host(IssueHost):
 def exact_corrected_starter_native_hit(self,*a):return True
 def exact_starter_harvest_inventory(self,*a):return self.cells
 def exact_starter_harvest_frozen(self,*a):return True
 def exact_starter_harvest_saved_tick(self,*a):return self.tick
 def exact_starter_harvest_native_wire(self,*a):return self.wire
 def exact_starter_harvest_same_file(self,*a):return True
class Test(unittest.TestCase):
 def test_native_paid_harvest_and_released_wear(self):
  path=os.getenv('ORIGINS_CORRECTED_STARTER_HARVEST_GOLDEN')
  if not path:self.skipTest('actual detached native harvest goldens required')
  rows=[json.loads(x.split('CORRECTED_STARTER_HARVEST_GOLDEN ',1)[1]) for x in Path(path).read_text().splitlines() if 'CORRECTED_STARTER_HARVEST_GOLDEN ' in x];allrows=fixture();self.assertEqual(len(rows),20)
  for (b,t,s,*_),row in zip(allrows,rows):
   v=verify(b,t,s,t.hit.tick+1,Wire(row['raw'].encode(),bytes.fromhex(row['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(row['raw'])['nativeFileSha'])
  # Actual durable issuer and harvest receipts, exact SQLite release and reopened tool wear.
  b,t,s,doc,row,issue,ip,ib=allrows[0];fh=FH();host=Host();keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))}
  with TemporaryDirectory() as tmp:
   f=CorrectedOwnerFenceJournal(Path(tmp)/'f',s.world,s.deployment,s.stage,s.geometry,s.packset,keys,b'v'*32,fh);ij=IssueJournal(Path(tmp)/'issue',ib,f,b'n'*32,create=True);fh.ledger=ij
   try:
    host.cells=issue.before;ij.prepare(host,issue.request,ip);tag=digest(keys['TOOL_ISSUE'],FENCE+b'PLAN\0'+canonical(ip.body()),'sha256');f.reserve(ip,tag,100);f.start(ip,tag,100);ij.start(host,ip);host.cells=issue.after;host.wire=IssueWire(row['raw'].encode(),bytes.fromhex(row['tag']));v=ij.recover(host,ip);tag=digest(keys['TOOL_ISSUE'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');f.settle(v,tag)
    mj,seat,mp=fixture_journal(Path(tmp)/'marker',b.sources.stage,'STARTER',t.site.key);j=Journal(Path(tmp)/'harvest',b,ij,f,b'h'*32,b'z'*32,marker_journal=mj,create=True);fh.ledger=j;j.enroll(s.owner);host.cells=t.inventoryBefore
    for tick in (1000,1009,1018):
     q=replace(t.hit,tick=tick,event=U(99));q=replace(q,event=event_id(b,q));raw=canonical(hit_fields(b,q));w=Wire(raw,digest(b'h'*32,(HIT+'\0').encode()+raw,'sha256'))
     if tick<1018:j.observe(host,q,w)
     else:j.observe(host,q,w,s)
    tag=digest(keys['HARVEST'],FENCE+b'PLAN\0'+canonical(s.body()),'sha256');f.reserve(s,tag,q.tick);f.start(s,tag,q.tick);j.start(host,s);host.cells=t.inventoryAfter;host.tick=q.tick+1;raw=rows[0]['raw'].encode();host.wire=Wire(raw,digest(b'z'*32,(WIRE+'\0').encode()+raw,'sha256'));v=j.recover(host,s);self.assertEqual(j.custody(s.owner).uses,12);tag=digest(keys['HARVEST'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');f.settle(v,tag);j.release(s);self.assertEqual(j.custody(s.owner).uses,9);self.assertEqual(j.custody(s.owner).stock,(0,0,1));j.close();mj.close()
   finally:ij.close();f.close()
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
