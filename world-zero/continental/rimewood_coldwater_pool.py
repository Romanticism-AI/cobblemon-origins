"""OFF two-deep coldwater niche, exact wet-72 terrain only, no spawning/runtime.
Separate source-water scope. Existing fishing bowl, all old native packet bytes
and all old primary slot identities remain protected by independent audits.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','continental','qa','platform','moltres','wildlife','economy','articuno')]
from offline_anvil import chunk_nbt,parse_chunk,RIMEWOOD_POOL_SOURCES,RIMEWOOD_POOL_ROWS,MELTWATER_SOURCES
from galespine_lee_spall import records,payload,first_hit
from stormlee_rainweir import rebuild,encode,zip_item
from three_realm_mid_hunt_landforms import read_world,collision,SITES
from dove_gully_native_join import stance_graph,walk,reconstruct
BASE='6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba'
REGION='region/r.-4.-3.mca'
BASE_REGION='957aaee4be4d708ca9d9ff34be0494b9c782a4be1092519f6acb1d8b26bda5a1'
PACKET=23;CX,CZ=-105,-96
COLS=frozenset(p[::2] for p in RIMEWOOD_POOL_SOURCES)
RIM=frozenset((x+dx,z+dz) for x,z in COLS for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)))-COLS
BOTTOM=frozenset((x,93,z) for x,z in COLS)
BASIN=(-1671,94,-1528)
SHORE=(-1677,98,-1529)
OBS=(-1663,99,-1528)
# Exact original primary site fallback; aquatic alternatives are mutually
# exclusive cross-niche candidates, not additional active capacity.
ALTERNATES=('F017','F025','F026')
ROTATION_SOURCE='hangingwater-rimewood-togepi'
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,extra_dry={'moss_block'})
MINERALS={'minecraft:andesite','minecraft:tuff','minecraft:packed_ice','minecraft:stone','minecraft:snow_block'}
def need(v,msg):
    if not v:raise ValueError(msg)
def h(raw):return sha256(raw).hexdigest()
def worldpos(p):x,y,z=p;return x+CX*16,y,z+CZ*16
def localpos(p):x,y,z=p;return x-CX*16,y,z-CZ*16
def read_packet(raw,wet=False):
    return parse_chunk(payload(raw),CX,CZ,**OPTS,rimewood_pool_sources=wet)
def wet_packet(src):
    old=read_packet(src);need(len(COLS)==54 and len(RIMEWOOD_POOL_SOURCES)==108 and len(RIM)==27,'exact hand-authored pool contour differs')
    def at(p):return old.get(localpos(p),'minecraft:air')
    need(all(at(p) in MINERALS for p in BOTTOM|RIMEWOOD_POOL_SOURCES),'unexpected pool bottom/source substrate')
    need(all(at((x,y,z)) in MINERALS for x,z in RIM for y in (94,95)),'uncontained two-deep pool')
    need(not(MELTWATER_SOURCES&RIMEWOOD_POOL_SOURCES),'fishing-source scope overlaps ecology pool')
    # Erode only the authored mineral cap over the two source layers;
    # all vegetation/trees and other original blocks remain untouched.
    removed={p:m for p,m in old.items() if worldpos(p)[::2] in COLS and p[1]>=96}
    need(len(removed)==58 and Counter(removed.values())=={'minecraft:andesite':26,'minecraft:packed_ice':24,'minecraft:snow_block':8},'unexpected mineral cap')
    new={p:m for p,m in old.items() if p not in removed}
    delta={localpos(p):'minecraft:water' for p in RIMEWOOD_POOL_SOURCES};need(delta.keys()<=new.keys(),'source must replace authored mineral')
    new.update(delta)
    # No inherited metadata flags may be silently normalized.
    old_encoded=chunk_nbt(CX,CZ,old,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True)
    need(old_encoded==payload(src),'original packet metadata differs')
    encoded=chunk_nbt(CX,CZ,new,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,rimewood_pool_sources=True)
    ned=encode(encoded);need(read_packet(ned,True)==new,'native water roundtrip differs')
    need(all(new.get(p)==m for p,m in old.items() if p not in removed and p not in delta),'unrelated occupied cell altered')
    return ned,old,new,removed
def local_audit(parent,old,new,review):
    # Candidate local graph uses source exact old terrain from the actual
    # 72 archive and only replaces the independently read changed packet.
    bounds=SITES['articuno']['bounds']
    world=read_world(parent,{'bounds':bounds})
    wet=dict(world)
    for p in old:wet.pop(worldpos(p),None)
    for p,m in new.items():wet[worldpos(p)]=m.removeprefix('minecraft:')
    oldc,newc=collision(world),collision(wet)
    g0,g1=stance_graph(oldc),stance_graph(newc)
    tie=tuple(review['oldTie']);_,a=walk(oldc,g0,tie);_,b=walk(newc,g1,tie)
    primary=[];protected=set()
    for s in review['beds']:
        bed,obs=tuple(s['bed']),tuple(s['observer'])
        x,y,z=bed
        protected|={(X,Y,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3) for Y in range(y-1,y+4)}
        for path in (s['retreatA'],s['retreatB']):
            for X,Y,Z in path:protected|={(X,Y+i,Z) for i in (-1,0,1,2)}
        need((a[bed],a[obs])==(b[bed],b[obs]),'original primary native dry distance changed')
        eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);target=(bed[0]+.5,bed[1]+.4,bed[2]+.5)
        need(first_hit(world,eye,target) is None and first_hit(wet,eye,target) is None,'old bed visual rays changed')
        primary.append({'family':s['family'],'bed':bed,'observer':obs,'tieToBed':a[bed],'tieToObserver':a[obs],
                        'nativeRayClear':True})
    cells={worldpos(p) for p in old.keys()|new.keys() if old.get(p)!=new.get(p)}
    need(not(cells&protected),'original bed or signed retreat raw cell changed')
    # Actual bounded normal-form model aquatic landing, depth two plus open sky.
    x,y,z=BASIN;need(all((X,Y,Z) in RIMEWOOD_POOL_SOURCES for X in range(x-2,x+3) for Z in range(z-2,z+3) for Y in (y,y+1)),'submerged body envelope not contained')
    need(all((X,Y,Z) not in wet for X in range(x-2,x+3) for Z in range(z-2,z+3) for Y in (y+2,y+3)),'submerged model needs clear surface')
    x,y,z=SHORE;shore_materials=[]
    for X in range(x-1,x+2):
        for Z in range(z-1,z+2):
            m=wet.get((X,y-1,Z));need(m in ('snow_block','andesite','tuff','packed_ice') and all((X,Y,Z) not in wet for Y in range(y,y+4)),'dry shore landing not clear')
            shore_materials.append(m)
    need(SHORE in b and OBS in b,'dry shore or observer unreachable')
    # Retain both real dry observer retreats outside the pool and old
    # primary bed footprints. Ensure every step headroom and reciprocal
    # cardinal dry movement from the actual native graph.
    excluded=protected|{(x,y,z) for x,z in COLS for y in range(93,101)};excluded.discard(OBS)
    p,d=walk(newc,g1,OBS,exclude=excluded)
    ca=sorted((v for v,n in d.items() if 6<=n<=16 and v[2]<OBS[2]-4),key=lambda v:(d[v],v))
    need(ca,'no first independent dry bank retreat');ra=reconstruct(p,ca[0])
    p,d=walk(newc,g1,OBS,exclude=excluded|set(ra[1:]))
    cb=sorted((v for v,n in d.items() if 6<=n<=16 and v[2]>OBS[2]+4),key=lambda v:(d[v],v))
    need(cb,'no second independent dry bank retreat');rb=reconstruct(p,cb[0]);need(not(set(ra[1:])&set(rb[1:])),'retreats alias')
    # Ray through air to actual source surface; the pool itself, not a
    # fictitious swimming client, is the visual witness. Water translucent
    # geometry is excluded only for this solid obstruction query.
    solid={p:m for p,m in wet.items() if m!='water'}
    eye=(OBS[0]+.5,OBS[1]+1.62,OBS[2]+.5);target=(BASIN[0]+.5,95.9,BASIN[2]+.5)
    need(first_hit(solid,eye,target) is None,'pool surface blocked from actual bank')
    # All old dry-foot positions removed by the source region's change are
    # reported, never silently reinterpreted as safe stepping on fluid.
    lost=sorted((x,y,z) for (x,z),heights in g0.items() for y in heights if y not in g1.get((x,z),set()))
    gained=sorted((x,y,z) for (x,z),heights in g1.items() for y in heights if y not in g0.get((x,z),set()))
    need(not gained,'hydrology created unintended new dry foothold')
    need(all((x,z) in COLS for x,y,z in lost),'dry stance removed outside pool footprint')
    return {'localPrimarySites':primary,'changedPrimaryRawCells':0,'oldLocalTie':tie,'dryFootPositionsRemoved':lost,
            'newDryFootPositions':gained,'submergedStaticLanding':BASIN,'submergedCells':50,
            'dryShoreModelLanding':SHORE,'shoreSupport':dict(Counter(shore_materials)),'observer':OBS,
            'poolSurfaceSolidRayClear':True,'dryRetreats':[ra,rb],'nativeSwimmingReviewed':False}
def build(parent,out,codec):
    need(h(parent.read_bytes())==BASE,'exact wet-72 archive required')
    with ZipFile(parent) as z:
        meta=json.loads(z.read('geometry-receipt.json'));r=meta['regions'];need(len(r)==55 and set(z.namelist())==set(r)|{'README.txt','geometry-receipt.json'},'unexpected member roster')
        raw=z.read(REGION);need(h(raw)==BASE_REGION==r[REGION]['sha256'],'unexpected preserved Rimewood region')
        packets=records(raw);src=packets[PACKET];dst,old,new,removed=wet_packet(src)
        changed=dict(packets);changed[PACKET]=dst
        revised=rebuild(raw,changed);need(records(revised)==changed and changed.keys()==packets.keys(),'native region packet table drift')
        prior=json.loads(z.read('geometry-receipt.json'))['composition']['threeRealmMidHuntLandforms']['realms']['articuno']
        report=local_audit(z,old,new,prior)
        nwater=len(RIMEWOOD_POOL_SOURCES);ndelta=len(removed)+nwater
        need(meta['source_water']==5 and not r[REGION].get('source_water',0),'old fishing source policy scope drift')
        r[REGION].update(sha256=h(revised),dry_blocks=r[REGION]['dry_blocks']-ndelta,source_water=nwater)
        meta['dry_blocks']-=ndelta;meta['source_water']+=nwater
        proof={'schema':'origins/rimewood-coldwater-pool-review/1','base':BASE,'region':REGION,'sourceRegion':BASE_REGION,
               'candidateRegion':h(revised),'unchangedRegions':54,'changedPackets':[PACKET],'waterSources':sorted(RIMEWOOD_POOL_SOURCES),
               'rimColumns':sorted(RIM),'mineralCapRemoved':len(removed),'dryToSourceWater':nwater,
               'oldFishingSourceCountPreserved':5,'totalSourceWater':meta['source_water'],
               'rotationPrimarySite':ROTATION_SOURCE,'exclusiveAlternatives':ALTERNATES,'additionalSimultaneousSlots':0,
               'physicalSlotsRemain72':True,'stage33AuthorityRepinned':False,'runtimeActivated':False,'visualApproval':False,**report}
        meta['composition']['rimewoodColdwaterPool']=proof
        with ZipFile(out,'x') as dest:
            for k,row in sorted(r.items()):
                value=revised if k==REGION else z.read(k);need(h(value)==row['sha256'],'unchanged region hash differs');zip_item(dest,k,value)
            zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(dest,'README.txt',b'OFF distinct Rimewood coldwater pool, no native swimming, capture, fishing, activation or authority.\n')
        fixture=rebuild(raw,{PACKET:dst})
        desc={'chunks':1,'dry_blocks':len(new)-nwater,'source_water':nwater,'sha256':h(fixture)}
        cr={'schema':meta['schema'],'terrain_chunks':1,'dry_blocks':desc['dry_blocks'],'source_water':nwater,'regions':{REGION:desc}}
        with ZipFile(codec,'x') as dest:
            zip_item(dest,REGION,fixture);zip_item(dest,'geometry-receipt.json',json.dumps(cr,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF exact one-packet Rimewood source-water reader fixture.\n')
    return {'archive':h(out.read_bytes()),'codec':h(codec.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','out','codec'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
