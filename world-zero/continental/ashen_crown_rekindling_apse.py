"""Review-only roof-supported apse in Ashen Crown’s empty Egg Observatory."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/x) for x in ('platform','wildlife','qa','qa/gameplay','encounters','moltres')]
from rimecross_valley import MASK,digest,distances,floors,neighbors,pinned,read,req,write_packets,zip_item
from ashen_crown_traverse import SEATS
from ashen_crown_interior import ROOMS,PLINTH
from iceglass_campaign_plan import rise_has_clearance
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='8ff2b133cddda3ec0241ea38c271b75afc7320c0c41ea5baa17d98dddf851126'
JOB='f5fc6643384b52db4c73a3fdca46068ef43262f1faf9d970df6f892678af8718'
PROOF='14f347f164f0d43a47c2ed7117b3f36e49993674a654767351e42d2c39dbd6ca'
REGION='region/r.0.4.mca'
RC=(0,4)
VIEWS={'processional-arrival':((190,161,2143),(205.4,164.1,2147.2)),
       'observatory-stand':((195,161,2141),(205.4,164.0,2147.3)),
       'dry-rim-turn':((196,161,2150),(205.0,164.6,2147.0))}
DAIS=(204,162,2147)
CROWN=(205,166,2147)


def eye(q):return q[0]+.5,q[1]+1.62,q[2]+.5


def first(blocks,a,b):
    return next((p for p in voxels_between(a,b) if p in blocks),None)


def design(old):
    art={}
    def put(x,y,z,m):
        q=x,y,z
        req(q not in old and q not in art,f'Native obsidian or authored solid at {q}')
        art[q]=m
    # A wide heavy twin slab at the back bears on the original volcanic
    # roof, not on the dais. Each course steps toward the center below it.
    # The front corbel is shallower on the route-facing northern side.
    for z,x1,x2,low in ((2143,204,205,166),(2144,204,206,164),
                       (2145,203,206,165),(2146,203,205,167),
                       (2147,203,207,167),(2148,203,205,167),
                       (2149,203,206,165),(2150,204,206,164),
                       (2151,203,204,166)):
        for x in range(x1,x2+1):
            req(old.get((x,170,z)) in ('basalt','blackstone','obsidian'),'Original roof no longer anchors the apse')
            put(x,169,z,'smooth_basalt' if x<=204 else 'blackstone')
            put(x,168,z,'blackstone' if z in (2143,2151) else 'smooth_basalt')
            if low==167 and x>x1+1:continue
            for y in range(low,168):
                if y<166 and x<x2-1:continue
                put(x,y,z,'obsidian' if (x+z)%4==0 and y==low else 'blackstone')
    for z in (2144,2145,2146,2148,2149,2150):
        for y in ((166,167) if z in (2144,2150) else (167,)):
            x=min(a for a,b,c in art if b==y and c==z)
            art[x,y,z]='terracotta' if z in (2144,2150) else 'copper_block'
    # A rear support and the old roof secure the lintel; the pale core
    # and layered fired-clay motif call back to the little pale stone below.
    for x,y,z,m in ((205,166,2147,'copper_block'),(206,166,2147,'blackstone'),
                    (206,165,2147,'terracotta'),(204,166,2147,'sea_lantern'),
                    (204,165,2146,'terracotta'),(204,165,2148,'terracotta'),
                    (205,165,2146,'blackstone'),(205,165,2148,'blackstone'),
                    (205,166,2146,'blackstone'),(205,166,2148,'blackstone'),
                    (206,167,2147,'smooth_basalt')):
        if (x,y,z) in art:art[x,y,z]=m
        else:put(x,y,z,m)
    # Reveal the pale luminous sample only in the center, not as an egg.
    return art


def check(old,art,r,owned):
    req(not old.keys()&art.keys(),'An original native block would change')
    req(all((x,z) in owned and 203<=x<=207 and 2143<=z<=2151 for x,_,z in art),'Apse left its fixed ceremonial bay')
    after=old|art
    signed=[[tuple(k) for k in r[n]] for n in ('main_route','return_route')]
    signed.extend([tuple(k) for k in seq] for seq in r['room_return_spurs'])
    anchors={k:tuple(v) for k,v in r['anchors'].items()}
    protected={(x,y+h,z) for seq in signed for x,y,z in seq for h in (-1,0,1,2)}
    for x,y,z in set(anchors.values())|{p for p,_,_,_ in SEATS.values()}:
        protected|={(x+i,y+h,z+j) for i in (-1,0,1) for j in (-1,0,1) for h in (-1,0,1,2)}
    px,py,pz=PLINTH
    protected|={(px+i,py+h,pz+j) for i in (-1,0,1) for j in (-1,0,1) for h in (-1,0,1,2,3)}
    req(not art.keys()&protected,'Apse would alter the old dais, ritual walk or control cells')
    f,g=floors(old),floors(after);start=anchors['combine']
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
    cues={}
    for i,(k,mat,target,kind) in SEATS.items():
        x,y,z=k;t=(x,y-1,z)
        req(old.get(t)==after.get(t)==mat and all((x,y+h,z) not in after for h in (0,1,2)),
            'A real traverse seat changed')
        if target:
            orient=tuple(q+.5 for q in target)
            req(old.get(target)==after.get(target)==kind and first(old,eye(k),orient)==first(after,eye(k),orient)==target,
                'Historical physical bearing first-hit changed')
            cues[str(i)]=target
    views={}
    for name,(k,_) in VIEWS.items():
        req(k in a,'Camera feet do not exist on the old dry path')
        ray=tuple(q+.5 for q in DAIS)
        req(old.get(DAIS)==after.get(DAIS)=='calcite' and first(old,eye(k),ray)==first(after,eye(k),ray)==DAIS,
            'Dais is hidden from a route eye')
        hit=first(after,eye(k),tuple(q+.5 for q in CROWN))
        req(hit in art,'New apse is hidden from a route eye')
        views[name]=hit
    ret=[]
    for cells in (old,after):
        dry={k:m for k,m in cells.items() if k[::2] in owned and not
             ((117<=k[0]<=119 and k[2]<=2145) or (144<=k[0]<=146 and k[2]<=2145) or
              (174<=k[0]<=177 and k[2]<=2148))}
        d=distances(dry,floors(dry),anchors['return'])
        req(anchors['entry'] not in d,'Blocked primary approach joined the dry rim inside the cut')
        ret.append({name:d[feet] for name,feet,*_ in ROOMS})
    req(ret[0]==ret[1],'Independent closed-front escape distances differ')
    return dict(oldStances=len(a),oldMovementEdgesIdentical=True,protectedCells=len(protected),
                signedSamples=[len(x) for x in signed],traverseFirstHits=cues,unchangedCalciteDaisFirstHits=len(VIEWS),
                sealedMainRetreatToReturnMouth=ret[1],newApseFirstHits=views)
def signed_job(job,mask):
    j=json.loads(pinned(job.read_bytes(),JOB))
    m=decompress(pinned(mask.read_bytes(),MASK))
    _,parts=sparse.parse_job(j,digest(m),sparse.parse_masks(json.loads(m)))
    return {(c.cx*16+x,y,c.cz*16+z):v.removeprefix('minecraft:') for c in parts for (x,y,z),v in c.cells.items()}


def build(host,job,proof,mask,out,codec=None):
    r=json.loads(pinned(proof.read_bytes(),PROOF))
    known=signed_job(job,mask)
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:
        raw=pinned(z.read(REGION),NATIVE)
    packets,old=read(raw,RC)
    req(all(old.get(k)==v for k,v in known.items()),'Authored native room differs')
    art=design(old); cols={k[::2] for k in known}
    req(all(k[::2] in cols for k in art),'Apse adds a column outside the approved shell')
    p=check(old,art,r,cols)
    blob,n=write_packets(raw,packets,art)
    reread,new=read(blob,RC)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in art}
    req(new==old|art and n==len(touched) and all(reread[k]==v for k,v in packets.items() if k not in touched),
        'Undeclared native voxel drift')
    p.update(schema='origins/ashen-crown-rekindling-apse-offline/1',source=HOST,priorRegion=NATIVE,candidateRegion=digest(blob),
             sourceJob=JOB,sourceProof=PROOF,addedVoxels=len(art),installed=False,nativeClient=False,guardian=False,
             rewards=False,livePuzzle=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,blob)
        zip_item(z,'Ashen-Crown-Rekindling-Apse-Proof.json',json.dumps(p,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,terrain_chunks=len(reread),
                    dry_blocks=len(new),regions={REGION:dict(sha256=digest(blob),chunks=len(reread),dry_blocks=len(new))})
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Offline geometry only; not installed or tested in a client.\n')
    return p


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
