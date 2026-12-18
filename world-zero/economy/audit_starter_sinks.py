"""Read-only canonical private workshop inputs, repair sinks and wear margins."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W),str(W/'moltres')]
from canonical_arrival import inputs
import canonical_workshops as workshop
import canonical_frostpine as frost
import canonical_repair_kit as kit
import canonical_stormfern as storm
import canonical_blackglass as black
import profession_chains as chains

def only(pattern,text):
    hit=re.findall(pattern,text,re.M)
    if len(hit)!=1:raise ValueError('authored command drift: '+pattern)
    return int(hit[0])

def regression(root):
    realms,_=inputs(root/'landmarks',root/'neutral')
    graph=chains.compile_graph(json.loads(chains.BASE.read_text()))
    by_output={r['output']:r for r in graph['recipes']}
    combined={'moltres_reserve':True}
    files=workshop.build(graph,realms,**combined)
    frost_cmd=frost.build(frost.bind(root))
    storm_cmd=storm.build(*storm.bind(root))
    black_cmd=black.build(black.bind(root)['nodes'])
    kit_cmd=kit.build(realms['articuno'])

    def flatten(output):
        if output not in by_output:return {output:1}
        materials={}
        for i,n in by_output[output]['inputs'].items():
            for k,v in flatten(i).items():materials[k]=materials.get(k,0)+n*v
        return materials
    prices={}
    for row in graph['recipes']:
        recipe=row['id']
        active=f'craft/{recipe}/1' in files
        prices[recipe]={'realm':row['realm'],'profession':row['profession'],
                        'immediate_inputs':row['inputs'],'base_materials':flatten(row['output']),
                        'compiled_in_canonical_workshop':active,'outputs_per_order':1,
                        'dormant_source':row.get('dormant_source',False)}
        if active==prices[recipe]['dormant_source']:
            raise ValueError('canonical workshop and dormant-source pricing disagree')
        if active:
            for q in (1,2,3):
                cmd=files[f'craft/{recipe}/{q}']
                only(r'store success score @s owrp_ok run give @s .* (1)$',cmd)

    # Frostpine and Stormfern spend one use on each accepted strike. Inspect
    # each exact node's transition to finish and canonical deposited +1, not
    # marketing prose or the separate private payout-only alternates.
    def tracked(pack,obj):
        step=only(fr'^scoreboard players remove @s {obj} (\d+)$',pack['wear'])
        hits={only(r'hits matches (\d+) run return run function .*:finish/',cmd)+1
              for k,cmd in pack.items() if k.startswith('hit/')}
        if hits!={3} or step!=1 or any(not row.endswith(' 1') for row in pack['deliver/1'].splitlines()):
            raise ValueError('staged harvest cost/payout drift')
        return step*next(iter(hits))
    wear_f=tracked(frost_cmd,'owze_dur')
    wear_s=tracked(storm_cmd,'owrh_uses2')
    wear_b={only(r'^scoreboard players remove @s owrh_uses3 (\d+)$',cmd)
            for k,cmd in black_cmd.items() if k.startswith('harvest/')}
    if wear_b!={3} or any(not row.endswith(' 1') for row in black_cmd['deliver/1'].splitlines()):
        raise ValueError('atomic Blackglass successful harvest cost/payout drift')
    for ii in range(1,7):
        debit=kit_cmd[f'debit/{ii}']
        commands=re.findall(r'clear @s .* (\d+)$',debit,re.M)
        if sum(map(int,commands))!=2:raise ValueError('Stillwing kit cost drift')

    art=[only(r'^scoreboard players add @s owze_dur (\d+)$',kit_cmd['repair'])]
    z=[only(r'^scoreboard players add @s owrh_uses2 (\d+)$',storm_cmd[f'service/grade/{i}']) for i in (1,2,3)]
    m=[only(r'^scoreboard players add @s owrh_uses3 (\d+)$',files[f'use/cistern_fitting/{i}']) for i in (1,2,3)]
    units=(2,flatten('stormfern_wrap')['stormfern_fiber'],flatten('cistern_fitting')['blackglass_copper'])
    recovery={}
    for realm,cost,spend,gains in zip(('articuno','zapdos','moltres'),(wear_f,wear_s,next(iter(wear_b))),units,(art,z,m),strict=True):
        recovery[realm]=dict(wear_per_successful_stock=cost,material_units_per_repair=spend,
            restored_uses=gains,net_yield_material_equivalent=[str(Fraction(g,cost)-spend) for g in gains],
            minimum_material_cost=spend)
    if recovery['articuno']['restored_uses']!=[9] or z!=[8,10,12] or m!=[10,12,12] or units!=(2,2,3):
        raise ValueError('observed canonical repair economy drift')
    black_threshold=[only(r'owrh_uses3 matches 0\.\.(\d+)',files[f'use/cistern_fitting/{i}']) for i in (1,2,3)]
    if black_threshold!=[2,0,0]:raise ValueError('Moltres service guard drift')
    if '#cut_uses owrp_reserve 3' not in files['load'] or 'owrp_nextfiber matches 2..' not in files['safety/stormfern_reserve']:
        raise ValueError('Zapdos repair reserve drift')
    if 'owrp_mreserve matches 3..' not in files['safety/moltres_reserve']:
        raise ValueError('Moltres reserve candidate drift')
    runtime_commands='\n'.join(files.values())+'\n'+'\n'.join(kit_cmd.values())+'\n'+'\n'.join(storm_cmd.values())
    # Narrow actual settlement-command scan; never a claim about the rest of ORIGINS.
    if re.search(r'\b(?:give|clear|item replace) .*\bminecraft:gold_(?:ingot|nugget)\b',runtime_commands):
        raise ValueError('new gold tender/output in audited scope')
    return {'schema':'origins/starter-workshop-material-sinks/1','scope':'canonical private workshops incl. reviewed optional Moltres reserve',
            'recipe_source_sha256':sha256(chains.BASE.read_bytes()).hexdigest(),'authored_gold_tender_in_audited_scope':False,
            'recipes':prices,'repair':recovery,
            'reserves':{'zapdos':'Preserve a wrap or enough Fiber/affordable harvest for two Fiber after Poultice.',
                        'moltres':'Optional exact reserve keeps one Copper after a Rivet or an actionable Fitting/future harvest.',
                        'articuno':'Two Timber per basic Repair Kit; ordinary trade fixture is read-only.',
                        'currency':'No cross-realm exchange or Gold sink enabled by this audit.'},
            'moltres_actionable_remaining_uses':{'Q1':[0,1,2],'Q2':[0],'Q3':[0]},
            'large_scale_stock_claim':'none; decimal fractions are per successful material-equivalent only',
            'runtime_executed':False}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('evidence_root',type=Path)
    print(json.dumps(regression(p.parse_args().evidence_root),indent=2,sort_keys=True))
