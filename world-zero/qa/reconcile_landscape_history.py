"""Three-way review of broad landscape and the sealed historical Twelve Fields.

Never overwrite historical world data, never infer compatible regions from the
historical changed-region list, and refuse different edits to one X/Z column.
"""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile
import json,zlib,os,tempfile

from compose_landscape_review import BASE,REGION,decoded,h,need,chunk_key,chunk_nbt,parse_chunk,payload,records,SECTOR,zip_item
from compare_landscape_routes import COMBINED
from compare_scoria_landscape_routes import SCORIA_REVIEW,SCORIA_MATERIAL_REVIEW
from realm_footprint import THUNDERHEAD_REVIEW,LATE_FRONTS,LATE_FRONTS_V2
HISTORY='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
SEALED='abc4c2106c924157a79ea35f6ceb368a83630a3b80d6a9bd4772eee474ba1595'


def regions(path,pin):
    need(h(path.read_bytes())==pin,'wrong exact archive: '+str(path))
    with ZipFile(path) as z:
        names=[n for n in z.namelist() if REGION.fullmatch(n)]
        need(len(names)==42 and len(set(names))==42,'wrong region census')
        return {n:z.read(n) for n in names}


def columns(voxels):
    out=defaultdict(dict)
    for (x,y,z),m in voxels.items():out[x,z][y]=m
    return out


def plan(base,history,candidate):
    a,b,c=map(columns,(base,history,candidate))
    requested={p for p in a.keys()|c.keys() if a.get(p)!=c.get(p)}
    conflicts={p for p in requested if b.get(p)!=a.get(p) and b.get(p)!=c.get(p)}
    changes={p for p in requested-conflicts if b.get(p)!=c.get(p)}
    return c,changes,conflicts


