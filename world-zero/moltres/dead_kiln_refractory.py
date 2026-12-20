"""Cinderline Dead Kiln: native refractory bank, not a boss or control change."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform'),str(ROOT/'encounters'),str(ROOT/'wildlife'),str(ROOT/'qa')]
from rimecross_valley import (MASK, digest, distances, floors, neighbors, pinned, read,
    req, zip_item)
from cinderline_lost_survey import JOB,PROOF,VIEWS as SURVEY
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db'
REGION='region/r.-4.2.mca'
COMBINE=(-1698,95,1249)
GUARDIAN=(-1695,95,1248)
NORTH=1238
BENCHES=(-1702,-1698,-1694)
CAMERAS={'kiln-arrival':((-1710,95,1249),(-1698.5,98.25,1238.5)),
         'kiln-controls':(COMBINE,(-1698.5,98.2,1238.5)),
         'kiln-return':((-1698,95,1258),(-1698.5,98.6,1238.5))}


def ray(a,b):
    return voxels_between((a[0]+.5,a[1]+1.62,a[2]+.5),b)


def traced(blocks,start,end):
    return next((p for p in ray(start,end) if p in blocks),None)


def piecework(old):
    painted={}
    raised={}
    def facing(x,y,mat):
        p=x,y,NORTH
        req(old.get(p)=='blackstone',f'Refractory seat was not the canonical wall: {p}')
        painted[p]=mat
    # Three masonry arches are cast as a single furnace bank. The central
    # combustion chamber is taller than the flue checks at each end. An
    # existing blackstone silhouette remains behind the bright seams.
    for sy in BENCHES:
        main=sy==BENCHES[1]
        width=2 if main else 1
        cap=100 if main else 99
        # Thick horizontal lintel and sober tuff jambs flank a broad
        # black lining. Avoid a lit plus sign: the lamps sit behind the
        # upper intake of the physical refractory frame.
        for dx in range(-width,width+1):
            facing(sy+dx,cap,'white_terracotta' if abs(dx)<width else 'tuff_bricks')
            if dx:
                facing(sy+dx,cap-1,'terracotta' if abs(dx)<width else 'tuff_bricks')
        for dx in (-width,width):
            for y in range(95,cap-1):
                facing(sy+dx,y,'tuff_bricks' if y%2==0 else 'terracotta')
        facing(sy,cap-1,'sea_lantern')
        facing(sy,95,'tuff_bricks')
        # Two-block-deep throat lips emphasize silhouette without
        # lowering any signed player clearance from chamber floor.
        for dx in range(-width,width+1):
            x=sy+dx
            join=(x,101,NORTH+1)
            req(old.get((x,102,NORTH+1))=='blackstone','No existing ceiling to carry refractory trim')
            req(join not in old and (x,100,NORTH+1) not in old,'Trim collides with an old fixture')
            raised[join]='tuff_bricks' if dx else 'polished_tuff'
            if main or dx:
                raised[x,100,NORTH+1]='terracotta' if not dx else 'tuff_bricks'
    # Heat-stained lintel and transverse insulated runs reach the old
    # flue line without crossing its two lantern ray directions.
    for x in range(-1704,-1691):
        if (x,101,NORTH) not in painted:facing(x,101,'terracotta')
    for x,z in ((-1702,1240),(-1702,1241),(-1702,1242),(-1702,1243),
                (-1698,1240),(-1698,1241),(-1698,1242),
                (-1694,1240),(-1694,1241),(-1694,1242),(-1694,1243)):
        p=x,101,z
        req(p not in old and old.get((x,102,z))=='blackstone','Unsupported or already occupied exhaust run')
        raised[p]='tuff_bricks' if z in (1241,1243) else 'terracotta'
    # Three inlaid ash-delivery tracks are flush with the old blackstone
    # floor, outside the centre controls and courtyard sight paths.
    for x in BENCHES:
        for z in (1241,1242,1243,1244):
            p=x,94,z
            req(old.get(p)=='blackstone','Bad deck support')
            painted[p]='polished_tuff' if z%2==1 else 'tuff_bricks'
    return painted,raised


def supported(blocks,p):
    x,y,z=p
    return (x,y-1,z) in blocks and (x,y,z) not in blocks and (x,y+1,z) not in blocks


def audit(before,painted,raised,proof):
    controls={tuple(p) for p in proof['anchors'].values()}
    fixtures={tuple(p[:3]) for seq in proof['fixtures'].values() for p in seq}
    protected=set(fixtures)
    for x,y,z in controls:
        protected.update((x+a,y+h,z+b) for a in (-1,0,1) for b in (-1,0,1) for h in (-1,0,1,2))
    req(not protected & (painted.keys()|raised.keys()),'A fixture or interaction cell would change')
    after=before|painted|raised
    # Every approved route, in both directions, retains the exact footing
    # and every head-clearance voxel. Full floor-graph comparison also
    # covers dozens of unnamed corner ledges and upper exits.
    path_groups=[proof['main_route'],proof['return_route'],*proof['room_return_spurs']]
    base,new=floors(before),floors(after)
    for path in path_groups:
        for p in map(tuple,path):
            x,y,z=p
            req(supported(before,p) and supported(after,p) and before[x,y-1,z]==after[x,y-1,z],
                f'Signed route floor/headroom changed at {p}')
        req(all(tuple(b) in neighbors(after,new,tuple(a)) and tuple(a) in neighbors(after,new,tuple(b))
                for a,b in zip(path,path[1:])), 'Signed path blocked')
    original=distances(before,base,COMBINE);candidate=distances(after,new,COMBINE)
    req(candidate==original,'Walkable interior changed')
    fixture_rays={}
    # Existing north-side flues stay visible from the boss-staging control.
    for name in ('kiln_flues','return_trace'):
        nn=0
        for px,py,pz,mat in proof['fixtures'][name]:
            if mat!='sea_lantern':continue
            frame=(px+.5,py+.01,pz+.5)
            source=COMBINE if name=='kiln_flues' else next(tuple(p) for p in proof['return_route'] if p[0]==px and p[2]==pz)
            req(traced(before,source,frame)==traced(after,source,frame),'Existing camera trace changed')
            if traced(after,source,frame)==(px,py,pz):nn+=1
        fixture_rays[name]=nn
    survey={}
    for name,(start,target,material,_) in SURVEY.items():
        aim=tuple(k+.5 for k in target)
        req(traced(before,start,aim)==target==traced(after,start,aim) and
            before[target]==after[target]==material,'Lost Return Survey witness changed')
        survey[name]=target
    new_lights=[p for p,m in painted.items() if m=='sea_lantern']
    rays={label:sum(traced(after,p,(x+.5,y+.5,z+.99))==(x,y,z) for x,y,z in new_lights)
          for label,(p,_) in CAMERAS.items()}
    req(all(v>=2 for v in rays.values()),'Furnace bank not legible from standing witness')
    return dict(oldReachableDistances=len(original),oldControlCells=len(protected),existingFixtureRays=fixture_rays,actualSurveySightRays=survey,
                kilnWindowRays=rays,signedPathSizes=[len(p) for p in path_groups])


def rewrite(raw,packets,overlay):
    from collections import defaultdict
    import zlib
    from galespine_lee_spall import payload,chunk_key
    from offline_anvil import parse_chunk,chunk_nbt,SECTOR
    by=defaultdict(dict)
    for (x,y,z),m in overlay.items():
        by[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    updated=dict(packets)
    for (cx,cz),target in by.items():
        i=chunk_key(cx,cz)
        previous=parse_chunk(payload(packets[i]),cx,cz)
        req(chunk_nbt(cx,cz,previous)==payload(packets[i]),'Noncanonical source packet attributes')
        data=zlib.compress(chunk_nbt(cx,cz,previous|target),9)
        blob=(len(data)+1).to_bytes(4,'big')+b'\x02'+data
        updated[i]=blob+bytes((-len(blob))%SECTOR)
    header=bytearray(SECTOR);sector=2;stream=[]
    for i,packet in sorted(updated.items()):
        n=len(packet)//SECTOR
        req(n<256,'Native packet too large')
        header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n])
        stream.append(packet);sector+=n
    return bytes(header)+raw[SECTOR:2*SECTOR]+b''.join(stream),len(by)


def build(host,job,proof,mask,out,codec=None):
    room=json.loads(pinned(proof.read_bytes(),PROOF))
    layout=json.loads(pinned(job.read_bytes(),JOB))
    raw_mask=decompress(pinned(mask.read_bytes(),MASK))
    source_digest=digest(raw_mask)
    owner=sparse.parse_masks(json.loads(raw_mask))
    _,chunks=sparse.parse_job(layout,source_digest,owner)
    expected={(c.cx*16+x,y,c.cz*16+z):m.removeprefix('minecraft:') for c in chunks for (x,y,z),m in c.cells.items()}
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:raw=pinned(z.read(REGION),NATIVE)
    a,old=read(raw,(-4,2))
    req(all(old.get(p)==m for p,m in expected.items()),'Exact authored Cinderline room no longer matches native region')
    painted,raised=piecework(old)
    info=audit(old,painted,raised,room)
    overlay=painted|raised
    native,n=rewrite(raw,a,overlay)
    b,new=read(native,(-4,2));touch={(x//16)%32+32*((z//16)%32) for x,_,z in overlay}
    req(new==old|overlay and n==len(touch) and
        all(b[k]==v for k,v in a.items() if k not in touch),'Native region mutations outside exact audit')
    info.update(schema='origins/dead-kiln-refractory-offline/1',host=HOST,sourceRegion=NATIVE,candidateRegion=digest(native),
                sourceJob=JOB,sourceProof=PROOF,newReliefVoxels=len(raised),recoloredNativeVoxels=len(painted),
                runtimeEnabled=False,liveGuardianSelected=False,nativeClient=False,serverStarted=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Dead-Kiln-Refractory-Proof.json',json.dumps(info,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,
            terrain_chunks=len(b),dry_blocks=len(new),regions={REGION:dict(sha256=digest(native),chunks=len(b),dry_blocks=len(new))})
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Art candidate only: no activated controls, rewards, guardian or server.\n')
    return info


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
