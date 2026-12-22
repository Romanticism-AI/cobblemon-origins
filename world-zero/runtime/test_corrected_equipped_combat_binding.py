import unittest,sys
from pathlib import Path
from uuid import UUID
from hmac import digest,compare_digest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'equipment'))
from test_corrected_gear_journal import Journal,U,H
from corrected_equipped_combat_binding import CorrectedEquippedCombatAuthority,DOMAIN,canonical
from corrected_owner_fence import Refused,WOODLAND,GEOMETRY,PACKSET
class Test(Journal):
 def test_corrected_role_binding(self):
  g=self.start(self.craft());raw,tag=self.receipt(g,H(100));s=self.local.commit_native(raw,tag);self.settle(s)
  self.other(2);g=self.start(self.move());raw,tag=self.receipt(g,H(101));s=self.local.commit_native(raw,tag)
  self.host.independently_verified_current_corrected_profile=lambda profile,t:True
  self.host.independently_verified_current_corrected_equipment=lambda *args:True
  authority=CorrectedEquippedCombatAuthority(self.local,Path(__file__).resolve().parents[1]/'equipment/corrected_woodland_gear_role_policy.json',b'Q'*32,self.host)
  scope=dict(deployment=UUID(self.deployment).hex,world=UUID(self.world).hex,stage=WOODLAND,archive=GEOMETRY[WOODLAND],packset=PACKSET,policy=H(90),geometryBasis=H(91),pairSelection=H(92),soloSelection=H(93))
  profile=dict(actor=UUID(self.owner).hex,session=UUID(self.session).hex,observed=s.settled_tick+1,nativeProfileSha=H(98),profileRevision=1,scope=scope,role=6,characterLevel=3,phase='DUNGEON_REWARD')
  with self.assertRaises(Refused):authority.sign(profile,self.owner,self.session,'RING_1',self.serial,self.fp,profile['observed'])
  self.settle(s);result,seal=authority.sign(profile,self.owner,self.session,'RING_1',self.serial,self.fp,profile['observed'])
  self.assertEqual(result['role'],6);self.assertTrue(compare_digest(seal,digest(b'Q'*32,DOMAIN+canonical(result),'sha256')))
  with self.assertRaises(Refused):authority.sign(profile,self.owner,self.session,'RING_1',self.serial,H(999),profile['observed'])
  self.host.independently_verified_current_corrected_profile=lambda profile,t:False
  with self.assertRaises(Refused):authority.sign(profile,self.owner,self.session,'RING_1',self.serial,self.fp,profile['observed'])
  self.host.independently_verified_current_corrected_profile=lambda profile,t:True
  g=self.start(self.move(nonce=12,rev=4,equip=False));raw,tag=self.receipt(g,H(102));s=self.local.commit_native(raw,tag);self.settle(s)
  with self.assertRaises(Refused):authority.sign(profile,self.owner,self.session,'RING_1',self.serial,self.fp,profile['observed'])
if __name__=='__main__':unittest.main()
