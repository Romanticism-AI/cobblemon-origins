"""Stage one reviewed-six copy with only the exact Kettlecut regional replacement."""
import json
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from kettlecut_reach import HOST, REGION, SOURCE, WORLD, N, S, OLD_N, OLD_S, INSPECTION, read
from galespine_lee_spall import first_hit, walk
from rimefold_basin import pinned
from verify_with_minecraft import SERVER_SHA256

ZIP='b7bf709e22f0323e7d03a7f8aed18362f05cc45f17beea6330d7e1831b60992f'
NEW='3b63b434bbc971efdc632f921177fb8ed46dc02b8b0cc443f3cad1e7ca90efbe'
WITNESS=(-1923,94,-1378)
AIM=(-1922.95,94.4,-1377.5)
AWAY=(-1927.5,94.4,-1377.5)
V2_FEET=(-1923.3,93,-1377.479749925935)


def check_optics(blocks):
    center=tuple(a+b for a,b in zip(INSPECTION[-1],(.5,0,.5)))
    poses=[V2_FEET,*[(center[0]+x,center[1],center[2]+z) for x in (-.25,0,.25) for z in (-.25,0,.25)]]
    deviations=(-.008,0,.008)
    for x,y,z in poses:
        eye=(x,y+1.62,z)
        if first_hit(blocks,eye,AWAY)==WITNESS:
            raise ValueError('Signed standing eye falsely hits calcite while turned away')
        for a in deviations:
            for b in deviations:
                for c in deviations:
                    aim=(AIM[0]+a,AIM[1]+b,AIM[2]+c)
                    if first_hit(blocks,eye,aim)!=WITNESS:
                        raise ValueError(f'Perturbed standing eye misses exact gauge: {eye} → {aim}')
    return {'feetSamples':len(poses),'targetPerturbationsPerPose':27,'positiveFirstHits':270,'negativeLookAway':10}


def stage(dry,candidate,dest):
    if (dry/'source.sha256').read_text().strip()!=HOST or any(p.is_symlink() for p in dry.rglob('*')):
        raise ValueError('Exact unplayed reviewed-six stage required')
    if any(p.exists() for p in (dry/'eula.txt',dry/'logs',dry/WORLD/'playerdata')):
        raise ValueError('Refusing a previously played fixture')
    pinned((dry/'server.jar').read_bytes(),SERVER_SHA256)
    pinned(candidate.read_bytes(),ZIP)
    original=pinned((dry/WORLD/REGION).read_bytes(),SOURCE)
    with ZipFile(candidate) as z:
        if set(z.namelist())!={REGION,'Kettlecut-Reach-Proof.json'}:
            raise ValueError('Kettlecut candidate must contain only region and proof')
        raw=pinned(z.read(REGION),NEW)
        proof=json.loads(z.read('Kettlecut-Reach-Proof.json'))
    _,old=read(original)
    _,new=read(raw)
    print(json.dumps({'offlineKettlecutOptics':check_optics(new),'nativeCameraVerified':False}))
    old_n,old_s=([tuple(p) for p in leg] for leg in proof['oldConnectorRoutes'])
    if any(new.get(p)!=m for p,m in old.items()) or new.get(WITNESS)!='calcite':
        raise ValueError('Old blocks or exact gauge missing')
    if old_n!=walk(old,OLD_N,N) or old_s!=walk(old,OLD_S,S) or old_n!=walk(new,OLD_N,N) or old_s!=walk(new,OLD_S,S):
        raise ValueError('Original regional connectors disagree')
    n,s,lower,rim=([tuple(p) for p in leg] for leg in proof['trails'])
    spur_index=lower.index(INSPECTION[0])
    lower=lower[:spur_index]+list(INSPECTION)+list(INSPECTION[-2::-1])+lower[spur_index+1:]
    def join(*paths):
        c=list(paths[0])
        for leg in paths[1:]:
            if c[-1]!=leg[0]:raise ValueError('Invalid path seam')
            c.extend(leg[1:])
        return c
    paths=[join(old_n,n,route,s[::-1],old_s[::-1]) for route in (lower,rim)]
    for q,length in zip(paths,(312,376),strict=True):
        if (len(q),q[0],q[-1])!=(length,OLD_N,OLD_S):
            raise ValueError(f'Unexpected old-road to old-road route length {len(q)}')
        if any((x,y-1,z) not in new or any((x,y+i,z) in new for i in range(3)) for x,y,z in q):
            raise ValueError('Exact dry floor/headroom geometry changed')
        if any(abs(x-a)+abs(z-c)!=1 or abs(y-b)>1 or
               any((u,min(y,b)+2,v) in new for u,v in ((x,z),(a,c)))
               for (x,y,z),(a,b,c) in zip(q,q[1:])):
            raise ValueError('Nonphysical connection or blocked jump')
    shutil.copytree(dry,dest)
    (dest/WORLD/REGION).write_bytes(raw)
    (dest/'Kettlecut-Tread.json').write_text(json.dumps({
        key:[(x,y,z,new[x,y-1,z]) for x,y,z in q] for key,q in zip(('low','high'),paths,strict=True)}))

if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
