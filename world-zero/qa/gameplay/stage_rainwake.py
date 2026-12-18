"""One scoped Vanilla disposable: reviewed-six save + exact ten-field terrain only."""
import json
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from galespine_lee_spall import walk, first_hit
from rainwake_scarp import HOST as NINE, SOURCE, REGION, N, S, OLD_N, OLD_S, HIGH_FEET, LOW_FEET, GAUGE_MARK, LOW_MARK, read
from rimefold_basin import HOST, WORLD, digest, pinned, req
from stage_private_nine_fields_fabric import REGIONS
from verify_with_minecraft import SERVER_SHA256

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
OVERLAY='54ed363b7de42e0a3f402229bce608292a0ba8225a6b45e22f3846a47e6cb2cc'
META='c3ce3b60931cd52d3b830c7beb5832778227ead4e4b2a3921ead5d9d72cac224'
NEW='03670914fa08d6925c96308a75b5b24e889712522c2a664e5aec5a91cf0c332d'
EYES={'sheltered swale':(LOW_FEET,LOW_MARK,'moss_block'),'rim gauge':(HIGH_FEET,GAUGE_MARK,'copper_block')}
EXPECTED={**REGIONS,REGION:(SOURCE,NEW)}


def stage(dry,geometry,meta,overlay,dest):
    req((dry/'source.sha256').read_text().strip()==HOST and not any(p.is_symlink() for p in dry.rglob('*')),
        'Exact unplayed reviewed-six vanilla stage required')
    req(not any((dry/p).exists() for p in ('eula.txt','logs',WORLD+'/playerdata',WORLD+'/session.lock')),
        'Already-played stage refused')
    pinned((dry/'server.jar').read_bytes(),SERVER_SHA256)
    pinned(geometry.read_bytes(),TEN)
    info=json.loads(pinned(meta.read_bytes(),META))
    req(info['base']==NINE and info['overlay']==OVERLAY and info['archive']==TEN and info['replacement']==REGION
        and info['unchangedRegions']==41 and info['nativeGameplayVerified'] is False,
        'Wrong exact ten-field composition')
    pinned(overlay.read_bytes(),OVERLAY)
    baseline=json.loads((dry/'World-Region-SHA256.json').read_text())['regions']
    with ZipFile(geometry) as z, ZipFile(overlay) as v:
        receipts=json.loads(z.read('geometry-receipt.json'))['regions']
        req(len(baseline)==42 and set(baseline)==set(receipts) and len(z.namelist())==44
            and set(z.namelist())=={'README.txt','geometry-receipt.json',*baseline},'Scope must be 42 native regions only')
        region_hashes={n:r['sha256'] for n,r in receipts.items()}
        req({n for n in baseline if baseline[n]!=region_hashes[n]}==set(EXPECTED)
            and all((baseline[n],region_hashes[n])==pair for n,pair in EXPECTED.items()),
            'Only the exact nine requested region replacements are allowed')
        req(set(p.name for p in (dry/WORLD/'region').iterdir())=={Path(n).name for n in baseline},
            'Unexpected region member in Vanilla stage')
        for name,sha in baseline.items():
            pinned((dry/WORLD/name).read_bytes(),sha)
            pinned(z.read(name),region_hashes[name])
        raw=pinned(z.read(REGION),NEW)
        req(pinned(v.read(REGION),NEW)==raw,'Overlay region differs from composed ten terrain')
        proof=json.loads(v.read('Rainwake-Scarp-Proof.json'))
        req(proof['sourceArchive']==NINE and proof['candidateRegion']==NEW and proof['oldRoadSteps']==[16,21,117]
            and proof['nativeGameVerified'] is False, 'Rainwake source geometry is not the signed proof')
        _,old=read(pinned((dry/WORLD/REGION).read_bytes(),SOURCE))
        _,terrain=read(raw)
        req(all(terrain.get(p)==m for p,m in old.items()),'Old Rainwake geometry changed')
        north=walk(old,OLD_N,N)
        south=walk(old,OLD_S,S)
        req([len(north)-1,len(south)-1,len(walk(old,OLD_N,OLD_S))-1]==[16,21,117]
            and walk(terrain,OLD_N,N)==north and walk(terrain,OLD_S,S)==south
            and len(walk(terrain,OLD_N,OLD_S))-1==117,'Old signed road was retargeted')
        n,s,low,rim=([tuple(p) for p in q] for q in proof['trails'])
        req((n[0],s[0],n[-1],s[-1])==(N,S,low[0],low[-1]) and (rim[0],rim[-1])==(low[0],low[-1]),
            'Signed internal trail seams do not join')
        path_lo=north[:-1]+n[:-1]+low[:-1]+s[::-1][:-1]+south[::-1]
        path_hi=south[:-1]+s[:-1]+rim[::-1][:-1]+n[::-1][:-1]+north[::-1]
        req((len(path_lo),len(path_hi))==(238,360),'Unexpected exact branch edge counts')
        for q in (path_lo,path_hi):
            req(all((x,y-1,w) in terrain and all((x,y+i,w) not in terrain for i in range(3)) for x,y,w in q),
                'Broken exact dry footing or head clearance')
            req(all(abs(x-a)+abs(w-c)==1 and abs(y-b)<=1 and
                    all((u,min(y,b)+2,v) not in terrain for u,v in ((x,w),(a,c)))
                    for (x,y,w),(a,b,c) in zip(q,q[1:])), 'Broken cardinal stride')
        for name,rows in zip(EYES,(path_lo,path_hi),strict=True):
            feet,target,mat=EYES[name]
            x,y,w=feet; a,b,c=target
            aim=(a+.5,b+.7,c+.5)
            start=(x+.5,y+1.62,w+.5)
            def proof_at(eye):
                away=(2*eye[0]-aim[0],eye[1]-.08,2*eye[2]-aim[2])
                return first_hit(terrain,eye,aim)==target and first_hit(terrain,eye,away)!=target
            req(terrain.get(target)==mat and feet in rows and
                all(proof_at((start[0]+i,start[1],start[2]+j))
                    for i in (-.25,0,.25) for j in (-.25,0,.25)),
                'Signed native blocks do not support robust eye geometry: '+name)
        def plan(rows):return [(x,y,z,terrain[x,y-1,z]) for x,y,z in rows]
        manifest={'geometryArchive':TEN,'overlayArchive':OVERLAY,'regionHashes':region_hashes,
                  'oldRegionHashes':{n:baseline[n] for n in EXPECTED},
                  'out':plan(path_lo),'back':plan(path_hi)}
        shutil.copytree(dry,dest)
        for name in EXPECTED:(dest/WORLD/name).write_bytes(z.read(name))
    (dest/'Rainwake-Tread.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')

if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
