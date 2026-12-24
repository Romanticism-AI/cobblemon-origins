"""Independent physical review of the 17 sole replacement-held ground beds.

Read exact existing 72-bed policy, actual Anvil packets and released Cobblemon
species. Never relevel, repin, activate, broaden the 40 active-review roster or
accept agent-reviewed species as user-approved. The native insertion fixture
can consume the translated exact floor/body envelope independently.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
from hashlib import sha256
from macro_water_species_candidates import read,need,air,wet,dry,body_cells,canray,MOD
from verify_signed_population_late_commercial_map import geom
import json,math

POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
MAP='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
REASON='creative replacement ecology requires independent native insertion review'

def h(raw):return sha256(raw).hexdigest()
def solid_floor(s):return dry(s) or s.get('Name') in {'minecraft:terracotta','minecraft:smooth_basalt','minecraft:tuff_bricks'}
def build(archive,policy,mod):
    read(archive,MAP);raw=read(policy,POLICY);source=json.loads(raw);read(mod,MOD)
    need(source['geometry']==MAP and source['physicalBeds']==72 and source['staticGroundCandidates']==40 and source['heldBeds']==32 and source['nativeActivation'] is False and source['ratesApproved'] is False,'exact held source')
    selected=[r for r in source['rows'] if r['disposition']=='HELD' and r['holds']==[REASON]]
    need(len(selected)==17 and Counter(r['canonicalApproval'] for r in selected)=={'user_approved':2,'agent_reviewed':15},'replacement cohort selection drift')
    rows=[];regions={}
    with ZipFile(archive) as a,ZipFile(mod) as b:
        cell,packet,_=geom(a);paths={Path(n).stem:n for n in b.namelist() if n.startswith('data/cobblemon/species/generation') and n.endswith('.json')}
        for row in selected:
            x,y,z=row['bed'];ox,oy,oz=row['observer'];site=row['site'];fam=row['family'];species=row['species'];native=b.read(paths[species.split(':')[1]]);nd=json.loads(native)
            need(h(native)==row['nativeSpeciesSha256'],'native source drift '+site)
            width=max(nd['hitbox']['width'],nd['hitbox']['width']*nd['baseScale']);height=max(nd['hitbox']['height'],nd['hitbox']['height']*nd['baseScale'])
            moving=nd['behaviour']['moving'];walk=moving.get('walk',{});flight=moving.get('fly',{}).get('canFly',False)
            need(not flight and walk.get('canWalk',True) and not walk.get('avoidsLand',False) and width==row['conservativeWidth'] and height==row['conservativeHeight'],'ground or body proof drift '+site)
            body=set(body_cells(x+.5,y,z+.5,width,height));floor={(xx,y-1,zz) for xx,yy,zz in body if yy==y}
            need(body and floor and all(air(cell(p)) for p in body) and all(solid_floor(cell(p)) for p in floor),'raw replacement body or floor unavailable '+site)
            need(solid_floor(cell((ox,oy-1,oz))) and air(cell((ox,oy,oz))) and air(cell((ox,oy+1,oz))) and canray(cell,(ox+.5,oy+1.62,oz+.5),(x+.5,y+height*.6,z+.5)),'observer/ray proof drift '+site)
            region=row['nativeRegion'];regions.setdefault(region,h(a.read(region)));need(regions[region]==row['regionSha'],'exact region drift '+site)
            chunks={(p[0]//16,p[2]//16) for p in body|floor|{(ox,oy,oz)}};chunkpins={f'{cx},{cz}':h(packet(cx,cz)) for cx,cz in sorted(chunks)}
            def relative(points):return [[px-x,py-y,pz-z,cell((px,py,pz))] for px,py,pz in sorted(points)]
            rows.append({'site':site,'slot':row['slot'],'family':fam,'species':species,'level':row['level'],'realm':row['realm'],'approval':row['canonicalApproval'],'temperament':row['canonicalPlacement']['temperament'],'requiredCharacterLevel':row['characterLevelFloor'],'requiredRegionalMilestone':row['regionalMilestoneFloor'],'cooldownMinTicks':row['cooldownMinTicks'],'cooldownMaxTicks':row['cooldownMaxTicks'],'nativeRegion':region,'regionSha':regions[region],'chunkPacketSha':chunkpins,'nativeSpeciesPath':paths[species.split(':')[1]],'nativeSpeciesSha256':h(native),'baseScale':nd['baseScale'],'conservativeWidth':width,'conservativeHeight':height,'bed':row['bed'],'observer':row['observer'],'floorRelative':relative(floor),'bodyRelative':relative(body),'observerSupportExact':True,'observerEyeRaySampled':True,'nativeRuntimeApproved':False,'independentTypedGateRequired':True})
    return {'schema':'origins/held-ground-replacement-insertion-envelope/1','sourcePolicySha256':POLICY,'geometry':MAP,'releasedCobblemonSha256':MOD,'sourceHeldBeds':32,'selectedStaticGroundReplacements':17,'currentStaticGroundRosterUnchanged':40,'currentNativeActiveBedsUnchanged':0,'userApprovedRootsInSelectedSites':2,'agentReviewedSelectedSites':15,'exactRegionFiles':regions,'rawBodyCells':sum(len(r['bodyRelative']) for r in rows),'rawFloorCells':sum(len(r['floorRelative']) for r in rows),'runtimeActivation':False,'repin':False,'rows':rows}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('policy',type=Path);p.add_argument('mod',type=Path);print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
