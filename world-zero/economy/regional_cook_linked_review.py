"""Reconstruct exact original Cook peers and compose linked expansion OFF."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import json
from fractions import Fraction
from math import ceil

import regional_cook_expansion as expansion
import rushwater_siltbud_cook as rush
import ember_scrape_sootcap_cook as ember
from galespine_lee_spall import records
from stormfern_usable_repair_reserve import bundle,js,need

FINAL='bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c'
EXPANSION='2345edaa34b9846e6025b906a4cb910d63282e80573c631330729b6583f45874'
WORKSHOP=rush.WORKSHOP
SHORE=rush.SHORE
NAMES={
    2:'ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip',
    3:'ORIGINS-Ember-Scrape-Sootcap-Cook-LINKED-OFF.zip',
}

def packet_scope(raw,area):
    xmin,xmax,zmin,zmax=area;chunks=defaultdict(set)
    for cx in range(xmin//16,xmax//16+1):
        for cz in range(zmin//16,zmax//16+1):chunks[(cx//32,cz//32)].add((cx,cz))
    out={}
    with ZipFile(BytesIO(raw)) as z:
        for (rx,rz),cs in sorted(chunks.items()):
            name=f'region/r.{rx}.{rz}.mca'
            packets=records(z.read(name)) if name in z.namelist() else {}
            for cx,cz in cs:
                index=cx%32+32*(cz%32)
                out[cx,cz]=packets.get(index)
    return out

def final_compatibility(progression,final):
    need((expansion.h(progression),expansion.h(final))==(expansion.PROGRESSION,FINAL),'exact progression and final broad map required')
    info={}
    for realm,area in expansion.AREAS.items():
        before,oldregions=expansion.native_area(progression,area);after,newregions=expansion.native_area(final,area)
        oldpack=packet_scope(progression,area);newpack=packet_scope(final,area)
        need(before==after and oldpack==newpack,'final broad map changed local native Cook chunks')
        info[str(realm)]={'decodedVoxels':len(before),'localChunkSlots':len(oldpack),'nativeNonemptyPackets':sum(x is not None for x in oldpack.values()),
                         'localPacketsByteIdentical':True,'decodedVoxelsExact':True,'priorRegions':oldregions,'finalRegions':newregions}
    return {'schema':'origins/regional-cook-final-local-compatibility/1','source':expansion.PROGRESSION,'final':FINAL,
            'active':False,'nativeGlobalRouteAudit':False,'localScopes':info}

def originals(root,dc8,workshop,shore):
    need((expansion.h(dc8),expansion.h(workshop),expansion.h(shore))==(expansion.DC8,WORKSHOP,SHORE),'exact signed original Cook dependencies required')
    raw={2:rush.compile_pack(rush.bind(root,dc8),workshop,shore),3:ember.compile_pack(ember.bind(root,dc8),workshop,shore)}
    need({k:expansion.h(v) for k,v in raw.items()}==expansion.PINS,'historical original Cook archive did not reproduce exact pin')
    return raw

def q1_pacing(shore):
    # Exact signed source evidence; ideal cooldown-only bound is not a measured
    # Fishing or multiplayer cadence. Two Articuno beds are supervised hand-harvest.
    with ZipFile(BytesIO(shore)) as z:
        meta=json.loads(z.read('origins-shore-cook-profession-xp.json'))
        need(meta['paidCookQ1']==8 and meta['firstPaidRecipeBonus']==8,'reviewed Articuno paid Cook XP changed')
        nodes=[k for k in z.namelist() if k.startswith('data/origins_private_shore_pith/function/node/')]
        need(len(nodes)>=2,'two original Shore beds missing')
        code='\n'.join(z.read(k).decode() for k in z.namelist() if k.startswith('data/origins_private_shore_pith/function/'))
        need('scoreboard players add #west owxsh_due 600' in code and 'scoreboard players add #south owxsh_due 600' in code,
             'original Shore cooldown changed')
    rows={}
    for realm,pools,cooldown,cost,xp,bonus in (('Articuno',2,600,2,8,8),('Zapdos',3,700,2,6,6),('Moltres',4,840,3,8,8)):
        orders=ceil((576-bonus)/xp);units=orders*cost
        floor_ticks=(ceil(units/pools)-1)*cooldown
        rate=Fraction(pools*20*3600*xp,cooldown*cost)
        rows[realm]={'pools':pools,'cooldownTicks':cooldown,'unitsPerPaidQ1':cost,'xpPerQ1':xp,'firstBonus':bonus,
                     'paidOrdersTo576':orders,'successfulRawUnitsTo576':units,'idealRegrowthFloorMinutes':float(Fraction(floor_ticks,1200)),
                     'idealSteadyXpPerHour':float(rate)}
    return {'modeledOnly':True,'measuredPlayerCadence':False,'supervisedShoreNotFishing':True,'rows':rows}

def build(root,dc8,progression,final,workshop,shore):
    source=originals(root,dc8,workshop,shore)
    proof=expansion.bind(root,dc8,progression)
    added=expansion.compile_expansion(proof)
    need(expansion.h(added)==EXPANSION,'previous qualified expansion archive changed')
    compat=final_compatibility(progression,final)
    linked={realm:expansion.link_base(raw,realm) for realm,raw in source.items()}
    members={'ORIGINS-Canonical-Workshops-OFF.zip':workshop,'Shore-Field-Cook-Scoped-XP-OFF.zip':shore,
             'ORIGINS-Regional-Cook-Expansion-OFF.zip':added,**{NAMES[k]:v for k,v in linked.items()}}
    manifest={'schema':'origins/regional-cook-linked-review/1','active':False,'nativePlayed':False,'visualApproval':False,
              'originalCookArchives':{str(k):expansion.h(v) for k,v in source.items()},
              'members':{k:expansion.h(v) for k,v in sorted(members.items())},'finalCompatibility':compat,
              'publishedV8Composition':False,'stockCostQualityXpChanged':False,'q1CookPacing':q1_pacing(shore)}
    raw=bundle({**{'REVIEW_ONLY/'+k:v for k,v in members.items()},'Linked-Review-Proof.json':js(manifest)})
    return raw,manifest,source

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('root','dc8','progression','final','workshop','shore','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--original-dir',type=Path)
    a=p.parse_args();raw,report,source=build(a.root,*(getattr(a,k).read_bytes() for k in ('dc8','progression','final','workshop','shore')))
    with a.out.open('xb') as f:f.write(raw)
    if a.original_dir:
        for realm,data in source.items():
            with (a.original_dir/f'original-{realm}.zip').open('xb') as f:f.write(data)
    print(json.dumps({'archive':expansion.h(raw),**report},sort_keys=True))
