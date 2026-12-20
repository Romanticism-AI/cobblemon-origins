from hashlib import sha256
from io import BytesIO
import re
import unittest
from wildlife_bridge import _emit,build,check,export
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
 def test_warning_requires_continuous_visibility_without_harm(self):
  for behavior in ('defensive','aggressive'):
   z=_emit(dict(p,species='swinub',behavior=behavior),{'backend':'native'},(30,66,50,86,40,81,76,'stone'),warning_only=True)
   actor=cmd(z,'player')
   probe='unless function origins_wild:visible run return run function origins_wild:forget'
   self.assertLess(actor.index(probe),actor.index('owzw_warn 1'))
   self.assertLess(actor.index('owzw_warn 1'),actor.index('Wildlife warning'))
   self.assertLess(actor.index('Wildlife warning'),actor.index('owzw_warn matches 40..'))
   self.assertNotIn('owzw_prov',cmd(z,'forget'))
   visible=cmd(z,'visible')
   self.assertIn('owzw_steps 10',visible)
   self.assertIn('anchored eyes facing entity',visible)
   self.assertIn('feet positioned ^ ^ ^0.5 anchored feet',visible)
   self.assertNotIn('owzw_harm',''.join(cmd(z,k) for k in ('visible','ray_visible','paired_visible')))
   ray=cmd(z,'ray_visible')
   self.assertLess(ray.index('unless loaded'),ray.index('unless block'))
   self.assertLess(ray.index('unless block'),ray.index('if entity'))
   self.assertIn('owzw_steps matches 1..',ray)
   self.assertTrue(ray.endswith('return 0\n'))
   paired=cmd(z,'paired_visible')
   for i in range(4):
    self.assertIn(f'unless score @s owzw_u{i} = @s owzw_c{i} run return 0',paired)
   self.assertIn('BattleId run return 0',paired)
   self.assertTrue(paired.endswith('return 1\n'))
   self.assertNotIn('damage @s',str(z))
  passive=build(c,dict(p,behavior='passive'),s,g,sha)
  self.assertNotIn(F+'visible.mcfunction',passive)
 def test_dead_specimen_cannot_warn_apply_pressure_or_return_to_anchor(self):
  for backend in ('mock','native'):
   z=_emit(dict(p,species='swinub'),{'backend':backend},(30,66,50,86,40,81,76,'stone'))
   self.assertIn('nbt={DeathTime:0s}',cmd(z,'alive'))
   self.assertIn('nbt={Health:0.0f}',cmd(z,'alive'))
   for name in ('validate_entity','leash','return_to_anchor',*(('tag_new',) if backend=='native' else ())):
    guard=cmd(z,name)
    self.assertIn('nbt={DeathTime:0s}',guard,name)
    self.assertIn('nbt={Health:0.0f}',guard,name)
    for action in ('run return run function origins_wild:leash','tp @s','tag @s add owzw.'):
     if action in guard:
      self.assertLess(guard.index('Health:0.0f'),guard.index(action),name)
   target=cmd(z,'target_alive')
   self.assertIn('tag=owzw.valid,distance=..0.65,sort=nearest,limit=1',target)
   self.assertIn('run return run function origins_wild:alive',target)
   self.assertTrue(target.endswith('return 0\n'))
   for name in ('paired_visible','paired_pulse'):
    guarded=cmd(z,name)
    self.assertTrue(guarded.startswith('execute unless function origins_wild:target_alive run return 0\n'))
    self.assertIn('UUID[3]',guarded)
 def test_defensive_advancement_cannot_bind_a_nearby_bystander_for_a_distant_hit(self):
  import json
  data=build(c,p,s,g,sha)
  event=json.loads(data['data/origins_wild/advancement/provoke.json'])
  victim=event['criteria']['near_attack']['conditions']['entity']
  self.assertEqual(victim['distance'],{'absolute':{'max':4}})
  self.assertIn('DeathTime:0s',victim['nbt'])
  reward=cmd(data,'provoke')
  self.assertLess(reward.index('Health:0.0f'),reward.index('function origins_wild:pair_target'))
  self.assertLess(reward.index('unless function origins_wild:pair_target run return 0'),
                  reward.index('set @s owzw_prov 100'))
  self.assertTrue(cmd(data,'pair_target').endswith('return 1\n'))
 def test_occlusion_clear_and_reacquire_contract(self):
  # Exercise the emitted warning/ray subset with deterministic cell and
  # UUID inputs; this is not Minecraft physics or Cobblemon client testing.
  pack=build(c,p,s,g,sha)
  actor=cmd(pack,'player')
  ray=cmd(pack,'ray_visible')
  reject=cmd(pack,'paired_visible')
  max_steps=int(re.search(r'owzw_steps (\d+)',cmd(pack,'visible'))[1])
  forget=int(re.search(r'owzw_warn (\d+)',cmd(pack,'forget'))[1])
  advance=int(re.search(r'add @s owzw_warn (\d+)',actor)[1])
  lead=int(re.search(r'owzw_warn matches (\d+) run tellraw',actor)[1])
  checked=[int(i) for i in re.findall(r'owzw_u(\d+) = @s owzw_c\d+',reject)]
  self.assertEqual(checked,[0,1,2,3])
  self.assertIn('unless function origins_wild:visible run return run function origins_wild:forget',actor)
  self.assertIn('remove @s owzw_prov 1',actor)
  self.assertIn('unless loaded ~ ~ ~ run return 0',ray)
  self.assertIn('unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',ray)
  self.assertNotIn('owzw_prov',cmd(pack,'forget'))
  def step(warn, provocation, cells, owned, candidate):
   visible=False
   for cell in cells[:max_steps]:
    if cell not in ('air','cave_air','target'):break
    if cell=='target':
     visible=all(owned[i]==candidate[i] for i in checked)
     break
   return (warn+advance if visible else forget,provocation-1)
  wall=['air','stone','target']; clear=['air','cave_air','target']
  owner=(11,22,33,44); nearby=(11,22,33,45)
  self.assertEqual(step(0,100,wall,owner,owner),(0,99))
  self.assertEqual(step(0,99,wall,owner,owner),(0,98))
  self.assertEqual(step(0,98,clear,owner,owner),(lead,97))
  self.assertEqual(step(25,97,wall,owner,owner),(0,96))
  self.assertEqual(step(0,96,clear,owner,nearby),(0,95))
  self.assertEqual(step(0,95,['air','unloaded','target'],owner,owner),(0,94))
  self.assertEqual(step(0,94,['air']*max_steps+['target'],owner,owner),(0,93))
  self.assertEqual(step(0,93,clear,owner,owner),(lead,92))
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
 def test_spawn_and_leash_require_clear_authored_landing_before_side_effects(self):
  for backend,mob,spawn_action in [('mock','minecraft:husk','summon minecraft:husk'),
                                    ('native','cobblemon:pokemon','function origins_wild:native_spawn')]:
   with self.subTest(backend=backend):
    z=_emit(dict(p,species='swinub'),{'backend':backend},(30,66,50,86,40,81,76,'stone'))
    gate='execute unless function origins_wild:landing_clear run return 0'
    spawn=cmd(z,'spawn')
    self.assertLess(spawn.index(gate),spawn.index('owzw_spawn 900'))
    self.assertLess(spawn.index('owzw_spawn 900'),spawn.index(spawn_action))
    leash=cmd(z,'return_to_anchor')
    self.assertLess(leash.index('nbt={Health:0.0f}'),leash.index(gate))
    self.assertLess(leash.index(gate),leash.index('tp @s ~ ~ ~'))
    self.assertLess(leash.index('tp @s ~ ~ ~'),leash.index('tag @s add owzw.valid'))
    self.assertIn('positioned 40.5 81 76.5 run function origins_wild:return_to_anchor',cmd(z,'leash'))
    self.assertIn('positioned 40.5 81 76.5 run function origins_wild:spawn',cmd(z,'tick_world'))
    entry=cmd(z,'landing_clear')
    visitor='@a[gamemode=!spectator,nbt={DeathTime:0s},nbt=!{Health:0.0f},distance=..2]'
    self.assertIn(f'execute if entity {visitor} run return 0',entry)
    self.assertIn(f'execute if entity @e[type={mob},distance=..2] run return 0',entry)
    self.assertNotIn('owzw.opt_in',entry)
    self.assertTrue(entry.startswith('execute unless loaded ~ ~ ~ run return 0\n'))
    self.assertIn('unless block ~ ~-1 ~ minecraft:stone run return 0',entry)
    self.assertTrue(entry.endswith('return 1\n'))
 def test_historical_vanilla_pack_is_pinned_without_new_landing_behavior(self):
  out=BytesIO()
  z=build(c,p,s,g,sha,historical_replay=True)
  self.assertNotIn(F+'landing_clear.mcfunction',z)
  export(z,out)
  self.assertEqual(sha256(out.getvalue()).hexdigest(),
                   '93851c718a8b226d23c4f948423386b9f1bcba8949b7501ed72c14c978e3ae60')
 def test_corporeal_demand_precedes_spawn_cooldown(self):
  for backend in ('mock','native'):
   for mode in ('defensive','aggressive','passive'):
    with self.subTest(backend=backend,mode=mode):
     z=_emit(dict(p,species='swinub',behavior=mode),{'backend':backend},(30,66,50,86,40,81,76,'stone'))
     demand=next(x for x in cmd(z,'tick_world').splitlines() if x.endswith('function origins_wild:spawn'))
     selector=demand.split(' unless entity ',1)[0]
     for guard in ('gamemode=adventure','tag=owzw.opt_in','owz_realm=1','owz_entry_safe=..0',
                   'nbt={DeathTime:0s}','nbt=!{Health:0.0f}'):
      self.assertIn(guard,selector)
     self.assertIn('if score #private owzw_spawn matches 0',demand)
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
