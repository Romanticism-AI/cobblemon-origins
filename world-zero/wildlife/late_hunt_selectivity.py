"""Use exact Anvil to distinguish surveyed approaches from a feasible first late host group."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
from zipfile import ZipFile

from gustbreak_private_habitats import SITES, REGION, NATIVE, read_region
from outwash_starter_habitats import sense
from slagveil_private_habitat import pin
from ten_field_coverage import distances, exact_graph
from twelve_field_campaign import ATLAS_PIN, TWELVE_TERRAIN, archive_meta

CAMPAIGN='345918ed055f5246524b94c9738ca50f35f970eb5b958f882e7aa8510a7032d9'
GUST_RECEIPT='9c556c56dc6768e46813c887b59fe590d04ebb8fd263210e0b7cb5dfcbd441d0'
NON_DRY={'water','lava','powder_snow','bubble_column'}
RADIUS=8


def local(blocks, at):
    """Physical surface/obstruction proxy only; not biome, LOS AI, or live wind."""
    x,y,z=at
    floor=blocks.get((x,y-1,z))
    if not floor or floor in NON_DRY or any((x,y+i,z) in blocks for i in range(3)):
        raise ValueError(f'Unknown stance/bed floor or headroom: {at}')
    top={}
    for (a,b,c),m in blocks.items():
        if abs(a-x)<=RADIUS and abs(c-z)<=RADIUS and ((a,c) not in top or top[a,c][0]<b):
            top[a,c]=b,m
    # A lateral obstruction is a solid block in the nominal two-high view at the sampled stance elevation.
    # Do not read beyond the pinned region for windows at its boundary.
    rays={}
    for name,dx,dz in [('east',1,0),('west',-1,0),('north',0,-1),('south',0,1)]:
        rays[name]=next((i for i in range(1,RADIUS+1)
             if (x+dx*i,y+1,z+dz*i) in blocks),None)
    return dict(floor=floor,localSurfaceColumns=len(top),openEyeCardinals=sum(v is None for v in rays.values()),
                firstEyeHeightBarrierByCardinal=rays,
                wetTopColumns=sum(m in NON_DRY for _,m in top.values()),
                upperReliefWithinEight=max(v for v,_ in top.values())-(y-1),
                lowerReliefWithinEight=(y-1)-min(v for v,_ in top.values()),
                topMaterialCounts=dict(sorted(Counter(m for _,m in top.values()).items())),
                firstCoverOverSeat=next((i for i in range(3,17) if (x,y+i,z) in blocks),None))


def audit(terrain,atlas,campaign,gust_receipt):
    for p,h in ((terrain,TWELVE_TERRAIN),(atlas,ATLAS_PIN),(campaign,CAMPAIGN),(gust_receipt,GUST_RECEIPT)):pin(p,h)
    source=json.loads(campaign.read_text())
    receipt=json.loads(gust_receipt.read_text())
    if (receipt['region_sha256']!=NATIVE or not receipt['zero_players'] or not receipt['clean_stop']
            or not receipt['temporary_chunk_tickets_released'] or receipt['authenticated_client_verified']
            or receipt['natural_spawning_verified'] or receipt['hunt_ai_battle_rewards_verified']):
        raise ValueError('Expected exact no-player command witness, not an ecology test')
    atlas_rows=archive_meta(atlas)['huntSurvey']
    regions=defaultdict(list)
    for r in atlas_rows:
        x,y,z=r['feet']
        if not RADIUS<=x%512<512-RADIUS or not RADIUS<=z%512<512-RADIUS:
            raise ValueError('A window crosses an unhandled Anvil sibling')
        regions[x//512,z//512].append(r)
    rows=[];native=[]
    with ZipFile(terrain) as f:
        hashes=json.loads(f.read('geometry-receipt.json'))['regions']
        for (rx,rz),batch in sorted(regions.items()):
            name=f'region/r.{rx}.{rz}.mca'
            b=f.read(name)
            if sha256(b).hexdigest()!=hashes[name]['sha256']:raise ValueError('Anvil census hash')
            blocks=read_region(b,rx,rz)
            for r in batch:
                realm=r['realm']
                d=source['realms'][realm]
                prior=next(q for q in d['knownHuntSurveys'] if q['site']==r['name'])
                home=prior['nativeDryEdges'];a,m,l=(v['homeDryEdges'] for v in d['milestones'])
                cut={'Starter':(0,a),'Middle':(a,m),'Late':(m,l)}[prior['band']]
                if prior['specimenLevel']!=r['speciesLevel'] or not cut[0]<home<cut[1]:
                    raise ValueError('Species tier no longer matches physical ordering')
                path=r['paths'][0]
                rows.append({**prior,'realm':realm,'stance':r['feet'],
                    'positionInMilestoneBracketPercent':float(round(100*Fraction(home-cut[0],cut[1]-cut[0]),1)),
                    'rayLength':r['rayLength'],'retreatNetRise':path[-1][1]-path[0][1],
                    'retreatMaximumRise':max(p[1] for p in path)-path[0][1],
                    'exposureAtObservationStance':local(blocks,r['feet'])})
            del blocks
        b=f.read(REGION)
        if sha256(b).hexdigest()!=NATIVE:raise ValueError('Exact native-proven hunt region changed')
        blocks=read_region(b,4,-2)
        graph,_=exact_graph(f,hashes,(625,2530,-1060,950),set())
        measured=distances(graph,(672,79,290),{s['stand'] for s in SITES.values()})
        # The route from one living ecology bed to the other is not one arbitrary rectangle.
        a,c=(s['stand'] for s in SITES.values())
        inter=distances(graph,a,{c})[c]
        for k,s in SITES.items():
            w=receipt['beds'][k]
            if (w['species']!='cobblemon:'+s['root'].lower() or w['level']!=s['level'] or not w['uncatchable']
                 or (w['exact_entities'],w['live_floors'],w['live_clearance'])!=(1,9,27)):
                raise ValueError('Different native host specimen or witnessed clearance')
            bed=s['bed']; sight,ray=sense(s['stand'],bed)
            if any(p in blocks for p in ray):raise ValueError('Exact authored watch ray must stay open')
            native.append(dict(zone=s['label'],species=s['root'],level=s['level'],
                specimenBed=bed,watch=s['stand'],retreat=s['exit'],dryHomeEdges=measured[s['stand']],
                eyeDistance=round(sight,3),bedExposure=local(blocks,bed),
                directNativeCommandProven=True,liveActorOrAiProven=False))
    rows.sort(key=lambda r:(r['realm'],r['specimenLevel'],r['nativeDryEdges']))
    return dict(schema='origins/twelve-field-late-hunt-selectivity/1',terrain=TWELVE_TERRAIN,atlas=ATLAS_PIN,
                campaign=CAMPAIGN,noPlayerCommandReceipt=GUST_RECEIPT,surveyStances=rows,
                futureHostGroup=dict(name='Gustbreak Moor',wouldStartOff=True,dryEdgesBetweenStances=inter,
                    specimens=native,territorialWarningIsNotAggression=True,noNewActivationOrRewards=True,
                    caveat='Only bed occupancy is native-tested; eligible player, scheduling, population, permissions and native movement are unproved.'),
                verifiedNaturalSpawning=False,verifiedHuntWithAuthenticatedPlayer=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('terrain','atlas','campaign','gust-receipt','out'):p.add_argument('--'+n,type=Path,required=True)
    v=vars(p.parse_args());out=v.pop('out')
    result=audit(**v)
    with out.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
