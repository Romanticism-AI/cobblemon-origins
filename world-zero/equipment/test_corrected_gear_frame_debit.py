"""Mixed-grade companion journal regressions; synthetic signed native fixtures, not gameplay."""
import json,os,unittest
from pathlib import Path
from hmac import digest as mac
from test_corrected_gear_journal import Journal,H
from corrected_owner_fence import Refused,canonical
from corrected_gear_journal import CorrectedGearJournal,FRAME_SCHEMA,RECIPES,h

class FrameDebit(Journal):
 def test_mixed_debit_atomic_same_file_and_reopen(self):
  recipe_index=Path(os.environ.get("ORIGINS_BASIC_CRAFT_INDEX",str(Path(__file__).parent/"stage33_basic_craft_native_index.json"))).read_bytes()
  def open_frame():
   j=CorrectedGearJournal(self.dir/"local.sqlite",self.common,self.runtime,self.index,self.receipt_key,self.host,recipe_index)
   self.addCleanup(j.close);return j
  self.local.close();self.local=open_frame();self.host.local=self.local
  craft=json.loads(self.craft());craft["craft"]["item"]="origins_equipment:articuno/frostpine_quilted_vest"
  g=self.start(canonical(craft));raw,tag=self.receipt(g,H(2001))
  body=dict(schema=FRAME_SCHEMA,planSha=g.owner_plan.intent,gearReceiptSha=h(raw),nativeFileSha=H(2001),committedTick=g.owner_plan.observed+3,recipeIndex=RECIPES,item=craft["craft"]["item"],realm="Articuno",frame="frostpine_timber",frameCount=2,q1=0,q2=1,q3=1,common="origins:drop_f002_soft_down",commonCount=3)
  def sign(o):
   b=canonical(o);return b,mac(self.receipt_key,(FRAME_SCHEMA+"\0").encode()+b,"sha256")
  with self.assertRaises(Refused):self.local.commit_native(raw,tag)
  for changed in (dict(body,q1=1,q2=0),dict(body,q2=-1,q3=3),dict(body,q3=2),dict(body,nativeFileSha=H(2002)),dict(body,commonCount=4),dict(body,gearReceiptSha=H(4))):
   with self.assertRaises(Refused):self.local.commit_native(raw,tag,*sign(changed))
  self.assertIsNone(self.local.local_receipt(g.owner_plan.nonce))
  # Q3-only debit is legal at rank2: output grade is capped by earned rank, not inferred from consumed grade.
  from corrected_gear_journal import parse_frame_debit,parse_receipt
  high_only=dict(body,q2=0,q3=2)
  self.assertEqual(parse_frame_debit(*sign(high_only),self.receipt_key,parse_receipt(raw,tag,self.receipt_key),self.local.frame_recipes),high_only)
  fr,ft=sign(body);s=self.local.commit_native(raw,tag,fr,ft);self.assertIsNone(self.local.settled_frame_debit(g.owner_plan.nonce));self.settle(s)
  self.assertEqual(self.local.settled_frame_debit(g.owner_plan.nonce),body)
  self.assertEqual(self.local.commit_native(raw,tag,fr,ft),s)
  # Authentic alternate distribution differs from the locally committed receipt; no overwrite.
  with self.assertRaises(Refused):self.local.commit_native(raw,tag,*sign(dict(body,q2=2,q3=0)))
  self.local.close()
  with self.assertRaises(Refused):CorrectedGearJournal(self.dir/"local.sqlite",self.common,self.runtime,self.index,self.receipt_key,self.host)
  self.local=open_frame();self.host.local=self.local
  self.assertEqual(self.local.settled_frame_debit(g.owner_plan.nonce),body)
  self.local.db.execute("UPDATE corrected_gear_frame_debit_v1 SET tag=? WHERE nonce=?",(b"x"*32,g.owner_plan.nonce))
  with self.assertRaises(Refused):self.local.settled_frame_debit(g.owner_plan.nonce)

if __name__=="__main__":unittest.main()
