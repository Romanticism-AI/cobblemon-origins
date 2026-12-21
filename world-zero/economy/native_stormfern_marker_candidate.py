"""Separate OFF six physical herbalist alias markers for three shared Stormfern stock pools.
Does not replace or mount final33; no mutation, XP, stock or placement of physical resource blocks.
"""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import json,re,sys
WORLD=Path(__file__).resolve().parents[1]
for sub in ('platform','continental','qa','fishing'):sys.path.insert(0,str(WORLD/sub))
from compose_final_physical_providers import Actual,h,flat,bundle,FINAL
from iceglass_commercial_miner import need
PACKSET='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
NS='origins_native_stormfern_marker';P='data/origins_canonical_stormfern/function/'
def guard(x):return 'execute unless '+x+' run return 0'
def compile_markers(geometry,packset):
 need(h(geometry)==FINAL[0] and h(packset)==PACKSET,'exact reviewed final 33 source required');world=Actual(geometry);p=flat(packset);src=flat(p['REVIEW_ONLY/ORIGINS-Canonical-Stormfern-OFF.zip']);f={};sites={}
 def put(k,*lines):f[f'data/{NS}/function/{k}.mcfunction']=('\n'.join(lines)+'\n').encode()
 gates=[guard('dimension minecraft:overworld'),*(guard(f'score #armed {k} matches 1') for k in ('owca_gate','owpa_gate','owxt_gate')),guard('score #armed owxsf_gate matches 0'),guard('score #windfold owwf_gate matches 0'),guard('score #native_host owsn_host matches 1')]
 put('load',*(f'scoreboard objectives add owsn_{k} dummy' for k in ('gate','host','state','cue')),'scoreboard players set #armed owsn_gate 0','scoreboard players set #native_host owsn_host 0','execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owsn.node]','return 1')
 put('operator/arm',*gates,'scoreboard players set #armed owsn_gate 1','return 1');put('operator/disarm','scoreboard players set #armed owsn_gate 0','execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owsn.node]','return 1')
 tick=[*(f'execute unless score #armed {k} matches 1 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owsn.node]' for k in ('owca_gate','owpa_gate','owxt_gate','owsn_gate')), 'execute unless score #armed owxsf_gate matches 0 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owsn.node]','execute unless score #windfold owwf_gate matches 0 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owsn.node]','execute unless score #native_host owsn_host matches 1 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owsn.node]',*gates,guard('score #armed owsn_gate matches 1')]
 for site in ('bank','clay','shelf'):
  for origin in (1,2):
   key=('reedlock_' if origin==1 else 'windfold_')+site;pool='stormfern_'+site
   shape=('' if origin==1 else 'windfold/')+'shape/'+site;raw=src[P+shape+'.mcfunction'].decode();states=[(int(x),int(y),int(z),m) for x,y,z,m in re.findall(r'unless block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_]+)',raw)]
   need(len(states)==(7 if origin==1 else 5),'Stormfern shape count')
   for x,y,z,m in states:world.guard(x,y,z,m)
   if origin==1:
    marker=re.search(r'positioned ([\d.-]+) ([\d.-]+) ([\d.-]+) if function origins_canonical_stormfern:shape/'+site+r' .*?run summon minecraft:interaction',src[P+'tick.mcfunction'].decode()).groups();stance=re.search(r'@s\[x=([\d.-]+),y=([\d.-]+),z=([\d.-]+),distance=\.\.([\d.]+)\]',src[P+'node/'+site+'.mcfunction'].decode()).groups()
   else:
    x,y,z,_=next(p for p in states if p[-1]=='minecraft:fern');marker=(str(x+.5),str(y),str(z+.5));stance=re.search(r'@s\[x=([\d.-]+),y=([\d.-]+),z=([\d.-]+),distance=\.\.([\d.]+),',src[P+'windfold/poll/'+site+'.mcfunction'].decode()).groups()
   put('shape/'+key,guard('dimension minecraft:overworld'),*(guard(f'loaded {x} {y} {z}') for x,y,z,_ in states),*(guard(f'block {x} {y} {z} {m}') for x,y,z,m in states),'return 1')
   sites[key]=dict(pool=pool,origin=origin,marker=marker,stance=stance,states=states,source=h(src[P+'finish/'+site+'.mcfunction']))
   at='execute in minecraft:overworld positioned '+' '.join(marker);sel=f'@e[type=minecraft:interaction,tag=owsn.{key},distance=..0.04]'
   tick += [f'{at} unless function {NS}:shape/{key} run kill {sel}',f'{at} unless score #{pool} owsn_state matches 1..2 run kill {sel}',f'{at} if function {NS}:shape/{key} if score #{pool} owsn_state matches 1..2 if entity @a[gamemode=adventure,distance=..14,scores={{owz_realm=2}}] unless entity {sel} run summon minecraft:interaction ~ ~ ~ {{width:0.55f,height:1.25f,response:1b,Tags:["owsn.node","owsn.{key}"]}}',f'{at} if function {NS}:shape/{key} if score #{pool} owsn_state matches 1 run particle minecraft:happy_villager ~ ~0.5 ~ .1 .1 .1 0 1 normal @a[distance=..10]',f'{at} if function {NS}:shape/{key} if score #{pool} owsn_state matches 3 run particle minecraft:smoke ~ ~0.4 ~ .08 .1 .08 0 1 normal @a[distance=..10]',f'{at} if function {NS}:shape/{key} if score #{pool} owsn_state matches 2 if score #{pool} owsn_cue matches 1 run particle minecraft:crit ~ ~0.6 ~ .1 .1 .1 0 1 normal @a[distance=..10]']
 world.z.close();need(len(sites)==6 and len({s['pool'] for s in sites.values()})==3,'alias scope');put('tick',*tick)
 for k in ('load','tick'):f[f'data/minecraft/tags/function/{k}.json']=json.dumps({'values':[NS+':'+k]}).encode()
 f['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'OFF native Stormfern shared alias marker candidate only'}}).encode();f['origins-native-stormfern-marker.json']=json.dumps(dict(schema='origins/native-stormfern-marker-off/1',geometry=FINAL[0],prior33=PACKSET,sites=sites,sharedPools=3,active=False,hostMounted=False,resourceWrites=False,xpAuthority=False,mutationAuthority=False),sort_keys=True).encode()
 return bundle(f)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('geometry',type=Path);p.add_argument('packset',type=Path);p.add_argument('out',type=Path);a=p.parse_args();raw=compile_markers(a.geometry.read_bytes(),a.packset.read_bytes());
 with a.out.open("xb") as out:out.write(raw)
 print(h(raw))
