"""Independent actual early native landform raw states, reserve, routes and fall safety."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno')]
import verify_graded_corridor_entrances as v3
from early_corridor_landform_infill import BASE,MASK,SITES,h,need
from verify_broad_corridor_landforms import (SIGNED,CENTRAL,RIME_SHORE,RIME_OBS,SHROOMISH,MARSH_OBS,proof_slots,seam_and_safety,mask_at,OFF,records,raw_states)
from sparse_world import parse_masks
FULL='723e9b1b9cd8981648bf96be22c3784fb0a1f083b83a43361fa53929ac586a3a'
PREVIOUS_BROAD={'articuno':{'Glacial Runoff Meadow':2560,'North Driftwood Grove':2690,'Upper Moraine Shoulder':2732},'zapdos':{'Dry Floodplain Channel':4032,'Sedge Terrace':3916,'Windbank Grove':3992},'moltres':{'Ash Scour Floor':2540,'Basalt Dike Shoulder':2670,'Cooled Clinker Shelf':2690}}
def raw(base,candidate,mask):
    masks=parse_masks(json.loads(decompress(mask.read_bytes())));new={r:set() for r in SITES};oldCount=added=0
    with ZipFile(base) as a,ZipFile(candidate) as b:
        x,y=(json.loads(z.read('geometry-receipt.json')) for z in (a,b));r=y['composition']['earlyCorridorLandformInfill'];carry=dict(y['composition']);carry.pop('earlyCorridorLandformInfill');need(carry==x['composition'],'previous lineage repinned')
        newRegions=set(y['regions'])-set(x['regions']);need(newRegions=={'region/r.-3.2.mca'}==set(r['newNativeRegions']),'unexpected new native region roster');need(x['regions'].keys()<=y['regions'].keys(),'prior native region missing')
        actual={n for n in y['regions'] if n not in x['regions'] or a.read(n)!=b.read(n)};need(actual==set(r['regions']),'changed actual region list differs')
        for n in sorted(actual):
            ap=records(a.read(n)) if n in x['regions'] else {};bp=records(b.read(n));need(ap.keys()<=bp.keys(),'prior packet lost');rx,rz=map(int,n[9:-4].split('.'));diff={i for i in bp if ap.get(i)!=bp[i]};need(diff==set(r['regions'][n]['changedPackets']),'changed packet identity differs')
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;before=raw_states(ap[i]) if i in ap else {};after=raw_states(bp[i]);need(all(after.get(p)==m for p,m in before.items()),'old native raw state changed');oldCount+=len(before);cols={p[::2] for p in before}
                for p in after.keys()-before.keys():
                    X,Z=cx*16+p[0],cz*16+p[2];need(p[::2] not in cols,'added to old occupied column');realms=[realm for realm,c in SITES.items() if c['bounds'][0]<=X<=c['bounds'][1] and c['bounds'][2]<=Z<=c['bounds'][3]];need(len(realms)==1,'new column outside uniquely authored site');realm=realms[0];need(masks[realm].get((cx,cz),(0,)*16)[p[2]]&(1<<p[0]),'new column outside signed realm reserve');new[realm].add((X,Z));added+=1
        need(sum(map(len,new.values()))==r['newTerrainColumns']==237025,'early native column count mismatch');need(added==r['newDryBlocks']==y['dry_blocks']-x['dry_blocks'],'early native voxel count mismatch');need(x['source_water']==y['source_water']==228,'water scopes changed');prior=x['composition']['midCorridorLandformInfill']['realms']
        return new,r,prior,{'changedNativeRegions':len(actual),'newNativeRegions':sorted(newRegions),'newTerrainColumns':sum(map(len,new.values())),'nativeDryCellsAdded':added,'originalRawStatesInChangedPacketsExact':oldCount,'nativeChunks':y['terrain_chunks']}
def verify(base,candidate,mask,signed,coverage,legacy,old_policy,sources):
    need((h(base.read_bytes()),h(candidate.read_bytes()),h(mask.read_bytes()),h(signed.read_bytes()))==(BASE,FULL,MASK,SIGNED),'wrong exact inputs')
    new,r,previous,counts=raw(base,candidate,mask);found,past,protected=proof_slots(candidate,coverage,legacy,old_policy,sources);print('early signed reserve/raw prior and original 72 slots exact',file=sys.stderr,flush=True)
    saved=v3.FULL
    try:v3.FULL=FULL;g=v3.V3Graph(candidate)
    finally:v3.FULL=saved
    realmProof={};newDest={};oldDest={}
    for realm,cfg in SITES.items():
        realmProof[realm]=seam_and_safety(g,new[realm],cfg,r['realms'][realm],base);print(realm,realmProof[realm]['newReachableDryColumns'],realmProof[realm]['newFreeEdgeSafetyProbes'],file=sys.stderr,flush=True)
        newDest[realm]={n:tuple(v) for n,v in r['realms'][realm]['broadDestinations'].items()};oldDest[realm]={n:tuple(v) for n,v in previous[realm]['broadDestinations'].items()}
    wp=json.loads(signed.read_text())['candidateWaypoints'];center=g.distances(CENTRAL,{tuple(w['feet']) for w in wp}|{(-1289,105,-441),(-1287,105,-440)});count=paths=oldBroad=0
    for realm in SITES:
        ww=[v for v in wp if v['realm']==realm];home=next(tuple(w['feet']) for w in ww if w['category']=='sanctuary');rr=[v for v in found if v['realm'].lower()==realm]
        targets={tuple(v['feet']) for v in ww}|{tuple(v[k]) for v in rr for k in ('bed','observer')}|set(newDest[realm].values())|set(oldDest[realm].values())
        if realm=='articuno':targets|={RIME_SHORE,RIME_OBS}
        if realm=='zapdos':targets|={SHROOMISH,MARSH_OBS}
        d=g.distances(home,targets)
        for w in ww:
            p=tuple(w['feet']);need((center[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed old route changed '+w['name']);count+=2
        for v in rr:
            b,o=tuple(v['bed']),tuple(v['observer']);p=past[v['site']];need((d[b],d[o])==(p['homeToBed'],p['homeToObserver']),'prior site route changed '+v['site']);paths+=2
        for name,p in oldDest[realm].items():need(d[p]==PREVIOUS_BROAD[realm][name],'prior V5 broad destination changed '+name);oldBroad+=1
        if realm=='articuno':need((d[RIME_SHORE],d[RIME_OBS])==(3178,3183),'Rimewood dry route changed')
        if realm=='zapdos':need((d[SHROOMISH],d[MARSH_OBS])==(637,656),'Rushwater dry route changed')
        realmProof[realm]['homeToNewDestinations']={n:d[p] for n,p in newDest[realm].items()}
    need(count==42 and paths==144 and oldBroad==9 and (center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'old route census/fishing mismatch')
    for x,y,z in g.water:
        _,f=mask_at(g,x,z);need(not(f&(1<<(y+1+OFF))),'water incorrectly became dry footing')
    return {'base':BASE,'archive':FULL,**counts,'signedDistancesUnchanged':count,'priorHomeSiteDistancesUnchanged':paths,'priorBroadDestinationDistancesUnchanged':oldBroad,'priorProtectedNativeRawCells':protected,'physicalSlotsByRealm':{'Articuno':24,'Zapdos':24,'Moltres':24},'waterSourcesUnchanged':228,'allWaterForbiddenAsDryFooting':True,'originalFishingBankDistances':[1673,1670],'rimewoodBankDistances':[3178,3183],'marshBankDistances':[637,656],'realms':realmProof,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','mask','signed','coverage','legacy','old_policy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
