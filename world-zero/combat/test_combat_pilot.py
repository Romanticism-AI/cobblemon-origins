"""Compile the exact module against a synthetic dry arena; no Minecraft certification."""
import unittest
from combat_pilot import build
t=dict(width=145,depth=320,terrain=[[(75,'stone',None)]*145 for _ in range(320)],blocks=[],realms={'articuno':{'status':'built','anchor':[158,112,116]}})
s=dict(backend='vanilla_training',family='F004',bounds=[110,70,299,130,81,314],foe=[120,76,306],desk=[164,112,126])
c={'registry':[dict(id='F004',species='Pidgey',**{'class':'Hunter'},approval='user_approved',realms=['Articuno'])],
   'approvedNotes':['F004: Keen Eye; Quick Attack.']}
F='data/origins_zero/function/combat/'
class Guard(unittest.TestCase):
 def test_compiles(self):
  z=build(t,s,c)
  def fn(k):return z[F+k+'.mcfunction']
  self.assertIn('owz_state matches 2 in minecraft:overworld',fn('tick'))
  self.assertIn('owz_entry_safe=..0',fn('spawn')+fn('resolve'))
  self.assertIn('owzc_at 5',fn('queue'))
  self.assertIn('owzc_steps 16',fn('resolve'))
  self.assertIn('owzc_cd 160',fn('resolve'))
  self.assertIn('distance=..0.6',fn('step'))
  self.assertNotIn('limit=',fn('step'))
  self.assertEqual(1,fn('resolve').count('run damage'))
  self.assertIn('owzc_reward matches 0',fn('reward'))
  self.assertIn('owzc_level 3',fn('victory'))
  v=fn('victory')
  self.assertLess(v.index('#field owzc_epoch > #claimed'),v.index('#claimed owzc_epoch = #field'))
  self.assertLess(v.index('#claimed owzc_epoch = #field'),v.index('add @s owzc_xp 1'))
  self.assertIn('minecraft:overworld',z['data/origins_zero/advancement/combat/watcher.json'])
  self.assertNotIn('owz_realm set',str(z))
  self.assertNotIn('data/origins_zero/function/tick.mcfunction',z)
  self.assertNotIn('keen_eye',str(z))
 def test_explicit_native_adapter(self):
  extra=dict(c,registry=c['registry']+[{'id':'F028','species':'Swinub','realms':['Articuno']}])
  z=build(t,dict(s,backend='cobblemon_experimental',species='swinub'),extra,allow_native=True)
  self.assertIn('$spawnpokemon $(species) level=3 uncatchable',z[F+'native_spawn.mcfunction'])
  self.assertNotIn('PokemonOriginalTrainerType:"NONE"', z[F+'spawn.mcfunction'])
  self.assertIn('unless data entity @s PokemonOwnerId',z[F+'spawn.mcfunction'])
  self.assertIn('unless score #new owzc_aux matches 1',z[F+'spawn.mcfunction'])
  self.assertNotIn('summon minecraft:stray',str(z))
  self.assertIn('cobblemon:pokemon',z['data/origins_zero/advancement/combat/watcher.json'])
 def test_no_native_by_default(self):
  with self.assertRaises(ValueError):build(t,dict(s,backend='cobblemon_experimental',species='swinub'),c)
 def test_stops_if_hazard(self):
  with self.assertRaises(AssertionError):build(dict(t,blocks=[[120,75,306,'lava']]),s,c)
 def test_no_unapproved_pact(self):
  with self.assertRaises(AssertionError):build(t,dict(s,family='F005'),c)
 def test_sanctuary_area_rejected(self):
  with self.assertRaises(AssertionError):build(t,dict(s,bounds=[110,76,119,130,81,134],foe=[120,76,126]),c)
if __name__=='__main__':unittest.main()
