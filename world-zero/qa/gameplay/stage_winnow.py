"""Reviewed-six Vanilla + exact ten-field baseline + one final Winnow Hollow region."""
import json
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from winnow_hollow import TEN, SOURCE, REGION, E, W, A, B, OLD_E, OLD_W, VIEWS, read
from galespine_lee_spall import first_hit, walk
from rimefold_basin import HOST, WORLD, pinned, req
from stage_rainwake import EXPECTED as TEN_REGIONS
from verify_with_minecraft import SERVER_SHA256

OVERLAY='e6e02ae3d3131e2945f4090d758869129864cb9e9a1935d4347fd7b923bf553b'
FINAL='6c87c59c07cba03d37febba0b3e7c5104bac99472c3bccb768ba11d068d08154'


def stage(dry,ten,overlay,dest):
    req((dry/'source.sha256').read_text().strip()==HOST and not any(p.is_symlink() for p in dry.rglob('*')),
        'Exact unplayed reviewed-six dry rehearsal required')
    req(not any((dry/n).exists() for n in ('eula.txt','logs',WORLD+'/playerdata',WORLD+'/session.lock')),
        'Refusing previously played dry world')
    pinned((dry/'server.jar').read_bytes(),SERVER_SHA256)
    pinned(ten.read_bytes(),TEN)
    pinned(overlay.read_bytes(),OVERLAY)
    baseline=json.loads((dry/'World-Region-SHA256.json').read_text())['regions']
    with ZipFile(ten) as g, ZipFile(overlay) as o:
        rates={k:v['sha256'] for k,v in json.loads(g.read('geometry-receipt.json'))['regions'].items()}
        req(len(rates)==42 and set(rates)==set(baseline) and len(g.namelist())==44
            and set(g.namelist())=={'README.txt','geometry-receipt.json',*baseline},
            'Unexpected exact ten-field members')
        req({n for n in rates if rates[n]!=baseline[n]}==set(TEN_REGIONS)
            and all((baseline[n],rates[n])==pair for n,pair in TEN_REGIONS.items()),
            'Existing ten-field provenance changed')
        req(set(p.name for p in (dry/WORLD/'region').iterdir())=={Path(n).name for n in baseline},
            'Reviewed-six stage region shape differs')
        for name in rates:
            pinned(g.read(name),rates[name])
            pinned((dry/WORLD/name).read_bytes(),baseline[name])
        req(set(o.namelist())=={REGION,'Winnow-Hollow-Proof.json'} and len(o.namelist())==2,'Foreign variant payload')
        original=pinned(g.read(REGION),SOURCE)
        raw=pinned(o.read(REGION),FINAL)
        p=json.loads(o.read('Winnow-Hollow-Proof.json'))
        req(p['source']==TEN and p['sourceRegion']==SOURCE and p['candidateRegion']==FINAL
            and p['worldRuntimeOrNodesAdded'] is False and p['nativePlayVerified'] is False
            and p['oldOccupiedColumnsChanged']==0 and p['existingRoadSteps']==[36,35,31],
            'Terrain-only authored source mismatch')
        _,old=read(original); _,current=read(raw)
        old_cols={q[::2] for q in old}
        req(all(current.get(q)==m for q,m in old.items()) and
            all(q[::2] not in old_cols for q in current.keys()-old.keys()),'Old terrain/resource columns touched')
        safe=[walk(old,a,b) for a,b in ((OLD_W,W),(OLD_E,E),(OLD_W,OLD_E))]
        req([len(q)-1 for q in safe]==[36,35,31] and safe==[walk(current,a,b) for a,b in
            ((OLD_W,W),(OLD_E,E),(OLD_W,OLD_E))],'Existing Moraine Shelf paths changed')
        contact_feet=list(map(tuple,p['oldContactFeetWithConservedDistances']))
        req(contact_feet==[W,(-1454,88,-604),E],'Unexpected old contact footprint')
        for i,a in enumerate(contact_feet):
            for b in contact_feet[i+1:]:
                req(len(walk(old,a,b))==len(walk(current,a,b)),'Original old-contact route distance changed')
        w,e,low,high=([tuple(q) for q in r] for r in p['treads'])
        req((w[0],e[0],w[-1],e[-1],low[0],low[-1],high[0],high[-1])==(W,E,A,B,A,B,A,B),
            'Broken original/additive route joins')
        out=safe[0][:-1]+w[:-1]+low[:-1]+e[::-1][:-1]+safe[1][::-1]
        back=safe[1][:-1]+e[:-1]+high[::-1][:-1]+w[::-1][:-1]+safe[0][::-1]
        for q,count in ((out,193),(back,271)):
            req(len(q)==count+1,'Unexpected exact walk length')
            req(all((x,y-1,z) in current and all((x,y+i,z) not in current for i in range(3))
                    for x,y,z in q),'Missing support or clear signed column')
            req(all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                    all((u,min(y,b)+2,v) not in current for u,v in ((x,z),(a,c)))
                    for (x,y,z),(a,b,c) in zip(q,q[1:])), 'Needs a nonstandard movement')
        for (name,(x,y,z),_),route in zip(VIEWS,(out,back),strict=True):
            target=tuple(p['cameras'][name]['solidFirstHit'])
            mat=p['cameras'][name]['material']
            aim=tuple(v+.5 for v in target)
            dot=lambda a,b:sum(u*v for u,v in zip(a,b))
            for dx in (-.25,0,.25):
                for dz in (-.25,0,.25):
                    eye=x+.5+dx,y+1.62,z+.5+dz
                    away=2*eye[0]-aim[0],eye[1]-.08,2*eye[2]-aim[2]
                    d1=tuple(u-v for u,v in zip(aim,eye));d2=tuple(u-v for u,v in zip(away,eye))
                    req((x,y,z) in route and current.get(target)==mat and first_hit(current,eye,aim)==target
                        and first_hit(current,eye,away)!=target and dot(d1,d2)/((dot(d1,d1)*dot(d2,d2))**.5)<-.5,
                        'Unsupported actual witness or look-away geometry '+name)
        final={**rates,REGION:FINAL}
        replaced={*TEN_REGIONS,REGION}
        req(REGION not in TEN_REGIONS and baseline[REGION]==SOURCE and len(replaced)==10,
            'Winnow must add one independent exact region atop nine ten-field replacements')
        manifest={'geometryArchive':TEN,'overlayArchive':OVERLAY,'tenRegionSha':SOURCE,
                  'overlayRegion':REGION,'overlayRegionSha':FINAL,'regionHashes':final,
                  'oldRegionHashes':{n:baseline[n] for n in replaced},
                  'out':[(*q,current[q[0],q[1]-1,q[2]]) for q in out],
                  'back':[(*q,current[q[0],q[1]-1,q[2]]) for q in back]}
        req({n for n in final if rates[n]!=final[n]}=={REGION},'Overlay must replace only one composed region')
        shutil.copytree(dry,dest)
        for n in replaced:(dest/WORLD/n).write_bytes(raw if n==REGION else g.read(n))
    (dest/'Winnow-Tread.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')

if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
