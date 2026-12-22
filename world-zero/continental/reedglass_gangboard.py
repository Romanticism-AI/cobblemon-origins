"""Optional mechanical Diversion Gallery gangboard; exact hosted geometry only."""
import argparse
from collections import deque,defaultdict
from hashlib import sha256
from math import dist,floor
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
import sys
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'platform'))
from offline_anvil import parse_chunk
from reedglass_sluice_l3 import SILL,LOWER,RETURN,DATUM_LAMP
from moraine_seam import cross

JOB='6abdbc57c1f85cb05fb67781926e1d405f042b91f54b2161c4a8d3d16357df34'
PROOF='f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf'
HOSTED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REGION='4a8fa305426aff7f5f7580cbfe37c52429b77a8163e1a7a29ee72446e782176f'
DATUM_REGION='188f4098da64e4dc6a454bcba74eafb11843b7b2124c96d6ea1fa84f88c2287a'
NS='origins_reedglass_gangboard'
CTL='owrg_ctl'
USE='owrg_use'
GUIDE='owrg_hint'
PLANK='dark_oak_planks'
WINCH=(1520,68,670)
CLEAR_BOX={
    'west':'x=1516.15,y=66,z=671.1,dx=1.7,dy=3,dz=4.8',
    'east':'x=1522.15,y=66,z=670.1,dx=1.7,dy=3,dz=3.8',
}
LANES={
 'west':{'selector':1,'plates':((1517,67,672),(1517,67,673),(1517,67,674)),
         'landings':((1517,68,671),(1517,68,675)),'ends':('tuff_bricks','tuff_bricks'),
         'catch':('clay','clay','cyan_terracotta')},
 'east':{'selector':2,'plates':((1523,67,671),(1523,67,672)),
         'landings':((1523,68,670),(1523,68,673)),'ends':('stone_bricks','tuff_bricks'),
         'catch':('clay','clay')},
}
AUTH=('owca_gate','owpa_gate')

def pin(p,d):
    raw=p.read_bytes()
    if sha256(raw).hexdigest()!=d:raise ValueError('Unreviewed exact Reedglass input: '+p.name)
    return raw

