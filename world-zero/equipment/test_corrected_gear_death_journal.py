"""Synthetic signed native death lifecycle fixtures. No actual player death or native runtime."""
import unittest,json
from hmac import digest as mac
from test_corrected_gear_journal import Journal,U,H
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,WOODLAND,GEOMETRY,PACKSET,canonical,Refused
from corrected_gear_reconnect import sign_reconnect
from corrected_gear_death_journal import CorrectedGearDeathJournal,HOLD,RECEIPT,h

class DeathHold(Journal):
 def test_death_hold_persists_beyond_ordinary_window_and_exact_replacement(self):
  self.host.independently_authenticated_death_start=lambda hold:True
  self.host.independently_durable_death_replacement=lambda hold,receipt:True
  reconnect=b"C"*32;death=b"D"*32
  g=self.start(self.craft());raw,tag=self.receipt(g,H(400));self.settle(self.local.commit_native(raw,tag));now=g.owner_plan.observed+5
  actual=[dict(serial=self.serial,epoch=1,fingerprint=self.fp)]
  with self.assertRaises(Refused):sign_reconnect(self.local,self.owner,self.session,now,1,H(500),H(501),g.owner_plan.intent,[],reconnect)
  prior=sign_reconnect(self.local,self.owner,self.session,now,1,H(500),H(501),g.owner_plan.intent,actual,reconnect)
  scope=json.loads(prior.raw);nonce=U(55)
  body=dict(schema=HOLD,owner=self.owner,session=self.session,nonce=nonce,revision=1,observed=now,scope=scope,priorFileSha=H(500),beforeInventorySha=H(502),retainedInventorySha=H(503))
  def sign(o,domain):
   raw=canonical(o);return raw,mac(death,(domain+"\0").encode()+raw,"sha256")
  journal=CorrectedGearDeathJournal(self.common,self.local,reconnect,death,self.host)
  holdraw,holdtag=sign(body,HOLD)
  with self.assertRaises(Refused):journal.begin(holdraw,b"x"*32)
  self.host.independently_authenticated_death_start=lambda hold:False
  with self.assertRaises(Refused):journal.begin(holdraw,holdtag)
  self.host.independently_authenticated_death_start=lambda hold:True
  self.assertEqual(journal.begin(holdraw,holdtag).body,body);self.assertTrue(self.common.death_held(self.owner));self.assertTrue(journal.durable(nonce,self.owner,self.session,1))
  from corrected_owner_cache import frame
  from base64 import b64encode
  import os
  from pathlib import Path
  c=frame(self.common,self.runtime,U(99),1,b"Y"*32)
  self.assertEqual(json.loads(c[0])["deathHeld"],[self.owner])
  self.assertFalse(self.common.death_held(U(66)))
  saved=self.common.db.execute("SELECT * FROM owner_death_hold WHERE nonce=?",(nonce,)).fetchone()
  self.common.db.execute("DELETE FROM owner_death_hold WHERE nonce=?",(nonce,))
  with self.assertRaises(Refused):frame(self.common,self.runtime,U(99),2,b"Y"*32)
  with self.assertRaises(Refused):self.common.death_held(self.owner)
  self.common.db.execute("INSERT INTO owner_death_hold VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",saved)

  def gather(t):return Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,self.world,self.deployment,self.owner,self.session,U(56),"HARVEST",2,t,t+40,H(77))
  p=gather(now+1)
  with self.assertRaises(Refused):self.common.reserve(p,self.tag(p),p.observed)
  # Process close/reopen: no auto expiry or release, ordinary owner revision still unchanged.
  self.local.close();self.common.close();self.common=CorrectedOwnerFenceJournal(self.dir/'common.sqlite',self.world,self.deployment,WOODLAND,GEOMETRY[WOODLAND],PACKSET,self.keys,self.coordinator,self.host);self.addCleanup(self.common.close);self.local=self.open();self.host.local=self.local
  journal=CorrectedGearDeathJournal(self.common,self.local,reconnect,death,self.host);self.assertTrue(self.common.death_held(self.owner));self.assertTrue(journal.quarantine(nonce,self.owner))
  committed=now+10000;result=dict(body,schema=RECEIPT,startSha=h(holdraw),replacementFileSha=H(504),replacementInventorySha=H(503),stockKeep=False,committedTick=committed)
  for bad in (dict(result,replacementInventorySha=H(502)),dict(result,stockKeep=True),dict(result,replacementFileSha=H(500)),dict(result,startSha=H(4)),dict(result,committedTick=now-1)):
   with self.assertRaises(Refused):journal.commit(*sign(bad,RECEIPT))
  raw,tag=sign(result,RECEIPT);self.host.independently_durable_death_replacement=lambda hold,receipt:False
  with self.assertRaises(Refused):journal.commit(raw,tag)
  self.assertTrue(self.common.death_held(self.owner));self.host.independently_durable_death_replacement=lambda hold,receipt:True
  r=journal.commit(raw,tag);self.assertEqual(r.body,result);self.assertFalse(self.common.death_held(self.owner));self.assertEqual(journal.head(self.owner),(1,committed));self.assertEqual(journal.commit(raw,tag),r)
  c2=frame(self.common,self.runtime,U(99),2,b"Y"*32);self.assertEqual(json.loads(c2[0])["deathHeld"],[])
  fixture=os.getenv("ORIGINS_DEATH_OWNER_CACHE_FIXTURE")
  if fixture:Path(fixture).write_text("\n".join(b64encode(x).decode()+":"+y.hex() for x,y in (c,c2))+"\n")

  with self.assertRaises(Refused):journal.commit(*sign(dict(result,replacementFileSha=H(505)),RECEIPT))
  with self.assertRaises(Refused):self.common.reserve(p,self.tag(p),p.observed)
  p=gather(committed+1);self.common.reserve(p,self.tag(p),p.observed);self.assertIsNotNone(self.common.outstanding(self.owner))
  self.assertEqual(self.local.settled_title(self.serial)[0],self.owner)
if __name__=="__main__":unittest.main()
