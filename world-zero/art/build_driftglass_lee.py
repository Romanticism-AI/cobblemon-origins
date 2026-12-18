"""Build a separate Driftglass lee shelter from exact pinned Slatewake terrain."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from gzip import decompress
from hashlib import sha256
import json
from math import dist,floor
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import sys
import zlib

BASE='7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e'
OLD_REGION='30725f1241859007f5f146e886b9ed4cfa445a7d4c87bd04dd25440665c1d8ab'
OLDER='9c0edd0cc75534ac9d37682d8f50d740fb839939706a4e647f2f8fcf57800c8f'
X0=-1838


def plan(preserved,original,protected):
    added={};categories=Counter()
    def put(label,dx,y,z,m):
        p=(X0+dx,y,z)
        # Overlapping pieces of the same material are simply their continuous
        # structure; never accept an accidental material collision.
        if p in added:
            req(added[p]==m,'Colliding architectural pieces: '+str(p))
            return
        req(p not in preserved and p not in protected,'Structure touched protected voxel '+str(p))
        added[p]=m;categories[label]+=1
    def post(label,dx,z,a,b,m):
        for y in range(a,b+1):
            put(label,dx,y,z,m)
    # The western observation shelf meets a deep dark eave, opening sideways
    # to the basin. The higher, broad shed roof pitches up across the spine to
    # the tall east back. Front and rear remain open, not new gate façades.
    eave={-4:121,-3:121,-2:122,-1:122,0:123,1:123,
          2:124,3:124,4:125,5:125,6:126,7:126,8:126}
    for dx,h in eave.items():
        for z in range(-851,-833):
            # Two roof ends are intentionally staggered. The north tip
            # projects east; the south sheds further on the lower west side.
            if (z==-851 and dx>3) or (z==-834 and dx<-1):
                continue
            edge=dx in (-4,8) or z in (-851,-850,-835,-834)
            put('Dark stepped shed roof',dx,h,z,'spruce_log' if edge else 'spruce_planks')
            if dx in (-4,8) or (dx-1 in eave and eave[dx-1]<h):
                put('Dark stepped shed roof',dx,h-1,z,'stripped_spruce_log')
    # East weather back: visually anchored stone heel; alternating openings
    # and beams above, broad enough to read as a storm wall rather than a box.
    for z in range(-849,-835):
        h=119 if z in (-849,-848,-837,-836) else 118 if z%3 else 117
        post('East weather back',7,z,116,h,'stone_bricks')
        if z in (-849,-845,-840,-836):
            post('East weather back',7,z,h+1,125,'spruce_log')
        else:
            put('East weather back',7,123,z,'spruce_planks')
            if z%3:put('East weather back',7,124,z,'spruce_planks')
    for dx,z,h in ((-3,-849,120),(-3,-836,120),(4,-849,123),(4,-836,123),
                   (-3,-843,120),(4,-842,123)):
        post('Structural jambs',dx,z,116,117,'stone_bricks')
        # posts are joined to the stepped roof but don't close the gateways.
        post('Structural jambs',dx,z,118,h,'spruce_log')
    for z in (-849,-836):
        for dx in range(-2,4):
            put('Bridging weather beams',dx,121 if dx<=1 else 122,z,'stripped_spruce_log')
    # Sight deck becomes volumetric: log sill, dry stone spine, elevated plank
    # bents, and a human-height copper index on a clearly branched sight arm.
    for z in range(-847,-838):
        for dx in range(-7,-3):
            if (z,dx) in ((-847,-7),(-839,-7)):
                continue
            m='stone_bricks' if dx==-7 or z in (-847,-839) else 'polished_tuff'
            put('Raised measurement shelf',dx,116,z,m)
            if dx<=-5:
                put('Raised measurement shelf',dx,117,z,'spruce_planks')
    for z in (-846,-845,-841,-840):
        put('West shelf retaining cheek',-7,118,z,'stone_bricks')
    for z in (-845,-841):
        post('West branched sight frame',-6,z,118,120,'spruce_log')
        put('West branched sight frame',-6,121,z,'stripped_spruce_log')
        put('West branched sight frame',-7,121,z,'stripped_spruce_log')
        put('West branched sight frame',-7,122,z,'copper_block')
        put('West branched sight frame',-5,120,z,'stripped_spruce_log')
    for z in (-844,-843,-842):
        put('West branched sight frame',-6,121,z,'spruce_log')
    put('West index pillar',-5,118,-843,'stripped_spruce_log')
    put('West index pillar',-5,119,-843,'calcite')
    put('West index pillar',-5,120,-843,'copper_block')
    # Visible working corner protected deep inside the high leeward roof.
    for z in (-846,-845,-844,-843,-842,-841,-840):
        if z in (-846,-843,-840):
            put('Chart bench',5,116,z,'polished_tuff')
        put('Chart bench',5,117,z,'spruce_planks' if z not in (-845,-842) else 'calcite')
    for z in (-844,-843):
        put('Chart bench',6,117,z,'stripped_spruce_log')
    # Stone supports actually rise from the east ridge and west downhill face.
    # Keep the signed routes untouched and taper the below-floor addition to
    # zero toward the ends, not as an artificial square apron.
    columns={(x,z) for x,y,z in original}
    for side in (-1,1):
        for zz in range(-860,-837):
            limit=8 if -850<=zz<=-843 else 7 if -853<=zz<=-841 else 5 if -856<=zz<=-840 else 3
            for step in range(2,limit+1):
                dx=step*side;x=X0+dx
                if (x,zz) not in columns or any((x,y,zz) in protected for y in range(108,117)):
                    continue
                top=next((yy for yy in range(115,99,-1) if (x,yy,zz) in original),None)
                if top is None:
                    continue
                if -852<=zz<=-839:
                    goal=114-max(0,step-5)-(1 if zz in (-852,-839) else 0)
                else:
                    goal=114-max(0,step-2)-(abs(zz+851)//3)
                goal=min(goal,top+5)
                for y in range(top+1,goal+1):
                    if (x,y,zz) not in preserved:
                        put('Tapered cut-stone foundation',dx,y,zz,
                            'polished_tuff' if y==goal and (x+zz)%4==0 else 'tuff' if y==goal else 'stone_bricks')
    return added,categories


def ray(a,b):
    n=max(1,int(dist(a,b)*65))
    return {tuple(floor(u+(v-u)*i/n) for u,v in zip(a,b)) for i in range(n+1)}


def req(ok,why):
    if not ok:
        raise ValueError(why)


def sha(b):
    return sha256(b).hexdigest()


def main(a):
    sys.path.insert(0,str(a.world.resolve()/'continental'))
    from slatewake_basin import sweep,MASK,REGION
    from rimefold_basin import read
    from sparse_world import parse_masks
    from galespine_lee_spall import chunk_key,SECTOR,payload,parse_chunk,chunk_nbt
    req(tuple(sha(p.read_bytes()) for p in (a.slatewake,a.rimefold,a.mask))==(BASE,OLDER,MASK),'Unreviewed inputs')
    with ZipFile(a.slatewake) as z,ZipFile(a.rimefold) as o:
        raw=z.read(REGION);proof=json.loads(z.read('Slatewake-Basin-Proof.json'))
        _,prior=read(o.read(REGION),True)
    req(sha(raw)==OLD_REGION,'Unreviewed Slatewake region')
    packets,old=read(raw,True)
    licensed=parse_masks(json.loads(decompress(a.mask.read_bytes())))['articuno']
    _,authored,paths,field,station,watch,*_=sweep(prior,licensed)
    req(old==prior|authored and len(watch)==proof['surveyWatch']['masonryBlocks'] and
        [list(map(list,path)) for path in paths]==proof['paths'],'Native watch reconstruction drift')
    keep={p:m for p,m in old.items() if p not in watch}
    signed={(x,y+i,z) for path in paths for x,y,z in path for i in (-1,0,1,2)}
    rr=((-1835,118,-820),(-1830,116,-867),(-1838,118,-824),(-1834,116,-861))
    targets=((-1837.5,117.85,-834.5),(-1837.5,117.85,-848.5))*2
    rays=[ray((x+.5,y+1.62,z+.5),target) for (x,y,z),target in zip(rr,targets)]
    protection=signed|set().union(*rays)
    addition,groups=plan(keep,old,protection)
    alt=keep|addition
    # Exact native lineage and all signed floor/three-air invariants.
    req(not (set(watch)&set(prior) or set(watch)&signed),'Old or signed voxels were cleared by Watch-only rebuild')
    older_cols={(x,z) for x,y,z in prior}
    req(all((x,z) in field and (x,z) not in older_cols for x,y,z in addition),'Alternate escaped Slatewake footprint')
    req(all(alt.get(p)==m for p,m in prior.items()),'Rimefold or old terrain changed')
    req(all(alt.get(p)==old.get(p) for p in signed) and all(not (r&alt.keys()) for r in rays),'Lost route or doorway ray')
    roof_and_furniture={p for p in addition if p[1]>=116}
    roots={(x,y,z) for x,y,z in roof_and_furniture if (x,y-1,z) in keep}
    pending=deque(sorted(roots))
    while pending:
        x,y,z=pending.popleft()
        for q in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
            if q in roof_and_furniture and q not in roots:
                roots.add(q);pending.append(q)
    req(roots==roof_and_furniture,'A weather beam or furniture member floats without structural contact')
    for _,z in ((0,-851),(0,-834)):
        # 5 cells original apron width, two cells either side of preserved axis.
        req(all((X0+dx,115,z) in alt and all((X0+dx,116+h,z) not in alt for h in (0,1,2))
                for dx in (-2,-1,0,1,2)),'Existing collision-safe doorway landing shrank')
    changed={p for p in old.keys()|alt.keys() if old.get(p)!=alt.get(p)}
    chunks=defaultdict(set)
    for x,y,z in changed:
        chunks[x//16,z//16].add((x,y,z))
    out=dict(packets)
    for (cx,cz),ps in sorted(chunks.items()):
        key=chunk_key(cx,cz);orig=payload(packets[key])
        blocks=parse_chunk(orig,cx,cz,persistent_spruce=True)
        req(chunk_nbt(cx,cz,blocks,persistent_spruce=True)==orig,'Untested native fields in a touched packet')
        for x,y,z in ps:
            p=(x%16,y,z%16);material=alt.get((x,y,z))
            if material is None:
                del blocks[p]
            else:
                blocks[p]='minecraft:'+material
        compressed=zlib.compress(chunk_nbt(cx,cz,blocks,persistent_spruce=True),9)
        packet=(len(compressed)+1).to_bytes(4,'big')+b'\x02'+compressed
        out[key]=packet+bytes((-len(packet))%SECTOR)
    header=bytearray(SECTOR);offset=2
    for key,p in sorted(out.items()):
        n=len(p)//SECTOR
        header[key*4:key*4+4]=offset.to_bytes(3,'big')+bytes([n]);offset+=n
    block_bytes=bytes(header)+raw[SECTOR:2*SECTOR]+b''.join(p for _,p in sorted(out.items()))
    check,roundtrip=read(block_bytes,True)
    req(roundtrip==alt and sum(check[k]!=p for k,p in packets.items())==len(chunks),'Native geometry round-trip diff')
    report={'schema':'origins/driftglass-lee-alternate/1','sourceArchive':BASE,'sourceRegion':OLD_REGION,
            'alternateRegion':sha(block_bytes),'olderRegionIntact':True,'region':REGION,
            'materialSections':dict(groups),'originalWatchOnlyVoxelsRemoved':len(old.keys()-alt.keys()),
            'newVoxels':len(alt.keys()-old.keys()),'materialChanges':sum(old[p]!=alt[p] for p in old.keys()&alt.keys()),
            'nativeRegionVoxels':len(alt),'touchedNativeChunks':len(chunks),'unchangedNativeChunks':len(packets)-len(chunks),
            'routePositionsWithExactFloorAnd3Air':sum(map(len,paths)),'doorWitnessesPreserved':len(rays),
            'preservedFiveWideLandings':2,'supportedUpperArchitectureBlocks':len(roots),'newRouteClaimed':False,'serverStarted':False}
    with ZipFile(a.out,'x') as z:
        for path,data in sorted({REGION:block_bytes,'Driftglass-Lee-Proof.json':(json.dumps(report,indent=2)+'\n').encode()}.items()):
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),data,compress_type=ZIP_DEFLATED,compresslevel=9)
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','slatewake','rimefold','mask','out'):
        p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(main(p.parse_args()),indent=2))
