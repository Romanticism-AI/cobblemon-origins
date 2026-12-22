"""Static Lotad surface and Shroomish dry woodland-margin models only."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json,sys
WORLD=Path(__file__).resolve().parents[2];sys.path[:0]=[str(WORLD/p) for p in ('','platform','continental','qa','moltres','wildlife','economy','zapdos')]
from rushwater_marsh_backswale import BASE,REGION,BOUNDS,read,LOTAD,SHROOMISH,OBS,ROTATION_SITE
from verify_rushwater_marsh_codec import FULL
from rotation_geometry_candidates import CAT,MOD,body,verify_abi
from rimewood_ecology_review import cells,HELD
from offline_anvil import RUSHWATER_MARSH_SOURCES,RUSHWATER_FALLEN_LOGS
from dove_gully_native_join import stance_graph,walk,reconstruct
from three_realm_starter_hunt_acreage import collision
def h(raw):return sha256(raw).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def audit(base,candidate,catalog,mod,held):
    for p,pin in ((base,BASE),(candidate,FULL),(catalog,CAT),(mod,MOD),(held,HELD)):need(h(p.read_bytes())==pin,'wrong exact habitat source')
    helds={r['family']:r for r in json.loads(held.read_text())['rows']};registry={r['id']:r for r in json.loads(catalog.read_text())['registry']};abi=verify_abi(mod)
    with ZipFile(candidate) as world,ZipFile(mod) as native:
        landscape=read(world,BOUNDS,wet=True);rows=[]
        need(all(landscape.get(p)=='spruce_log[axis=x]' for p in RUSHWATER_FALLEN_LOGS),'exact horizontal woodland remnant absent')
        for family in ('F045','F057'):
            prior=helds[family];s=registry[family];raw=native.read(prior['speciesNativePath']);need(h(raw)==prior['speciesNativeSha256'],'wrong species dimensions source')
            meta=json.loads(raw);dims=body(meta);moving=meta['behaviour']['moving'];need(dims==prior['declaredBody'] and moving==prior['nativeDeclaredMoving'],'native body declaration drift')
            placement=next(p for p in prior['canonicalPlacements'] if p['realm']=='Zapdos')
            need(placement['district']=='Rushwater Flats' and placement['level']=='2','wrong canonical ecological niche')
            if family=='F045':
                need(moving['swim'].get('canWalkOnWater') is True,'native surface trait differs')
                center=(LOTAD[0],68,LOTAD[2]);body_cells,support=cells(center,dims)
                need(all(p not in landscape for p in body_cells) and all(p in RUSHWATER_MARSH_SOURCES and landscape.get(p)=='water' for p in support),'actual standard model surface volume differs')
                detail={'staticSurfaceCenter':center,'bodyAirCells':len(body_cells),'bodyWaterSurfaceCells':len(support),'nativeUnderwaterBreathingNotClaimed':True,'humanDryFootingNeverAllowed':True}
            else:
                need(moving['swim'].get('avoidsWater') is True,'native dry-root trait differs')
                center=SHROOMISH;body_cells,support=cells(center,dims)
                need(all(p not in landscape for p in body_cells) and all(landscape.get(p) in ('tuff','andesite','moss_block','podzol') for p in support),'actual standard dry model differs')
                need(min(abs(center[0]-x)+abs(center[2]-z) for x,y,z in RUSHWATER_FALLEN_LOGS)<=4,'dry model not near fallen wood')
                dry={p:('tuff' if m in ('dirt','spruce_log','spruce_log[axis=x]') else m) for p,m in collision(landscape).items()}
                g=stance_graph(dry);p,d=walk(dry,g,center)
                expected=(913,69,561);need(expected in d,'dry path away from marsh unavailable')
                refuge=reconstruct(p,expected);need(all(q[::2] not in {x[::2] for x in RUSHWATER_MARSH_SOURCES} for q in refuge),'dry-only retreat crossed water')
                detail={'staticDryCenter':center,'bodyAirCells':len(body_cells),'bodyDrySupportCells':len(support),'dryRefuge':refuge,'separateHorizontalFallenLogCells':sorted(RUSHWATER_FALLEN_LOGS)}
            rows.append({'family':family,'species':s['species'],'approval':s['approval'],'nativeDeclaredMoving':moving,'canonicalPlacement':placement,
                         'conservativeStandardBody':dims,'nativeBehaviorApproved':False,'nativeSpawnApproved':False,**detail})
    return {'base':BASE,'archive':FULL,'nativeMod':MOD,'nativeScaleABI':abi,'priorHeldRootProof':HELD,
            'alternateRows':rows,'primaryExclusiveSlot':ROTATION_SITE,'newSimultaneousSlots':0,
            'otherFishingSpeciesHeld':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','catalog','mod','held'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
