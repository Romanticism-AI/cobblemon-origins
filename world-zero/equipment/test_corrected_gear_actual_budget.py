"""Exercise actual gear control and request validation against existing exact
detached native starter/repair harvested material SQLite fixture. No new award.
"""
import os,json,unittest,subprocess
from pathlib import Path
from uuid import UUID
from unittest.mock import patch
from hashlib import sha256
from hmac import digest
from corrected_owner_fence import canonical,Refused
from corrected_gear_journal import CorrectedGearJournal
from corrected_gear_profession_progress import CorrectedBasicGearContribution
from corrected_gear_read_control import CorrectedGearReadControl,PROFILE,tag
from corrected_starter_material_budget import MaterialBudget
from corrected_ordinary_gear_worker import CorrectedOrdinaryGearWorker,REQUEST
import test_corrected_starter_service_acquisition as existing_fixture
from workshop_native_cas import Snapshot,Progress

class EarnedBudget(unittest.TestCase):
 @unittest.skipUnless(os.getenv('ORIGINS_CORRECTED_STARTER_KIT_GOLDEN'),'exact native starter fixture required')
 def test_actual_earned_frame_control(self):
  original=MaterialBudget.exact_frame;done=[];case=self
  def probe(budget,owner,key,q1,q2,q3):
   answer=original(budget,owner,key,q1,q2,q3)
   if done or (key,q1,q2,q3)!=('frostpine_timber',0,0,3):return answer
   done.append(True);common=budget.shared;workshop=budget.w;root=Path(__file__).parent;db=Path(workshop.db.execute('PRAGMA database_list').fetchone()[2]).parent
   gear=CorrectedGearJournal(db/'gear-credit-control.sqlite',common,'a'*64,(root/'stage33_basic_native_index.json').read_bytes(),b'G'*32,common.host,(root/'stage33_basic_craft_native_index.json').read_bytes())
   old=workshop.basic_bridge;workshop.basic_bridge=CorrectedBasicGearContribution(gear,(root/'stage33_basic_craft_native_index.json').read_bytes());fresh=workshop.current(owner)is None
   row=common.db.execute("SELECT plan,revision FROM owner_operation WHERE owner=? AND state='settled' ORDER BY revision DESC LIMIT 1",(owner,)).fetchone();p=json.loads(row[0]);session=p['session'];now=common.db.execute("SELECT tick FROM owner_head WHERE owner=?",(owner,)).fetchone()[0]+1
   try:
    if fresh:
     class Enrollment:
      def snapshot(self,*_):return Snapshot(owner,common.world,session,0,None,0,(None,)*41,Progress((0,)*3,(0,)*9,(0,)*3,()))
      def corrected_fresh_workshop_enrollment(self,*_):return True
     workshop.enroll(Enrollment(),owner)
    c=CorrectedGearReadControl(gear,str(UUID(int=98765)),b'j'*32,b'f'*32,b'p'*32,b'r'*32,(root/'corrected_woodland_gear_role_policy.json').read_bytes(),explicit=True,workshop=workshop,budget=budget)
    raw=canonical(dict(schema=PROFILE,scope=c.scope,boot=c.boot,owner=owner,session=session,observed=now,profileRevision=1,nativeProfileSha='b'*64,scopeSha='c'*64,role=2,level=3,xp=0,originOnly=True,phase='PAID'))
    frame=c.issue(raw,tag(b'j'*32,PROFILE,raw),now);economy=json.loads(frame.raw)['economy'];case.assertEqual(economy['credits']['frostpine_timber'],[0,0,3]);case.assertEqual(economy['levels'],[1,1,1]);case.assertEqual(economy['evidence'],budget.ledger(owner)[1])
    cp=os.getenv('ORIGINS_GEAR_WIRE_CP')
    if cp:
     (db/'gear-economy.raw').write_bytes(frame.raw);(db/'gear-economy.tag').write_bytes(frame.tag);subprocess.run(['java','-cp',cp,'origins.equipment.CorrectedGearEconomyFrameTest',str(db/'gear-economy.raw'),str(db/'gear-economy.tag')],check=True)
    # Actual control cannot advertise a nonexistent Q1/over-cap frame;
    # actual MaterialBudget rejects before owner reservation.
    for a,b,cnt in ((1,0,0),(0,0,4)):
     with case.assertRaises(Refused):original(budget,owner,key,a,b,cnt)
   finally:
    if fresh:workshop.db.execute('DELETE FROM owners WHERE owner=?',(owner,))
    workshop.basic_bridge=old;gear.close()
   return answer
  with patch.object(MaterialBudget,'exact_frame',probe):existing_fixture.Test('test_issue_three_harvests_kit_and_one_paid_native_service_join').test_issue_three_harvests_kit_and_one_paid_native_service_join()
  self.assertEqual(done,[True])
