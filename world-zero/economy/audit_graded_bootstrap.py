"""Reproduce item dependencies, graded mastery, and paid repair cycles from exact sources."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from audit_starter_sinks import regression, only
from canonical_arrival import inputs
import canonical_tool_issue as tools
import canonical_workshops as workshops
import profession_chains as chains

COOK='df6859b9d88e75360cfd8a4d0955bc2911fa4ad9778bfe2cc42c9892be72ba25'
GAUGE='516968dbb22f5bded893dfa7aafd62ab799e89f05cf93adf9c51132fc6d5bbee'
RECIPE_GRADES=(1,2,3)

def expect(ok,note):
    if not ok: raise ValueError(note)

def exact_pack(path,digest):
    expect(sha256(path.read_bytes()).hexdigest()==digest,'exact private economy artifact required')
    return ZipFile(path)

def find(pack,suffix):
    keys=[k for k in pack.namelist() if k.endswith('/'+suffix+'.mcfunction')]
    expect(len(keys)==1,'private function ceased to be unique '+suffix)
    return pack.read(keys[0]).decode()

def private_effect(path):
    with exact_pack(path,COOK) as z:
        order=find(z,'cook/order')
        base=only(r'owxsh_paid run clear @s .* ([0-9]+)$',order)
        portion=only(r'item replace entity .*quality:1.* ([0-9]+)$',find(z,'cook/place/1'))
        ex=find(z,'field/exchange')
        spend=only(r'owcp_paid run clear @s .* ([0-9]+)$',ex)
        duration=only(r'effect give @s minecraft:water_breathing ([0-9]+) 0 true$',ex)
        delay=only(r'players add @s owcp_due ([1-9][0-9]*)$',ex)
        expect('quality:1' in order and base>=2 and portion==1 and spend==1,'Cook identity or payment drift')
    return dict(grade=1,input='river_pith',direct_debit=base,output='meltwater_cake',units=portion,consumed_for_effect=spend,
                water_breathing_seconds=duration,cooldown_ticks=delay,default_source_enabled=False)

def private_gauge(path):
    with exact_pack(path,GAUGE) as z:
        result={}
        for q in (2,3):
            ex=find(z,f'exchange/{q}')
            duration=only(r'effect give @s minecraft:slow_falling ([0-9]+) 0 true$',ex)
            delay=only(r'players add @s owra_due ([1-9][0-9]*)$',ex)
            expect(f'quality:{q}' in ex and ':reserve run return' in ex and ':consume_one' in ex
                and 'owra_paid matches 1' in ex,'exact grade, repair reserve or exact payment drift')
            result['Q'+str(q)]={'existing_poultices_used':1,'slow_falling_seconds':duration,'cooldown_ticks':delay}
        return result

def plan(recipes,target,grade):
    """Grade-minimum fresh-bench witness, including all direct prerequisites and mastery."""
    raw=Counter(); ranks=Counter(); orders=[]
    def get(item,q):
        if item not in recipes:
            raw[item,q]+=1; return
        r=recipes[item]
        profession=(r['realm'],r['profession'])
        # Every presently compiled ordinary profession representative in this
        # graph has a Q1 order; for Blacksmith and Artisan use the same order.
        while ranks[profession]<chains.MASTER[q]: get(item,1)
        for child,n in r['inputs'].items():
            for _ in range(n): get(child,q)
        orders.append([item,q])
        ranks[profession]+=1
    get(target,grade)
    expect(len(orders)<=24,'unexpected extended mastery path')
    return {'material_requests_by_grade':{f'{item}.Q{q}':n for (item,q),n in sorted(raw.items())},
            'ordered_paid_crafts':orders}

def q1_bootstrap(start,cut,cost,gain,limit=24):
    """One uninterrupted paid-service-qualified cycle per round; renew stock requires real harvest."""
    n=start; raw=0; rows=[]
    for _ in range(limit):
        earned,n_before=divmod(n,cut)
        raw+=earned
        if raw<cost:
            rows.append((earned,n_before,raw,'needs real reserve'))
            break
        raw-=cost
        n=n_before+gain
        expect(n<=start,'repair exceeds authored cap')
        rows.append((earned,n_before,raw,n))
    return rows

def audit(root,cook,gauge):
    old=regression(root)
    realms,_=inputs(root/'landmarks',root/'neutral')
    data=chains.compile_graph(json.loads(chains.BASE.read_text()))
    workshop=workshops.build(data,realms,moltres_reserve=True)
    issue=tools.build(realms)
    names={'articuno':'owze_dur','zapdos':'owrh_uses2','moltres':'owrh_uses3'}
    active={r['output']:r for r in data['recipes'] if 'craft/'+r['id']+'/1' in workshop}
    requests={}
    for item,r in active.items():
        for q in RECIPE_GRADES:
            body=workshop[f'craft/{item}/{q}']
            only(r'store success score @s owrp_ok run give @s .* (1)$',body)
            exact_or_better=r['realm'] in ('zapdos','moltres')
            for ingredient in r['inputs']:
                if exact_or_better:
                    for grade in range(q,4):
                        expect(chains.canonical_pred(data,ingredient,grade) in body,'missing accepted grade')
                    for grade in range(1,q):
                        expect(chains.canonical_pred(data,ingredient,grade) not in body,'illegal down-chain grade')
            by_key=requests.setdefault(item,{})
            by_key[f'Q{q}']={'production':1,'input_grade_rule':'at_least_requested' if exact_or_better else 'exact',
                'mastery_minimum':chains.MASTER[q],**plan(active,item,q)}
    cycles={}
    for realm,wear in names.items():
        start=only(fr'players set @s {wear} (\d+)$',issue['init/'+realm])
        r=old['repair'][realm]; cut=r['wear_per_successful_stock']; cost=r['material_units_per_repair']; gain=r['restored_uses'][0]
        steps=q1_bootstrap(start,cut,cost,gain)
        expect(len(steps)==24 and set(i[3] for i in steps)<=set(range(1,start+1)),'uninterrupted Q1 bootstrap stalled')
        expect(q1_bootstrap(0,cut,cost,gain)==[(0,0,0,'needs real reserve')],'repair from empty appeared')
        cycles[realm]=dict(issued=start,cut_success_cost=cut,q1_spend=cost,q1_restore=gain,traced_paid_cycles=len(steps),
            raw_units_from_actual_cuts=sum(s[0] for s in steps),raw_units_spent=len(steps)*cost,
            final_real_raw_reserve=steps[-1][2],final_uses=steps[-1][3],
            leaves_real_stock_required_when_no_further_cut=True)
    expect(old['moltres_actionable_remaining_uses']=={'Q1':[0,1,2],'Q2':[0],'Q3':[0]},'baseline residual regression changed, re-evaluate proposal')
    base_speed={}
    for q in RECIPE_GRADES:
        body=workshop[f'use/reedlock_poultice/{q}']
        duration=only(r'effect give @s minecraft:speed ([0-9]+) 0 true$',body)
        expect(':consume_one' in body and 'owrp_ok matches 1' in body,'canonical Alchemist effect debit drift')
        base_speed['Q'+str(q)]={'poultices_used':1,'speed_seconds':duration}
    return {'schema':'origins/graded-physical-stock-bootstrap/1','source_sha256':old['recipe_source_sha256'],
        'ordinary_workshop_outputs':requests,'uninterrupted_paid_q1_wear_cycles':cycles,
        'canonical_alchemist_speed':base_speed,'meltwater_cook_exact_private':private_effect(cook),'alchemist_split_gauge_exact_private':private_gauge(gauge),
        'no_authored_gold_tender':not old['authored_gold_tender_in_audited_scope'],
        'unactivated_graph_nodes':sorted(k for k,x in old['recipes'].items() if x['dormant_source']),
        'repair_reserve_proof':'no cut at less than three uses; all repair paths spend authentic material; advanced routes may also require Tier II',
        'known_moltres_residual_softlock':{'remaining_uses_with_only_q2_or_q3_fitting':[1,2],
                'canonical_refuses_high_at_nonzero':True,'fix_scope':'separate pinned optional workshop, not applied'},
        'model_limits':['paid-service-qualified','no interrupted hits','source cooldown and travel excluded',
            'ideal sustainable renewable gather is not free conversion','no prices, rates, balance or new native proof claimed']}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('root','cook','gauge'):p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.root,a.cook,a.gauge),indent=2,sort_keys=True))
