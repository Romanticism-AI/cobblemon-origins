"""Independent exact native old-cell and dry-graph proof of three broad landforms."""
from argparse import ArgumentParser
from array import array
from collections import Counter,defaultdict,deque
from gzip import decompress
from pathlib import Path
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','platform','continental','qa','moltres','wildlife','wildlife/renewable_population','economy','zapdos','articuno')]
from mid_corridor_landform_infill import BASE,MASK,SITES,opts,h,need,D4,D8
from offline_anvil import parse_chunk,MELTWATER_SOURCES,RIMEWOOD_POOL_SOURCES,RUSHWATER_MARSH_SOURCES
from galespine_lee_spall import records,payload
from verify_leegrass_final_meadow import raw_states
from compare_landscape_routes import CENTRAL
from compact_realm_access_routes import REGION as REGION_NAME,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from verify_rimewood_pool_global import proof_slots
from rimewood_coldwater_pool import SHORE as RIME_SHORE,OBS as RIME_OBS
from rushwater_marsh_backswale import SHROOMISH,OBS as MARSH_OBS
from verify_seventy_two_wet_geometry import SIGNED
from sparse_world import parse_masks
FULL='76582ba2b946f2ea1f1703202e3daa57b1d1d71f556873cd2c3757f789c788ab'
WATERS=MELTWATER_SOURCES|RIMEWOOD_POOL_SOURCES|RUSHWATER_MARSH_SOURCES
class BroadGraph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(h(archive.read_bytes())==FULL,'wrong exact broad landform candidate')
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
                        a=unique.get((v,f))
                        if a is None:a=len(self.masks);unique[v,f]=a;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1)&~f)
                        ids.append(a)
                    self.chunks[cx,cz]=ids
        need(self.water==WATERS,'three independent exact water scopes differ')
