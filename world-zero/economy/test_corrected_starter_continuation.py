"""Detached source proof for post-first-service continued gathering.
Actual site identity pinned, signed service fixture explicitly synthetic; no native player.
"""
from dataclasses import asdict,replace
from types import SimpleNamespace
from uuid import UUID
from pathlib import Path
import unittest,os
from corrected_starter_harvest import *
from corrected_owner_fence import WOODLAND,GEOMETRY,PACKSET
from corrected_starter_service_journal import exact_scope
from stage33_cook_paid import fingerprint
U=lambda n:str(UUID(int=n))
H=lambda n:format(n,'064x')
SOURCE='b77d4345cd92d98812494981f4fc415b3f71e23f3ee065a3d8ccf2c35f4bb855'
ISSUE='5ee64492d5ad3d50c93c2df1ce9f3fe84cebbe89fc7a119e58b072b372b25173'
class Test(unittest.TestCase):
 def test_three_realms_post_service_next_harvest(self):
  rows=[]
  for realm,site,initial_count,wear in ((1,'kettle',3,12),(2,'stormfern_shelf',3,11),(3,'basalt_shoulder',4,10)):
   owner,world,deployment,session,serial,marker=map(U,(100+realm,2,3,4,200+realm,300+realm));tool=tool_sha(realm,owner,serial);award=(6,5,7)[realm-1];renew=(600,500,700)[realm-1];cells=[None]*41;cells[0]=Cell(tool,1,None,None);cells[1]=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);cells=tuple(cells)
   book=SimpleNamespace(identity=SOURCE,sources=SimpleNamespace(stage=WOODLAND,geometry=GEOMETRY[WOODLAND],packset=PACKSET),sites={site:Site(site,realm,(0,0,0),(0,0,0),.85,(),H(12),renew,award)})
   head=Head(owner,realm,serial,tool,H(50),12-3*(initial_count-1),award*(initial_count-1),(0,0,initial_count-1),initial_count-1,U(99))
   # Last first-cycle native harvest is independently issued and has exact Q3.
   node=Node()
   for tick in (1000,1009,1018):
    q=Hit(owner,world,deployment,session,U(999),site,marker,H(70),serial,H(50),tool,0,head.uses,tick,0);q=replace(q,event=event_id(book,q));t=transition(book,q,head,node,cells,H(90))
    if type(t) is Node:node=t
   pp=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,world,deployment,owner,session,q.event,'HARVEST',initial_count+1,q.tick,q.tick+60,h(canonical(asdict(t))));old=fields(book,t,pp,1019)
   sp=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,world,deployment,owner,session,U(800+realm),'FIELD_USE',initial_count+2,1200,1260,H(81))
   service=dict(scope=exact_scope(sp),owner=UUID(owner).hex,session=UUID(session).hex,nonce=UUID(sp.nonce).hex,prior=H(82),realm=realm,role=2,grade=0 if realm==1 else 1,selected=0,toolSerial=UUID(serial).hex,toolSha=tool,toolIssueSha=H(50),wearBefore=t.after.uses,wearAfter=wear,partSha=H(83),partIssueSha=H(84),beforeInv=H(85),afterInv=H(86),pointsBefore=1,talents=[0,0,0,0],tick=1200)
   edge=(h(canonical(service)),H(87),1200,t.after.uses,wear,initial_count)
   restored=replace(t.after,uses=wear);node=Node();before=t.inventoryAfter
   for tick in (2000,2009,2018):
    hit=replace(q,tick=tick,uses=wear,event=U(999));hit=replace(hit,event=event_id(book,hit));post=transition(book,hit,restored,node,before,H(91),edge)
    if type(post) is Node:node=post
   self.assertIsInstance(post,Continuation);self.assertEqual(post.after.uses,wear-3);self.assertEqual(post.after.xp,award*(initial_count+1));self.assertEqual(post.after.stock,(0,0,initial_count+1))
   with self.assertRaises(ValueError):transition(book,hit,restored,node,before,H(91))
   p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,world,deployment,owner,session,hit.event,'HARVEST',initial_count+3,hit.tick,hit.tick+60,h(canonical(asdict(post))))
   d=fields(book,post,p,2019)
   # Detached initial issuer record is syntactically actual native exact tool shape.
   issue=dict(stage=p.stage,geometry=p.geometry,packset=p.packset,source=ISSUE,owner=owner,world=world,deployment=deployment,session=session,nonce=U(600+realm),serial=serial,requestTick=100,tick=101,sharedRevision=1,fencePlanSha=H(88),intent=H(89),realm=realm,role=2,selected=0,slot=0,originClassProof=H(92),issuerWitness=H(93),toolUnitSHA=tool,inventoryBefore=H(94),inventoryAfter=H(95))
   rows.append(dict(fields=d,initial=old,service=service,issue=issue,before=[asdict(c) if c else None for c in post.inventoryBefore],after=[asdict(c) if c else None for c in post.inventoryAfter]))
  emit=os.getenv('ORIGINS_CORRECTED_CONTINUATION_FIXTURE')
  if emit:Path(emit).write_bytes(canonical(rows))
  golden=os.getenv('ORIGINS_CORRECTED_CONTINUATION_GOLDEN')
  if golden:
   found=[json.loads(x.split('CORRECTED_CONTINUATION_GOLDEN ',1)[1]) for x in Path(golden).read_text().splitlines() if 'CORRECTED_CONTINUATION_GOLDEN ' in x];self.assertEqual(len(found),3)
   for e,r in zip(rows,found):
    doc=json.loads(r['raw']);file=doc.pop('nativeFileSha');self.assertEqual(canonical(doc),canonical(e['fields']));self.assertTrue(sh(file));self.assertEqual(bytes.fromhex(r['tag']),digest(b'c'*32,(CONTINUATION+'\0').encode()+r['raw'].encode(),'sha256'))
if __name__=='__main__':unittest.main()
