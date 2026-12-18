"""Recompute early L2–4 signed dry-path spacing; no entities, packs, or coordinates in the output."""
from argparse import ArgumentParser
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from ten_field_coverage import exact_graph,distances
from canonical_hunt_pilot import STAND as SWINUB
from frostpine_starter_habitats import SITES as FROST
from kettlecut_private_habitats import SITES as KETTLE
from zapdos_field_ledger import HOME as Z, DUNGEON as REED,LEDGER
from zapdos_mid_habitats import SITES as ZMID
from outwash_starter_habitats import HOME as M, SITES as OUTWASH
from ember_private_pilot import STAND as NUMEL
from quarry_ashlee_habitat import CINDERLINE,STAND as ASHLEE

TERRAIN_SHA='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'


def verify(p):
    h=sha256(p.read_bytes()).hexdigest()
    if h!=TERRAIN_SHA:
        raise ValueError('expected the exact signed Twelve Fields terrain')
    with ZipFile(p) as z:
     regions=json.loads(z.read('geometry-receipt.json'))['regions']
     cases=[
      ('Articuno',(-1176,116,-502),(-2160,-1090,-1499,-350),
       {'Frostpine Swinub L3':SWINUB,'Chingling L2':FROST['snow-ledge']['stand'],
        'Proposed Starly L3':(-1637,95,-606),'Moraine Intake approach':(-1792,91,-1120),
        'Kettlecut Hoothoot L4':KETTLE['spruce-lee']['stand']},
       [('Chingling L2','Moraine Intake approach'),('Chingling L2','Proposed Starly L3'),('Proposed Starly L3','Moraine Intake approach')]),
      ('Zapdos',Z,(605,2530,-1050,870),
       {'Leegrass Pidgey L2':LEDGER[0]['stand'],'Rushwater Spearow L2':LEDGER[1]['stand'],'Reedglass Sluice approach':REED,
        'Reedglass Aron L4':next(q['stand'] for q in ZMID.values() if q['level']==4)},
       [('Leegrass Pidgey L2','Rushwater Spearow L2'),('Rushwater Spearow L2','Reedglass Sluice approach'),('Reedglass Sluice approach','Reedglass Aron L4')]),
      ('Moltres',M,(-2140,210,490,2580),
       {'Ember Scrape Numel L2':NUMEL,'Outwash Rhyhorn L3':OUTWASH['basalt-shoulder']['stand'],
        'Cinderline Quarry approach':CINDERLINE,'Haul Basin Cyndaquil L5':ASHLEE},
       [('Outwash Rhyhorn L3','Ember Scrape Numel L2'),('Ember Scrape Numel L2','Cinderline Quarry approach'),('Cinderline Quarry approach','Haul Basin Cyndaquil L5')]),
     ]
     out={}
     for realm,home,extent,targets,joins in cases:
      g,_=exact_graph(z,regions,extent,set(targets.values()))
      d=distances(g,home,set(targets.values()))
      out[realm]={'fromSanctuary':{n:d.get(p) for n,p in targets.items()},
        'directPairs':{a+' → '+b:distances(g,targets[a],{targets[b]}).get(targets[b]) for a,b in joins}}
     return dict(sourceSHA256=h,mode='signed reciprocal dry geometry, never gameplay activation',realms=out)

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('terrain',type=Path)
    a=cli.parse_args()
    print(json.dumps(verify(a.terrain),indent=2))
