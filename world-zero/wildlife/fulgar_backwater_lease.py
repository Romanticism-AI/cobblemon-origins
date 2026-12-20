"""A mutually exclusive private canonical Bank work face. Native authorization required."""
from argparse import ArgumentParser
from dataclasses import dataclass,replace
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from canonical_stormfern import NS,bind,build as canonical
from profession_chains import CONSUME_ONE
from gustbreak_private_habitats import read_region
from slagveil_private_habitat import pin
from wildlife_bridge import export

GEO='a2e14cefd49f84667f3f1164e2ea66d8602b9965a3f67ced6070ed372ce5e37f'
REGION='region/r.3.1.mca'
R_SHA='7fcc1f561253305a9a625e765e822c21a2a774af53c73c769341521b241a32db'
TIER='de4501de065ab4c841808d1918b393538615d65d9ff1cb3cecc801926bed5423'
CURRENT_DRY='4bceb1b008678924bf6406adad0dd924eb7a54588995c6c9908695c717273b82'
CURRENT_ISSUER='b70241dab8a6af6d22390aafda491bb8fea4cd9a27dabe77d8f3e5e6fe1703e2'
HNS='origins_stormlee_herbalist_tier2'
HOST=(1959,79,854)
FEET=(1958,79,854)
CENTER='1958.83 79 854.5'
MARK='owxsf.backwater'
BANK='#sf_bank'
CAP='owbwh_cap'
TIME='owbwh_attack'
CAPKEY='owxsf_origin'
NEAR='entity @s[type=minecraft:player,tag=owrh.issued2,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},x=1958.5,y=79,z=854.5,distance=..0.65,scores={owz_realm=2,owz_entry_safe=..0,owrh_id=1..,owzp_lv=5..6,owrh_uses2=1..12}]'
SET='score #early owxsf_early matches 1'
GATES=('owca_gate','owpa_gate','owxt_gate','owxsf_gate','owhb_gate')
LEASE=100
REGEN=500


@dataclass(frozen=True)
class Sample:
    armed: bool=True
    exact_ground: bool=True
    authenticated: bool=True
    held_tier2: bool=True
    player_level: int=5
    claimant: int=1
    source: int=2
    wear: int=12
    free_slot: bool=True


@dataclass(frozen=True)
class Bank:
    owner: int=0
    source: int=0
    hits: int=0
    precision: bool=False
    last: int=-10
    until: int=0
    ready: int=0


def model(s,b,t):
    """Pure 3-cut protocol: quality is earned by timing, not by eligibility."""
    n=b if not b.owner or t<b.until else Bank(ready=b.ready)
    if not (s.armed and s.exact_ground and s.authenticated and s.held_tier2 and
            s.player_level in (5,6) and s.claimant>0 and s.source==2 and 1<=s.wear<=12):
        return b,s.wear,0
    if n.ready>t or n.owner and (n.owner!=s.claimant or n.source!=s.source) or n.hits and t-n.last<6:
        return n,s.wear,0
    precise=n.precision or bool(n.hits and 8<=t-n.last<=14)
    if n.hits==2:
        if not precise:return Bank(ready=n.ready),s.wear,0
        if not s.free_slot:return n,s.wear,0
        return Bank(ready=t+REGEN),s.wear-1,2
    return replace(n,owner=s.claimant,source=s.source,hits=n.hits+1,precision=precise,last=t,until=t+LEASE),s.wear-1,0


def evidence(draft,tier,*,current_qualification=False):
    draft_id,issuer_id=(CURRENT_DRY,CURRENT_ISSUER) if current_qualification else (GEO,TIER)
    pin(draft,draft_id);pin(tier,issuer_id)
    with ZipFile(draft) as z:
        raw=z.read(REGION);p=json.loads(z.read('Fulgar-Backwater-Proof.json'))
    if sha256(raw).hexdigest()!=R_SHA or p['nativeWaterApplied'] or p['registered'] or p['resource']['extraStock']:
        raise ValueError('Expected exact unmodified dry training field')
    b=read_region(raw,3,1)
    for (x,y,z),floor in ((HOST,'moss_block'),(FEET,'andesite')):
        if b.get((x,y-1,z))!=floor or any((x,y+i,z) in b for i in range(3)):
            raise ValueError('The single exact source/work stance is obstructed')
    if tuple(p['resource']['feet'])!=FEET or tuple(p['resource']['habitatMoss'])!=(1959,78,854):
        raise ValueError('Wrong source reservation')
    w=p['resource']['dryRetreatBothContacts']
    report=dict(terrain=draft_id,region=R_SHA,qualifiedIssuer=issuer_id,host=HOST,feet=FEET,retreat=w,
                material='Stormfern Fiber',requiredGrade='one timed cut',grantedQuality=2,
                startingGateOff=True,independentStock=False,shares='Rushwater Bank',
                leaseTicks=LEASE,regenTicks=REGEN,requiredPlayerLevels=[5,6],
                nativeAuthenticationRequired=True,clientOrGameTested=False,approvedPackFamily='canonicalStormfern replacement only')
    if current_qualification:
        report.update(source='current_canonical_dry_baseline',nativeAuthorityAcceptsCurrentPair=False,
                      nativeAuthorityStillRequiresIndependentReview=True)
    return report


