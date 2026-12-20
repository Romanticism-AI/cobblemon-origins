"""Review-only a frozen pilgrimage relief integrated with the Crown Perch stone wall."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/x) for x in ('platform','wildlife','qa','qa/gameplay','encounters','moltres')]
from rimecross_valley import MASK,digest,distances,floors,neighbors,pinned,read,req,write_packets,zip_item
from whiteout_crosswind import FEATURES,COMMANDS
from whiteout_roost_l10 import ROOMS,MAIN,ESC,CROSS,ENTRY,RETURN,ANCHOR,ENTRY_OLD,RETURN_OLD
from moraine_seam import cross
from iceglass_campaign_plan import rise_has_clearance
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5'
JOBS=('7563e36ddc34edc8cab97eead7137edb4c7175124d1eb4b5ecf0a2b963502051',
      'fc72133cab076ed6d3132593a8276a4d97bc66d094438e7c766e79a9daa6870c')
PROOF='53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c'
REGION='region/r.-2.-5.mca'
RC=(-2,-5)
VIEWS={'pilgrim-descent':((-605,162,-2259),(-594.6,165.7,-2253.5)),
       'crown-perch':(ROOMS['Crown Perch'],(-594.4,165.6,-2253.0)),
       'return-turn':((-605,162,-2246),(-594.4,165.5,-2253.5))}
# z, bottom, crest, west face. The northern edge still carries the original
# Articuno tail stroke; the south end lost one feather vane to wall ice.
PROFILE=((-2259,168,168,-595),(-2258,167,168,-596),(-2257,167,169,-597),
         (-2256,166,169,-598),(-2255,165,168,-598),(-2254,165,168,-599),
         (-2253,165,167,-599),(-2252,165,168,-598),(-2251,166,168,-597),
         (-2250,167,168,-596),(-2249,168,168,-595))


def eye(q):return q[0]+.5,q[1]+1.62,q[2]+.5


def first(blocks,a,b):
    return next((p for p in voxels_between(a,b) if p in blocks),None)


def design(old):
    art={}
    faces={}
    for z,lo,hi,west in PROFILE:
        for y in range(lo,hi+1):
            # Full-width bonding stone rather than suspended strips. The
            # wall's recess depth changes with its old irregular curve.
            start=west+(1 if y==hi else 0)
            bed=next((x for x in range(start,-591) if (x,y,z) in old),None)
            # The central original masonry is recessed. Neighbor courses
            # support its short cantilever where no block exists directly
            # east; the connectedness proof below ties it to old rock.
            if bed is None:
                req(z in (-2254,-2253,-2252),'Original flank wall support changed')
                bed=-596
            if start==bed:continue
            for x in range(start,bed):
                art[x,y,z]='polished_tuff' if x==bed-1 else 'deepslate_bricks'
            faces[y,z]=start
    for (y,z),x in faces.items():
        bottom=next(lo for zz,lo,_,_ in PROFILE if zz==z)
        mat='deepslate_bricks'
        # Each exposed square belongs either to a white crest cluster,
        # the darker engraved ground, or the translucent lower feather.
        if y==bottom and z not in (-2259,-2249):
            mat='packed_ice' if z in (-2258,-2256,-2255,-2251) else 'blue_ice'
        if y>bottom and (z<=-2255 or z in (-2253,-2252,-2251)):
            mat='calcite'
        if (y,z) in ((167,-2254),(166,-2253),(167,-2252)):
            mat='white_terracotta'
        if (y,z)==(166,-2254):mat='sea_lantern'
        art[x,y,z]=mat
    def sides(q):
        x,y,z=q
        return ((x-1,y,z),(x+1,y,z),(x,y-1,z),(x,y+1,z),(x,y,z-1),(x,y,z+1))
    reached={q for q in art if any(p in old for p in sides(q))}
    todo=list(reached)
    while todo:
        for q in sides(todo.pop()):
            if q in art and q not in reached:
                reached.add(q)
                todo.append(q)
    req(reached==set(art),'A feather does not connect to a native stone anchor')
    return art


def check(old,art,r,owned):
    req(not old.keys()&art.keys(),'An original wall, stance or native target would change')
    req(all((x,z) in owned and -599<=x<=-592 and -2259<=z<=-2249 for x,_,z in art),
        'Frozen relief escaped its authored historical wall')
    after=old|art
    signed=[[(x,y,z) for (x,z),y in cross(seq).items()] for seq in (MAIN,ESC,*CROSS)]
    pair={p for p,_,_ in FEATURES.values()}|set(COMMANDS.values())
    anchors=set(ROOMS.values())|{ENTRY,RETURN,ANCHOR,ENTRY_OLD,RETURN_OLD}
    protected={(x,y+h,z) for seq in signed for x,y,z in seq for h in (-1,0,1,2)}
    for x,y,z in anchors|pair:
        protected|={(x+i,y+h,z+j) for i in (-1,0,1) for j in (-1,0,1) for h in (-1,0,1,2)}
    protected|={q for _,q,_ in FEATURES.values()}
    req(not art.keys()&protected,'An old signed approach or paired control cell would change')
    f,g=floors(old),floors(after);start=ROOMS['Crown Perch']
    a,b=distances(old,f,start),distances(after,g,start)
    req(a==b and all(set(neighbors(old,f,k))==set(neighbors(after,g,k)) for k in a),
        'The historic dry movement graph changed')
    req(all(k in a for k in anchors|set(sum(signed,[]))),'A signed chamber or route became unreachable')
    clipped=[]
    for seq in signed:
        for u,v in zip(seq,seq[1:]):
            qb=set(neighbors(old,f,u));qa=set(neighbors(after,g,u))
            req(qb==qa,'A signed transition changed')
            for low,high in ((u,v),(v,u)):
                if high[1]>low[1]:
                    source=rise_has_clearance(old,low,high)
                    req(source==rise_has_clearance(after,low,high),'A signed rise changed physical clearance')
                    if not source:clipped.append((low,high))
    old_rays={}
    for name,(k,t,m) in FEATURES.items():
        x,y,z=k
        req(old.get((x,y-1,z))==after.get((x,y-1,z))=='polished_tuff',
            'Original paired reader floor altered')
        req(old.get(t)==after.get(t)==m and first(old,eye(k),tuple(q+.5 for q in t))==
            first(after,eye(k),tuple(q+.5 for q in t))==t,'Historical paired bearing first-hit changed')
        old_rays[name]=t
    for name,k in COMMANDS.items():
        x,y,z=k;floor='andesite' if name=='right' else 'polished_tuff'
        req(after.get((x,y-1,z))==floor and all((x,y+h,z) not in after for h in (0,1,2)),
            'Original compare pad is not usable')
    ret=[]
    for cells in (old,after):
        sealed={k:m for k,m in cells.items() if not (-669<=k[0]<=-654 and -2324<=k[2]<=-2315)}
        sky=floors(sealed)
        from_old=distances(sealed,sky,ANCHOR)
        from_mouth=distances(sealed,sky,RETURN)
        req(ENTRY not in from_old and RETURN_OLD in from_old and RETURN in from_old,
            'The closed main entry or independent old trail did not match')
        ret.append({name:[from_old[k],from_mouth[k]] for name,k in ROOMS.items()})
    req(ret[0]==ret[1],'Independent dry escape to old trail changed')
    req({name:d[0] for name,d in ret[0].items()}==r['retreat_when_primary_sealed'],
        'Independent return no longer matches canonical recorded distances')
    views={}
    for name,(k,aim) in VIEWS.items():
        req(k in a,'Camera feet are outside original verified dry movement')
        hits={p for dy in range(-2,4) for dz in range(-5,6) if
              (p:=first(after,eye(k),(aim[0],aim[1]+dy,aim[2]+dz))) in art}
        req(len(hits)>=4,'Art is not visible from the specified real standing eyes')
        views[name]=sorted(hits)
    return dict(oldStances=len(a),oldMovementEdgesIdentical=True,protectedCells=len(protected),
                signedSamples=[len(x) for x in signed],oldStaticRiseWarnings=clipped,pairedFirstHits=old_rays,
                sealedRetreatToOldTrailAndMouth=ret[1],newShrineSurfaceHits=views)
def signed_job(job,mask):
    documents=[json.loads(pinned(path.read_bytes(),sha)) for path,sha in zip(job,JOBS,strict=True)]
    m=decompress(pinned(mask.read_bytes(),MASK))
    scope=sparse.parse_masks(json.loads(m))
    parts=[chunk for j in documents for chunk in sparse.parse_job(j,digest(m),scope)[1]]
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
    req(all(k[::2] in cols for k in art),'Relief adds a column outside the approved shell')
    p=check(old,art,r,cols)
    blob,n=write_packets(raw,packets,art)
    reread,new=read(blob,RC)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in art}
    req(new==old|art and n==len(touched) and all(reread[k]==v for k,v in packets.items() if k not in touched),
        'Undeclared native voxel drift')
    p.update(schema='origins/whiteout-frost-vigil-wing-offline/1',source=HOST,priorRegion=NATIVE,candidateRegion=digest(blob),
             sourceJobs=JOBS,sourceProof=PROOF,addedVoxels=len(art),installed=False,nativeClient=False,guardian=False,
             rewards=False,livePuzzle=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,blob)
        zip_item(z,'Whiteout-Frost-Vigil-Wing-Proof.json',json.dumps(p,sort_keys=True).encode()+b'\n')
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
    p.add_argument('host',type=Path)
    p.add_argument('job',type=Path,nargs=2)
    for n in ('proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
