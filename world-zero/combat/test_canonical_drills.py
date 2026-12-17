from pathlib import Path
import os,unittest
from canonical_drills import *
class Drills(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  b=Path(os.environ['ORIGINS_HUNTS'])
  cls.blocks=verify(b/'Frostpine-Hollow-Proof.json',b/'Frostpine-Hollow-Sparse-Job.json')
  cls.files=build(cls.blocks)
 def f(self,p):return self.files[f'data/{NS}/function/{p}.mcfunction']
 def test_authored_aim_and_clearance(self):
  s=trace(self.blocks)
  self.assertIn(len(s),range(14,25))
  for i in range(len(s)):
   walls={**self.blocks,s[i]:'stone'}
   self.assertFalse(trace(walls))
  self.assertFalse(trace(self.blocks,max_steps=13))
 def test_legacy_balance_unchanged(self):
  for n,name,cd,*_ in DRILLS:
   f=self.f(f'role/{n}')
   self.assertIn(name,f);self.assertIn('owad_cool '+str(cd),f)
   self.assertLess(f.index('bound_cast'),f.index('owad_cool'))
  for key,val in [('role/1','resistance 2 0'),('role/2','speed 2 0'),
                  ('role/5','regeneration 3 0'),('role/6','absorption 4 0')]:
   self.assertIn(val,self.f(key))
 def test_no_production_damage_or_rewards(self):
  text=''.join(self.files.values())
  for term in ('owzc_xp','spawnpokemon','give @a','cobblemon:pokemon','summon','loot give','kill @'):
   self.assertNotIn(term,text)
  self.assertIn('owad.frostpine_dummy',self.f('impact'))
  self.assertIn('DeathLootTable:"minecraft:empty"',self.f('impact'))
  self.assertIn('x=-1294.5,y=105,z=-446.5,distance=..0.85',self.f('impact'))
  self.assertIn('store success score @s owad_hit',self.f('impact'))
  self.assertLess(self.f('impact').index('owad_valid matches 1'),self.f('impact').index(' run damage'))
 def test_authority_and_no_stale_casts(self):
  for k in ('operator/arm','world'):
   f=self.f(k)
   for gate in ('owzw_on matches 1..','owpa_gate matches 1','owca_gate matches 1','owzs_stage matches 2'):
    self.assertIn(gate,f)
  self.assertIn('owad_gate 0',self.f('load'))
  self.assertIn('class:eligible/starter_slot_1',self.f('session'))
  self.assertIn('owz_realm=1',self.f('session'))
  self.assertIn('dimension minecraft:overworld',self.f('session'))
  self.assertIn('function origins_canonical_drills:clear',self.f('tick'))
  self.assertNotIn('@a',self.f('impact'))
 def test_baked_mode_real_witness_not_fake_install(self):
  checks=witnesses(self.blocks)
  self.assertGreaterEqual(len(checks),72)
  fn=self.f('geometry/witness')
  for (x,y,z),block in checks.items():
   self.assertIn(f'unless loaded {x} {y} {z}',fn)
   self.assertIn(f'unless block {x} {y} {z} minecraft:{block}',fn)
  self.assertIn('in minecraft:overworld unless function origins_canonical_drills:geometry/witness',
                self.f('operator/arm_baked'))
  self.assertIn('owad_gate matches 1 unless function origins_canonical_drills:geometry/witness',
                self.f('cast'))
  self.assertNotIn('set #frostpine_hollow owzs_stage', ''.join(self.files.values()))
  self.assertIn('#baked owad_gate 0',self.f('load'))
  self.assertIn('#baked owad_gate 0',self.f('operator/disarm'))
  self.assertIn('owzw_on matches 1..',self.f('operator/arm_baked'))
 def test_feedback_is_based_on_success_without_xp(self):
  for k in ('role/1','role/5','role/6'):
   self.assertIn('store success score @s owad_valid run effect give @s',self.f(k))
  for k in ('role/1','role/2','role/3','role/4'):
   self.assertIn('owad_hit matches 1 run scoreboard players add @s owad_outcome 1',self.f(k))
  self.assertIn('owad_outcome matches 0',self.f('feedback'))
  self.assertIn('owad_outcome matches 1',self.f('feedback'))
  self.assertIn('owad_outcome matches 2',self.f('feedback'))
  self.assertIn('owad_outcome matches 3',self.f('feedback'))
  self.assertIn('owad_use matches 2 run function origins_canonical_drills:status',self.f('player'))
if __name__=='__main__':unittest.main()