def reconcile_region(a,b,c,rx,rz):
    if a==c:return b,0,0,[]
    if b==c:return b,0,0,[]
    ap,av=decoded(a,rx,rz,plants=True);bp,bv=decoded(b,rx,rz,plants=True);cp,cv=decoded(c,rx,rz,plants=True)
    target,changes,conflicts=plan(av,bv,cv)
    if conflicts:return b,len(changes),0,sorted(conflicts)
    if not changes:return b,0,0,[]
    if a==b:return c,len(changes),len(cp),[]
    by=defaultdict(set)
    for x,z in changes:by[x//16,z//16].add((x,z))
    updated=dict(bp)
    for (cx,cz),coords in by.items():
        i=chunk_key(cx,cz)
        prior=parse_chunk(payload(bp[i]),cx,cz,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=True) if i in bp else {}
        if i in bp:need(chunk_nbt(cx,cz,prior,persistent_spruce=True,wetland_plants=True)==payload(bp[i]),'historical chunk contains unsupported metadata')
        current={(x,y,z):m for (x,y,z),m in prior.items() if (cx*16+x,cz*16+z) not in coords}
        for x,z in coords:
            for y,m in target.get((x,z),{}).items():current[x%16,y,z%16]='minecraft:'+m
        if not current:updated.pop(i,None);continue
        data=zlib.compress(chunk_nbt(cx,cz,current,persistent_spruce=True,wetland_plants=True),9)
        blob=(len(data)+1).to_bytes(4,'big')+b'\x02'+data
        updated[i]=blob+bytes((-len(blob))%SECTOR)
    head=bytearray(SECTOR);sector=2;stream=[]
    for i,p in sorted(updated.items()):
        n=len(p)//SECTOR;need(0<n<256,'oversized region packet')
        head[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n]);stream.append(p);sector+=n
    out=bytes(head)+b[SECTOR:2*SECTOR]+b''.join(stream)
    _,actual=decoded(out,rx,rz,plants=True)
    expected={p:m for p,m in bv.items() if p[::2] not in changes}
    expected.update({(x,y,z):m for x,z in changes for y,m in target.get((x,z),{}).items()})
    need(actual==expected,'reconciled full-region readback differs')
    need(all(updated[i]==p for i,p in bp.items() if (rx*32+i%32,rz*32+i//32) not in by),'untouched historical chunks changed')
    return out,len(changes),len(by),[]


def candidate_pin(candidate):
    pin=h(candidate.read_bytes())
    need(pin in (COMBINED,SCORIA_REVIEW,SCORIA_MATERIAL_REVIEW,THUNDERHEAD_REVIEW,LATE_FRONTS,LATE_FRONTS_V2),'unreviewed broad landscape variant')
    return pin


def audit(base,candidate,receipt):
    pin=candidate_pin(candidate)
    a=regions(base,BASE);c=regions(candidate,pin)
    raw=receipt.read_bytes();need(h(raw)==SEALED,'wrong historical receipt')
    d=json.loads(raw);need(d['geometrySha256']==HISTORY,'wrong historical target')
    authored={n for n in a if a[n]!=c[n]}
    return {'schema':'origins/landscape-history-preflight/1','base':BASE,'candidate':pin,'history':HISTORY,
            'broadChangedRegions':sorted(authored),'sealedHistoricalChangedRegions':sorted(d['changedRegions']),
            'definiteSharedRegion':sorted(authored & d['changedRegions'].keys()),
            'historicalBeforeHashDiffersFromBase':sorted(n for n,v in d['changedRegions'].items() if h(a[n])!=v['before']),
            'historicalArchiveRead':False,'mergePermitted':False,'runtimeVerified':False}


def reconcile(base,history,candidate,output):
    pin=candidate_pin(candidate)
    a=regions(base,BASE);b=regions(history,HISTORY);c=regions(candidate,pin)
    need(a.keys()==b.keys()==c.keys(),'region sets differ')
    result={};notes={};conflicts={}
    for n in sorted(a):
        rx,rz=map(int,REGION.fullmatch(n).groups())
        out,ncols,nchunks,blocked=reconcile_region(a[n],b[n],c[n],rx,rz)
        result[n]=out
        if blocked:conflicts[n]={'count':len(blocked),'sample':blocked[:30]}
        if a[n]!=c[n]:notes[n]={'changedColumns':ncols,'rewrittenChunks':nchunks,'sourceHistoricalSha256':h(b[n]),'resultSha256':h(out)}
    report={'schema':'origins/landscape-history-reconciliation/1','history':HISTORY,'candidate':pin,
            'historicalArchiveRead':True,'conflicts':conflicts,'regions':notes,'written':False,'runtimeVerified':False,'visualApproval':False}
    if conflicts:return report
    # Full archive output only if all shared columns and chunk preservation checks pass.
    # Build on the same filesystem, then publish without overwriting or
    # exposing a partially written archive. The historic input stays sealed.
    need(not output.exists(),'output already exists')
    fd,tmp=tempfile.mkstemp(prefix='.landscape-review-',suffix='.zip',dir=output.parent)
    os.close(fd)
    try:
        with ZipFile(tmp,'w') as z:
            metadata={};count=0;total=0
            for n,raw in sorted(result.items()):
                rx,rz=map(int,REGION.fullmatch(n).groups())
                packets,vox=decoded(raw,rx,rz,plants=True)
                metadata[n]={'chunks':len(packets),'dry_blocks':len(vox),'sha256':h(raw)}
                count+=len(packets);total+=len(vox)
                zip_item(z,n,raw)
            zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':metadata,'terrain_chunks':count,'dry_blocks':total},sort_keys=True).encode())
            zip_item(z,'README.txt',b'Historical landscape reconciliation candidate. No runtime, visual approval or gameplay verified.')
        with open(tmp,'rb') as f:os.fsync(f.fileno())
        os.link(tmp,output)
    finally:
        os.unlink(tmp)
    report.update(written=True,sha256=h(output.read_bytes()))
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','receipt'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--history',type=Path);p.add_argument('--output',type=Path)
    args=p.parse_args()
    if bool(args.history)!=bool(args.output):p.error('history and output must be provided together')
    report=audit(args.base,args.candidate,args.receipt)
    if args.history:report=reconcile(args.base,args.history,args.candidate,args.output)
    print(json.dumps(report,indent=2))
    if args.history and not report['written']:raise SystemExit(2)
