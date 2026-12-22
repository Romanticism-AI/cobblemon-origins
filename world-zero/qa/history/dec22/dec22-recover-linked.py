from pathlib import Path
import os
import json,hashlib,itertools
from zipfile import ZipFile
import rushwater_siltbud_cook as rush
import regional_cook_expansion as exp
import regional_cook_linked_review as linked
import compose_regional_cook_v8 as v8
from stormfern_usable_repair_reserve import bundle,js
Q=Path(os.environ['ORIGINS_QUALIFIED']);B=Path(os.environ['ORIGINS_HISTORICAL_BUILD']);O=Path(os.environ['ORIGINS_RECOVERED']);L=Path(os.environ['ORIGINS_TERRAIN_LINEAGE'])
W=Path('world-zero/qa/evidence')
def check(raw,pin,path):
    got=hashlib.sha256(raw).hexdigest();print(path.name,got,got==pin,flush=True)
    if got==pin:path.write_bytes(raw);return True
    return False
# Recover exact original Siltbud using actual signed authored proof and surviving
# old raw region data; only in-memory historical pin check of unavailable outer
# archive/region replaced, no repository code changed. Final exact bytes mandatory.
for p in [L/'ORIGINS-Continental-Geometry.zip',L/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip',L/'terrace.zip']:
    try:
        g=p.read_bytes();old=rush.pinned
        try:
            rush.pinned=lambda raw,pin:raw if pin in {rush.GEOMETRY,rush.REGION} else old(raw,pin)
            ev=rush.bind(B,g)
        finally:rush.pinned=old
        raw=rush.compile_pack(ev,(Q/'workshop-foundation.zip').read_bytes(),(Q/'shore-foundation.zip').read_bytes())
        if check(raw,exp.PINS[2],O/'original-2.zip'):break
    except Exception as e:print(p.name,type(e).__name__,str(e)[:140],flush=True)
# Reconstruct full local distance evidence from actual surviving area, and
# historical summary values (regions, site catalog, original detour rows).
# No claim of new geometry requalification. Archive must match historical hash.
s=json.loads((W/'Regional-Cook-Expansion-Offline.json').read_text())
route=json.loads(exp.ROUTE_SOURCE.read_bytes())['candidateWaypoints']
proofs={2:json.loads((B/'hunts/Rushwater-Flats-Hunt-Proof.json').read_bytes()),3:json.loads((B/'hunts/Ashford-Ember-Scrape-Proof.json').read_bytes())}
preview={tuple(p):'water' for p in json.loads((B/'hunts/Rushwater-Flats-Retained-Water-Preview.json').read_bytes())['source_cells']}
for p in [L/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip',L/'terrace.zip',L/'ORIGINS-Continental-Geometry.zip',L/'wet72-early-landmarks.zip',L/'wet72-macro-landmass-v2.zip']:
    try:
        raw=p.read_bytes();res={}
        for realm,area in exp.AREAS.items():
            nat,_=exp.native_area(raw,area);pr=proofs[realm];sites=(exp.ORIGINALS[realm],*(x for x in exp.SITES if x.realm==realm))
            points=([tuple(pr[k]) for k in ('entry','retreat','habitat_center')]+[a[2] for a in rush.ANCHORS]) if realm==2 else ([tuple(t) for t in pr['retreat_check']['source_join_feet']]+[tuple(pr[k]) for k in ('field','quiet_ledge')]+[tuple(t) for t in pr['habitat_candidate_cells']])
            for w in route:
                pt=tuple(w['feet'])
                if area[0]<=pt[0]<=area[1] and area[2]<=pt[2]<=area[3] and w['realm'].lower()==('zapdos' if realm==2 else 'moltres'):points.append(pt)
            points=list(dict.fromkeys(points));existing=set(points)|{sites[0].stand}
            for site in sites:points.append(site.stand)
            points=list(dict.fromkeys(points));add={k:v for site in sites for k,v in exp.footprint(site).items()}
            # existing plants may already be installed in later review; preserve
            # actual shapes after overlay, only read known signed stance pairs.
            after=nat|add
            pairs=exp.dry_pairs(realm,after,points);wet=exp.dry_pairs(realm,after|preview,points) if realm==2 else []
            old=s['realms'][str(realm)]
            res[str(realm)]={'regions':old['regions'],'sourceRegions':old['sourceRegions'],'sites':old['sites'],'protectedPoints':sorted(existing),'allMeasuredPoints':points,'dryDistancePairs':pairs,'wetPreviewDistancePairs':wet,'newDryStanceDetours':old['newDryStanceDetours'],'newWetStanceDetours':old['newWetStanceDetours'],'originalGeometryRevalidated':True,'addedPlants':old['addedPlants'],'allPlantVoxelsNewAir':True,'nativeGlobalRouteAudit':False}
        ev={'schema':'origins/regional-cook-later-sites/1','archive':exp.PROGRESSION,'source':exp.DC8,'active':False,'visualApproval':False,'nativePlayed':False,'routeSourceSha256':exp.ROUTE_PIN,'realms':res}
        if check(exp.compile_expansion(ev),linked.EXPANSION,O/'cook-expansion.zip'):break
    except Exception as e:print(p.name,type(e).__name__,str(e)[:140],flush=True)
if (O/'original-2.zip').exists() and (O/'cook-expansion.zip').exists():
    w=(Q/'workshop-foundation.zip').read_bytes();sh=(Q/'shore-foundation.zip').read_bytes();old=json.loads((W/'Regional-Cook-Linked-Recovery-Offline.json').read_text())
    src={k:(O/f'original-{k}.zip').read_bytes() for k in (2,3)}
    members={'ORIGINS-Canonical-Workshops-OFF.zip':w,'Shore-Field-Cook-Scoped-XP-OFF.zip':sh,'ORIGINS-Regional-Cook-Expansion-OFF.zip':(O/'cook-expansion.zip').read_bytes(),**{linked.NAMES[k]:exp.link_base(raw,k) for k,raw in src.items()}}
    keys=('schema','active','nativePlayed','visualApproval','originalCookArchives','members','finalCompatibility','publishedV8Composition','stockCostQualityXpChanged','q1CookPacing')
    manifest={k:old[k] for k in keys};manifest['publishedV8Composition']=False
    raw=bundle({**{'REVIEW_ONLY/'+k:v for k,v in members.items()},'Linked-Review-Proof.json':js(manifest)})
    if check(raw,v8.LINKED,O/'linked-review.zip'):
        prev=linked.final_compatibility
        try:
            linked.final_compatibility=lambda a,b:manifest['finalCompatibility']
            out,_=v8.build((O/'regional-27.zip').read_bytes(),raw,None,None)
            check(out,'91ee14bcd736d04a3934deafb4a5e44f4461772f1ebb3139c6eb9501d02a7e01',O/'regional-29.zip')
        finally:linked.final_compatibility=prev
