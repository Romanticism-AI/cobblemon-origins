"""Exact V2/V3 changed raw cells and global native route/free-edge proof."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','platform','continental','qa','moltres','wildlife/renewable_population','economy','zapdos','articuno')]
from verify_broad_corridor_landforms import (BASE as OLD,FULL as V2,MASK,SIGNED,WATERS,SITES,opts,h,need,D4,D8,REGION_NAME,OFF,PASSABLE,
    records,payload,parse_chunk,raw_states,PooledNativeRouteGraph,proof_slots,changed_native,seam_and_safety,mask_at,CENTRAL,RIME_SHORE,RIME_OBS,SHROOMISH,MARSH_OBS)
FULL='2dd379e9e8efa26bdab0bfa9ea1983d0e6e2df56b9a6fa55c7631cee8078b9eb'
class V3Graph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(h(archive.read_bytes())==FULL,'wrong exact V3 broad candidate')
        self.masks=[0];self.feet=[0];self.chunks={};self.water=set();unique={(0,0):0};flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                m=REGION_NAME.fullmatch(name)
                if not m:continue
                rx,rz=map(int,m.groups())
                for i,p in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(p),cx,cz,**opts(cx,cz));masks=[0]*256;forbidden=[0]*256
                    for (x,y,z0),v in vox.items():
                        col=x+16*z0
                        if v not in flora:masks[col]|=1<<(y+OFF)
                        if v=='minecraft:water':forbidden[col]|=1<<(y+1+OFF);self.water.add((cx*16+x,y,cz*16+z0))
                    ids=array('I')
                    for v,f in zip(masks,forbidden,strict=True):
                        n=unique.get((v,f))
                        if n is None:n=len(self.masks);unique[v,f]=n;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1)&~f)
                        ids.append(n)
                    self.chunks[cx,cz]=ids
        need(self.water==WATERS,'three exact independent water scopes differ')

def raw_delta(old,base,candidate,new):
    with ZipFile(old) as a,ZipFile(base) as b,ZipFile(candidate) as c:
        x,y=(json.loads(z.read('geometry-receipt.json')) for z in (b,c));r=y['composition']['midCorridorGradedEntrances'];carried=dict(y['composition']);carried.pop('midCorridorGradedEntrances')
        need(carried==x['composition'] and x['regions'].keys()==y['regions'].keys(),'V3 lineage changed')
        actual={n for n in x['regions'] if b.read(n)!=c.read(n)};need(actual==r['regions'].keys(),'V3 changed extra region')
        edited=set();removed=changed=oldRaw=0
        for n in sorted(actual):
            ap,bp,cp=(records(z.read(n)) for z in (a,b,c));need(bp.keys()==cp.keys(),'V3 packet roster altered')
            rx,rz=map(int,n[9:-4].split('.'));diff={i for i in bp if bp[i]!=cp[i]};need(diff==set(r['regions'][n]['changedPackets']),'V3 exact changed packet list differs')
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;aa=raw_states(ap[i]) if i in ap else {};bb,cc=raw_states(bp[i]),raw_states(cp[i]);need(cc.keys()<=bb.keys(),'V3 added a voxel');need(all(cc.get(q)==v for q,v in aa.items()),'original exact raw state altered');oldRaw+=len(aa)
                for q in bb:
                    if bb[q]==cc.get(q):continue
                    p=cx*16+q[0],cz*16+q[2];need(any(p in v for v in new.values()),'edited column not V2-authored')
                    edited.add(p)
                    if q in cc:changed+=1
                    else:removed+=1
        claimed=set()
        for v in r['realms'].values():
            for k in ('highSeamTeeth','gradedApproachColumns','featheredShoulderColumns'):
                claimed.update((x,z) for x,_,z,_ in v[k])
        need(edited==claimed,'V3 physical edited column witness differs');need(removed==r['removedNewDryCells']==x['dry_blocks']-y['dry_blocks']==6115,'V3 removed count differs')
        need(x['source_water']==y['source_water']==228 and x['terrain_chunks']==y['terrain_chunks']==17859,'native census differs')
        return {'actualEditedColumns':len(edited),'removedNewDryCells':removed,'newMaterialCapChanges':changed,'oldOriginalRawStatesInChangedPacketsExact':oldRaw,'changedRegions':len(actual)}

def verify(old,base,candidate,mask,signed,coverage,legacy,old_policy,sources):
    need((h(old.read_bytes()),h(base.read_bytes()),h(candidate.read_bytes()),h(mask.read_bytes()),h(signed.read_bytes()))==(OLD,V2,FULL,MASK,SIGNED),'wrong exact input')
    new,review,_=changed_native(old,base,mask);delta=raw_delta(old,base,candidate,new)
    found,prior,protected=proof_slots(candidate,coverage,legacy,old_policy,sources);print('native changed raw cells and 72 original sites exact',file=sys.stderr,flush=True)
    g=V3Graph(candidate);realmProof={};allDest={}
    for r,cfg in SITES.items():
        realmProof[r]=seam_and_safety(g,new[r],cfg,review['realms'][r],old)
        print(r,realmProof[r]['newReachableDryColumns'],realmProof[r]['newFreeEdgeSafetyProbes'],file=sys.stderr,flush=True)
        allDest[r]={n:tuple(v) for n,v in review['realms'][r]['broadDestinations'].items()}
    wp=json.loads(signed.read_text())['candidateWaypoints'];center=g.distances(CENTRAL,{tuple(w['feet']) for w in wp}|{(-1289,105,-441),(-1287,105,-440)})
    count=paths=0
    for r in SITES:
        ww=[v for v in wp if v['realm']==r];home=next(tuple(w['feet']) for w in ww if w['category']=='sanctuary');rr=[v for v in found if v['realm'].lower()==r]
        targets={tuple(v['feet']) for v in ww}|{tuple(v[k]) for v in rr for k in ('bed','observer')}|set(allDest[r].values())
        if r=='articuno':targets|={RIME_SHORE,RIME_OBS}
        if r=='zapdos':targets|={SHROOMISH,MARSH_OBS}
        d=g.distances(home,targets)
        for w in ww:
            p=tuple(w['feet']);need((center[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name']);count+=2
        for v in rr:
            b,o=tuple(v['bed']),tuple(v['observer']);q=prior[v['site']];need((d[b],d[o])==(q['homeToBed'],q['homeToObserver']),'prior primary route changed '+v['site']);paths+=2
        if r=='articuno':need((d[RIME_SHORE],d[RIME_OBS])==(3178,3183),'Rimewood dry route changed')
        if r=='zapdos':need((d[SHROOMISH],d[MARSH_OBS])==(637,656),'Rushwater dry route changed')
        realmProof[r]['homeToNewDestinations']={n:d[p] for n,p in allDest[r].items()}
    need(count==42 and paths==144 and (center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'prior route census or fishing changed')
    for x,y,z in g.water:
        _,f=mask_at(g,x,z);need(not(f&(1<<(y+1+OFF))),'water incorrectly became dry footing')
    return {'original':OLD,'base':V2,'archive':FULL,'nativeChunks':len(g.chunks),'signedDistancesUnchanged':count,'priorHomeSiteDistancesUnchanged':paths,'priorProtectedNativeRawCells':protected,'physicalSlotsByRealm':{'Articuno':24,'Zapdos':24,'Moltres':24},'waterSourcesUnchanged':228,'allWaterForbiddenAsDryFooting':True,'originalFishingBankDistances':[1673,1670],'rimewoodBankDistances':[3178,3183],'marshBankDistances':[637,656],**delta,'realms':realmProof,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','base','candidate','mask','signed','coverage','legacy','old_policy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
