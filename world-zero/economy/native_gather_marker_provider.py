"""OFF exact six physical native gather markers/visual availability, no paid or block writer."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
import json,re,math
from iceglass_commercial_miner import need
from field_gather_wear import FROST,COPPER
from verify_blackglass_physical_hosts import CANDIDATE
from author_blackglass_physical_hosts import NAMES
from author_current_commercial_shelf import decode
from galespine_lee_spall import records,payload
NS='origins_native_gather_marker'
def h(v):return sha256(v).hexdigest()
def build(geometry,frost,copper):
    need((h(geometry),h(frost),h(copper))==(CANDIDATE,FROST,COPPER),'exact physical native gather proposal+source')
    f={};sites={}
    def put(k,*rows):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(rows)+'\n'
    def guard(x):return 'execute unless '+x+' run return 0'
    def fn(x):return 'function '+NS+':'+x
    gates=[guard('dimension minecraft:overworld'),*(guard(f'score #armed {k} matches 1') for k in ('owca_gate','owpa_gate','owxt_gate')),*(guard(f'score #armed {k} matches 0') for k in ('owxft_gate','owxb_gate')),guard('score #native_host owng_host matches 1')]
    put('load',*(f'scoreboard objectives add owng_{k} dummy' for k in ('gate','host','state','cue')),'scoreboard players set #armed owng_gate 0','scoreboard players set #native_host owng_host 0','execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owng.node]','return 1')
    put('operator/arm',*gates,'scoreboard players set #armed owng_gate 1','return 1')
    put('operator/disarm','scoreboard players set #armed owng_gate 0','execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owng.node]','return 1')
    cleanup=[*(f'execute unless score #armed {k} matches 1 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owng.node]' for k in ('owca_gate','owpa_gate','owxt_gate','owng_gate')),*(f'execute unless score #armed {k} matches 0 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owng.node]' for k in ('owxft_gate','owxb_gate')),'execute unless score #native_host owng_host matches 1 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owng.node]']
    tick=[*cleanup,*gates,guard('score #armed owng_gate matches 1')]
    with ZipFile(BytesIO(geometry)) as gz:
      cache={}
      for raw,pin,ns,shape,finish,realm,keys,radius in ((frost,FROST,'origins_canonical_frostpine','shape','finish',1,('kettle','outwash','shoulder'),14),(copper,COPPER,'origins_canonical_blackglass','ore','harvest',3,('basalt_shoulder','calcite_rib','dry_fan'),15)):
        with ZipFile(BytesIO(raw)) as z:
          old=z.read(f'data/{ns}/function/tick.mcfunction').decode()
          for key in keys:
            marker=re.search(r'positioned ([\d.-]+) ([\d.-]+) ([\d.-]+) if function '+ns+':'+shape+'/'+key+r' .*?run summon minecraft:interaction',old).groups()
            node=z.read(f'data/{ns}/function/node/{key}.mcfunction').decode();stance=re.search(r'x=([\d.-]+),y=([\d.-]+),z=([\d.-]+),distance=\.\.([\d.]+)',node).groups()
            rawshape=z.read(f'data/{ns}/function/{shape}/{key}.mcfunction').decode();states=[]
            for x,y,t,v in re.findall(r'(?:if|unless) block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_]+)',rawshape):
              x,y,t=map(int,(x,y,t));cx,cz=x//16,t//16;k=(cx,cz);name=f'region/r.{cx//32}.{cz//32}.mca'
              if k not in cache:cache[k]=decode(payload(records(gz.read(name))[cx%32+32*(cz%32)]),cx,cz,shelf=name in (*NAMES,'region/r.-4.-4.mca'))
              need(cache[k].get((x%16,y,t%16),'minecraft:air')==v,'native provider actual geometry false')
              states.append((x,y,t,v))
            need(len(states)==(8 if realm==1 else 7),'exact source shape inventory')
            put('shape/'+key,guard('dimension minecraft:overworld'),*(guard(f'loaded {x} {y} {t}') for x,y,t,_ in states),*(guard(f'block {x} {y} {t} {v}') for x,y,t,v in states),'return 1')
            sites[key]={'realm':realm,'marker':marker,'stance':stance,'states':states,'source':h(z.read(f'data/{ns}/function/{finish}/{key}.mcfunction'))}
            at='execute in minecraft:overworld positioned '+' '.join(marker);selector=f'@e[type=minecraft:interaction,tag=owng.{key},distance=..0.04]'
            tick += [f'{at} unless function {NS}:shape/{key} run kill {selector}',f'{at} unless score #{key} owng_state matches 1..2 run kill {selector}',
              f'{at} if function {NS}:shape/{key} if score #{key} owng_state matches 1..2 if entity @a[gamemode=adventure,distance=..{radius},scores={{owz_realm={realm}}}] unless entity {selector} run summon minecraft:interaction ~ ~ ~ {{width:0.5f,height:1.25f,response:1b,Tags:["owng.node","owng.{key}"]}}',
              f'{at} if function {NS}:shape/{key} if score #{key} owng_state matches 1 run particle minecraft:happy_villager ~ ~0.5 ~ .1 .1 .1 0 1 normal @a[distance=..10]',
              f'{at} if function {NS}:shape/{key} if score #{key} owng_state matches 3 run particle minecraft:smoke ~ ~0.4 ~ .08 .1 .08 0 1 normal @a[distance=..10]',
              f'{at} if function {NS}:shape/{key} if score #{key} owng_state matches 2 if score #{key} owng_cue matches 1 run particle minecraft:crit ~ ~0.6 ~ .1 .1 .1 0 1 normal @a[distance=..10]']
    put('tick',*tick)
    for k in ('load','tick'):f[f'data/minecraft/tags/function/{k}.json']=json.dumps({'values':[NS+':'+k]})
    f['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'OFF native gather markers and availability only'}})
    f['origins-native-gather-marker.json']=json.dumps({'schema':'origins/native-gather-marker/1','geometry':CANDIDATE,'sites':sites,'hostMounted':False,'active':False,'mutationAuthority':False,'states':{'1':'available','2':'claimed','3':'depleted','other':'unavailable'},'nativeCallbackRequired':True},sort_keys=True)
    need(len(sites)==6,'expected exact site roster')
    out=BytesIO()
    with ZipFile(out,'w') as z:
      for k,v in sorted(f.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','frost','copper','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw=build(a.geometry.read_bytes(),a.frost.read_bytes(),a.copper.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(h(raw))