def mask_at(graph,x,z):
    c=graph.chunks.get((x//16,z//16))
    if c is None:return 0,0
    i=c[x%16+16*(z%16)];return graph.masks[i],graph.feet[i]
def ys(bitmask):
    while bitmask:
        b=bitmask&-bitmask;bitmask^=b;yield b.bit_length()-OFF-1
def neighbors(graph,p):
    # Exact existing dry graph edge semantics, including blocked
    # upward/downward headroom. No diagonal or swimming steps.
    x,y,z=p;m,f=mask_at(graph,x,z);bit=1<<(y+OFF);need(f&bit,'non-standable native dry address')
    for dx,dz in D4:
        X,Z=x+dx,z+dz;nm,nf=mask_at(graph,X,Z)
        arrived=nf&(bit|(bit<<1)|(bit>>1))
        if m&(bit<<2):arrived&=~(bit<<1)
        if nm&(bit<<1):arrived&=~(bit>>1)
        for H in ys(arrived):yield X,H,Z
def old_local_masks(base,bounds):
    xa,xb,za,zb=bounds;world=defaultdict(int);flora=PASSABLE|{'minecraft:brown_mushroom'}
    with ZipFile(base) as z:
        for rx in range(xa//512,xb//512+1):
            for rz in range(za//512,zb//512+1):
                n=f'region/r.{rx}.{rz}.mca'
                if n not in z.namelist():continue
                for i,p in records(z.read(n)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    if cx*16+15<xa or cx*16>xb or cz*16+15<za or cz*16>zb:continue
                    for (x,y,z0),m in parse_chunk(payload(p),cx,cz,**opts(cx,cz)).items():
                        X,Z=cx*16+x,cz*16+z0
                        if xa<=X<=xb and za<=Z<=zb and m not in flora:world[X,Z]|=1<<(y+OFF)
    return world
def old_pair_distances(base,vertices):
    xmin,xmax=min(p[0] for p in vertices)-70,max(p[0] for p in vertices)+70
    zmin,zmax=min(p[2] for p in vertices)-70,max(p[2] for p in vertices)+70
    m=old_local_masks(base,(xmin,xmax,zmin,zmax));f={p:(v<<1)&~v&~(v>>1) for p,v in m.items()}
    total=0
    for a in sorted(vertices):
        need(f.get(a[::2],0)&(1<<(a[1]+OFF)),'old gate stance missing')
        left=set(vertices)-{a};seen={a};q=deque([a]);d=0
        while q and left:
            d+=1
            for _ in range(len(q)):
                x,y,z=q.popleft();bit=1<<(y+OFF);source=m[x,z]
                for dx,dz in D4:
                    X,Z=x+dx,z+dz;target=m.get((X,Z),0);arrival=f.get((X,Z),0)&(bit|(bit<<1)|(bit>>1))
                    if source&(bit<<2):arrival&=~(bit<<1)
                    if target&(bit<<1):arrival&=~(bit>>1)
                    for Y in ys(arrival):
                        n=X,Y,Z
                        if n in seen:continue
                        seen.add(n);q.append(n)
                        if n in left:
                            # This actual old local route achieves the
                            # absolute horizontal Manhattan lower bound;
                            # no new route can shorten any such pair.
                            need(d==abs(n[0]-a[0])+abs(n[2]-a[2]),'old gate pair is not Manhattan exact '+str((a,n,d)))
                            left.remove(n);total+=1
        need(not left,'old verified gate pair unreachable')
    return total
def changed_native(base,candidate,mask):
    masks=parse_masks(json.loads(decompress(mask.read_bytes())));new={r:set() for r in SITES};proof=[]
    with ZipFile(base) as a,ZipFile(candidate) as b:
        ma,mb=(json.loads(z.read('geometry-receipt.json')) for z in (a,b))
        review=mb['composition']['midCorridorLandformInfill'];carry=dict(mb['composition']);carry.pop('midCorridorLandformInfill')
        need(carry==ma['composition'] and ma['regions'].keys()==mb['regions'].keys(),'earlier lineage changed')
        actual={n for n in ma['regions'] if a.read(n)!=b.read(n)}
        need(actual==set(review['regions']) and len(actual)==10,'unexpected changed native regions')
        for n in sorted(actual):
            rx,rz=map(int,n[9:-4].split('.'));ap,bp=records(a.read(n)),records(b.read(n));need(ap.keys()<=bp.keys(),'old native packet lost')
            delta={i for i in bp if ap.get(i)!=bp[i]};expected=review['regions'][n];need(delta==set(expected['changedPackets']),'changed packet list differs')
            for i in sorted(delta):
                cx,cz=32*rx+i%32,32*rz+i//32;before=raw_states(ap[i]) if i in ap else {};after=raw_states(bp[i])
                need(all(after.get(p)==m for p,m in before.items()),'old raw native block state altered')
                oldcols={p[::2] for p in before}
                for (x,y,z),state in after.items():
                    if (x,y,z) in before:continue
                    need((x,z) not in oldcols,'added a cell above or below old occupied column')
                    X,Z=cx*16+x,cz*16+z
                    realms=[r for r,s in SITES.items() if s['bounds'][0]<=X<=s['bounds'][1] and s['bounds'][2]<=Z<=s['bounds'][3]]
                    need(len(realms)==1,'added column outside single authored realm bounds')
                    r=realms[0];need(masks[r].get((cx,cz),(0,)*16)[z]&(1<<x),'added column outside signed native reserve')
                    new[r].add((X,Z))
                proof.append({'region':n,'packet':i,'oldRawCellsExact':len(before),'addedNativeCells':len(after)-len(before)})
        need(sum(len(v) for v in new.values())==review['newTerrainColumns']==239542,'independent authored column census differs')
        need(sum(x['addedNativeCells'] for x in proof)==mb['dry_blocks']-ma['dry_blocks']==3640886,'independent added voxel census differs')
        need(ma['source_water']==mb['source_water']==228 and mb['terrain_chunks']==17859,'native archive census differs')
        return new,review,proof

def rooted_columns(graph,columns):
    # Read actual contiguous solid core interval from bottom to first air.
    # Every core must share an actual face with a rooted old or new core,
    # rather than rely on nominal generated heights.
    cores={};extras=set();roots=set()
    for x,z in columns:
        m,_=mask_at(graph,x,z);need(m,'empty claimed new column')
        low=m&-m;rest=m//low;length=0
        while rest&1:length+=1;rest>>=1
        core=((1<<length)-1)*low;cores[x,z]=core
        for y in ys(m&~core):extras.add((x,y,z))
    for (x,z),core in cores.items():
        for dx,dz in D4:
            p=x+dx,z+dz
            if p not in columns and mask_at(graph,*p)[0]&core:roots.add((x,z))
    seen=set(roots);q=deque(roots)
    while q:
        x,z=p=q.popleft()
        for dx,dz in D4:
            n=x+dx,z+dz
            if n in cores and n not in seen and cores[p]&cores[n]:seen.add(n);q.append(n)
    need(seen==columns,'actual new terrain column lacks face-rooted solid core')
    # Tree/branch solid cells outside the contiguous base column also
    # must be face-connected to an actual solid core.
    rooted=set();q=deque()
    directions=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
    for x,y,z in extras:
        if any(cores.get((x+dx,z+dz),0)&(1<<(y+dy+OFF)) for dx,dy,dz in directions):
            p=x,y,z;rooted.add(p);q.append(p)
    while q:
        x,y,z=q.popleft()
        for dx,dy,dz in directions:
            n=x+dx,y+dy,z+dz
            if n in extras and n not in rooted:rooted.add(n);q.append(n)
    need(rooted==extras,'unrooted actual tree or solid overhang')
    return {'faceRootedNewActualColumns':len(seen),'oldSolidFaceRootColumns':len(roots),'rootedSolidFeatureCells':len(rooted)}

def seam_and_safety(graph,columns,cfg,review,base):
    # Independent exact crossing edges across all old/new cardinal seams.
    edges=set()
    for x,z in columns:
        m,f=mask_at(graph,x,z)
        if not f:continue
        for y in ys(f):
            p=x,y,z
            for q in neighbors(graph,p):
                if q[::2] not in columns:edges.add((p,q))
    old={q for p,q in edges}
    pinned=set(map(tuple,cfg['gate']))
    # A broad bank's endpoint column can share a second neighboring
    # old top. Only immediate (at most two horizontal) endpoint fringe
    # is accepted, and EVERY actual crossing endpoint must then satisfy
    # the old native all-pairs Manhattan proof. No generic gate expansion.
    fringe={q for q in old-pinned if not any(abs(q[0]-v[0])+abs(q[2]-v[2])<=2 and abs(q[1]-v[1])<=1 for v in pinned)}
    need(old and not fringe,'unexpected new dry edge beyond old gate fringe '+str(sorted(fringe)[:20]))
    pair_count=old_pair_distances(base,old)
    # Actual new dry exploration reachability from all old gate edges.
    seen={p for p,q in edges};q=deque(seen);pre={p:None for p in seen};steps={p:1 for p in seen}
    while q:
        p=q.popleft()
        for n in neighbors(graph,p):
            if n[::2] in columns and n not in seen:seen.add(n);q.append(n);pre[n]=p;steps[n]=steps[p]+1
    reachable={p[::2] for p in seen};need(len(reachable)>=len(columns)*.80,'broad area not genuinely reachable')
    unsafe=[];probes=0
    for x,y,z in seen:
        bit=1<<(y+OFF)
        for dx,dz in D8:
            X,Z=x+dx,z+dz;m,_=mask_at(graph,X,Z);probes+=1
            if m&(bit|(bit<<1)):continue
            if not(m&((bit>>1)|(bit>>2)|(bit>>3)|(bit>>4))):unsafe.append(((x,y,z),(X,Z)))
    need(not unsafe,'reachable new unsupported >3-block fall '+str(sorted(unsafe)[:25]))
    places={}
    for name,pos in review['broadDestinations'].items():
        p=tuple(pos);need(p in seen,'actual new dry destination blocked '+name)
        path=[p]
        while pre[path[-1]] is not None:path.append(pre[path[-1]])
        path.reverse();places[name]={'feet':p,'nativeApproachFromGate':steps[p],'path':path}
    return {**rooted_columns(graph,columns),'actualOldDryGateVertices':sorted(old),'pinnedGateFringeVertices':sorted(old-pinned),'actualNativeOldNewEdges':len(edges),'oldGatePairDistancesExactlyManhattan':pair_count,
            'newReachableDryColumns':len(reachable),'newReachableNativeStances':len(seen),'newFreeEdgeSafetyProbes':probes,
            'newUnsupportedFallsOverThree':0,'newDryWalkDestinations':places}

def verify(base,candidate,mask,signed,coverage,old,old_policy,sources):
    need((h(base.read_bytes()),h(candidate.read_bytes()),h(mask.read_bytes()),h(signed.read_bytes()))==(BASE,FULL,MASK,SIGNED),'wrong exact map or signed sources')
    new,review,changes=changed_native(base,candidate,mask)
    print('native old cells/source reserve exact; original slot proof next',file=sys.stderr,flush=True)
    found,prior,protected=proof_slots(candidate,coverage,old,old_policy,sources)
    print('72 original raw sites exact; building actual native graph',file=sys.stderr,flush=True)
    g=BroadGraph(candidate)
    realmProof={};allDest={}
    for r,cfg in SITES.items():
        realmProof[r]=seam_and_safety(g,new[r],cfg,review['realms'][r],base)
        print(r,realmProof[r]['newReachableDryColumns'],realmProof[r]['newFreeEdgeSafetyProbes'],file=sys.stderr,flush=True)
        allDest[r]={name:tuple(v) for name,v in review['realms'][r]['broadDestinations'].items()}
    wp=json.loads(signed.read_text())['candidateWaypoints'];center=g.distances(CENTRAL,{tuple(w['feet']) for w in wp}|{(-1289,105,-441),(-1287,105,-440)})
    count=0;paths=0
    for r in SITES:
        ww=[v for v in wp if v['realm']==r];home=next(tuple(w['feet']) for w in ww if w['category']=='sanctuary')
        rr=[v for v in found if v['realm'].lower()==r]
        targets={tuple(v['feet']) for v in ww}|{tuple(v[k]) for v in rr for k in ('bed','observer')}|set(allDest[r].values())
        if r=='articuno':targets|={RIME_SHORE,RIME_OBS}
        if r=='zapdos':targets|={SHROOMISH,MARSH_OBS}
        d=g.distances(home,targets)
        for w in ww:
            p=tuple(w['feet']);need((center[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name']);count+=2
        for v in rr:
            b,o=tuple(v['bed']),tuple(v['observer']);q=prior[v['site']];need((d[b],d[o])==(q['homeToBed'],q['homeToObserver']),'primary route changed '+v['site']);paths+=2
        if r=='articuno':need((d[RIME_SHORE],d[RIME_OBS])==(3178,3183),'Rimewood public dry routes changed')
        if r=='zapdos':need((d[SHROOMISH],d[MARSH_OBS])==(637,656),'Rushwater marsh public dry routes changed')
        realmProof[r]['homeToNewDestinations']={n:d[p] for n,p in allDest[r].items()}
    need(count==42 and paths==144,'wrong verified prior route census')
    need((center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'old fishing bank route changed')
    for x,y,z in g.water:
        _,f=mask_at(g,x,z);need(not(f&(1<<(y+1+OFF))),'water incorrectly became dry footing')
    return {'base':BASE,'archive':FULL,'nativeChunks':len(g.chunks),'signedDistancesUnchanged':count,'priorHomeSiteDistancesUnchanged':paths,
            'priorProtectedNativeRawCells':protected,'physicalSlotsByRealm':{'Articuno':24,'Zapdos':24,'Moltres':24},
            'waterSourcesUnchanged':228,'allWaterForbiddenAsDryFooting':True,'originalFishingBankDistances':[1673,1670],
            'rimewoodBankDistances':[3178,3183],'marshBankDistances':[637,656],
            'newTerrainColumns':sum(len(v) for v in new.values()),'newRegions':0,
            'newNativeDryCells':sum(p['addedNativeCells'] for p in changes),'originalRawCellsInChangedPacketsExact':sum(p['oldRawCellsExact'] for p in changes),
            'realms':realmProof,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','mask','signed','coverage','old','old_policy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
