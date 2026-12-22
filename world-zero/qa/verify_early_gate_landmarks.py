"""Exact early-landmark native raw delta, nursery guards and full dry graph."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
import verify_graded_corridor_entrances as v3
from early_gate_landmark_composition import BASE,PRIOR,SITES,h,need
from compose_early_nursery_world_review import CHANGED,WORLD
from verify_early_nursery_world_combined import nursery_opts,PROVIDER,SURVEY,LAYOUT,EARLY,PREVIOUS_BROAD
from verify_early_corridor_landforms import raw as early_raw,MASK,SIGNED
from verify_broad_corridor_landforms import CENTRAL,RIME_SHORE,RIME_OBS,SHROOMISH,MARSH_OBS,proof_slots,seam_and_safety,mask_at,OFF,records,raw_states
from verify_signed_population_late_commercial_map import geom
FULL='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
def raw_delta(prior,base,candidate,new):
    with ZipFile(prior) as a,ZipFile(base) as b,ZipFile(candidate) as c:
        x,y=(json.loads(z.read('geometry-receipt.json')) for z in (b,c));r=y['composition']['earlyGateLandmarkComposition'];carry=dict(y['composition']);carry.pop('earlyGateLandmarkComposition');need(carry==x['composition'],'prior composition altered');need(x['regions'].keys()==y['regions'].keys(),'region roster altered')
        actual={n for n in x['regions'] if b.read(n)!=c.read(n)};need(actual==set(r['regions']),'changed region list mismatch');added=removed=materials=oldExact=0
        for n in sorted(actual):
            ap=records(a.read(n)) if n in a.namelist() else {};bp,cp=(records(z.read(n)) for z in (b,c));need(bp.keys()==cp.keys(),'changed packet roster');rx,rz=map(int,n[9:-4].split('.'));diff={i for i in bp if bp[i]!=cp[i]};need(diff==set(r['regions'][n]['changedPackets']) and not(diff&set(CHANGED.get(n,()))),'changed exact nursery or unexpected packet')
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;aa=raw_states(ap[i]) if i in ap else {};bb,cc=raw_states(bp[i]),raw_states(cp[i]);need(all(cc.get(q)==v for q,v in aa.items()),'pre-early original raw changed');oldExact+=len(aa);oldcols={p[::2] for p in aa}
                for q in bb.keys()|cc.keys():
                    if bb.get(q)==cc.get(q):continue
                    p=cx*16+q[0],cz*16+q[2];need(any(p in cols for cols in new.values()),'edit outside new early authored column');need(not(q[::2] in oldcols),'edit to pre-early occupied column')
                    if q not in bb:added+=1
                    elif q not in cc:removed+=1
                    else:materials+=1
        need(added-removed==r['netNewDryCells']==y['dry_blocks']-x['dry_blocks']==1812,'native delta differs');need(x['source_water']==y['source_water']==228 and x['terrain_chunks']==y['terrain_chunks']==18815,'native water/chunk census differs')
        return {'changedRegions':len(actual),'addedCells':added,'removedCells':removed,'changedMaterials':materials,'earlierRawStatesExact':oldExact,'nurseryPacketsChanged':0}
def verify(prior,early,base,candidate,mask,signed,coverage,legacy,old_policy,provider,survey,layout,sources):
    need(tuple(h(p.read_bytes()) for p in (prior,early,base,candidate,mask,signed,provider,survey,layout))==(PRIOR,WORLD,BASE,FULL,MASK,SIGNED,PROVIDER,SURVEY,LAYOUT),'wrong exact inputs')
    new,earlyReview,midReview,_=early_raw(prior,early,mask);delta=raw_delta(prior,base,candidate,new)
    found,previous,protected=proof_slots(candidate,coverage,legacy,old_policy,sources)
    provider=json.loads(provider.read_bytes());survey=json.loads(survey.read_bytes());layout=json.loads(layout.read_bytes());route=set();guard=set()
    with ZipFile(base) as a,ZipFile(candidate) as b:
        before,after=geom(a)[0],geom(b)[0]
        for _,_,x,y,z,mat in provider['exactPhysicalStates']:
            p=x,y,z;need(before(p)==after(p) and after(p)['Name']==mat,'provider guard changed');guard.add(p)
        for r in survey['realms'].values():
            for x,y,z in r['route']:
                for dy in (-1,0,1,2):p=x,y+dy,z;route.add(p);need(before(p)==after(p),'nursery route envelope changed')
            for n in r['nodes']:
                x,y,z=n['host'];sx,sy,sz=n['stance']
                for p in ((x,y-1,z),(sx,sy-1,sz),(sx,sy,sz),(sx,sy+1,sz),(x,y,z)):need(before(p)==after(p),'nursery host/stance changed')
        sockets={tuple(v['at']) for n in layout['nodes'] if n['materialOutput']=='cobblemon:red_apricorn' for v in n['states']};ray={tuple(p) for n in layout['nodes'] for p in n['rayAirCells']};need(len(sockets)==61 and len(ray)==20 and all(before(p)==after(p)=={'Name':'minecraft:air'} for p in sockets|ray),'nursery reserved socket/air changed');need(len(provider['exactPhysicalStates'])==276 and len(route)==1452,'nursery guard count mismatch')
    print('all old native/raw nursery and 72 site guards exact; full actual graph next',file=sys.stderr,flush=True)
    savedFull,savedOpts=v3.FULL,v3.opts
    try:v3.FULL=FULL;v3.opts=nursery_opts;g=v3.V3Graph(candidate)
    finally:v3.FULL=savedFull;v3.opts=savedOpts
    realmProof={}
    for realm,cfg in SITES.items():
        realmProof[realm]=seam_and_safety(g,new[realm],cfg,earlyReview['realms'][realm],prior);print(realm,realmProof[realm]['newReachableDryColumns'],realmProof[realm]['newFreeEdgeSafetyProbes'],file=sys.stderr,flush=True)
    wp=json.loads(signed.read_text())['candidateWaypoints'];center=g.distances(CENTRAL,{tuple(w['feet']) for w in wp}|{(-1289,105,-441),(-1287,105,-440)});count=paths=wide=0;routes={}
    for r in SITES:
        ww=[v for v in wp if v['realm']==r];home=next(tuple(w['feet']) for w in ww if w['category']=='sanctuary');rr=[v for v in found if v['realm'].lower()==r];dest={n:tuple(p) for n,p in (midReview[r]['broadDestinations']|earlyReview['realms'][r]['broadDestinations']).items()};expected=PREVIOUS_BROAD[r]|EARLY[r]
        targets={tuple(v['feet']) for v in ww}|{tuple(v[k]) for v in rr for k in ('bed','observer')}|set(dest.values())
        if r=='articuno':targets|={RIME_SHORE,RIME_OBS}
        if r=='zapdos':targets|={SHROOMISH,MARSH_OBS}
        d=g.distances(home,targets)
        for w in ww:
            p=tuple(w['feet']);need((center[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name']);count+=2
        for v in rr:
            b,o=tuple(v['bed']),tuple(v['observer']);p=previous[v['site']];need((d[b],d[o])==(p['homeToBed'],p['homeToObserver']),'prior habitat route changed '+v['site']);paths+=2
        for n,p in dest.items():need(d[p]==expected[n],'broad route changed '+n);wide+=1
        routes[r]={n:d[p] for n,p in dest.items()}
        if r=='articuno':need((d[RIME_SHORE],d[RIME_OBS])==(3178,3183),'Rimewood wet-bank route changed')
        if r=='zapdos':need((d[SHROOMISH],d[MARSH_OBS])==(637,656),'Rushwater wet-bank route changed')
    need(count==42 and paths==144 and wide==18 and len(g.chunks)==18815 and protected==19141 and (center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'prior route census')
    for x,y,z in g.water:
        _,f=mask_at(g,x,z);need(not(f&(1<<(y+1+OFF))),'water incorrectly dry footing')
    return {'base':BASE,'archive':FULL,**delta,'nativeChunks':len(g.chunks),'signedDistancesUnchanged':count,'priorHomeSiteDistancesUnchanged':paths,'broadDestinationDistancesUnchanged':wide,'exactBroadDistances':routes,'priorProtectedNativeRawCells':protected,'physicalSlotsByRealm':dict.fromkeys(('Articuno','Zapdos','Moltres'),24),'providerCourtGuards':276,'nurseryRouteEnvelopeCells':len(route),'emptyCropSockets':61,'emptyRayCells':20,'physicalCopperNodes':3,'waterSourcesUnchanged':228,'allWaterForbiddenAsDryFooting':True,'originalFishingBankDistances':[1673,1670],'rimewoodBankDistances':[3178,3183],'marshBankDistances':[637,656],'realmEarlySafety':realmProof,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('prior','early','base','candidate','mask','signed','coverage','legacy','old_policy','provider','survey','layout'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
