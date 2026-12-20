"""An exact, idle ceramic transfer bank for High Relay in Iceglass L6."""
from argparse import ArgumentParser
from gzip import decompress
import json
from math import floor,sqrt
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'wildlife'),str(ROOT/'qa'),str(ROOT/'qa'/'gameplay')]
from rimecross_valley import (MASK,digest,distances,floors,neighbors,pinned,read,req,write_packets,zip_item)
from iceglass_relay_canonical import (TRUNK,BRANCHES,TAIL_LANE,ROOMS,MARKS,LIGHTS,world,trace,ORIGIN,OUT)
from iceglass_observation import POINTS,STEP,STEPS
from iceglass_campaign_plan import CUES,SIGHT_OFFSETS,rise_has_clearance
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='8fc166eeae5a08a8ba49d54b3ac2c482f64e5df73c52d5334723d94fd25a0f5d'
JOB='bbc2ad11fd68b11dd99b5233a27e52d2f6cc13072c7e5b163acc426f5392f193'
PROOF='0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687'
REGION='region/r.-3.-4.mca'
HEAD=(-1430,129,-1872)
VIEWS={'high-relay':(world(ROOMS['High Relay']),(-1430.5,129.25,-1871.5)),
       'approach-from-west':((-1438,125,-1873),(-1431.5,129.0,-1871.5)),
       'east-return-turn':((-1424,125,-1872),(-1430.5,129.2,-1871.5))}


def eye(p):return p[0]+.5,p[1]+1.62,p[2]+.5


def first(c,a,b):
    return next((p for p in voxels_between(a,b) if p in c),None)


def ornament(old):
    added={}
    def put(x,y,z,m):
        p=x,y,z
        req(p not in old and p not in added,f'Cannot overlap an original block: {p}')
        added[p]=m
    mounts=(-1440,-1434,-1427,-1423)
    for x in mounts:
        req(old.get((x,129,-1871))=='copper_block','No exact existing gantry conductor')
    # A continuous transfer conductor is held by the four original gantry
    # blocks. Ceramic isolators physically surround the intermediate feed
    # blocks; the far end terminates instead of leading into the escape.
    for x in range(mounts[0]+1,mounts[-1]):
        if x in mounts:continue
        put(x,129,-1871,'white_terracotta' if x in (-1439,-1436,-1435,-1433,-1431,-1429,-1426,-1424)
            else 'copper_block')
    for x in (-1437,-1430,-1425):
        put(x,128,-1871,'white_terracotta')
        put(x,130,-1871,'calcite')
        put(x,129,-1870,'packed_ice')
    for x in (-1438,-1432,-1428,-1424):
        put(x,130,-1871,'polished_tuff')
    put(-1430,129,-1872,'sea_lantern')
    put(-1437,129,-1872,'calcite')
    put(-1425,129,-1872,'calcite')
    return added


