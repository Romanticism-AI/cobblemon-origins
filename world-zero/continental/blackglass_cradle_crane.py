"""Review-only roof-mounted lifting rig for Blackglass Hoist's dry L6 cradle."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/x) for x in ('platform','wildlife','qa','qa/gameplay','encounters','moltres')]
from rimecross_valley import MASK,digest,distances,floors,neighbors,pinned,read,req,write_packets,zip_item
from blackglass_balance import JOB,PROOF,STANDS
from blackglass_interior import ROOMS
from iceglass_campaign_plan import rise_has_clearance
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='5cd33d9ba7a44102b01713813029fc20145f9af78ac19ddb11b59c0e5ea184ca'
REGION='region/r.-3.3.mca'
RC=(-3,3)
APPROACH='region/r.-3.4.mca'
APPROACH_SHA='f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0'
DRUM=(-1198,96,1995)
VIEWS={'gallery-arrival':((-1207,92,1999),(-1198.0,96.2,1995.5)),
       'weighing-stand':((-1198,92,1991),(-1197.5,96.3,1995.3)),
       'return-approach':((-1190,92,1991),(-1197.7,96.5,1995.5))}


def eye(p):return p[0]+.5,p[1]+1.62,p[2]+.5


def first(blocks,a,b):
    return next((p for p in voxels_between(a,b) if p in blocks),None)


def design(old):
    art={}
    def place(x,y,z,mat):
        p=x,y,z
        req(p not in old and p not in art,f'Cradle voxel collides with native history: {p}')
        art[p]=mat
    # Two dark roof skids. Their copper straps belong to solid existing
    # basalt/obsidian, and the middle crosspiece is the hoist's winch carrier.
    for x in (-1200,-1196):
        for z in range(1989,1999):
            req(old.get((x,99,z)) in ('basalt','obsidian'),'Expected native roof over the hoist')
            place(x,98,z,'copper_block' if z in (1990,1994,1997) else 'deepslate_bricks')
        for z in (1991,1997):
            place(x,97,z,'deepslate_bricks')
    for z in (1994,1996):
        for x in range(-1200,-1195):
            place(x,97,z,'deepslate_bricks' if x in (-1200,-1196) else 'copper_block')
    for x in range(-1200,-1195):
        place(x,96,1995,'copper_block' if x in (-1200,-1196) else 'cyan_terracotta')
    for x in (-1199,-1198,-1197):
        place(x,97,1995,'copper_block')
    place(-1198,95,1995,'polished_andesite') # protected hanging drawhead above empty clearance
    place(-1198,96,1994,'copper_block')
    place(-1198,96,1996,'copper_block')
    return art


def check(old,art,r,owned):
    after=old|art
    signed=[[tuple(k) for k in r[n]] for n in ('main_route','return_route')]
    signed.extend([tuple(k) for k in seq] for seq in r['room_return_spurs'])
    anchors={k:tuple(v) for k,v in r['anchors'].items()}
    stands={k:row[:2] for k,row in STANDS.items()}
    protected={(x,y+h,z) for seq in signed for x,y,z in seq for h in (-1,0,1,2)}
    for x,y,z in set(anchors.values())|{f for f,_ in stands.values()}:
        protected|={(x+i,y+h,z+j) for i in (-1,0,1) for j in (-1,0,1) for h in (-1,0,1,2)}
    req(not art.keys()&protected,'A signed stance or floor would change')
    f,g=floors(old),floors(after); start=anchors['combine']
    a,b=distances(old,f,start),distances(after,g,start)
    req(a==b and all(set(neighbors(old,f,k))==set(neighbors(after,g,k)) for k in a),
        'Old native movement graph changed')
    req(all(k in a for k in set(anchors.values())|set(sum(signed,[]))),'A signed chamber became unreachable')
    for seq in signed:
        req(all(v in neighbors(after,g,u) and u in neighbors(after,g,v) for u,v in zip(seq,seq[1:])),
            'A signed approach edge is no longer reciprocal')
        for u,v in zip(seq,seq[1:]):
            for low,high in ((u,v),(v,u)):
                req(high[1]<=low[1] or rise_has_clearance(after,low,high),'A signed rise lost headroom')
    rays={}
    for name,(k,m) in stands.items():
        x,y,z=k;t=(x,y-1,z)
        req(old.get(t)==after.get(t)==m,'A physical counterweight support changed')
        req(all((x,y+h,z) not in after for h in (0,1)),'A physical sample stance lost clearance')
        for dx,dz in ((0,0),(.42,0),(0,.42)):
            aimed=(x+.5+dx,y-.1,z+.5+dz)
            req(first(old,eye(k),aimed)==first(after,eye(k),aimed)==t,'Sample physical footing first-hit shifted')
        rays[name]=t
    sealed=[]
    for blocks in (old,after):
        dry={k:m for k,m in blocks.items() if k[::2] in owned and not any((
              2062<=k[2]<=2066 and k[0]<=-1202,
              2036<=k[2]<=2041 and k[0]<=-1216,
              2007<=k[2]<=2012 and k[0]<=-1212))}
        d=distances(dry,floors(dry),anchors['return'])
        req(anchors['entry'] not in d,'Sealed main route still reaches entry')
        sealed.append({name:d[feet] for name,feet,*_ in ROOMS})
    req(sealed[0]==sealed[1],'Independent sealed-main escape distances changed')
    new_rays={}
    for name,(k,_) in VIEWS.items():
        req(k in a,'Stock eye feet do not exist on the old dry path')
        hit=first(after,eye(k),tuple(c+.5 for c in DRUM))
        req(art.get(hit) in ('cyan_terracotta','copper_block','polished_andesite'),
            'The new rig is occluded from a signed eye: '+name)
        new_rays[name]=hit
    return dict(oldStances=len(a),oldMovementEdgesIdentical=True,protectedCells=len(protected),
                signedSamples=[len(seq) for seq in signed],sampleStanceFirstHits=rays,
                sealedMainRetreatToReturnMouth=sealed[1],newMachineFirstHits=new_rays)


def build(host,job,proof,mask,out,codec=None):
    j=json.loads(pinned(job.read_bytes(),JOB)); r=json.loads(pinned(proof.read_bytes(),PROOF))
    m=decompress(pinned(mask.read_bytes(),MASK))
    _,parts=sparse.parse_job(j,digest(m),sparse.parse_masks(json.loads(m)))
    known={(c.cx*16+x,y,c.cz*16+z):v.removeprefix('minecraft:') for c in parts for (x,y,z),v in c.cells.items()}
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:
        raw=pinned(z.read(REGION),NATIVE)
        approach=pinned(z.read(APPROACH),APPROACH_SHA)
    packets,local=read(raw,RC)
    apack,adjacent=read(approach,(-3,4))
    old=local|adjacent
    req(all(old.get(k)==v for k,v in known.items()),'Authored native room differs')
    art=design(old); cols={k[::2] for k in known}
    req(all(k[::2] in cols for k in art),'Crane adds a column outside the approved shell')
    p=check(old,art,r,cols)
    blob,n=write_packets(raw,packets,art)
    reread,new=read(blob,RC)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in art}
    req(new==local|art and n==len(touched) and all(reread[k]==v for k,v in packets.items() if k not in touched),
        'Undeclared native voxel drift')
    p.update(schema='origins/blackglass-cradle-crane-offline/1',source=HOST,priorRegion=NATIVE,candidateRegion=digest(blob),
             sourceJob=JOB,sourceProof=PROOF,approachRegion=APPROACH_SHA,addedVoxels=len(art),installed=False,nativeClient=False,guardian=False,
             rewards=False,livePuzzle=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,blob)
        zip_item(z,'Blackglass-Cradle-Crane-Proof.json',json.dumps(p,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,terrain_chunks=len(reread)+len(apack),
                    dry_blocks=len(new)+len(adjacent),regions={REGION:dict(sha256=digest(blob),chunks=len(reread),dry_blocks=len(new)),
                        APPROACH:dict(sha256=APPROACH_SHA,chunks=len(apack),dry_blocks=len(adjacent))})
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob)
            zip_item(z,APPROACH,approach)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Offline geometry only; not installed or tested in a client.\n')
    return p


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
