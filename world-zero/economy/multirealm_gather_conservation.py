"""Exact current-baseline OFF shared gathering lease/conservation correction."""
from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from stormfern_usable_repair_reserve import bundle,js,need,read

PINS={
 'Frostpine':'0073250a10e432b9685d7ec146feeab5cfedab50c936fe87cf0bc01e6293b828',
 'Stormfern':'544e058ca4ddcbe87607955d4eeb533695bd57440cb7912f5f1eaa45f681232b',
 'Blackglass-Copper':'7ffdf71aa3db2bd0f6f849b23a0ee3ac8a9921b43a79f62a360b5330752ffe83',
 'Workshops':'308a9fe4f9e24b17dd22e3429d6ce1e0b06fbf5c605bfcb7eae78337b234e356',
 'Repair-Kit':'59187fbabb8af8c7012d6f02ea6f8520b913428d2acc8daf83b46b595c3ff458'}
RECIPES='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'

@dataclass(frozen=True)
class Realm:
    pack:str;ns:str;nodes:tuple;holder:str;owner:str;lease:str;clock:str;now:str;identity:str;wear:str;paid:str;atomic:bool
    @property
    def path(self):return 'data/'+self.ns+'/function/'

LANES=(
 Realm('Frostpine','origins_canonical_frostpine',('kettle','outwash','shoulder'),'#ft_','owxft_owner','owxft_lock','#global','owxft_now','owze_id','owze_dur','owxft_paid',False),
 Realm('Stormfern','origins_canonical_stormfern',('bank','clay','shelf'),'#sf_','owxsf_owner','owxsf_until','#now','owxsf_time','owrh_id','owrh_uses2','owxsf_result',False),
 Realm('Blackglass-Copper','origins_canonical_blackglass',('basalt_shoulder','calcite_rib','dry_fan'),'#','owxb_owner','owxb_lease','#global','owxb_now','owrh_id','owrh_uses3','owxb_placed',True))

def sha(raw):return sha256(raw).hexdigest()
def name(pack):return f'ORIGINS-Canonical-{pack}-OFF.zip'
def message(text):return 'tellraw @s '+json.dumps({'text':text})
def transform(files,lane):
    files=dict(files);p=lane.path
    need({k.removeprefix(p+'hit/').removesuffix('.mcfunction') for k in files if k.startswith(p+'hit/')}==set(lane.nodes),'exact shared node membership changed')
    for node in lane.nodes:
        path=p+'hit/'+node+'.mcfunction';rows=files[path].decode().splitlines()
        old=f'execute unless score @s {lane.wear} matches '
        guard=[i for i,x in enumerate(rows) if x.startswith(old)]
        need(len(guard)==1,'exact wear eligibility changed')
        i=guard[0]
        need(rows[i].startswith(old+('3..12 ' if lane.atomic else '1..12 ')),'wrong prior wear floor')
        # Only a *different* live lease on this same owner blocks a new
        # claim. Expired unloaded nodes don't hold players indefinitely;
        # existing current claim can still finish, preserving oldest work.
        here=lane.holder+node
        guards=[f'execute unless score {here} {lane.owner} = @s {lane.identity} if score {lane.holder+other} {lane.owner} = @s {lane.identity} if score {lane.holder+other} {lane.lease} > {lane.clock} {lane.now} run return run '+message('Finish your current resource node or let its claim expire before taking another.') for other in lane.nodes if other!=node]
        if not lane.atomic:
            rows[i]=rows[i].replace('matches 1..12','matches 3..12')
        rows[i:i]=guards;files[path]=('\n'.join(rows)+'\n').encode()
        finish=p+('harvest/' if lane.atomic else 'finish/')+node+'.mcfunction'
        body=files[finish].decode().splitlines()
        paid=[j for j,x in enumerate(body) if x.startswith(f'execute unless score @s {lane.paid} matches 1 ')]
        need(len(paid)==1,'exact successful delivery receipt missing')
        wear=f'scoreboard players remove @s {lane.wear} 3'
        if lane.atomic:
            need(body.count(wear)==1 and body.index(wear)>paid[0],'Blackglass successful three-use wear changed')
        else:
            need(body.count(f'function {lane.ns}:wear')==1 and body.index(f'function {lane.ns}:wear')>paid[0],'old final wear boundary changed')
            body.insert(paid[0]+1,wear)
            body.insert(0,f'execute unless score @s {lane.wear} matches 3..12 run return 0')
            files[finish]=('\n'.join(body)+'\n').encode()
    if not lane.atomic:
        wearpath=p+'wear.mcfunction';lines=files[wearpath].decode().splitlines()
        need(lines[0]==f'scoreboard players remove @s {lane.wear} 1' and len(lines)==3,'old partial wear source changed')
        # Preserve old global 6-tick swing cooldown, even on first two hits.
        files[wearpath]=('\n'.join(lines[1:])+'\n').encode()
    return files

