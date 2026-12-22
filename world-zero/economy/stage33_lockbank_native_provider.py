"""Exact historical Lockbank replacement, marker-only, distinct native harvest gate.
No legacy importer state, old native grade/XP/tag authority, item grants, or terrain writes.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
import json
SOURCE='8ee0e71a4b02f4715d6872c22844693bea410a211b91a5e3e2da0c46c079603f'
GEOMETRY='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
PACKSET='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
NS='origins_stage33_lockbank_native';P='data/'+NS+'/function/';GATE='owln_gate';HOST='owln_host';STATE='owln_state';CUE='owln_cue';TAG='owln.lockbank';CENTER='1398.13 67 318.5'
FACE=(((1397,66,318),'clay'),((1398,66,318),'andesite'),((1398,67,318),'air'),((1398,68,318),'air'),((1397,67,318),'air'))
def h(raw):return sha256(raw).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def dump(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'
def build(old):
 need(type(old) is bytes and h(old)==SOURCE,'exact signed legacy Lockbank member required')
 with ZipFile(BytesIO(old)) as z:
  need(len(z.namelist())==len(set(z.namelist()))==15,'exact historical source roster');meta=json.loads(z.read('origins-lockbank-shared-issuer.json'))
  need(meta['active'] is False and not meta['grantsQualification'] and not meta['grantsTool'] and meta['leaseTicks']==100 and meta['regenTicks']==650 and meta['nativeProgressionLevel']==3 and meta['nodes']==1 and meta['requiresExternalMinerAuthority'] and meta['source']['host']==[1397,66,318] and meta['source']['stand_feet']==[1398,67,318],'old exact source terms changed')
  tick=z.read('data/origins_sparse_harvest/function/tick.mcfunction');hit=z.read('data/origins_sparse_harvest/function/hit/zapdos.mcfunction');pay=z.read('data/origins_sparse_harvest/function/pay/zapdos.mcfunction');node=z.read('data/origins_sparse_harvest/function/node/zapdos.mcfunction')
  need(tick.count(b'if score #build owz_state matches 2')==4 and b'owzc_level=3..' in tick and b'owxg_lock 100' in hit and b'owxg_swing 6' in hit and b'owxg_delta matches 8..14' in hit and b'owxg_due 650' in pay and pay.count(b'run give @s minecraft:clay_ball')==3 and b'owxg_hits matches 3' in pay,'legacy gate and exact harvest terms changed')
 f={}
 def put(n,*lines):f[P+n+'.mcfunction']=('\n'.join(lines)+'\n').encode()
 def fn(n):return 'function '+NS+':'+n
 marker=f'@e[type=minecraft:interaction,tag={TAG},distance=..0.04]'
 gates=f'if score #armed {GATE} matches 1 if score #native_host {HOST} matches 1'
 eligible='@a[gamemode=adventure,distance=..12,scores={owz_realm=2,owzp_lv=3..}]'
 f['pack.mcmeta']=dump({'pack':{'pack_format':48,'description':'ORIGINS Stage33 Lockbank native marker gate (OFF)'}})
 for kind in ('load','tick'):f[f'data/minecraft/tags/function/{kind}.json']=dump({'values':[NS+':'+kind]})
 put('load',*(f'scoreboard objectives add {x} dummy' for x in (GATE,HOST,STATE,CUE)),f'scoreboard players set #armed {GATE} 0',f'scoreboard players set #native_host {HOST} 0',f'scoreboard players set #lockbank {STATE} 0',f'scoreboard players set #lockbank {CUE} 0')
 shape=['execute unless dimension minecraft:overworld run return 0']
 for p,mat in FACE:
  q=' '.join(map(str,p));shape.extend((f'execute unless loaded {q} run return 0',f'execute unless block {q} minecraft:{mat} run return 0'))
 put('shape',*shape,'return 1')
 prefix='execute in minecraft:overworld positioned '+CENTER+' '
 put('tick',prefix+f'unless score #armed {GATE} matches 1 run kill {marker}',
     prefix+f'unless score #native_host {HOST} matches 1 run kill {marker}',
     prefix+f'{gates} unless {fn("shape")} run kill {marker}',
     prefix+f'{gates} if {fn("shape")} if entity {eligible} unless entity {marker} run summon minecraft:interaction ~ ~ ~ {{width:.65f,height:1.2f,response:1b,Tags:["{TAG}"]}}',
     prefix+f'{gates} if {fn("shape")} if score #lockbank {STATE} matches 1 run particle minecraft:happy_villager ~ ~0.5 ~ .12 .12 .12 0 1 normal @a[distance=..8]',
     prefix+f'{gates} if {fn("shape")} if score #lockbank {STATE} matches 3 run particle minecraft:smoke ~ ~0.35 ~ .12 .12 .12 0 1 normal @a[distance=..8]',
     prefix+f'{gates} if {fn("shape")} if score #lockbank {CUE} matches 1 run particle minecraft:crit ~ ~0.65 ~ .08 .14 .08 0 2 normal @a[distance=..7]')
 proof=dict(schema='origins/stage33-lockbank-native-marker-provider/1',legacy=SOURCE,geometry=GEOMETRY,packset=PACKSET,active=False,legacyProviderMustBeAbsent=True,oldBuildStateMutated=False,nativeHarvestOnly=True,sourceDirectHitTerms=dict(hits=3,minimumCadenceTicks=6,qualityWindow=[8,14],leaseTicks=100,regenTicks=650,outputPerSuccess=1,qualities=[1,2,3]),sourceExternalMinerAuthorityRequired=True,canonicalLevelMinimum=3,requiresReedglassEarnedDiscovery=True,markerTag=TAG,host=FACE,center=[1398.13,67,318.5],nativeHostRequired=True,toolIssued=False,itemGranted=False,xpGranted=False,stage33AuthorityRepinned=False)
 f['origins-stage33-lockbank-native-marker.json']=dump(proof)
 for name,raw in f.items():
  if name.endswith('.mcfunction'):need(not any(x in raw for x in (b'#build',b'owz_state',b'owzc_',b'owxg_',b'owzs_',b'give @s',b'item replace',b'run function origins_sparse_harvest',b'setblock',b'owln_host 1')),'unexpected legacy or mutation authority in new marker gate')
 with BytesIO() as s:
  with ZipFile(s,'w') as z:
   for n,v in sorted(f.items()):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
  return s.getvalue(),proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('legacy',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw,proof=build(a.legacy.read_bytes());a.output.open('xb').write(raw);print(json.dumps(dict(archive=h(raw),**proof),sort_keys=True))
