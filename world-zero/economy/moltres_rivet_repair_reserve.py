"""Keep one unit of the Cistern Fitting recipe reachable after Blackglass Rivet (OFF)."""
import argparse
import json
from pathlib import Path
import re

from stormfern_usable_repair_reserve import (
    P, NS, WORKSHOP, SHORE, bundle, js, need, read, sha,
)

REVIEW_WORKSHOP = '75cd0c64644de79fa84bc9fe9487f9ef519c34d93f49b495dafe6790ad1eb016'
REVIEW_SHORE = '75953b082928e9a742c781d2f3c2667530083017d117b36649712ac7c6792b45'
BLACKGLASS = '24b05644caff36b1b63fe0e12a32f6ffa5c3bb887f541e2eeb89d653238c2a92'
SOURCES = {WORKSHOP: SHORE, REVIEW_WORKSHOP: REVIEW_SHORE}
GUARD = NS + ':safety/moltres_rivet_reserve'
COPPER = {q: f'minecraft:raw_copper[custom_data~{{origins_realm_harvest:{{realm:3,gather:1b,quality:{q}}}}},custom_model_data=423233]' for q in (1, 2, 3)}
FITTING = {q: f'minecraft:copper_ingot[custom_data~{{origins_craft:{{key:"cistern_fitting",quality:{q}}}}},custom_model_data=423244]' for q in (1, 2, 3)}
RIVET = 'minecraft:copper_ingot[custom_data~{origins_craft:{key:"blackglass_rivet",quality:1}},custom_model_data=423243]'
PICK = 'minecraft:wooden_pickaxe[custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}},custom_model_data=423232]'
SUM, COUNT, WEAR = 'owmr_sum', 'owmr_count', 'owrh_uses3'


def build(workshop, blackglass, shore):
    workshop_sha = sha(workshop)
    need(workshop_sha in SOURCES, 'unrecognized exact Workshop predecessor')
    files = read(workshop, workshop_sha)
    mine = read(blackglass, BLACKGLASS)
    peer = read(shore, SOURCES[workshop_sha])
    def source(key):
        return files[P + key + '.mcfunction'].decode()
    for g, maximum in ((1, 2), (2, 0), (3, 0)):
        use = source(f'use/cistern_fitting/{g}')
        need(FITTING[g] in use and f'{WEAR} matches 0..{maximum}' in use
             and 'tag=owrh.issued3' in use and PICK in use, 'Cistern repair authority changed')
    for n in ('basalt_shoulder','calcite_rib','dry_fan'):
        harvest = mine[f'data/origins_canonical_blackglass/function/harvest/{n}.mcfunction']
        need(f'{WEAR} matches 3..12'.encode() in harvest and
             f'players remove @s {WEAR} 3'.encode() in harvest, 'mine must consume fixed three wear')
    fitting = source('craft/cistern_fitting/1')
    need(f'run clear @s {RIVET} 1' in fitting and f'run clear @s {COPPER[1]} 1' in fitting
         and fitting.count('scoreboard players set @s owrp_due 1') == 2
         and 'conservation/deliver/craft/cistern_fitting/1' in fitting,
         'Q1 companion recipe terms changed')
    path = P + 'safety/moltres_rivet_reserve.mcfunction'
    need(path not in files and not any(s in source('load') for s in (SUM, COUNT)), 'reserved objective collision')
    files[P + 'load.mcfunction'] += ''.join(f'scoreboard objectives add {name} dummy\n' for name in (SUM, COUNT)).encode()
    count = lambda item: f'execute store result score @s {COUNT} run clear @s {item} 0'
    # Quantity ≥3 guarantees at least one eligible-for-Q1 unit survives the
    # unchanged ordered two-unit debit. No anticipated mine output is counted.
    rows = [f'scoreboard players set @s {SUM} 0']
    for g in (1,2,3):
        rows += [count(COPPER[g]), f'scoreboard players operation @s {SUM} += @s {COUNT}']
    rows += [f'execute if score @s {SUM} matches 3.. run return 1',
             'execute unless entity @s[tag=owrh.issued3] run return 0',
             f'execute unless score @s {WEAR} matches 0..12 run return 0', count(PICK),
             f'execute unless score @s {COUNT} matches 1.. run return 0']
    # A Q1 fitting can always be used by the time the remaining three-use
    # harvests are consumed (0/1/2 remains); Q2/3 admitted only if already usable.
    for g in (1,2,3):
        rows += [count(FITTING[g]),
                 f'execute if score @s {COUNT} matches 1..' +
                 ('' if g == 1 else f' if score @s {WEAR} matches 0') + ' run return 1']
    rows += ['return 0']
    files[path] = ('\n'.join(rows) + '\n').encode()
    guard = f'execute unless function {GUARD} run return run tellraw @s ' + json.dumps({
        'text': 'Keep one Blackglass Copper for a Cistern Fitting, or carry a fitting that can service your pick. Nothing spent.'
    })
    for g in (1,2,3):
        exact = [COPPER[q] for q in range(g,4)]
        for suffix in ('craft','craft/check'):
            key = f'{suffix}/blackglass_rivet/{g}'
            lines = source(key).splitlines()
            counts = [mt[1] for ln in lines if (mt := re.search(r'run clear @s (.+) 0$',ln))]
            need(counts == exact,'Rivet recipe grade or read order changed')
            boundary = [i for i,ln in enumerate(lines) if
                        ln.startswith('execute unless function origins_professions:' + ('space' if suffix.endswith('/check') else 'conservation/select_slot') + ' ')]
            need(len(boundary)==1,'Rivet reserve boundary missing')
            charges = [(i,mt[1]) for i,ln in enumerate(lines) if (mt := re.search(r'run clear @s (.+) 1$',ln))]
            need(charges == [] if suffix.endswith('/check') else
                 [v for _,v in charges] == [p for p in exact for _ in range(2)]
                 and min(i for i,_ in charges)>boundary[0], 'Rivet debit ordering changed')
            lines.insert(boundary[0],guard)
            files[P+key+'.mcfunction']=('\n'.join(lines)+'\n').encode()
    files['origins-moltres-rivet-repair-reserve.json'] = js({
        'schema':'origins/moltres-rivet-repair-reserve/1','active':False,
        'predecessorWorkshopSha256':workshop_sha,'blackglassSha256':BLACKGLASS,
        'unchangedRecipeDebits':True,'unchangedOutputAndPractice':True,
        'notAnEmergencyGrant':True,'requiresMatchingShorePeer':True,
    })
    output = bundle(files)
    for name,key in (('origins-shore-cook-paid-delivery.json','workshopPeer'),
                     ('origins-shore-cook-profession-xp.json','workshopCraftXpSha256')):
        info=json.loads(peer[name])
        need(info[key]==workshop_sha,'Shore Cook references a different Workshop')
        info[key]=sha(output)
        peer[name]=js(info)
    return output,bundle(peer)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('workshop','blackglass','shore','out-workshop','out-shore'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args()
    outputs=build(*(getattr(a,n).read_bytes() for n in ('workshop','blackglass','shore')))
    for path,raw in zip((a.out_workshop,a.out_shore),outputs,strict=True):
        with path.open('xb') as fp:fp.write(raw)
        print(sha(raw),path)


if __name__=='__main__': main()
