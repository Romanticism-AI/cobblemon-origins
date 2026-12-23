"""Synthetic corrected native signature paid receipt and same-file title journal regressions."""
import json,unittest,os
from pathlib import Path
from hmac import digest as mac
from test_corrected_gear_journal import Journal,U,H
from corrected_owner_fence import canonical,Refused
from corrected_gear_reconnect import sign_reconnect
from corrected_signature_journal import CorrectedSignatureJournal,parse_plan,SCHEMA,APPEARANCE,RECIPES,RULES
class SignaturePilot(Journal):
 def test_atomic_signature_genesis_move_reconnect_and_no_legacy_bypass(self):
  source=Path(os.environ.get("ORIGINS_SIGNATURE_NATIVE_INDEX",str(Path(__file__).parent/"stage33_signature_native_carriers.json"))).read_bytes();key=b"S"*32
  self.host.independently_authorized_signature_plan=lambda g:True
  self.host.independently_durable_signature_receipt=lambda r,tag:True
  sig=CorrectedSignatureJournal(self.local,source,key,self.host)
  original=self.host.independently_durable_lane_commit
  def durable(s):
   if s.plan.lane!="SIGNATURE_CRAFT":return original(s)
   r=sig.local_receipt(s.plan.nonce);return r is not None and (r.plan.owner_plan,r.receipt_sha,r.native_file,r.committed_tick)==(s.plan,s.receipt,s.native_file,s.settled_tick)
  self.host.independently_durable_lane_commit=durable
  r=next(r for r in RULES.values() if r.family=="F028" and "common_only"in r.recipe);s=self.scope(50,1)
  d=dict(recipe=r.recipe,item=r.item,family=r.family,species=r.species,realm=r.realm,profession=r.profession,grade=r.grade,outputSlot=35,serial=self.serial,specimen=U(251),profileSha=H(23),profileRevision=4,characterLevel=3,rank=1,paidPractice=0,before=H(24),after=H(25),recipeIndex=RECIPES,debits=[dict(slot=i,key=k,grade=q,before=n,after=0)for i,(k,q,n)in enumerate(r.debits)])
  o=dict(schema=SCHEMA,scope=s,lane="SIGNATURE_CRAFT",appearance=APPEARANCE,loadedVisualProfile=H(30),titleFingerprint=self.fp,craft=d)
  g=parse_plan(canonical(o));p=g.owner_plan
  with self.assertRaises(Refused):parse_plan(canonical(dict(o,craft=dict(d,debits=[dict(d["debits"][0],before=11),*d["debits"][1:]]))))
  self.common.reserve(p,self.tag(p),p.observed);sig.reserve(g.raw);self.common.start(p,self.tag(p),p.observed+1)
  body=dict(o,nativeFileSha=H(700),committedTick=p.observed+3);raw=canonical(body);tag=mac(key,(SCHEMA+"\0").encode()+raw,"sha256")
  self.host.independently_durable_signature_receipt=lambda r,tag:False
  with self.assertRaises(Refused):sig.commit_native(raw,tag)
  self.host.independently_durable_signature_receipt=lambda r,tag:True
  settled=sig.commit_native(raw,tag);self.assertIsNone(self.local.settled_title(self.serial));self.settle(settled)
  title=self.local.settled_title(self.serial);self.assertEqual((title[1],title[4],title[6],title[7]),(r.item,APPEARANCE,"feet",4));self.assertEqual(sig.commit_native(raw,tag),settled)
  # Exact current equipment operation uses original GEAR move wire but distinct signature genesis.
  native_move=json.loads(self.move(nonce=51,rev=2,slot="FEET"));native_move["loadedVisualProfile"]=H(30);g2=self.start(canonical(native_move));self.settle(self.local.commit_native(*self.receipt(g2,H(701))))
  self.assertEqual(self.local.settled_binding(self.owner,"FEET")[:3],(self.serial,1,self.fp))
  actual=[dict(serial=self.serial,epoch=1,fingerprint=self.fp)]
  proof=sign_reconnect(self.local,self.owner,self.session,g2.owner_plan.observed+4,2,H(810),H(811),g2.owner_plan.intent,actual,b"C"*32)
  self.assertEqual(json.loads(proof.raw)["bindings"][0]["slot"],"FEET")
  self.local.close();self.local=self.open();self.host.local=self.local;self.assertIsNone(self.local.settled_title(self.serial))
  sig=CorrectedSignatureJournal(self.local,source,key,self.host)
  self.assertEqual(self.local.settled_binding(self.owner,"FEET")[:3],(self.serial,1,self.fp))
  self.assertEqual(self.local.settled_title(self.serial),title)
  # Existing signature cannot be reissued as ordinary on another nonce.
  g3=parse_plan(canonical(o));self.assertEqual(g3.serial,self.serial)
  from corrected_gear_journal import parse_plan as parse_basic
  b=parse_basic(self.craft(nonce=54,rev=3));self.common.reserve(b.owner_plan,self.tag(b.owner_plan),b.owner_plan.observed)
  with self.assertRaises(Refused):self.local.reserve(b.raw)
if __name__=="__main__":unittest.main()
