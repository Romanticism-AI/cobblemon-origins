"""Verify exact OFF Slatejaw Gible treads, safe retreat and released Cobblemon cue without running Minecraft."""
import argparse
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from slatejaw_gully import records,load,sight,walking,WATCH,RETREAT

ARCHIVE='48c6cbc99f51719dfe7cdc925bd9f427a3eff35fae3c6729f620f0d8fa8ced25'
MEMBER='region/r.-2.4.mca'
REGION='31ed1ae9ca93db8018682e0950bf4673455b567f643afc91c5cbe759fe4b5a0f'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
DEN=(-775,133,2289)
SILL=(-774,133,2289)
APPROACH=(-772,134,2291)
def digest(x):return sha256(x).hexdigest()

def verify(geometry,cobblemon):
    if digest(geometry.read_bytes())!=ARCHIVE or digest(cobblemon.read_bytes())!=MOD:
        raise ValueError('Wrong Slatejaw optional geometry or official Cobblemon release')
    with ZipFile(geometry) as z: r=z.read(MEMBER)
    if digest(r)!=REGION:raise ValueError('Wrong native Slatejaw region')
    b=load(records(r))
    for x,y,z in (DEN,SILL,APPROACH):
        if b.get((x,y-1,z))!='minecraft:tuff' or any((x,y+i,z) in b for i in range(3)):
            raise ValueError('Tread or clearance changed')
    out=walking(b,DEN,SILL);trail=walking(b,APPROACH,RETREAT)
    if len(out)!=2 or APPROACH in out or any(p in out for p in trail):
        raise ValueError('Native ambush sweep intersects retreat')
    for x,y,z in out:
        for height in (.4,.5,.6,.7):
            aim=(x+.5,y+height,z+.5)
            if sight(b,APPROACH,aim) is not None or sight(b,RETREAT,aim) is None:
                raise ValueError('Expected mutual sight at approach and blocked retreat ray')
    with ZipFile(cobblemon) as z:
        species=z.read('data/cobblemon/species/generation4/gible.json')
        poser=z.read('assets/cobblemon/bedrock/pokemon/posers/0443_gible/gible.json')
        cue=z.read('assets/cobblemon/bedrock/pokemon/animations/0443_gible/gible.animation.json')
    g=json.loads(species);clip=json.loads(cue)['animations']['animation.gible.cry']
    if (g['baseScale'],g['hitbox']['width'],g['hitbox']['height'])!=(.75,.93,.93) or json.loads(poser)['animations']['cry']!="q.bedrock_stateful('gible', 'cry')" or clip['animation_length']!=1.5 or clip['sound_effects']['0.25']['effect']!='pokemon.gible.cry':
        raise ValueError('Exact body or warning cue changed')
    return {'archive':ARCHIVE,'region':REGION,'member':MEMBER,'den':DEN,'sill':SILL,'actualTriggerTread':APPROACH,'watch':WATCH,
            'retreat':RETREAT,'retreatDryEdges':len(trail)-1,'routeFromDenToSillEdges':len(out)-1,
            'exactTuffTreads':3,'exactAirClearanceCells':9,'minimumPlayerClearance':round(hypot(1.2,1.2),4),
            'eightLookAndRetreatHeightsVerified':True,'gibleAssetSha256':{'species':digest(species),'poser':digest(poser),'cry':digest(cue)},
            'nativeClientLaunched':False,'geometryOrSiteInstalled':False}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path);p.add_argument('cobblemon',type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
