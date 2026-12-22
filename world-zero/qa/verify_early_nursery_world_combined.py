"""Independent exact packet merge, nursery guards and entire native dry-route audit."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
import verify_graded_corridor_entrances as v3
from compose_early_nursery_world_review import ANCESTOR,NURSERY,WORLD,CHANGED,h,need,records
from verify_broad_corridor_landforms import (SIGNED,CENTRAL,RIME_SHORE,RIME_OBS,SHROOMISH,MARSH_OBS,proof_slots,mask_at,OFF,opts)
from verify_signed_population_late_commercial_map import geom
from verify_early_corridor_landforms import PREVIOUS_BROAD
FULL='26c2773e3a4fa7be5825e8bdd3032dbea3249d426052eaef13268988c0d14d1a'
PROVIDER='e99dcd705ad97df68d40e34e8ba0cf1db25b70ec9d2ea3d97aeb74b56c8d64d8'
SURVEY='257120c982a366fd5a751040c48275921af54be6af2b271afc8e82544ad50129'
LAYOUT='1631f0a748fbc5850a34d10c00852b57184d55f5f925593d4336e0ec0f9bb16c'
EARLY={'articuno':{'Firwind Meadow':601,'Frostpine Upland':705,'Snowmelt Crossing':726},'zapdos':{'Low March Grove':1356,'Rainreed Verge':1016,'Sedgewater Hollow':1211},'moltres':{'Cinder Shoulder':1671,'Lower Emberwash':1521,'Red Ash Bench':1691}}
def nursery_opts(cx,cz):
    result=opts(cx,cz);n=f'region/r.{cx//32}.{cz//32}.mca';i=cx%32+32*(cz%32)
    if n in CHANGED and i in CHANGED[n]:result['commercial_shelf']=True;result['stormfern_hosts']=True
    return result

def verify(ancestor,nursery,world,candidate,signed,coverage,legacy,old_policy,provider,survey,layout,sources):
    need(tuple(h(p.read_bytes()) for p in (ancestor,nursery,world,candidate,signed,provider,survey,layout))==(ANCESTOR,NURSERY,WORLD,FULL,SIGNED,PROVIDER,SURVEY,LAYOUT),'wrong exact native inputs')
    provider=json.loads(provider.read_bytes());survey=json.loads(survey.read_bytes());layout=json.loads(layout.read_bytes())
    with ZipFile(ancestor) as a,ZipFile(nursery) as b,ZipFile(world) as c,ZipFile(candidate) as d:
        cm,dm=(json.loads(z.read('geometry-receipt.json')) for z in (c,d));need(cm['regions'].keys()==dm['regions'].keys() and len(dm['regions'])==56,'combined native roster')
        changed={n for n in cm['regions'] if c.read(n)!=d.read(n)};need(changed==set(CHANGED),'combined changed region differs');overlap=0;checkPackets=0
        for n,expected in CHANGED.items():
            ap,bp,cp,dp=[records(z.read(n)) for z in (a,b,c,d)];dn={i for i in bp if bp[i]!=ap.get(i)};dw={i for i in cp if cp[i]!=ap.get(i)};need(dn==set(expected) and not(dn&dw),'native packet overlap');need(cp.keys()==dp.keys(),'combined packet roster changed')
            need(all(dp[i]==(bp[i] if i in dn else p) for i,p in cp.items()),'merged region packet differs');checkPackets+=len(dn);overlap+=len(dn&dw)
        need(checkPackets==15 and overlap==0 and dm['dry_blocks']==cm['dry_blocks']+26==56368516 and dm['source_water']==228 and dm['terrain_chunks']==18815,'combined native census')
        prior=geom(a)[0];current=geom(d)[0];route=set()
        for _,_,x,y,z,mat in provider['exactPhysicalStates']:
            p=x,y,z;need(prior(p)==current(p) and current(p)['Name']==mat,'court/profession guard changed')
        for realm,r in survey['realms'].items():
            for x,y,z in r['route']:
                for dy in (-1,0,1,2):p=(x,y+dy,z);route.add(p);need(prior(p)==current(p),'nursery signed route envelope changed')
            for n in r['nodes']:
                x,y,z=n['host'];sx,sy,sz=n['stance']
                for p,m in (((x,y-1,z),n['hostSupport']),((sx,sy-1,sz),n['stanceSupport']),((sx,sy,sz),'minecraft:air'),((sx,sy+1,sz),'minecraft:air')):need(current(p)['Name']==m,'nursery host support or stance changed')
                need(current((x,y,z))['Name']==('minecraft:copper_ore' if n['resource']=='minecraft:raw_copper' else 'minecraft:air'),'actual ore or reserved fruit socket changed')
        sockets={tuple(v['at']) for n in layout['nodes'] if n['materialOutput']=='cobblemon:red_apricorn' for v in n['states']};ray={tuple(p) for n in layout['nodes'] for p in n['rayAirCells']}
        need(len(sockets)==61 and len(ray)==20 and all(current(p)=={'Name':'minecraft:air'} for p in sockets|ray),'native crop sockets or ray changed');need(len(route)==1452 and len(provider['exactPhysicalStates'])==276,'nursery/profession witness census changed')
        # Verify both exact prior broad receipt destinations separately.
        mid=cm['composition']['midCorridorLandformInfill']['realms'];early=cm['composition']['earlyCorridorLandformInfill']['realms']
    found,previous,protected=proof_slots(candidate,coverage,legacy,old_policy,sources);print('all 72/19,141 old sites, 276 provider and 1452 nursery envelope guards exact; full native graph next',file=sys.stderr,flush=True)
    savedFull,savedOpts=v3.FULL,v3.opts
    try:v3.FULL=FULL;v3.opts=nursery_opts;g=v3.V3Graph(candidate)
    finally:v3.FULL=savedFull;v3.opts=savedOpts
    wp=json.loads(signed.read_text())['candidateWaypoints'];center=g.distances(CENTRAL,{tuple(w['feet']) for w in wp}|{(-1289,105,-441),(-1287,105,-440)});count=paths=wide=0;routes={}
    for r in ('articuno','zapdos','moltres'):
        ww=[v for v in wp if v['realm']==r];home=next(tuple(w['feet']) for w in ww if w['category']=='sanctuary');rr=[v for v in found if v['realm'].lower()==r]
        destinations={n:tuple(p) for n,p in (mid[r]['broadDestinations']|early[r]['broadDestinations']).items()};expected=PREVIOUS_BROAD[r]|EARLY[r]
        targets={tuple(v['feet']) for v in ww}|{tuple(v[k]) for v in rr for k in ('bed','observer')}|set(destinations.values())
        if r=='articuno':targets|={RIME_SHORE,RIME_OBS}
        if r=='zapdos':targets|={SHROOMISH,MARSH_OBS}
        d=g.distances(home,targets)
        for w in ww:
            p=tuple(w['feet']);need((center[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name']);count+=2
        for v in rr:
            b,o=tuple(v['bed']),tuple(v['observer']);p=previous[v['site']];need((d[b],d[o])==(p['homeToBed'],p['homeToObserver']),'prior habitat route changed '+v['site']);paths+=2
        for n,p in destinations.items():need(d[p]==expected[n],'broad route changed '+n);wide+=1
        routes[r]={n:d[p] for n,p in destinations.items()}
        if r=='articuno':need((d[RIME_SHORE],d[RIME_OBS])==(3178,3183),'Rimewood wet-bank route changed')
        if r=='zapdos':need((d[SHROOMISH],d[MARSH_OBS])==(637,656),'Rushwater wet-bank route changed')
    need(count==42 and paths==144 and wide==18 and len(g.chunks)==18815 and protected==19141 and (center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'combined route census mismatch')
    for x,y,z in g.water:
        _,f=mask_at(g,x,z);need(not(f&(1<<(y+1+OFF))),'water incorrectly considered dry footing')
    return {'archive':FULL,'sharedAncestor':ANCESTOR,'nursery':NURSERY,'earlyWorld':WORLD,'nativeChunks':len(g.chunks),'nativePacketOverlap':0,'exactNurseryChangedPackets':checkPackets,'signedDistancesUnchanged':count,'priorHomeSiteDistancesUnchanged':paths,'broadDestinationDistancesUnchanged':wide,'exactBroadDistances':routes,'priorProtectedNativeRawCells':protected,'physicalSlotsByRealm':{'Articuno':24,'Zapdos':24,'Moltres':24},'courtProfessionGuards':276,'nurseryRouteEnvelopeCells':len(route),'emptyNativeCropSockets':len(sockets),'emptyEyeRayCells':len(ray),'physicalCopperNodes':3,'nativeApricornBlocksPlaced':0,'resourceCreditAuthorized':False,'waterSourcesUnchanged':228,'allWaterForbiddenAsDryFooting':True,'originalFishingBankDistances':[1673,1670],'rimewoodBankDistances':[3178,3183],'marshBankDistances':[637,656],'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('ancestor','nursery','world','candidate','signed','coverage','legacy','old_policy','provider','survey','layout'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