def native(archive,coords):
    receipts={(2,1):REGION,(3,1):DATUM_REGION}
    with ZipFile(archive) as z:
        regions={q:z.read(f'ORIGINS-Private-Rehearsal/region/r.{q[0]}.{q[1]}.mca') for q in receipts}
    if any(sha256(v).hexdigest()!=receipts[q] for q,v in regions.items()):
        raise ValueError('Unreviewed native Reedglass or Flood Datum region')
    cache={}
    for x,y,z in coords:
        cx,cz=x//16,z//16
        reg=cx//32,cz//32
        if reg not in regions:raise ValueError('Read outside reviewed gallery or datum region')
        r=regions[reg]
        if (cx,cz) not in cache:
            i=(cx%32+(cz%32)*32)*4
            offset=int.from_bytes(r[i:i+3],'big')*4096
            n=r[i+3];size=int.from_bytes(r[offset:offset+4],'big')
            if offset<8192 or (offset+n*4096)>len(r) or not 2<=size<=4096*n-4 or r[offset+4]!=2:
                raise ValueError('Invalid exact Anvil chunk envelope')
            decoder=zlib.decompressobj()
            chunk=decoder.decompress(r[offset+5:offset+4+size],512_000)
            if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
                raise ValueError('Invalid exact Anvil zlib stream')
            cache[cx,cz]=parse_chunk(chunk,cx,cz)
    return {(x,y,z):cache[x//16,z//16].get((x%16,y,z%16),'minecraft:air').removeprefix('minecraft:')
            for x,y,z in coords}

def xyz(p):
    return ' '.join(map(str,p))

def required():
    solid={(x,y-1,z):m for lane in LANES.values() for (x,y,z),m in
           zip(lane['plates'],lane['catch'])}
    solid.update({(x,y-1,z):m for lane in LANES.values() for (x,y,z),m in zip(lane['landings'],lane['ends'])})
    x,y,z=WINCH;solid[x,y-1,z]='stone_bricks'
    air={(x,y+h,z) for lane in LANES.values() for x,y,z in (*lane['landings'],*lane['plates'])
         for h in (range(4) if y==67 else range(3))}
    air.update((x,y+h,z) for h in range(3))
    assert not solid.keys()&air
    return solid,air

def walker(b):
    feet=defaultdict(set)
    for x,y,z in b:
        if not ((x,y+1,z) in b or (x,y+2,z) in b):feet[x,z].add(y+1)
    def graph(a,dy=1):
        if a[1] not in feet[a[0],a[2]]:raise ValueError(('Missing walk start',a))
        seen={a:0};todo=deque([a])
        while todo:
            x,y,z=todo.popleft()
            for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                for h in feet[u,v]:
                    k=(u,h,v)
                    if k in seen or abs(h-y)>dy:continue
                    if (h>y and (x,y+2,z) in b) or (h<y and (u,h+2,v) in b):continue
                    seen[k]=seen[x,y,z]+1;todo.append(k)
        return seen
    return graph

def ray(b,eye,target):
    q=tuple(v+.5 for v in target);n=int(dist(eye,q)*40)+1
    for i in range(1,n+1):
        p=tuple(floor(v+(u-v)*i/n) for v,u in zip(eye,q))
        if p in b:return p
    return None

def verify(job,proof,archive):
    j=json.loads(pin(job,JOB));p=json.loads(pin(proof,PROOF));pin(archive,HOSTED)
    if j['job_id']!='reedglass_l3' or p['realm']!='zapdos' or p['level']!=3 or tuple(p['anchors']['guardian'])!=(1499,69,673):
        raise ValueError('Not the reviewed canonical Reedglass room')
    b={(c['cx']*16+x,y,c['cz']*16+z):m for c in j['chunks'] for x,z,a,d,m in c['columns'] for y in range(a,d+1) if c['realm']=='zapdos'}
    signed={(x,y,z) for route in (SILL,LOWER,RETURN) for (x,z),y in cross(route).items()}
    stations={tuple(q) for q in p['anchors'].values()}
    solid,air=required()
    footprint={**solid,**{q:'air' for q in air}}
    footprint.update({DATUM_LAMP:'sea_lantern',(1495,71,675):'sea_lantern'})
    original=native(archive,footprint)
    if original!=footprint or any(b.get(q,'air')!=m for q,m in footprint.items()):
        raise ValueError('Reedglass exact saved and authored material/clearance disagree')
    pset={q for lane in LANES.values() for q in lane['plates']}
    if len(pset)!=5 or {(x,z) for x,_,z in pset}&{(x,z) for x,_,z in signed|stations}:
        raise ValueError('Gangboards overlap signed route, gate or guardian')
    baseline=walker(b)
    scopes={}
    # From the existing north footbed, prove both ordinary exits and all signed
    # witnesses in every physical mode, plus a separate pressure-vault retreat
    # with the dungeon-authored encounter plane blocked.
    anchor=tuple(p['anchors']['prepare'])
    normal=set(baseline(anchor))
    if not signed|stations<=normal:raise ValueError('Baseline canonical ordinary and return graph disconnected')
    eye=(WINCH[0]+.5,WINCH[1]+1.62,WINCH[2]+.5)
    for key,active in LANES.items():
        world={**b,**{q:PLANK for q in active['plates']}}
        walk=walker(world)
        if not signed|stations<=set(walk(anchor)):
            raise ValueError('Deck mode obstructs a signed route or resident witness')
        barrier={**world,**{(x,y,z):'stone' for x in range(1507,1510) for z in range(668,677) for y in range(69,73)}}
        escape=walker(barrier)(tuple(p['anchors']['guardian']))
        if tuple(p['anchors']['entry']) not in escape or tuple(p['anchors']['return']) not in escape:
            raise ValueError('Safe pressure-vault retreat no longer exists behind optional mode')
        low=LANES['west' if key=='east' else 'east']
        both={}
        for lane in (active,low):
            lo,hi=lane['landings']
            walk_lo=walk(lo,0)
            historic=baseline(lo,0).get(hi)
            both['active' if lane is active else 'idle']={
                'landings':lane['landings'],'level_detour_before':historic,'level_path_in_mode':walk_lo.get(hi)}
            if lane is active:
                if walk_lo.get(hi)!=len(lane['plates'])+1 or historic is not None and historic<=walk_lo[hi]:
                    raise ValueError('Physical board failed to establish a new shorter level crossing')
            else:
                if any(lo not in walk(q) or hi not in walk(q) for q in lane['plates']):
                    raise ValueError('Idle dry catch cannot retreat to both landings')
        visible=[q for q in active['plates'] if ray(world,eye,q)==q]
        if not visible:raise ValueError('Cannot see independent visible winch consequence from station')
        scopes[key]={'active_board':active['plates'],'first_hit_board_from_winch':visible,
                     'options':both,'all_signed_routes_preserved':True,
                     'dry_pressure_return_with_plane_blocked_steps':escape[tuple(p['anchors']['entry'])]}
    return {'schema':'origins/private-reedglass-gangboard/1','hosted_sha256':HOSTED,'job_sha256':JOB,
            'proof_sha256':PROOF,'region_sha256':REGION,'datum_region_sha256':DATUM_REGION,'winch':WINCH,'states':scopes,
            'mutation_air_cells':sorted(pset),'reserved_guardian':p['anchors']['guardian'],
            'standard_route_and_return_open':True,'no_water_or_hydraulics':True,
            'no_rewards_or_authority':True,'active_by_default':False,'native_execution_verified':False}

def build(job,proof,archive):
    evidence=verify(job,proof,archive)
    return _build_verified(evidence)

def _build_verified(evidence,*,stage33=False):
    # Historical bytes unchanged. Separate Stage33 source review has stronger seat/fixed guards.
    out={}
    def obj(p,n):out[p]=(json.dumps(n,sort_keys=True,separators=(',',':'))+'\n').encode()
    def fn(p,*rows):out[f'data/{NS}/function/{p}.mcfunction']=('\n'.join(rows)+'\n').encode()
    def call(p):return 'function '+NS+':'+p
    def need(p):return 'execute unless '+p+' run return 0'
    def say(msg,c='aqua'):return 'tellraw @s '+json.dumps({'text':msg,'color':c},separators=(',',':'))
    def setv(p,v):return f'scoreboard players set {p} {CTL} {v}'
    def isv(p,v):return f'score {p} {CTL} matches {v}'
    def button(label,code):
        return {'text':label,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {USE} set {code}'}}
    authority=tuple(f'score #armed {g} matches 1' for g in AUTH)
    if stage33:authority+=tuple(f'score #{k} ocs_ctl matches 1' for k in ('armed','geometry','room_reedglass'))
    eligible='gamemode=adventure,scores={owz_realm=2,owpa_home=2,owpa_slot1=1,owzp_class=1..5,owzp_lv=3..10,owca_death=0}'
    if stage33:
        eligible=eligible.replace('owzp_class=1..5','owzp_class=1..6').removesuffix('}')+',owz_entry_safe=0,ocs_site=2,ocs_stage=1..2,ocs_nonce=1..,ocs_group=1..,ocs_role=1,ocs_size=1..2,ocs_level=3..10}'
    local=f'x=1520.5,y=68,z=670.5,distance=..7,{eligible},nbt={{DeathTime:0s}}'
    stance=f'@s[x=1520.5,y=68,z=670.5,distance=..0.82,{eligible},nbt={{DeathTime:0s,OnGround:1b}}]'
    solid,air=required()
    reserved=tuple(q for lane in LANES.values() for q in lane['plates'])
    detectors=[f'entity @a[{box}]' for box in CLEAR_BOX.values()]
    obj('pack.mcmeta',{'pack':{'pack_format':48,'description':'Reedglass Diversion Gallery Gangboard (Private OFF)'}})
    obj('origins-reedglass-gangboard-evidence.json',evidence)
    for k in ('load','tick'):obj(f'data/minecraft/tags/function/{k}.json',{'values':[NS+':'+k]})
    fn('load',f'scoreboard objectives add {CTL} dummy',f'scoreboard objectives add {USE} trigger',
       f'scoreboard objectives add {GUIDE} dummy',setv('#armed',0),f'scoreboard players add #laid {CTL} 0',
       setv('#detent',0),f'scoreboard players reset * {USE}',f'scoreboard players reset * {GUIDE}')
    fn('operator/arm',*(need(q) for q in authority),*([need(call('fixed')),need(call('known'))] if stage33 else []),setv('#armed',1),'return 1')
    fn('operator/disarm',setv('#armed',0),f'scoreboard players reset * {USE}',f'scoreboard players reset * {GUIDE}',
       'execute in minecraft:overworld run '+call('stow/quiet'),'return 1')
    fn('tick',f'execute unless {isv("#armed",1)} in minecraft:overworld run return run '+call('stow/quiet'),
       *(f'execute unless {q} run return run '+call('operator/disarm') for q in authority),
       f'execute if {isv("#detent","1..")} run scoreboard players remove #detent {CTL} 1',
       f'execute as @a[scores={{{GUIDE}=1}}] at @s unless dimension minecraft:overworld run '+call('leave'),
       f'execute as @a[scores={{{GUIDE}=1}}] at @s if dimension minecraft:overworld unless entity @s[{local}] run '+call('leave'),
       f'execute in minecraft:overworld as @a[{local}] at @s if dimension minecraft:overworld run '+call('player'))
    fn('leave',f'scoreboard players reset @s {GUIDE}',f'scoreboard players reset @s {USE}')
    fn('guide',f'scoreboard players set @s {GUIDE} 1','tellraw @s '+json.dumps([
        {'text':'Diversion Gallery winch: set one gangboard over the dry settling channel. Stand on the north winch footing. '},
        button('[West bridge · Relief side]',1),{'text':'  '},button('[East bridge · Intake side]',2),
        {'text':'. The other side stays dry and can be climbed out. No flow is changed.'}],separators=(',',':')))
    if stage33:
        fn('current_scope',*(need(q) for q in authority),need('dimension minecraft:overworld'),
           need('entity @s['+eligible+',nbt={DeathTime:0s}]'),
           'execute if entity @s[nbt={Health:0.0f}] run return 0',
           *(need(f'score @s ocs_{a} = @s ocs_{b}') for a,b in (('nonce','seen'),('group','bg'),('size','bz'),('role','br'),('site','bs'),('deaths','dm'))),
           need('score @s owz_realm = @s ocs_bw'),need('score @s ocs_role <= @s ocs_size'),need('score @s owzp_lv >= @s ocs_level'),
           need('score #now ocs_clock matches 0..'),need('score @s ocs_exp > #now ocs_clock'),
           'function origins_starter:authority/read',need('score #alive ocs_ctl matches 1'),'return 1')
    fn('player',*([f'execute unless {call("current_scope")} run return run '+call('leave')] if stage33 else []),f'execute unless score @s {GUIDE} matches 1 run '+call('guide'),
       *(f'execute if score @s {USE} matches {v["selector"]} run '+call('choose/'+k) for k,v in LANES.items()),
       f'scoreboard players set @s {USE} 0',f'scoreboard players enable @s {USE}')
    fn('fixed',*(need(f'loaded {xyz(q)}') for q in reserved),
       *(need(f'block {xyz(q)} minecraft:{m}') for q,m in sorted(solid.items())),
       *(need(f'block {xyz(q)} minecraft:air') for q in sorted(air-set(reserved))),'return 1')
    for state in (0,1,2):
        expected={q:PLANK if (state and q in next(v['plates'] for v in LANES.values() if v['selector']==state)) else 'air' for q in reserved}
        fn(f'known/{state}',need(isv('#laid',state)),*(need(f'block {xyz(q)} minecraft:{m}') for q,m in expected.items()),'return 1')
    fn('known',*(f'execute if {isv("#laid",n)} run return run '+call(f'known/{n}') for n in (0,1,2)),'return 0')
    for key,v in LANES.items():
        bit=v['selector'];title=key.title()
        fn('choose/'+key,*(need(q) for q in authority),need(isv('#armed',1)),need('dimension minecraft:overworld'),
           f'execute unless entity {stance} run return run '+say('Stand on the north winch footing to shift the gangboard.','yellow'),
           *([need(call('current_scope'))] if stage33 else []),
           f'execute if {isv("#laid",bit)} if {call("known")} run return run '+say(f'{title} bridge is already down. No change.'),
           *(f'execute if {q} run return run '+say('The gallery is occupied. Leave the crossing and its landing clear before shifting.','yellow') for q in detectors),
           f'execute if {isv("#detent","1..")} run return run '+say('The winch is settling. Wait a moment before shifting again.','yellow'),
           f'execute unless {call("fixed")} run return run '+say('Unsafe clearance or foundations: use the open dry paths.','yellow'),
           f'execute unless {call("known")} run return run '+say('The bridge position cannot be confirmed. Use the open dry paths.','yellow'),
           call('stow/owned'),setv('#laid',bit),setv('#detent',24),*(f'setblock {xyz(q)} minecraft:{PLANK} keep' for q in v['plates']),
           f'execute if {call(f"known/{bit}")} run return run '+say(f'{title} bridge lowered. The other crossing is still dry and open below.'),
           setv('#armed',0),say('Bridge did not lower cleanly. Step away and use the fixed dry path.','yellow'))
        fn('stow/'+key,*(f'execute if block {xyz(q)} minecraft:{PLANK} run setblock {xyz(q)} minecraft:air replace' for q in v['plates']))
    fn('stow/quiet',need(isv('#laid','1..2')),*(need(f'loaded {xyz(q)}') for q in reserved),
       *([need(call('fixed')),need(call('known'))] if stage33 else []),
       *(f'execute if {q} run return 0' for q in detectors),call('stow/owned'),'return 1')
    fn('stow/owned',*(f'execute if {isv("#laid",v["selector"])} run '+call('stow/'+k) for k,v in LANES.items()),
       setv('#laid',0),'return 1')
    return out,evidence

def export(job,proof,archive,out):
    files,audit=build(job,proof,archive)
    with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            i=ZipInfo(k,(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED
            z.writestr(i,v)
    return audit

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('job','proof','archive','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(export(a.job,a.proof,a.archive,a.output),indent=2))
