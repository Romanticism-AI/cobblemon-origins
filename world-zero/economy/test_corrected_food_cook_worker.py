"""Exact physical source + common worker signed edible harvest and Cook flow.
No live Minecraft session; native same-file codecs tested independently.
"""
from corrected_profession_worker import *
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,WOODLAND
from corrected_starter_acquisition import Book as IssueBook
from corrected_starter_harvest_source import Book as HarvestBook
from corrected_food_source import Book as FoodBook
from corrected_profession_sources import CorrectedSources
from stage33_cook_paid import Request,Gate,Progress,Snapshot,Cell
from test_corrected_resource_markers import fixture_journal
from test_corrected_food_nodes import hit,next_hit
from test_corrected_starter_acquisition import FH,U
from tempfile import TemporaryDirectory
import unittest
class Test(unittest.TestCase):
 def test_actual_worker_paid_edible_owned_source(self):
  data=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes()
  ib=IssueBook(WOODLAND,data,providers);hb=HarvestBook(WOODLAND,data,providers);fb=FoodBook(WOODLAND,data,providers);cb=CorrectedSources(WOODLAND,data,providers)
  keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};fh=FH();owner,world,deploy,session=map(U,(3,1,2,4))
  with TemporaryDirectory() as tmp:
   d=Path(tmp);f=CorrectedOwnerFenceJournal(d/'f',world,deploy,ib.sources.stage,ib.sources.geometry,ib.sources.packset,keys,b'v'*32,fh)
   ij=IssueJournal(d/'i',ib,f,b'i'*32,create=True);site=next(v for v in hb.sites.values() if v.realm==1);smj,_,_=fixture_journal(d/'starter',hb.sources.stage,'STARTER',site.key);hj=HarvestJournal(d/'h',hb,ij,f,b'h'*32,b'n'*32,marker_journal=smj,create=True)
   site=fb.sites['reedbank'];mj,marker,proof=fixture_journal(d/'marker',WOODLAND,'FOOD',site.key)
   fj=edible.Journal(d/'food',fb,f,b'F'*32,b'G'*32,marker_journal=mj,create=True);cj=cook.CorrectedCookJournal(d/'cook',cb,f,b'C'*32,food=fj,create=True)
   aa=StarterAdapters(ij,hj,food=fj,cook_journal=cj);fh.ledger=aa;ww=Worker(d/'w',aa,f,b'R'*32,b'A'*32,explicit=True,create=True)
   def frame(phase,nonce,now,request=None,plan=None,proof=None,proofTag=None):
    raw,tag=sign(TRANSPORT,dict(scope=ww.scope,phase=phase,owner=owner,nonce=nonce,request=request,plan=plan,proof=proof,proofTag=proofTag),b'R'*32);ack,mac=ww.ingest(raw,tag,now)
    self.assertEqual(ww.ingest(raw,tag,now),(ack,mac));return auth(ack,mac,b'A'*32,ACK)
   def settle(a,tick,key,domain):
    self.assertEqual(a['phase'],'RESERVED');p=plan_doc(a['plan']);a=frame('RESERVED_FROZEN',p.nonce,tick+1,plan=p.body());self.assertEqual(a['phase'],'STARTED')
    a=frame('STARTED_FROZEN',p.nonce,tick+2,plan=p.body());self.assertEqual(a['phase'],'DISPATCH');doc=a['payload']['marker'];due=a['payload']['due']
    doc['nativeFileSha']=h(canonical(doc)+b'synthetic fixture');raw=canonical(doc);tag=digest(key,domain+raw,'sha256')
    a=frame('SAVED',p.nonce,due+1,plan=p.body(),proof=raw.hex(),proofTag=tag.hex());self.assertEqual(a['phase'],'SETTLED');return p
   def harvest(tick):
    q=hit(fb,site,owner,world,session,marker.marker,U(90),tick,deploy,proof)
    for q in (q,next_hit(q,tick+9)):
     raw=canonical(edible.hit_fields(q));tag=digest(fj.hit_key,edible.HIT_DOMAIN+raw,'sha256')
     req=dict(kind='FOOD_HIT',source=fb.identity,request=asdict(q),cells=[None]*41,selected=0,gate='AUTHENTICATED_NATIVE_EDIBLE_STRIKE',observation=raw.hex(),observationTag=tag.hex())
     a=frame('REQUEST',q.event,q.tick,request=req)
     if q.tick==tick:self.assertEqual(a['phase'],'OBSERVED')
    return settle(a,q.tick,fj.key,edible.DOMAIN)
   recipe=cb.cook.recipes[2,2];inv=[None]*41;inv[8]=Cell(recipe.raw,recipe.cost,None,None);snap=Snapshot(owner,world,session,0,None,0,tuple(inv),Progress())
   def cook_request(nonce,tick):
    q=Request(owner,world,session,nonce,tick,2,2);g=Gate(q,cj.available_food(owner).evidence_sha,'b'*64,'c'*64,True,True,True)
    return dict(kind='COOK',source=cb.identity,request=asdict(q),snapshot=asdict(snap),gate=asdict(g),fresh=True)
   try:
    q=cook_request(U(101),100)
    with self.assertRaises(ValueError):frame('REQUEST',U(101),100,request=q)
    self.assertEqual(cj.available_food(owner).count(2,2),0)
    harvest(200);harvest(1000);self.assertEqual(cj.available_food(owner).count(2,2),2)
    q=cook_request(U(102),1800);a=frame('REQUEST',U(102),1800,request=q);p=settle(a,1800,cj.key,cook.DOMAIN)
    self.assertEqual(cj.available_food(owner).count(2,2),0);self.assertEqual(cj.level(owner),(14,1,(0,1,0)))
    # Full worker restart, same exact durable food/COOK source; paid credits remain spent.
    ww.close();ww=Worker(d/'w',aa,f,b'R'*32,b'A'*32,explicit=True);self.assertEqual(cj.durable(p).plan,p);self.assertEqual(cj.available_food(owner).units,(0,)*6)
   finally:ww.close();cj.close();fj.close();hj.close();ij.close();mj.close();smj.close();f.close()
if __name__=='__main__':unittest.main()
