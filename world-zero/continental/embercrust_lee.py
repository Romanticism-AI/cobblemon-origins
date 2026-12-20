"""Hand-authored basalt shelter for a proposed tier-7 base Vulpix habitat."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'wildlife'),str(ROOT/'platform'),str(ROOT/'qa')]
from rhyolite_saddle import MASK,REGION,records,surface_window,write_packets
from rimecross_valley import digest,distances,floors,neighbors,pinned,req,top,zip_item
from sparse_world import parse_masks
from outwash_starter_habitats import MOD,sense
from gustbreak_private_habitats import CAT

SADDLE='50c1570c8e064bcf18d9bd6272a3baa91e812661cba50d15ffcea7b6f21b1ac7'
OLD='fee8af3dcd61442c16114fa095d85e31f2259b2f3627b123ba3ff93fef1da960'
SADDLE_FEET=(-667,145,2253)
BED=(-652,135,2231)
LOOK=(-651,137,2237)
# Native raster slices, ordered north/back to south/mouth. The black
# buttresses are founded from existing ground; the concave ceiling starts
# high enough for an ordinary player to move below it. Each list entry is
# a deliberately irregular x span with first and last generous block Y.
CROWN={
 2226:[(-655,-651,133,136)],
 2227:[(-657,-653,133,139),(-652,-648,132,137)],
 2228:[(-658,-656,133,139),(-655,-650,134,141),(-649,-646,132,138)],
 2229:[(-658,-656,134,138),(-655,-655,133,140),(-654,-649,137,141),(-648,-646,133,139)],
 2230:[(-657,-655,134,140),(-654,-650,138,141),(-649,-648,138,140),(-647,-645,133,138)],
 2231:[(-657,-655,135,140),(-654,-653,139,142),(-652,-649,139,141),(-648,-646,134,139)],
 2232:[(-656,-655,135,139),(-654,-651,139,141),(-650,-648,139,140),(-647,-646,134,139)],
 2233:[(-656,-655,136,138),(-654,-652,140,141),(-650,-648,140,140),(-647,-647,134,138)],
 2234:[(-655,-655,136,137),(-647,-646,135,138)],
 2235:[(-646,-646,135,138)],
}
# This detached old flow fragment sits east of the mouth; it is a
# ground-connected cover screen, never a fabricated wall across a road.
SCREE=[(-647,2236,3),(-646,2236,3),(-645,2236,2),(-646,2237,4),(-645,2237,3),
       (-644,2237,2),(-645,2238,2),(-644,2238,2),(-644,2239,1),
       (-658,2231,2),(-658,2232,1),(-659,2232,1),(-656,2226,1)]


def form(old,owned):
    surface=top(old)
    add={}
    def put(x,y,z,m):
        req(owned.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)), 'outside reserve')
        if (x,y,z) not in old:add[x,y,z]=m
    for z,slices in CROWN.items():
        for lo,hi,base,cap in slices:
            for x in range(lo,hi+1):
                for y in range(base,cap+1):
                    m='tuff' if (x in (-657,-645) or y==139 and z in (2228,2229)) else 'basalt'
                    if y>=140 and (x+z)%5 in (0,1):m='terracotta'
                    elif y==base and (x+z)%4==2:m='blackstone'
                    put(x,y,z,m)
    for x,z,n in SCREE:
        for y in range(surface[x,z]+1,surface[x,z]+1+n):
            put(x,y,z,'tuff' if n<=2 else 'basalt')
    x,y,z=BED
    for u in range(x-1,x+2):
        for v in range(z-1,z+2):
            for h in range(surface[u,v]+1,y):put(u,h,v,'tuff')
    return add


def verify(old,added):
    world=old|added
    top_old=top(old)
    stand=floors(world)
    reached=distances(world,stand,SADDLE_FEET)
    req(all(p in reached for p in (LOOK,BED)),f'Exact habitat stations not accessible: {LOOK in reached}, {BED in reached}')
    dx,dy,dz=BED
    for x in range(dx-1,dx+2):
        for z in range(dz-1,dz+2):
            req(dy in stand.get((x,z),()) and (x,dy+2,z) not in world and any((x,h,z) in added for h in range(dy+3,dy+9)),
                'Shaded bed is not a clear 3x3 niche')
    d,ray=sense(LOOK,BED)
    req(5<d<9 and not any(p in world for p in ray),f'Standing-eye trace is blocked ({d}, {[p for p in ray if p in world]})')
    # The exact best available retreat must turn east past the basalt
    # fragment and lose bed sight while still on a dry reachable stance.
    from collections import deque
    q=deque([LOOK]);parent={LOOK:None};steps={LOOK:0};end=None
    while q:
        p=q.popleft()
        if p[0]>=-644 and p[2]>=2238 and 7<=steps[p]<=13 and any(k in added for k in sense(p,BED)[1]):
            end=p;break
        if steps[p]>=13:continue
        for nxt in neighbors(world,stand,p):
            if nxt not in parent and p in neighbors(world,stand,nxt):
                parent[nxt]=p;steps[nxt]=steps[p]+1;q.append(nxt)
    req(end is not None,'No dry covered retreat beside drift')
    route=[end]
    while parent[route[-1]] is not None:route.append(parent[route[-1]])
    route.reverse()
    # All saddletop route supports and the old exact campaign line remain.
    req(all(x>-664 and z<2240 for x,_,z in added),'Construction touches exact crossing corridor')
    req(all((x,top_old[x,z],z) in old for x,_,z in added),'Shelter hangs beyond substrate')
    return dict(bed=BED,stand=LOOK,retreat=route,retreatEdges=len(route)-1,fromSaddleDryEdges=reached[LOOK],
        eyeDistance=round(d,3),eyeRay=ray,retreatCover=next(k for k in sense(end,BED)[1] if k in added),
        newColumns=len({p[::2] for p in added}),addedVoxels=len(added))


def make(saddle,mask,catalog,mod,out,codec):
    pinned(saddle.read_bytes(),SADDLE)
    owner=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    data=json.loads(pinned(catalog.read_bytes(),CAT))
    row=next(r for r in data['registry'] if r['id']=='F086')
    pinned(mod.read_bytes(),MOD)
    with ZipFile(mod) as j:root=json.loads(j.read('data/cobblemon/species/generation1/vulpix.json'))
    req(row['species']=='Vulpix' and row['class']=='Mage' and row['approval']=='agent_reviewed' and 'Moltres' in row['realms']
         and root['implemented'] and root['primaryType']=='fire' and root['name']=='Vulpix','Wrong candidate base root')
    with ZipFile(saddle) as s:raw=pinned(s.read(REGION),OLD)
    prior=records(raw);old=surface_window(prior)
    add=form(old,owner);proof=verify(old,add)
    native,n=write_packets(raw,prior,add);after=records(native)
    keys={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(surface_window(after)==old|add and n==len(keys) and
        all(after[k]==v for k,v in prior.items() if k not in keys),'Non-additive candidate')
    proof.update(schema='origins/embercrust-lee-habitat/1',region=REGION,
        sourceRegion=OLD,candidateRegion=digest(native),sourceArchive=SADDLE,
        species='Vulpix',form='base Fire, not Alola',level=7,levelApproved=False,classApproval='agent_reviewed',
        activeEncounters=False,newReward=False,newBoss=False,installed=False,nativePlaytest=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Embercrust-Lee-Proof.json',json.dumps(proof,sort_keys=True).encode()+b'\n')
    if codec:
        # Count whole region so the unchanged official offline parser can
        # cross-check the exact same bytes and not just a visual crop.
        from offline_anvil import parse_chunk
        from galespine_lee_spall import payload
        blocks=sum(len(parse_chunk(payload(p),-64+i%32,128+i//32,persistent_spruce=True,
                   wetland_plants=True,extra_dry={'moss_block'})) for i,p in after.items())
        state=dict(sha256=digest(native),chunks=len(after),dry_blocks=blocks)
        receipt=dict(schema='origins.world-zero.offline-anvil-receipt.v1',regions={REGION:state},
            terrain_chunks=len(after),dry_blocks=blocks,has_world_metadata=False)
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Offline review only: no runtime content or installation.\n')
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('saddle','mask','catalog','mod','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(make(**vars(p.parse_args())),indent=2))