def build(nodes,court,proof):
    # Generate exactly the already witnessed shared first-hit/lease parent and
    # bind its single alternate Bank origin to the new legal work face.
    alt=dict(id='leegrass',pool='bank',host=HOST,feet=FEET,soil='moss_block',floor='andesite')
    f={k.replace('leegrass','backwater'):v.replace('leegrass','backwater') for k,v in canonical(nodes,court,early=alt).items()}
    def put(k,*rows):f[k]='\n'.join(rows)+'\n'
    def call(k):return f'function {NS}:{k}'
    def req(s):return f'execute unless {s} run return 0'
    gates=tuple(req(f'score #armed {k} matches 1') for k in GATES)
    dim=req('dimension minecraft:overworld')
    shape=(dim,req('loaded 1958 79 854'),req('loaded 1959 79 854'),
           req('block 1958 78 854 minecraft:andesite'),req('block 1959 78 854 minecraft:moss_block'),
           *(req(f'block 1958 {y} 854 minecraft:air') for y in range(79,82)),
           *(req(f'block 1959 {y} 854 minecraft:air') for y in (80,81)))
    positioned=f'execute positioned {CENTER}'
    node=f'@e[type=minecraft:interaction,tag={MARK},distance=..0.16,sort=nearest,limit=1]'
    # Nature uses the existing rooted moss, not a new dirt plug.
    put('shape/backwater',*shape,req('block 1959 79 854 minecraft:fern'),'return 1')
    put('operator/plant_backwater',dim,'execute if entity @a run return 0',
        *(g for g in gates if 'owxsf_gate' not in g and 'owhb_gate' not in g),
        req('score #armed owxsf_gate matches 0'),req('score #early owxsf_early matches 0'),
        *shape,req('block 1959 79 854 minecraft:air'),
        'setblock 1959 79 854 minecraft:fern keep','return run '+call('shape/backwater'))
    del f['plant/backwater']
    put('operator/arm_backwater',*gates,dim,req(call('shape/backwater')),
        'scoreboard players set #early owxsf_early 1','return 1')
    f['load']+=f'scoreboard objectives add {CAP} dummy\nscoreboard objectives add {TIME} dummy\nscoreboard players reset * {CAP}\n'
    f['operator/disarm_backwater']=f['operator/disarm_backwater'].replace('return 1\n',f'scoreboard players reset * {CAP}\nreturn 1\n')
    f['tick']=('execute if score #early owxsf_early matches 1 unless score #armed owhb_gate matches 1 run '+
               call('operator/disarm_backwater')+'\n'+f['tick'])
    # Keep physical ready/exhausted feedback and stock expiration, but never
    # consume the optional hit from the datapack tick. Only the native host
    # synchronously calls private/poll with a one-call per-actor capability.
    original=f['node/backwater'].splitlines()
    read_prefix='execute if score #early owxsf_early matches 1 if data entity @s attack on attacker'
    if sum(line.startswith(read_prefix) for line in original)!=1:
        raise ValueError('Canonical first-hit path changed; review pinned adaptation')
    put('node/backwater',*(l for l in original if not l.startswith(read_prefix)
          and l!='execute if data entity @s attack run data remove entity @s attack'))
    put('private/poll',dim,*gates,req(SET),req(call('shape/backwater')),
        'execute store result score #pulse owxsf_time run time query gametime',
        f'scoreboard players set #markers {TIME} 0',
        f'{positioned} store result score #markers {TIME} if entity @e[type=minecraft:interaction,tag={MARK},distance=..0.16]',
        req(f'score #markers {TIME} matches 1'),
        f'{positioned} as {node} run return run {call("private/read_attack")}','return 0')
    put('private/read_attack',req('data entity @s attack'),
        f'scoreboard players set #tap {TIME} -1',
        f'execute store result score #tap {TIME} run data get entity @s attack.timestamp 1',
        f'execute unless score #tap {TIME} = #pulse owxsf_time run return 0',
        f'scoreboard players set #consumed {TIME} 0',
        f'execute on attacker if score @s {CAP} = @s owrh_id run {call("private/consume")}',
        f'execute if score #consumed {TIME} matches 1 run data remove entity @s attack','return 1')
    put('private/consume',req(f'score @s {CAP} matches 1..'),
        f'scoreboard players set #consumed {TIME} 1',
        req(NEAR),req(f'function {HNS}:held_tier2'),'return run '+call('private/post_read'))
    # The current native-authenticated player can create exactly their own
    # canonical-style hit receipt. Competing, wrong-site or data-tag-only
    # actors never pass the same-call native capability check.
    guards=(dim,*gates,req(SET),req(NEAR),req(call('shape/backwater')),
            req(f'score @s {CAP} = @s owrh_id'),req(f'function {HNS}:held_tier2'))
    put('private/post_read',*guards,
        'scoreboard players operation #now owxsf_time = #pulse owxsf_time',
        'scoreboard players add #sf_bank owxsf_owner 0',
        'scoreboard players add #sf_bank owxsf_ready 0',
        'execute if score #sf_bank owxsf_ready matches 1.. if score #sf_bank owxsf_ready <= #now owxsf_time run scoreboard players set #sf_bank owxsf_ready 0',
        'execute if score #sf_bank owxsf_owner matches 1.. if score #sf_bank owxsf_until <= #now owxsf_time run '+call('release/backwater'),
        'scoreboard players operation #sf_bank owxsf_delta = #now owxsf_time',
        'scoreboard players operation #sf_bank owxsf_delta -= #sf_bank owxsf_last',
        'return run '+call('hit/backwater'))
    prior=f['hit/backwater'].splitlines()
    if 'scoreboard players set #sf_bank owxsf_origin 2' not in prior:
        raise ValueError('Canonical alternative lost source-qualified Bank lock')
    put('hit/backwater',*guards,
        *prior[:-1],
        'tellraw @s {"text":"Backwater · Three cuts; at least one follow-up in the spark window. Both banks share the same stock."}')
    put('finish/backwater',*guards,req('score #sf_bank owxsf_owner = @s owrh_id'),
        req('score #sf_bank owxsf_origin matches 2'),
        'scoreboard players operation @s owxsf_quality = #sf_bank owxsf_quality',
        'execute if score #sf_bank owxsf_delta matches 8..14 run scoreboard players add @s owxsf_quality 1',
        'execute unless score @s owxsf_quality matches 2..3 run return run '+call('private/reject_quality'),
        'scoreboard players set @s owxsf_result 0',
        call('deliver/2'),
        'execute unless score @s owxsf_result matches 1 run return run tellraw @s {"text":"Free a slot. No final cut or wear was spent."}',
        'scoreboard players operation #sf_bank owxsf_ready = #now owxsf_time',
        f'scoreboard players add #sf_bank owxsf_ready {REGEN}',call('release/backwater'),call('wear'),
        'tellraw @s {"text":"Stormfern Fiber Q2 clipped. Rushwater Bank and Backwater now share one 500-tick regeneration."}','return 1')
    put('private/reject_quality',call('release/backwater'),
        'tellraw @s {"text":"No fiber. Hit at least one follow-up in the spark window before the final cut."}','return 0')
    out={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'Canonical Stormfern | Fulgar Backwater exclusive trial (OFF)'}}),
         'origins-fulgar-backwater-lease.json':json.dumps(proof,sort_keys=True)}
    for e in ('tick','load'):out[f'data/minecraft/tags/function/{e}.json']=json.dumps({'values':[f'{NS}:{e}']})
    for k,body in f.items():out[f'data/{NS}/function/{k}.mcfunction']=body
    out[f'data/{NS}/item_modifier/consume_one.json']=json.dumps(CONSUME_ONE)
    return out


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for n in ('draft','tier','canonical-root','out'):a.add_argument('--'+n,type=Path,required=True)
    a.add_argument('--private-exclusive-off',action='store_true',required=True)
    a.add_argument('--current-qualification',action='store_true')
    v=a.parse_args()
    if v.out.exists() or not v.out.name.endswith('-OFF.zip'):a.error('Expected distinct OFF variant name')
    e=evidence(v.draft,v.tier,current_qualification=v.current_qualification)
    export(build(*bind(v.canonical_root),e),v.out)
