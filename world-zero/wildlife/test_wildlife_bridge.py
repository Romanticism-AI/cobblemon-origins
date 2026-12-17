import unittest
from wildlife_bridge import build,check
F='data/origins_wild/function/'
sha='ab'*32
c={'registry':[dict(id='F001',species='Geodude',realms=['Articuno'])]}
p=dict(family='F001',species='geodude',level=2,realm='Articuno',behavior='defensive',medium='land',local_anchor=[40,81,76])
g=dict(width=125,depth=120,blocks=[],realms={'articuno':{'status':'built','anchor':[10,80,10]}},
       terrain=[[[80,'stone',None] for x in range(125)] for z in range(120)])
s=dict(private_only=True,realm='Articuno',dimension='minecraft:overworld',terrain_sha256=sha,backend='mock',
       world_box=[30,66,50,86],protected_boxes=[[8,8,12,12]],anchor=[40,81,76],authored_local_anchor=[40,81,76],world_mapping='verified_identity')
def cmd(z,name):return z[F+name+'.mcfunction']
class Native(unittest.TestCase):
 def test_bad_activation(self):
  for bad in [dict(s,private_only=False),dict(s,terrain_sha256='0'*64),dict(s,world_mapping='guessed'),
              dict(s,protected_boxes=[[30,66,50,86]]),dict(s,protected_boxes=[[15,8,18,12]])]:
   with self.assertRaises(ValueError):build(c,p,bad,g,sha)
 def test_bad_ground_and_water(self):
  with self.assertRaises(ValueError):build(c,p,s,dict(g,blocks=[[40,80,76,'lava']]),sha)
  with self.assertRaises(ValueError):build(c,dict(p,medium='water'),s,g,sha)
 def test_two_player_warning_contract(self):
  z=build(c,p,s,g,sha)
  self.assertIn('as @a[tag=owzw.opt_in] at @s run function origins_wild:player',cmd(z,'tick_world'))
  for key in ('player','provoke','pressure','ray','reset_player','forget'):
   rec=cmd(z,key)
   self.assertNotIn('@a',rec);self.assertNotIn('@p',rec)
  self.assertIn('unless score @s owzw_seen = #private owzw_seen run function origins_wild:reset_player',cmd(z,'player'))
  self.assertIn('owzw_warn matches 40..',cmd(z,'player'));self.assertIn('owzw_prov matches 1..',cmd(z,'player'))
  self.assertIn('owz_entry_safe=..0',cmd(z,'pressure'));self.assertIn('owzw_harm matches 1',cmd(z,'pressure'))
  self.assertIn('unless loaded',cmd(z,'ray'))
  self.assertIn('damage @s 1',cmd(z,'paired_pulse'))
  self.assertNotIn('set #private owzw_on 1',str(z))
  self.assertIn('unless loaded',cmd(z,'leash'))
 def test_passive_and_aggressive_are_distinct(self):
  passive=build(c,dict(p,behavior='passive'),s,g,sha);self.assertNotIn(F+'pressure.mcfunction',passive)
  aggressive=build(c,dict(p,behavior='aggressive'),s,g,sha)
  self.assertNotIn(F+'provoke.mcfunction',aggressive);self.assertIn(F+'ray.mcfunction',aggressive)
 def test_uuid_isolation_and_resets(self):
  z=build(c,p,s,g,sha)
  pair=cmd(z,'pair_target');pulse=cmd(z,'paired_pulse');actor=cmd(z,'player')
  self.assertIn('unless score @s owzw_steps matches 1',pair)
  for idx in range(4):
   self.assertIn(f'score @s owzw_u{idx}',pair)
   self.assertIn(f'UUID[{idx}] 1',pair)
   self.assertIn(f'unless score @s owzw_u{idx} = @s owzw_c{idx}',pulse)
  self.assertLess(pulse.index('owzw_u3 = @s owzw_c3'),pulse.index('damage @s'))
  self.assertNotIn('@a',pair+pulse)
  self.assertIn('owzw_death deathCount',cmd(z,'load'))
  self.assertIn('add #private owzw_epoch 1',cmd(z,'load'))
  self.assertIn('owzw_death matches 1..',actor)
  self.assertIn('unless dimension minecraft:overworld',actor)
  self.assertIn('unless score @s owzw_local = #private owzw_epoch',actor)
  self.assertIn('owzw_pair 0',cmd(z,'reset_player'))
 def test_two_actor_uuid_replay(self):
  z=build(c,p,s,g,sha);pulse=cmd(z,'paired_pulse')
  import re
  gates=re.findall(r'unless score @s owzw_u(\d) = @s owzw_c(\d)',pulse)
  def permits(player,candidate):
   return all(player[int(a)]==candidate[int(b)] for a,b in gates)
  alice=(11,22,33,44);bob=(11,22,33,45)
  self.assertTrue(permits(alice,alice));self.assertTrue(permits(bob,bob))
  self.assertFalse(permits(alice,bob));self.assertFalse(permits(bob,alice))
  for i in range(4):
   other=list(alice);other[i]+=1
   self.assertFalse(permits(alice,other))
 def test_native_fail_closed(self):
  with self.assertRaises(ValueError):build(c,p,dict(s,backend='native'),g,sha)
  private=dict(s,backend='native',native_console_proof='cobblemon-1.8.4-swinub-nbt-only')
  with self.assertRaises(ValueError):build(c,p,private,g,sha)
  c2={'registry':[dict(id='F028',species='Swinub',realms=['Articuno'])]}
  z=build(c2,dict(p,family='F028',species='swinub',level=3),private,g,sha)
  for name in ('validate_entity','leash','return_to_anchor','paired_pulse'):
   self.assertIn('BattleId',cmd(z,name))
  self.assertIn('$spawnpokemon $(species) level=3 uncatchable',cmd(z,'native_spawn'))
  self.assertIn('#new owzw_spawn matches 1',cmd(z,'spawn'))
  self.assertIn('PokemonOwnerId',cmd(z,'tag_new'));self.assertIn('PokemonOwnerId',cmd(z,'leash'))
  self.assertIn('Species:"cobblemon:swinub"',cmd(z,'spawn'))
  self.assertNotIn('PokemonOriginalTrainerType:"NONE"',str(z))
if __name__=='__main__':unittest.main()

