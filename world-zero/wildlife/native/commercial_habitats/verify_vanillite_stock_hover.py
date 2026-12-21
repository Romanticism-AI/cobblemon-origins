"""Released Vanillite grounded spawn policy and independent natural hover evidence, not a game test."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from argparse import ArgumentParser
import json,subprocess,re
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
def verify(mod,geometry):
 if sha256(mod.read_bytes()).hexdigest()!=MOD:raise ValueError('wrong released Cobblemon')
 v=next(s for s in json.loads(geometry.read_bytes())['sites'] if s['family']=='F030')
 with ZipFile(mod) as z:
  raw=z.read('data/cobblemon/spawn_pool_world/0582_vanillite.json')
  pool=json.loads(raw);species=json.loads(z.read('data/cobblemon/species/generation5/vanillite.json'));move=species['behaviour']['moving']
  if len(pool['spawns'])!=3 or any(r['spawnablePositionType']!='grounded' or r['pokemon']!='vanillite' for r in pool['spawns']) or not(move['fly']['canFly'] and not move['walk']['canWalk']):raise ValueError('released stock spawn/hover policy changed')
 # Exact released native ABI: capability reads the form and the actual
 # flying getter reads a behavior flag, not a fabricated capability.
 text=subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(mod),'com.cobblemon.mod.common.entity.pokemon.PokemonEntity'],text=True)
 def method(name):
  m=re.search(r'public boolean '+name+r'\(\);\n(.*?)(?=\n  (?:public|private|protected) |\Z)',text,re.S)
  if not m:raise ValueError('missing native '+name)
  return m.group(1)
 if 'PokemonBehaviourFlag.FLYING' not in method('isFlying') or 'getBehaviourFlag' not in method('isFlying') or 'getCanFly' not in method('canFly') or 'getCanWalk' not in method('canWalk'):raise ValueError('native stock hover flag/capability ABI changed')
 v['stockSpawnPoolSha']=sha256(raw).hexdigest()
 v['stockSpawnContext']='grounded'
 v['stockHoverReadback']='isFlying behaviour flag + canFly + !canWalk + ungrounded bounded Y'
 return v
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('mod',type=Path);p.add_argument('geometry',type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),indent=2))
