"""Offline Fulgar Runworks L6 overhead Ground Bus / Live Bypass wayfinding."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'wildlife'),str(ROOT/'encounters'),str(ROOT/'qa')]
from rimecross_valley import (MASK,digest,distances,floors,neighbors,pinned,read,req,write_packets,zip_item)
from fulgar_runworks_l6 import ANCHORS,ROAD,JOIN,ROAD_CONTACT,MIDDLE,UPPER,LOWER,RETURN,RECOVERY,cross
from fulgar_grounding import PROOF,JOB,STATIONS,PORTS,offset,centered
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

PARENT='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='e39735a60bb6db12ddd070860fc2ac577d7408ec3594b60ce25f3166b14cc2e6'
REGION='region/r.4.0.mca'
COLD=(2403,119,219)
WARM=(2401,119,219)
VIEWS={'court-control':(ANCHORS['test'],(2402.5,118.9,220.5)),
       'raised-entry':((2398,115,219),(2402.7,118.7,221.5)),
       'freight-from-below':((2400,113,227),(2402.4,118.5,221.5))}
SIGNS={'ground':COLD,'bypass':WARM}


def eye(p):return p[0]+.5,p[1]+1.62,p[2]+.5


def first(geometry,o,end):
    return next((p for p in voxels_between(o,end) if p in geometry),None)


def design(old):
    added={}
    def put(x,y,z,s):
        p=x,y,z
        req(p not in old and p not in added,'Fulgar existing world material would change')
        added[p]=s
    # Asymmetric connected conduits are in the actual catwalk axes. Blue
    # has a long outgoing run; warm terracotta is deliberately capped and
    # stops on the opposite side of the inspection pair.
    for x,zr in ((2403,range(218,229)),(2401,range(215,220))):
        for z in zr:
            req((x,121,z) in old,'Bus raceway lacks natural roof bearing')
            mat='cyan_terracotta' if x==2403 else 'terracotta'
            if (x,z) in ((2403,218),(2401,215),(2403,228)):mat='deepslate_bricks'
            put(x,120,z,mat)
    put(*COLD,'cyan_terracotta')
    put(*WARM,'terracotta')
    # Copper hangers and visible under-deck inspection heads show why
    # the far conductor leads away rather than mirror the bypass.
    for x,z in ((2402,222),(2404,222),(2402,226),(2404,226),(2400,216),(2402,216)):
        req((x,121,z) in old,'Counterframe lacks a known roof bolt')
        put(x,120,z,'copper_block')
    for z in (222,226):
        put(2403,119,z,'sea_lantern')
    for x,z in ((2401,217),(2404,223),(2404,227)):
        if x==2401:put(x,119,z,'deepslate_bricks')
        else:
            req((x,121,z) in old,'No roof for secondary brace')
            put(x,120,z,'polished_tuff')
    return added


def check(old,art,proof):
    after=old|art
    protected=set()
    points={ROAD,JOIN,ROAD_CONTACT,*ANCHORS.values()}
    for p in (*points,*(offset(k) for k in PORTS)):
        x,y,z=p
        protected.update((x+a,y+h,z+b) for a,b in ((0,0),(-1,0),(1,0),(0,-1),(0,1))
                         for h in (-1,0,1,2))
    for name,st in STATIONS.items():
        x,y,z=st.anchor
        roof=(x,st.roof[0],z)
        req(old.get(roof)==after.get(roof)==st.roof[1],f'Direct station roof witness changed: {name}')
        protected.add(roof)
    lines=[[(x,y,z) for (x,z),y in cross(q).items()] for q in (MIDDLE,UPPER,LOWER,RETURN,RECOVERY)]
    protected|={(x,y+h,z) for seq in lines for x,y,z in seq for h in (-1,0,1,2)}
    req(not art.keys()&protected,'Fixture enters signed physical or control clearance')
    a,b=floors(old),floors(after)
    early=distances(old,a,ANCHORS['test']);late=distances(after,b,ANCHORS['test'])
    req(early==late and all(set(neighbors(old,a,p))==set(neighbors(after,b,p)) for p in early),'Old movement graph changed')
    req(all(k in late for k in points|set(sum(lines,[]))),'Real catwalk or old road disconnected')
    closed={ (2418,y,z):'stone' for y in range(113,117) for z in range(224,231)}
    freight_closed={(2396,y,z):'stone' for y in range(113,117) for z in range(226,229)}
    exit_evidence=[]
    alt=[]
    for m in (old,after):
        blocked=m|closed;ga=floors(blocked)
        answer=distances(blocked,ga,ANCHORS['guardian'])
        req(all(p in answer for p in lines[3]) and ROAD in answer,'Closed encounter exit broken')
        exit_evidence.append(answer[ROAD])
        blocked=m|freight_closed;ga=floors(blocked)
        trial=distances(blocked,ga,ANCHORS['prepare'])
        req(all(k in trial for k in (ANCHORS['test'],ANCHORS['combine'],(2404,111,235))) and
            (2396,113,227) not in trial,'Middle closure makes alternative approaches inaccessible')
        alt.append([trial[k] for k in (ANCHORS['test'],ANCHORS['combine'],(2404,111,235))])
    req(exit_evidence[0]==exit_evidence[1]==proof['dry_return_steps_with_gate_blocked'] and alt[0]==alt[1],
        'Prior gate/freight repetition distances changed')
    labels={}
    for name,info in PORTS.items():
        station=STATIONS[info[0]]
        p=offset(name);x,y,z=p
        req(old.get((x,y-1,z))==after.get((x,y-1,z))==station.floor and
            all((x,y+i,z) not in after for i in (0,1,2)),'A real click volume would change')
        aim=centered(p,1.5)
        req(first(old,eye(station.anchor),aim)==first(after,eye(station.anchor),aim) is None,
            'Optional physical label approach ray changed')
        labels[name]={'station':p,'worldTextOrigin':aim,'clear':True}
    current={}
    for name,p in SIGNS.items():
        aim=(p[0]+.5,p[1]+.01,p[2]+.5)
        hit=first(after,eye(ANCHORS['test']),aim)
        req(hit==p,'New color cue not visible from the actual control')
        current[name]=hit
    for name,(p,_) in VIEWS.items():req(p in late,f'Non-walkable stock camera: {name}')
    return dict(stancesPreserved=len(early),allOriginalMoveEdgesPreserved=True,protectedCells=len(protected),
        routeSamples=[len(x) for x in lines],dryReturnWithGateBlocked=exit_evidence[1],
        freightAlternativesWhenBlocked=alt[1],canonicalPortRays=labels,courtVisualRays=current)


def build(host,job,proof,mask,out,codec=None):
    a_mask=decompress(pinned(mask.read_bytes(),MASK))
    territory=sparse.parse_masks(json.loads(a_mask))
    _,jobs=sparse.parse_job(json.loads(pinned(job.read_bytes(),JOB)),digest(a_mask),territory)
    room=json.loads(pinned(proof.read_bytes(),PROOF))
    known={(c.cx*16+x,y,c.cz*16+z):m.removeprefix('minecraft:') for c in jobs for (x,y,z),m in c.cells.items()}
    pinned(host.read_bytes(),PARENT)
    with ZipFile(host) as z:raw=pinned(z.read(REGION),NATIVE)
    old_pk,old=read(raw,(4,0))
    req(all(old.get(k)==v for k,v in known.items()),'Exact canonical Fulgar job differs from native geometry')
    art=design(old);report=check(old,art,room)
    zap=territory['zapdos']
    req(all((x//512,z//512)==(4,0) and zap.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,y,z in art),
        'Candidate crosses native realm scope')
    native,n=write_packets(raw,old_pk,art);packets,result=read(native,(4,0))
    changed={(x//16)%32+32*((z//16)%32) for x,_,z in art}
    req(result==old|art and n==len(changed) and all(packets[k]==v for k,v in old_pk.items() if k not in changed),
        'Native terrain changed outside exact overlay')
    report.update(schema='origins/fulgar-bus-canopy-offline/1',host=PARENT,oldRegion=NATIVE,candidateRegion=digest(native),
                  approvedJob=JOB,approvedProof=PROOF,addedVoxels=len(art),runtime=False,installed=False,
                  electricity=False,water=False,newCombat=False,rewards=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Fulgar-Bus-Canopy-Proof.json',json.dumps(report,sort_keys=True).encode()+b'\n')
    if codec:
        info=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,
                  regions={REGION:dict(sha256=digest(native),chunks=len(packets),dry_blocks=len(result))},
                  terrain_chunks=len(packets),dry_blocks=len(result))
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(info,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Offline art only; no runtime installation or save.\n')
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