def residual(files,path,obj,grade,old_threshold):
    rows=files[path].decode().splitlines()
    prefix=f'execute unless score @s {obj} matches 0..{old_threshold} run return run tellraw @s '
    hits=[i for i,x in enumerate(rows) if x.startswith(prefix)]
    need(len(hits)==1 and rows.count(f'scoreboard players add @s {obj} 12')==1,'exact premium repair rules changed')
    i=hits[0];rows[i]=f'execute unless score @s {obj} matches 0..2 run return run '+message('Wait until fewer than three working uses remain. No item spent.')
    j=rows.index(f'scoreboard players add @s {obj} 12')
    need(any('item modify' in x for x in rows[:j]) and any('matches 1 run return 0' in x for x in rows[:j]),'premium paid unit boundary changed')
    rows[j]=f'scoreboard players set @s {obj} 12'
    if 'Stormfern' in path or 'stormfern' in path:
        rows[-1]=message(f'Stormkeeper Shears restored to 12 uses. One Q{grade} Wrap spent.')
    files[path]=('\n'.join(rows)+'\n').encode()

def build(inputs,recipe_source):
    need(sha(recipe_source)==RECIPES,'exact current approved recipe source required')
    graph=json.loads(recipe_source);by={r['id']:r['inputs'] for r in graph['recipes']}
    need(by['stormfern_wrap']=={'stormfern_fiber':2} and by['blackglass_rivet']=={'blackglass_copper':2} and by['cistern_fitting']=={'blackglass_rivet':1,'blackglass_copper':1},'repair costs changed')
    need(set(inputs)==set(PINS),'exact five current canonical peers required')
    files={k:read(inputs[k],v) for k,v in PINS.items()}
    kit=files['Repair-Kit'];repair=next(v.decode() for k,v in kit.items() if k.endswith('/repair.mcfunction'))
    need('owze_dur matches 0..3' in repair and 'scoreboard players add @s owze_dur 9' in repair,'Articuno basic repair changed')
    out={lane.pack:transform(files[lane.pack],lane) for lane in LANES}
    residual(out['Stormfern'],LANES[1].path+'service/grade/3.mcfunction','owrh_uses2',3,0)
    out['Workshops']=dict(files['Workshops'])
    for q in (2,3):
        residual(out['Workshops'],f'data/origins_professions/function/use/cistern_fitting/{q}.mcfunction','owrh_uses3',q,0)
    final={name(k):bundle(v) for k,v in out.items()}
    # Existing Articuno repair-kit bytes stay exact; no economy is installed automatically.
    final[name('Repair-Kit')]=inputs['Repair-Kit']
    metadata={'schema':'origins/current-baseline-multirealm-conservation/1','active':False,
        'sourceRecipeSha256':RECIPES,'predecessor':{name(k):v for k,v in PINS.items()},
        'members':{k:sha(v) for k,v in sorted(final.items())},'notV8Composition':True,
        'successfulExtractionCost':3,'stockPerSuccessfulExtraction':1,'leaseTicksUnchanged':100,
        'singleLiveLeasePerPlayerPerRealm':True,'interruptedWorkCostsWear':False,
        'premiumResidualRepairCap':12,'gradeTimingUnchanged':True,'existingPricesAndPaidInputsUnchanged':True,
        'modeledUninterruptedBasicCycles':{k:uninterrupted(cost,dose) for k,cost,dose in (('Articuno',2,9),('Zapdos',2,8),('Moltres',3,10))},
        'modeledOnlyNoPlayerTelemetry':True}
    return bundle({**{'REVIEW_ONLY/'+k:v for k,v in final.items()},'Conservation-Proof.json':js(metadata)})

def reachable_basic(wear,stock,cost,accessible=True):
    """Exact potential from current completed-cut budget, no free material."""
    return type(wear) is int and 0<=wear<=12 and type(stock) is int and stock>=0 and stock+(wear//3 if accessible else 0)>=cost

def uninterrupted(cost,dose,cycles=24):
    # Start with a real issued 12-use tool and no stock; pay each repair
    # using only outputs of completed three-use cuts, no minted starter reserve.
    use=12;raw=0;cuts=spent=0
    for _ in range(cycles):
        n=use//3;raw+=n;cuts+=n;use-=3*n
        need(raw>=cost,'real material shortfall');raw-=cost;spent+=cost
        need(use+dose<=12,'Q1 repair exceeds existing tool cap');use+=dose
    return dict(cycles=cycles,cuts=cuts,spent=spent,rawReserve=raw,remainingWear=use)

def lease_permitted(owner,current,claims,now):
    # model of exact per-node guard, includes already-held lease continuation
    here=claims.get(current)
    if here is not None and here[0]==owner and here[1]>now:return True
    return not any(k!=current and who==owner and until>now for k,(who,until) in claims.items())

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('canonical_runtime',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();source=Path(__file__).resolve().parents[1]/'profession_chains.json'
    raw=build({k:(a.canonical_runtime/name(k)).read_bytes() for k in PINS},source.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw))
