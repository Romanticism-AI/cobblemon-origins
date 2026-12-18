"""Opt-in private Rimefold talus trial; outputs only geometry and audit input."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from gzip import decompress
from hashlib import sha256
import json
from math import sin
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import zlib

from rimefold_basin import HOST as SOURCE, MASK, REGION, WEST, EAST, read, req as need
from galespine_lee_spall import chunk_key, SECTOR, payload, parse_chunk, chunk_nbt, walk
from sparse_world import parse_masks

CANDIDATE='9c0edd0cc75534ac9d37682d8f50d740fb839939706a4e647f2f8fcf57800c8f'

XS={ 'West shoulder': (-1704,-1663), 'East shoulder': (-1637,-1589) }
NEAR=((1,0),(-1,0),(0,1),(0,-1))


def top(cells):
    tops={}
    for (x,y,z),mat in cells.items():
        if -1720<=x<=-1575 and -656<=z<=-604:
            tops[x,z]=max(y,tops.get((x,z),-65))
    return tops


def adjacent(p):
    return [(p[0]+dx,p[1]+dz) for dx,dz in NEAR]


def screen(base,addition,mask_file):
    h=lambda p:sha256(p.read_bytes()).hexdigest()
    need((h(base),h(addition),h(mask_file))==(SOURCE,CANDIDATE,MASK),'File hash drift')
    mask=parse_masks(json.loads(decompress(mask_file.read_bytes())))['articuno']
    def inside(p):
        x,z=p
        return mask.get((x//16,z//16),(0,)*16)[z%16] & (1<<(x%16))
    with ZipFile(base) as a,ZipFile(addition) as b:
        _,old=read(a.read('ORIGINS-Private-Rehearsal/'+REGION),False)
        _,new=read(b.read(REGION),True)
        documented=json.loads(b.read('Rimefold-Basin-Proof.json'))
    need(all(new.get(p)==m for p,m in old.items()),'Not additive geometry')
    oldtops=top(old); newtops=top(new); basintops={p:y for p,y in newtops.items() if p not in oldtops}
    paths=[walk(old,WEST,EAST),*documented['paths']]
    signed={(x,z) for path in paths for x,y,z in path}
    buffer={(x+dx,z+dz) for x,z in signed for dx in range(-2,3) for dz in range(-2,3)
            if abs(dx)+abs(dz)<=2}
    report={}
    for name,(a,b) in XS.items():
        sections={}
        core=set()
        excluded=Counter()
        for x in range(a,b+1):
            crest=max((z,h) for (i,z),h in basintops.items() if i==x and z<=-642)
            approach=min((z,h) for (i,z),h in oldtops.items() if i==x and z>=-650)
            nz,ny=crest;sz,sy=approach
            if not 4<=sz-nz<=18:continue
            # Envelope tapers at its outer X shoulders and never places a block;
            # interface pruning here is not an approval for any grading algorithm.
            taper=max(0,5-min(x-a,b-x))
            screened=[]
            for z in range(nz+1+taper//2,sz-taper//2):
                p=x,z
                if p in newtops: excluded['occupied']+=1
                elif p in buffer: excluded['signedTwoBlockBuffer']+=1
                elif not inside(p): excluded['outsideRealmMask']+=1
                else: screened.append(z);core.add(p)
            if screened:
                sections[str(x)]={'basin':[nz,ny],'approach':[sz,sy],'eligibleZ':screened,
                                  'edgeDeltaY':sy-ny}
        left=set(core);lobes=[]
        while left:
            start=next(iter(left));q=deque([start]);left.remove(start)
            component={start}
            while q:
                for p in adjacent(q.popleft()):
                    if p in left:
                        component.add(p);q.append(p);left.remove(p)
            old_edge={q for p in component for q in adjacent(p) if q in oldtops}
            basin_edge={q for p in component for q in adjacent(p) if q in basintops and q not in buffer}
            lobes.append({'columns':len(component),
                          'bounds':[min(x for x,z in component),min(z for x,z in component),
                                    max(x for x,z in component),max(z for x,z in component)],
                          'oldEdgeColumns':len(old_edge),'basinEdgeColumns':len(basin_edge),
                          'oldHeightRange':[min(oldtops[p] for p in old_edge),max(oldtops[p] for p in old_edge)] if old_edge else None,
                          'basinHeightRange':[min(basintops[p] for p in basin_edge),max(basintops[p] for p in basin_edge)] if basin_edge else None})
        lo,hi=min(q['edgeDeltaY'] for q in sections.values()),max(q['edgeDeltaY'] for q in sections.values())
        need(not (set(newtops)&core or core&buffer or any(not inside(p) for p in core)),'Envelope violation')
        report[name]={'inclusiveX':[a,b],'eligibleVacantColumns':len(core),
                      'exclusions':dict(excluded),'endHeightDeltaYRange':[lo,hi],
                      'connectedComponents':sorted(lobes,key=lambda k:(-k['columns'],k['bounds'])),
                      'allExactPerXSections':sections}
    return {'mode':'read-only feasibility; no terrain authored','source':SOURCE,'addition':CANDIDATE,
            'mask':MASK,'signedRouteBuffer':'radius two cardinal/Manhattan, protected across all heights',
            'originalPathLength':len(paths[0])-1,'knownPaths':len(paths),'survey':report}


SURVEY_SHA='fe6aadf34584467309990b746c109699aec80c991f15ae1d9bf60dd5a5debe11'
CONFIG={
    'East shoulder':(402,-1637,-1589,'06567b988888061dcc3cd3a6675fc7c58776c817301d35cb9c506ace67e0e076'),
    'West shoulder':(83,-1704,-1693,'2c78170b3be9ad0d850293f3c194450d7eead2b6cdad3b60647e6d74db67840b'),
}


def digest(b):
    return sha256(b).hexdigest()


def select(survey):
    chosen={}
    for name,(expected,a,b,footprint_sha) in CONFIG.items():
        points={}
        for x,section in survey['survey'][name]['allExactPerXSections'].items():
            x=int(x)
            if a<=x<=b:
                points.update({(x,z):section for z in section['eligibleZ']})
        need(len(points)==expected,'Unexpected available shoulder size')
        if name=='East shoulder':
            # The old lip drops abruptly at its last X column. Recede here
            # rather than imposing a manufactured new escarpment.
            points={p:r for p,r in points.items() if p[0] < -1589 and not (p[0]==-1590 and p[1]>-636)}
        footprint=json.dumps(sorted(points),separators=(',',':')).encode()
        need(digest(footprint)==footprint_sha,'Reviewed shoulder footprint changed: '+name)
        chosen[name]=points
    return chosen


def grade(chosen,existing,baseline,route):
    terrain={}
    stats={}
    for name,points in chosen.items():
        tops={}
        for (x,z),r in sorted(points.items()):
            basin_z,basin_y=r['basin']; old_z,old_y=r['approach']
            wide=(name=='East shoulder')
            # Shoulder continues from its smoother basin lip, then dips on
            # narrow angled erosion grooves before reaching the old outer scarp.
            t=(z-basin_z)/(old_z-basin_z)
            bend=.5+.15*sin(x*.218)
            cut=max(0,1-abs(t-bend)/.31)
            shape=sin(.167*x+.43*z)*.42+sin(.33*x-.09*z)*.29
            low=basin_y*(1-t)+(old_y-2.7)*t
            y=round(low-(1.5 if wide else .9)*cut+shape)
            near_old=[baseline[n] for n in adjacent((x,z)) if n in baseline]
            if near_old:
                y=min(y,min(near_old)-2)  # deliberately no ordinary step into the old corridor
            else:
                contact=[existing[n] for n in adjacent((x,z)) if n in existing and n not in baseline]
                if contact:
                    # Do not guess a new cliff on the basin approach.
                    c=min(contact,key=lambda h:abs(h-y))
                    y=max(c-1,min(c+1,y))
            need((x,z) not in existing and (x,z) not in route,'Shoulder touched occupied or protected column')
            tops[x,z]=y
            # Dry, mottled upstream strata, no vegetation field or plinth.
            lith='andesite' if t>.62 else 'tuff'
            if wide and .24<t<.53 and abs(sin(x*.26+z*.20))<.19:
                lith='calcite'
            for v in range(y-3,y+1):
                terrain[x,v,z]=lith if v==y else 'stone' if v<=y-2 else 'tuff'
        max_side=max(abs(y-tops[q]) for p,y in tops.items() for q in adjacent(p) if q in tops)
        edge_drops=[baseline[q]-y for p,y in tops.items() for q in adjacent(p) if q in baseline]
        need(bool(edge_drops) and min(edge_drops)>=2,'Potential ordinary step into old corridor')
        need(max_side<=4,'Talus contains a newly imposed interior escarpment')
        stats[name]={'columns':len(tops),'topY':[min(tops.values()),max(tops.values())],
                     'maxInteriorAdjacentRelief':max_side,'dropUnderOldRim':[min(edge_drops),max(edge_drops)],
                     'basinTouchEdges':sum(q in existing and q not in baseline for p in tops for q in adjacent(p))}
    return terrain,stats


def route_map(cells,anchors):
    # Exact ordinary reversible step/support graph in a generous local crop,
    # excluding foliage as a traversable support. No jumping more than one Y.
    floors=defaultdict(set)
    for x,y,z in cells:
        if -1720<=x<=-1568 and -737<=z<=-605 and cells[x,y,z]!='spruce_leaves' and (
                (x,y+1,z) not in cells and (x,y+2,z) not in cells):
            floors[x,z].add(y+1)
    def dist(start):
        x,y,z=start
        need(y in floors[x,z],'Signed anchor lost clear dry support')
        found={start:0}; q=deque([start])
        while q:
            x,y,z=p=q.popleft()
            for a,c in adjacent((x,z)):
                for h in floors[a,c]:
                    n=a,h,c
                    if (n in found or abs(h-y)>1 or (h>y and (x,y+2,z) in cells)
                            or (h<y and (a,h+2,c) in cells)):
                        continue
                    found[n]=found[p]+1;q.append(n)
        return found
    distances={}
    for i,p in enumerate(anchors[:-1]):
        found=dist(p)
        for j in range(i+1,len(anchors)):
            need(anchors[j] in found,'Signed anchor pair lost traversability')
            distances[str((i,j))]=found[anchors[j]]
    need(len(distances)==15,'Expected the exact fifteen signed anchor pairs')
    return distances


def native(existing_raw,packets,addition):
    grouped=defaultdict(dict)
    for (x,y,z),m in addition.items():
        grouped[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    output=dict(packets)
    for (cx,cz),add in grouped.items():
        index=chunk_key(cx,cz)
        if index in packets:
            oldraw=payload(packets[index])
            old=parse_chunk(oldraw,cx,cz,persistent_spruce=True)
            need(chunk_nbt(cx,cz,old,persistent_spruce=True)==oldraw,'Touched chunk has unpreservable native fields')
        else:
            old={}
        need(not old.keys()&add.keys(),'Native pack addition overlaps existing blocks')
        compressed=zlib.compress(chunk_nbt(cx,cz,old|add,persistent_spruce=True),9)
        packet=(len(compressed)+1).to_bytes(4,'big')+b'\x02'+compressed
        output[index]=packet+bytes((-len(packet))%SECTOR)
    header=bytearray(SECTOR);cursor=2
    for key,p in sorted(output.items()):
        n=len(p)//SECTOR
        header[4*key:4*key+4]=cursor.to_bytes(3,'big')+bytes([n])
        cursor+=n
    result=bytes(header)+existing_raw[SECTOR:2*SECTOR]+b''.join(v for _,v in sorted(output.items()))
    return result,len(grouped)


def zip_write(path,files):
    with ZipFile(path,'x') as z:
        for n,raw in sorted(files.items()):
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),raw,compress_type=ZIP_DEFLATED,compresslevel=9)


def run(a):
    survey=screen(a.baseline,a.candidate,a.mask)
    need(digest((json.dumps(survey,indent=2)+'\n').encode())==SURVEY_SHA,'Exact read-only survey changed')
    with ZipFile(a.baseline) as oz,ZipFile(a.candidate) as nz:
        _,baseline=read(oz.read('ORIGINS-Private-Rehearsal/'+REGION),False)
        raw=nz.read(REGION)
        packets,existing=read(raw,True)
        routes=json.loads(nz.read('Rimefold-Basin-Proof.json'))['paths']
    signed=[walk(baseline,WEST,EAST),*routes]
    protected={(x+u,z+v) for path in signed for x,y,z in path for u in range(-2,3) for v in range(-2,3)
               if abs(u)+abs(v)<=2}
    chosen=select(survey)
    block,stats=grade(chosen,top(existing),top(baseline),protected)
    need(set(block).isdisjoint(existing),'Unexpected voxel overlap')
    after=existing|block
    anchors=[WEST,EAST,tuple(routes[0][-1]),tuple(routes[1][-1]),
             tuple(routes[2][len(routes[2])//2]),tuple(routes[3][len(routes[3])//2])]
    distances=route_map(existing,anchors)
    need(route_map(after,anchors)==distances,'New geometric shortcut detected')
    for p in signed:
        need(all((x,y-1,z) in after and all((x,y+h,z) not in after for h in (0,1))
                 for x,y,z in p),'Signed route clearance mismatch')
    raw_new,touched=native(raw,packets,block)
    rp,rb=read(raw_new,True)
    need(rb==after,'Readback voxel equality failed')
    altered=sum(rp[k]!=v for k,v in packets.items())
    need(altered+len(rp)-len(packets)==touched,'Unexpected touched chunks')
    proof={'mode':'private morphological addition only','source':SOURCE,'rimefoldBase':CANDIDATE,
           'surveySHA256':SURVEY_SHA,'region':REGION,'beforeRegion':digest(raw),'afterRegion':digest(raw_new),
           'shoulders':stats,'columnsAdded':sum(y['columns'] for y in stats.values()),
           'blocksAdded':len(block),'oldBlocksRemovedOrReplaced':0,'radiusTwoRouteBuffer':True,
           'anchors':anchors,'sameAllFifteenAnchorPairs':distances,'unchangedChunkPackets':len(packets)-altered,
           'addedChunks':len(rp)-len(packets),'changedOrAddedChunks':touched,
           'serverStarted':False,'nativeWalk':False,'visualClientReview':False}
    zip_write(a.out,{REGION:raw_new,'Rimefold-Talus-Proof.json':(json.dumps(proof,indent=2)+'\n').encode()})
    receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(rp),
             'dry_blocks':len(rb),'regions':{REGION:{'chunks':len(rp),'dry_blocks':len(rb),'sha256':digest(raw_new)}}}
    zip_write(a.audit_out,{REGION:raw_new,'geometry-receipt.json':(json.dumps(receipt,indent=2)+'\n').encode(),
        'README.txt':b'Exact private Rimefold talus region offline decode input only. Not a world or deployment.\n'})
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('baseline','candidate','mask','out','audit-out'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    need(a.out.resolve()!=a.audit_out.resolve() and not a.out.exists() and not a.audit_out.exists(),
         'Require two fresh distinct outputs')
    print(json.dumps(run(a),indent=2))
