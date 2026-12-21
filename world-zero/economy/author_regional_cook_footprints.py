"""OFF native 14-cell additive Cook footprint successor of exact preferred V1."""
from argparse import ArgumentParser
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import itertools,json,sys,zlib
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'platform'),str(WORLD/'continental'),str(WORLD/'qa')]
from offline_anvil import chunk_nbt,parse_chunk,SECTOR
from galespine_lee_spall import records,payload,chunk_key
import regional_cook_expansion as expansion
import regional_cook_linked_review as linked
import compose_current_regional_cook as current
from stormfern_usable_repair_reserve import read,need

V1='860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06'
REVIEW='def6adb9c6c41e7c9e140634b2f1d3ed16f85b102e5f2d9e5025f3d2812f8967'
SITES=tuple(expansion.ORIGINALS.values())+expansion.SITES
SAFE_KEYS=frozenset(s.key for s in SITES if s.key!='cinder_road')


def decode(raw,cx,cz,*,cooked=False):
    return parse_chunk(raw,cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=cooked)

def rewrite(raw,updates):
    oldpack=records(raw); packets=dict(oldpack);bychunk=defaultdict(dict)
    for (x,y,z),m in updates.items():bychunk[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    witnesses=[]
    for (cx,cz),add in sorted(bychunk.items()):
        k=chunk_key(cx,cz);before=payload(oldpack[k]);old=decode(before,cx,cz)
        # Refuse unrelated metadata rewrites; require one of the earlier
        # canonical writer options to reproduce the old packet's exact NBT.
        need(any(before==chunk_nbt(cx,cz,old,persistent_spruce=p,wetland_plants=w) for p,w in itertools.product((False,True),repeat=2)), 'unrecognized touched chunk metadata')
        need(not old.keys()&add.keys(),'refuse occupied or previously planted footprint')
        after=chunk_nbt(cx,cz,old|add,persistent_spruce=True,wetland_plants=True,cook_plants=True)
        need(decode(after,cx,cz,cooked=True)==old|add,'new native block state readback changed unrelated voxels')
        blob=zlib.compress(after,9);p=(len(blob)+1).to_bytes(4,'big')+b'\2'+blob;packets[k]=p+bytes(-len(p)%SECTOR)
        witnesses.append({'chunk':[cx,cz],'oldNbt':expansion.h(before),'newNbt':expansion.h(after),'newCells':len(add),'unchangedOldCells':len(old)})
    need(all(v==packets[k] for k,v in oldpack.items() if k not in {chunk_key(*p) for p in bychunk}),'unrelated packet changed')
    header=bytearray(SECTOR);contents=[];sector=2
    for k,p in sorted(packets.items()):
        n=len(p)//SECTOR;need(1<=n<256,'chunk allocation invalid');header[k*4:k*4+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;contents.append(p)
    revised=bytes(header)+raw[SECTOR:2*SECTOR]+b''.join(contents)
    need(records(revised)==packets,'native packet table changed during serialization')
    return revised,witnesses

def read_area(raw,area,cooked):
    xmin,xmax,zmin,zmax=area;chunks=defaultdict(set);out={}
    for cx in range(xmin//16,xmax//16+1):
        for cz in range(zmin//16,zmax//16+1):chunks[cx//32,cz//32].add((cx,cz))
    with ZipFile(BytesIO(raw)) as z:
        for (rx,rz),cs in chunks.items():
            name=f'region/r.{rx}.{rz}.mca'
            if name not in z.namelist():continue
            ps=records(z.read(name))
            for cx,cz in cs:
                k=chunk_key(cx,cz)
                if k not in ps:continue
                for (x,y,t),m in decode(payload(ps[k]),cx,cz,cooked=cooked).items():out[cx*16+x,y,cz*16+t]=m.removeprefix('minecraft:')
    return out

def build(source,progression,review,*,safe_subset=False):
    need((expansion.h(source),expansion.h(progression),expansion.h(review))==(V1,expansion.PROGRESSION,REVIEW),'exact reviewed V1, progression and current 29 required')
    need(type(safe_subset) is bool,'explicit safe subset selection required')
    chosen=tuple(s for s in SITES if not safe_subset or s.key in SAFE_KEYS)
    peers=read(review,REVIEW);raw_exp=peers[current.c.REVIEW+'ORIGINS-Regional-Cook-Expansion-OFF.zip'];p=read(raw_exp,linked.EXPANSION)
    evidence=json.loads(p['origins-regional-cook-expansion.json'])['sourceEvidence'];need(evidence['archive']==expansion.PROGRESSION and evidence['active'] is False,'wrong approved footprint evidence')
    patches=defaultdict(dict);per_realm={};witnesses=[]
    for realm,area in expansion.AREAS.items():
        old=read_area(source,area,False);historic=read_area(progression,area,False)
        need(old==historic and linked.packet_scope(source,area)==linked.packet_scope(progression,area),'latest V1 changed Cook source local packets')
        rows=evidence['realms'][str(realm)]['sites'];changes={}
        for s in (v for v in chosen if v.realm==realm):
            row=next(v for v in rows if v['key']==s.key);expected=expansion.expected(s);foot=expansion.footprint(s)
            need(dict((tuple(x),y) for x,y in row['expected'])==expected and dict((tuple(x),y) for x,y in row['footprint'])==foot,'site recipe geometry mismatch')
            need(all(old.get(pt,'air')==m for pt,m in expected.items()) and not(old.keys()&foot.keys()),'source footprint occupied or stance changed')
            for pt,m in foot.items():
                need(pt not in changes,'site overlap');changes[pt]=m;patches[f'region/r.{pt[0]//512}.{pt[2]//512}.mca'][pt]=m
            witnesses.append({'site':s.key,'label':s.label,'stance':s.stand,'footprint':list(foot.items()),'originalAirOnly':True})
        all_points=[tuple(v) for v in evidence['realms'][str(realm)]['allMeasuredPoints']]
        prior=expansion.dry_pairs(realm,old,all_points);after=expansion.dry_pairs(realm,old|changes,all_points)
        expected_pairs=[(tuple(x),tuple(y),v) for x,y,v in evidence['realms'][str(realm)]['dryDistancePairs']]
        if not safe_subset:
            need(after==expected_pairs,'actual plant placement differs from signed local route witness')
        else:
            need(all(x[:2]==y[:2] and 0<=y[2]-x[2]<=6 for x,y in zip(prior,after,strict=True)),'safe subset local detour exceeds original bound')
        protected={tuple(p) for p in evidence['realms'][str(realm)]['protectedPoints']}
        protected_pairs=[(x,y) for x,y in zip(prior,after,strict=True) if x[0] in protected and x[1] in protected]
        need(len(protected_pairs)==len(protected)**2 and all(x==y for x,y in protected_pairs),'protected signed local distances changed')
        per_realm[str(realm)]={'protectedPoints':sorted(protected),'protectedDistancePairsUnchanged':len(protected_pairs),'totalMeasuredPairsExactlyUnchanged':sum(x==y for x,y in zip(prior,after,strict=True)),'distancePairs':len(after),'matchesPriorQualifiedPlantProjection':after==expected_pairs,'priorWetPreviewProofTransfersByExactLocalPackets':realm==2}
    nadd=2*len(chosen);need(sum(map(len,patches.values()))==nadd and len(witnesses)==len(chosen),'unexpected site count')
    with ZipFile(BytesIO(source)) as z:
        meta=json.loads(z.read('geometry-receipt.json'));before=meta['regions'];regions={n:z.read(n) for n in before};need(len(regions)==55 and all(expansion.h(v)==before[n]['sha256'] for n,v in regions.items()),'source region checksum mismatch')
    modified={};touched=[]
    for name,patch in patches.items():
        modified[name],chunk_witness=rewrite(regions[name],patch);touched.extend(chunk_witness)
        before[name]={**before[name],'dry_blocks':before[name]['dry_blocks']+len(patch),'sha256':expansion.h(modified[name])}
    meta['dry_blocks']+=nadd;meta['composition']={'parent':V1,'sourceReview':REVIEW,'cookFootprints':witnesses,'addedDryBlocks':nadd,'oldOccupiedBlocksChanged':0,'unchangedRegions':55-len(modified),'nativeRuntimeVerified':False,'visualApproval':False}
    output=BytesIO()
    with ZipFile(output,'w') as z:
        def put(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        for name,raw in sorted(regions.items()):put(name,modified.get(name,raw))
        put('geometry-receipt.json',json.dumps(meta,sort_keys=True).encode());put('README.txt',b'OFF Cook resource footprint geometry only. No entities, install, authority or activation.')
    result=output.getvalue()
    for realm,area in expansion.AREAS.items():
        dst=read_area(result,area,True);src=read_area(source,area,False);delta={p:m for patch in patches.values() for p,m in patch.items() if p in dst and p not in src and area[0]-16<=p[0]<=area[1]+16 and area[2]-16<=p[2]<=area[3]+16}
        need(dst==src|delta,'final archive readback changed other local blocks')
    proof={'schema':'origins/regional-cook-footprints-off/1','base':V1,'sourceReview':REVIEW,'archive':expansion.h(result),'addedDryBlocks':nadd,'oldOccupiedBlocksChanged':0,'regionsChanged':sorted(modified),'unchangedRegions':55-len(modified),'touchedChunks':touched,'terrainChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],'sites':witnesses,'localRoutes':per_realm,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,'mountAuthorized':False}
    if safe_subset:proof['blockedSites']=['cinder_road'];proof['allSevenRuntimeArmGeometrySatisfied']=False
    return result,proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('source','progression','review','out','proof'):p.add_argument(k,type=Path)
    p.add_argument('--safe-subset',action='store_true',help='Place only independently reviewed six candidate footprints; leave Cinder Road untouched.');a=p.parse_args();raw,proof=build(*(getattr(a,k).read_bytes() for k in ('source','progression','review')),safe_subset=a.safe_subset)
    with a.out.open('xb') as f:f.write(raw)
    with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in proof.items() if k not in ('touchedChunks','sites','localRoutes')},sort_keys=True))
