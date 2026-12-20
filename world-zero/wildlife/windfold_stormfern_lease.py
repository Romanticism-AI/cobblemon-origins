"""OFF replacement maps exact close Windfold workfaces to the same three Rushwater pools."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD),str(WORLD/'continental'),str(WORLD/'platform')]
from canonical_stormfern import ANCHORS,DEPS,LEASE,NS,TOOL,pos
from windfold_stormfern_survey import BOX,walking,sight,standable
from windfold_tread_review import load

TERRAIN='10d9509c52574a9783153b81a9800139f20789dce963ad84fbb316c4b464992a'
SURVEY='35a465364ff200b2902f7d3765ae16ac984840253ea3f64e441bfc691ceaef86'
STOCK='544e058ca4ddcbe87607955d4eeb533695bd57440cb7912f5f1eaa45f681232b'
SCOPED='9bd6dba475e42aac94e4bddfd96e328424a8c9d81f5e234923201d71bbaa898e'
SCOPED_WEAR='327bf0177e7261eb9d76ff91b05af35275af20feda1e48b77c411880ae58b01f'
DEBIT='scoreboard players remove @s owrh_uses2 3'
PAID='owwf_paid'
AWARD='function '+NS+':profession/award'
P='data/'+NS+'/function/'
SITES=(
    ('shelf',1,'Runnel Shelf',(2564,98,-951),(2563,98,-953),(2564,98,-955),'moss_block',2.510),
    ('clay',2,'Split Rib Seam',(2538,103,-965),(2538,103,-968),(2538,103,-970),'moss_block',2.302),
    ('bank',3,'Stonebraid Seep',(2504,110,-960),(2502,110,-961),(2500,111,-960),'andesite',2.240),
)


def sha(raw):return sha256(raw).hexdigest()
def need(v,why):
    if not v:raise ValueError(why)
def cond(v):return 'execute unless '+v+' run return 0'
def call(k):return 'function '+NS+':'+k


def terrain_witness(path,survey):
    need(sha(path.read_bytes())==TERRAIN and sha(survey)==SURVEY,'exact Windfold Anvil and retained survey required')
    reviewed=json.loads(survey)
    with ZipFile(path) as z:
        receipt=json.loads(z.read('geometry-receipt.json'))['composition']['windfoldStormfernSurvey']
        _,worlds=load((z,),BOX)
        w=worlds[z]
    need(receipt['sites']==reviewed['sites'] and not receipt['registered'] and len(receipt['sites'])==3,
         'native site catalog differs')
    rows=[]
    for native,sig in zip(receipt['sites'],SITES,strict=True):
        pool,code,name,survey_feet,feet,target,support,distance=sig
        x,y,z=feet; u,v,t=target
        need((native['name'],tuple(native['stand']),tuple(native['plantTarget']))==(name,survey_feet,target)
             and native['eyeTargetDistance']>4 and native['status']=='proposed_off',
             'unexpected old survey view or activation')
        soil=w.get((x,y-1,z))
        need(standable(w,feet) and feet not in w and (x,y+1,z) not in w and soil=='minecraft:'+support
             and w.get(target)=='minecraft:fern' and w.get((u,v-1,t))=='minecraft:moss_block'
             and sight(w,feet,target)==distance and distance<=2.55,'close exact dry aim not proven')
        flora={(p[0],p[2]) for p in native['fernWitnesses']}
        route=walking(w,survey_feet,feet,flora)
        need(len(route)==4 and all(p not in w and (p[0],p[1]+1,p[2]) not in w for p in route),
             'close spur was lost or crosses plants')
        rows.append(dict(pool=pool,code=code,name=name,survey=suv(survey_feet,native['eyeTargetDistance']),
                         close=suv(feet,distance),target=target,dryCloseSpur=route,floor=support))
    return rows


def suv(feet,dist):return dict(feet=feet,eyeTargetDistance=dist)


def build(raw,terrain,survey,*,scoped=False):
    need(type(scoped) is bool and sha(raw)==(SCOPED if scoped else STOCK),
         'requires exact selected current Stormfern provider; never stack with other variants')
    rows=terrain_witness(terrain,survey)
    with ZipFile(BytesIO(raw)) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate stock entries')
        f={n:z.read(n).decode() for n in z.namelist()}
    old=json.loads(f['origins-canonical-stormfern-proof.json'])
    need(tuple((n['id'],tuple(n['host']),tuple(n['feet'])) for n in old['nodes'])==ANCHORS,
         'wrong canonical original pool coordinates')
    def path(k):return P+k+'.mcfunction'
    def put(k,*v):f[path(k)]='\n'.join(v)+'\n'
    def parts(k):return f[path(k)].splitlines()
    def add(k,*v):put(k,*parts(k),*v)
    def replace_line(k,a,b):
        lines=parts(k)
        need(lines.count(a)==1,'canonical command changed '+k+': '+a)
        lines[lines.index(a):lines.index(a)+1]=b
        put(k,*lines)
    if scoped:
        xp=json.loads(f['origins-gathering-profession-levels.json'])
        wear=json.loads(f['origins-deferred-gathering-wear-candidate.json'])
        need((wear['baseline_pack'],wear['partial_cost'],wear['paid_debit'],xp['basePackSha256'],
              xp['experiencePerSuccess'],xp['respawnTicks'],xp['cap'])==(STOCK,0,3,SCOPED_WEAR,5,500,10)
             and xp['startsOff'] is True and xp['classXP'] is False and xp['tierAuthority'] is False,
             'exact scoped paid-wear and Herbalist receipt metadata changed')
        need(parts('wear')==['scoreboard players operation @s owxsf_next = #now owxsf_time',
                            'scoreboard players add @s owxsf_next 6'],
             'scope must not charge partial cuts')
        need(not any(PAID in v for k,v in f.items() if k.endswith('.mcfunction')),'paid latch already in use')
        add('load',f'scoreboard objectives add {PAID} dummy',f'scoreboard players reset * {PAID}')
        # The scoped predecessor used only the successful slot result. Freshly consume an additional
        # one-shot paid witness after the shared final wear and release, even if XP is gated off.
        put('profession/award',cond(f'score @s {PAID} matches 1'),f'scoreboard players reset @s {PAID}',
            *parts('profession/award'))
    from_origin='owwf_from'; owner_origin='owwf_origin'
    load_constraints=('scoreboard players set #windfold owwf_gate 0','scoreboard players reset * owwf_cap',
                       'scoreboard players reset * owwf_seen','scoreboard players reset * owwf_from')
    add('load',*(f'scoreboard objectives add owwf_{k} dummy' for k in ('gate','cap','seen','from','origin','left')),
        'scoreboard objectives add owwf_leave minecraft.custom:minecraft.leave_game',*load_constraints)
    replace_line('operator/disarm','return 1',(*load_constraints,'return 1'))
    for pool,code,_,survey_feet,feet,target,floor,_ in SITES:
        s='#sf_'+pool
        aliasguard=f'execute if score {s} {owner_origin} matches 2 unless score {s} owwf_left = @s owwf_leave run return 0'
        origin=f'execute if score {s} owxsf_owner matches 1.. unless score {s} {owner_origin} = @s {from_origin} run return 0'
        add('load',f'execute if score {s} {owner_origin} matches 2 run '+call('release/'+pool),
            f'execute if score {s} owxsf_owner matches 1.. run scoreboard players set {s} {owner_origin} 1')
        add('release/'+pool,f'scoreboard players set {s} {owner_origin} 0',f'scoreboard players reset {s} owwf_left')
        # Existing original marker ticks still use their own verified physical detection.
        oldhit=parts('hit/'+pool)
        oldfinish=parts('finish/'+pool)
        shared=parts('node/'+pool)
        need(len(shared)>9 and all(s+' ' in v for v in shared[:4]) and shared[6].endswith('#now owxsf_time')
             and shared[7].endswith(s+' owxsf_last'),'review exact stock expiry and delay')
        put('windfold/refresh/'+pool,*shared[:4],*shared[6:8])
        h=f'function {NS}:finish/{pool}'
        need(sum(h in x for x in oldhit)==1 and sum(f'operation {s} owxsf_owner = @s owrh_id' in x for x in oldhit)==1
             and sum(f'add {s} owxsf_ready 500' in x for x in oldfinish)==1
             and f'scoreboard players add {s} owxsf_until {LEASE}' in oldhit
             and sum('owxsf_delta matches 8..14' in x for x in oldfinish)==1,
             'review exact stock timing, shared first-hit and regrowth')
        # Track source face per original holder. Same worker cannot hop faces within a claim.
        i=next(i for i,x in enumerate(oldhit) if h in x)
        oldhit[i:i]=[origin,aliasguard]
        i=next(i for i,x in enumerate(oldhit) if f'operation {s} owxsf_owner = @s owrh_id' in x)+1
        oldhit[i:i]=[f'scoreboard players operation {s} {owner_origin} = @s {from_origin}',
                     f'execute if score @s {from_origin} matches 2 run scoreboard players operation {s} owwf_left = @s owwf_leave']
        put('windfold/strike/'+pool,cond(f'score @s {from_origin} matches 1..2'),*oldhit)
        put('hit/'+pool,f'scoreboard players set @s {from_origin} 1',call('windfold/strike/'+pool),
            f'scoreboard players reset @s {from_origin}')
        if scoped:
            halt=[i for i,x in enumerate(oldfinish) if x.startswith('execute unless score @s owxsf_result matches 1 ')]
            deliver=[i for i,x in enumerate(oldfinish) if call('deliver/') in x]
            markers=(DEBIT,f'scoreboard players add {s} owxsf_ready 500',call('release/'+pool),call('wear'),AWARD)
            need(len(halt)==1 and len(deliver)==3 and max(deliver)<halt[0]
                 and all(oldfinish.count(x)==1 for x in markers)
                 and [halt[0],*(oldfinish.index(x) for x in markers)]
                    ==sorted(set([halt[0],*(oldfinish.index(x) for x in markers)]))
                 and not any(DEBIT in x for x in oldhit)
                 and any('owrh_uses2 matches 3..12' in x for x in oldhit)
                 and any('owrh_uses2 matches 3..12' in x for x in oldfinish),
                 'scoped transaction no longer settles one three-use debit after slot success')
            oldfinish.insert(oldfinish.index(AWARD),f'scoreboard players set @s {PAID} 1')
        put('finish/'+pool,cond(f'score @s {from_origin} matches 1..2'),origin,aliasguard,*oldfinish)
        a,b,c=feet;x,y,z=target
        put('windfold/shape/'+pool,cond('dimension minecraft:overworld'),cond(f'loaded {pos(feet)}'),
            cond(f'loaded {pos(target)}'),cond(f'block {a} {b-1} {c} minecraft:{floor}'),
            cond(f'block {a} {b} {c} minecraft:air'),cond(f'block {a} {b+1} {c} minecraft:air'),
            cond(f'block {x} {y-1} {z} minecraft:moss_block'),cond(f'block {pos(target)} minecraft:fern'),'return 1')
        put('windfold/poll/'+pool,cond(f'score @s owwf_cap matches {code}'),'scoreboard players reset @s owwf_cap',
            cond('score #windfold owwf_gate matches 1'),*(cond(f'score #armed {k} matches 1') for k in (*DEPS,'owxsf_gate')),
            cond(call('eligible')),cond(call('windfold/shape/'+pool)),
            cond(f'entity @s[x={a+.5},y={b},z={c+.5},distance=..0.30,nbt={{OnGround:1b,DeathTime:0s}}]'),
            'execute if entity @s[nbt={Health:0.0f}] run return 0',cond(f'items entity @s weapon.mainhand {TOOL}'),
            'execute store result score #now owxsf_time run time query gametime',
            cond('score @s owwf_seen = #now owxsf_time'),'scoreboard players reset @s owwf_seen',
            'scoreboard players add @s owwf_leave 0',call('windfold/refresh/'+pool),
            f'scoreboard players set @s {from_origin} 2',call('windfold/strike/'+pool),
            f'scoreboard players reset @s {from_origin}','return 1')
    # No registration, arm, marker summoning, raw native hits, plants or inventory changes here.
    f['origins-windfold-shared-stock-proof.json']=json.dumps(dict(terrain=TERRAIN,survey=SURVEY,stock=STOCK,
        sites=rows,sharedPools=['#sf_'+r['pool'] for r in rows],distinctStockCount=3,unchangedRespawn=500,
        independentWear=False,qualityWindows=[8,14],nativePublisherRegistered=False,startsOff=True,
        markerSpawned=False,authenticatedClientTested=False),sort_keys=True,separators=(',',':'))+'\n'
    if scoped:
        key='origins-windfold-shared-stock-proof.json'
        report=json.loads(f[key])
        report.update(stock=SCOPED,integratedScopedPaidWear=True,deferredPaidWear=3,partialWear=0,
                      herbalistXpPerSettledHarvest=5,oneShotPaidXpWitness=True,requiresSameGlobalXpGate=True)
        f[key]=json.dumps(report,sort_keys=True,separators=(',',':'))+'\n'
    return f


def bundle(raw,terrain,survey,*,scoped=False):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(build(raw,terrain,survey,scoped=scoped).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('stock','terrain','survey','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--scoped',action='store_true',help='use exact deferred-wear + scoped Herbalist XP predecessor')
    a=p.parse_args();data=bundle(a.stock.read_bytes(),a.terrain,a.survey.read_bytes(),scoped=a.scoped)
    with a.out.open('xb') as f:f.write(data)
    print(sha(data))
