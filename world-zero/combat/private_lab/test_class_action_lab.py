import unittest
from class_action_lab import compile_lab,ACTIONS,CLASS_IDS
manifest={'dimension':'minecraft:overworld','origin':[1200,120,1200],'private_only':True}
F='data/origins_class_lab/function/'
class TestLab(unittest.TestCase):
 def setUp(self):self.records=compile_lab(manifest)
 def code(self,x):return self.records[F+x+'.mcfunction']
 def test_requires_private_arm_and_compatible_platform(self):
  self.assertIn('unless score #private owzca_on matches 1',self.code('tick'))
  self.assertIn('owz_state matches 2',self.code('tick'))
  self.assertIn('owz_entry_safe=..0',self.code('tick'))
  self.assertIn('owzp_class=1..6',self.code('tick'))
  self.assertIn('owzp_lv=1..',self.code('tick'))
  self.assertNotIn('set #private owzca_on 1',self.code('load')+self.code('tick'))
  self.assertEqual(self.code('load').count('#private owzca_on 0'),1)
 def test_only_supported_fixture_actions(self):
  for role,num in CLASS_IDS.items():
   self.assertIn(f'owzp_class matches {num}',self.code('action'))
   rec=self.code('role/'+role.lower())
   self.assertIn('private fixture',rec)
   self.assertIn(f' @s owzca_cd {ACTIONS[role][1]}',rec)
  self.assertEqual(ACTIONS['Guardian'][2],'fixture_only')
 def test_walls_reach_and_clearance(self):
  self.assertIn('unless loaded',self.code('trace'))
  self.assertIn('unless block ~ ~ ~ minecraft:air',self.code('trace'))
  self.assertIn('unless block ~ ~1 ~ minecraft:air',self.code('action'))
  self.assertIn('owzca_steps 1',self.code('trace'))
  self.assertIn('owzca_type 13',self.code('role/hunter'))
 def test_two_players_select_only_themselves_and_tagged_husk(self):
  for k in ['player','action','trace','try_hit']+['role/'+r.lower() for r in CLASS_IDS]:
   self.assertNotIn('@a',self.code(k),k)
   self.assertNotIn('@p',self.code(k),k)
  for line in self.code('try_hit').splitlines():
   if ' run damage ' in line:
    self.assertIn('@e[type=minecraft:husk,tag=owzca.dummy,',line)
    self.assertTrue(line.endswith(' by @s'))
  self.assertIn('effect give @s',self.code('role/priest'))
  self.assertIn('add @s owzca_cd 0',self.code('player'))
  self.assertNotIn('summon ',str(self.records))
 def test_runtime_scope_before_role_or_target(self):
  self.assertIn('set #private owzca_on 0',self.code('load'))
  for name in ('load','disarm_private'):
   self.assertIn('reset * owzca_use',self.code(name))
  for name in ('trace','try_hit',*('role/'+r.lower() for r in CLASS_IDS)):
   code=self.code(name)
   for gate in ('unless score #build owz_state matches 2','unless score #private owzca_on matches 1',
     'unless score @s owzca_busy matches 1','unless dimension minecraft:overworld',
     'positioned as @s unless entity','owz_realm=1','owz_entry_safe=..0'):
    self.assertIn(gate,code,name)
  code=self.code('try_hit')
  self.assertIn('if entity @s[x=1214,y=120,z=1214,dx=20,dy=3,dz=20]',code)
  self.assertLess(code.index('unless score @s owzca_safe matches 1'),code.index('run damage'))
  self.assertIn('store success score @s owzca_hit run damage',code)
  self.assertNotIn('set @s owzca_hit 1',code)
 def test_banned_production_scope(self):
  for spec in ({**manifest,'private_only':False},{**manifest,'origin':[120,120,300]},
               {**manifest,'dimension':'minecraft:the_nether'}):
    with self.assertRaises(ValueError):compile_lab(spec)
if __name__=='__main__':unittest.main()