def check(old,art,p,owned_columns):
    after=old|art
    signed=[[world(q) for q in trace(nodes)] for nodes in (TRUNK,*BRANCHES,TAIL_LANE)]
    controls={tuple(r['feet']) for r in p['chambers'].values()}|{tuple(v) for v in p['role_stances'].values()}
    controls.update(tuple(p[k]) for k in ('front_threshold','return_socket','old_entry_contact','old_return_contact','old_route_anchor'))
    protected={(x,y+h,z) for seq in signed for x,y,z in seq for h in (-1,0,1,2)}
    for x,y,z in controls:
        protected.update((x+a,y+h,z+b) for a,b in ((0,0),(0,1),(0,-1),(1,0),(-1,0)) for h in (-1,0,1,2))
    lamps={tuple(c) for group in p['light_fixtures'].values() for c in group}
    protected|=lamps
    for feet,_,target,_ in POINTS.values():
        x,y,z=feet
        protected|={(x,y+h,z) for h in (-1,0,1,2)}|{target}
    req(not art.keys()&protected,'A signed control, lamp or route cell would change')
    base,candidate=floors(old),floors(after); start=world(ROOMS['High Relay'])
    a=distances(old,base,start);b=distances(after,candidate,start)
    req(a==b and all(set(neighbors(old,base,k))==set(neighbors(after,candidate,k)) for k in a),
        'Prior readable movement graph changed')
    req(all(k in b for k in controls|set(sum(signed,[]))),'Canonical controls or walks disconnected')
    for seq in signed:
        req(all(r in neighbors(after,candidate,q) and q in neighbors(after,candidate,r) for q,r in zip(seq,seq[1:])),
            'Nonreciprocal signed crossing')
        req(all(r[1]<=q[1] or rise_has_clearance(after,q,r) for q,r in zip(seq,seq[1:])),
            'Standing step ceiling clipped')
    optical={}
    for name,(feet,material,target,kind) in POINTS.items():
        x,y,z=feet
        req(old.get((x,y-1,z))==after.get((x,y-1,z))==material and old[target]==after[target]==kind,
            'Existing optical receiver or its dry stand changed')
        rr=[]
        for dx,dz in ((0,0),(.18,.13),(-.18,-.13)):
            o=x+.5+dx,y+1.62,z+.5+dz
            v=[s+.5-t for s,t in zip(target,o)]
            n=sqrt(sum(k*k for k in v))
            track=[tuple(floor(q+STEP*j*d/n) for q,d in zip(o,v)) for j in range(STEPS+1)]
            req(next((k for k in track if k in old),None)==target==next((k for k in track if k in after),None),
                f'Optional physical first hit changed: {name}')
            rr.append(target)
        optical[name]=rr
    scenery={}
    for name,(q,t,m) in CUES.items():
        req(old.get(t)==after.get(t)==m,'Existing campaign lamp changed')
        chosen=[]
        for o in SIGHT_OFFSETS:
            aim=tuple(c+d for c,d in zip(t,o))
            prior=first(old,eye(q),aim)
            req(prior==first(after,eye(q),aim),f'Old campaign first hit altered: {name}')
            if prior==t:chosen.append(o)
        req(chosen,f'No exact first-hit campaign witness in old archive: {name}')
        scenery[name]=chosen
    for qq in lamps:req(old.get(qq)==after.get(qq)=='sea_lantern','Old fixture material changed')
    end=world(OUT)
    run=[]
    escaped=[]
    for geom in (old,after):
        inside={k:m for k,m in geom.items() if k[::2] in owned_columns}
        f=floors(inside);go=distances(inside,f,ORIGIN);back=distances(inside,f,end)
        req(go[end]==back[ORIGIN]==p['through_steps'],'Original dry interior loop differs')
        run.append(go[end])
        cut={q:m for q,m in inside.items() if not(q[2]==ORIGIN[2] and ORIGIN[0]<=q[0]<=ORIGIN[0]+2)}
        safe=distances(cut,floors(cut),end)
        req(ORIGIN not in safe,'A clipped portal became passable')
        data={n:safe[world(q)] for n,q in ROOMS.items()}
        req(data==p['front_lip_cut_return_steps'],'Earlier physical escape changed')
        escaped.append(data)
    new_rays={}
    for k,(feet,aim) in VIEWS.items():
        req(feet in b,'A stock viewer is not on a real dry floor')
        hit=first(after,eye(feet),tuple(q+.5 for q in HEAD))
        req(hit==HEAD,'New transfer cue has no actual first-hit view')
        new_rays[k]=hit
    return dict(oldStancesPreserved=len(a),oldMoveGraphIdentical=True,signedWalkSamples=[len(s) for s in signed],
                protectedCells=len(protected),throughBothDirections=run[1],frontLipCutIndependentReturn=escaped[1],
                oldLampBlocks=len(lamps),actualCampaignFirstHits=scenery,optical12Rays=optical,newRelayFirstHits=new_rays)


def build(host,job,proof,mask,out,codec=None):
    layout=json.loads(pinned(job.read_bytes(),JOB));r=json.loads(pinned(proof.read_bytes(),PROOF))
    m=decompress(pinned(mask.read_bytes(),MASK));scope=sparse.parse_masks(json.loads(m))
    _,jobs=sparse.parse_job(layout,digest(m),scope)
    known={(c.cx*16+x,y,c.cz*16+z):mat.removeprefix('minecraft:') for c in jobs for (x,y,z),mat in c.cells.items()}
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:raw=pinned(z.read(REGION),NATIVE)
    a,old=read(raw,(-3,-4))
    req(all(old.get(k)==v for k,v in known.items()),'Canonical authored native block differs')
    art=ornament(old); cols={p[::2] for p in known}
    req(all(p[::2] in cols for p in art),'Adds a column outside the approved shell')
    p=check(old,art,r,cols)
    native,n=write_packets(raw,a,art)
    b,new=read(native,(-3,-4))
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in art}
    req(new==old|art and n==len(touched) and all(b[k]==v for k,v in a.items() if k not in touched),'Undeclared native voxel drift')
    p.update(schema='origins/iceglass-transfer-bank-offline/1',source=HOST,priorRegion=NATIVE,candidateRegion=digest(native),
        sourceJob=JOB,sourceProof=PROOF,addedVoxels=len(art),installed=False,nativeClient=False,opticalRuntime=False,
        guardian=False,rewards=False,liveFluids=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Iceglass-Transfer-Bank-Proof.json',json.dumps(p,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,terrain_chunks=len(b),
                    dry_blocks=len(new),regions={REGION:dict(sha256=digest(native),chunks=len(b),dry_blocks=len(new))})
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Offline geometry-only art, no native client or server testing.\n')
    return p


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
