"""Verify exact reviewed Cinderwake terrain and its unchanged signed campaign."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from compact_realm_access_routes import CompactGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
from cinderwake_scar import BOX,OLD,PARENT,load,sha,records,payload,parse_chunk,rebuild_region,zip_item,need
from windfold_stormfern_survey import clear,standable

CANDIDATE='37c9f154cfb1b89068d0d8f95743dbb23b6fecdbe5aa62457be13eb6c8d9c171'

def local(original,parent,candidate):
    need(tuple(sha(p.read_bytes()) for p in (original,parent,candidate))==(OLD,PARENT,CANDIDATE),'Unreviewed sources')
    with ZipFile(original) as old,ZipFile(parent) as a,ZipFile(candidate) as b:
        g=json.loads(b.read('geometry-receipt.json'))
        p=g['composition']['cinderwakeScar'];foot=[tuple(r) for r in p['trailFeet']]
        changes=Counter();voxels=Counter()
        for n in g['regions']:
            src=a.read(n);dst=b.read(n)
            if src==dst:continue
            need(n in p['changedRegions'],'Unreported region edits')
            ex=records(old.read(n)) if n in old.namelist() else {}
            before,after=records(src),records(dst)
            need(before.keys()==after.keys() and all(before[k]==after[k] for k in ex),
                 'Earlier authored region packets changed')
            rx,rz=map(int,n.removesuffix('.mca').split('.')[1:])
            for k,u in before.items():
                if after[k]==u:continue
                cx,cz=rx*32+k%32,rz*32+k//32
                need(cx*16>=-624 and -655<cx*16<-410,'Affected older Embercrust/Oxide/saddle chunk')
                changes[n]+=1
                opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
                v=parse_chunk(payload(u),cx,cz,**opts);w=parse_chunk(payload(after[k]),cx,cz,**opts)
                voxels['added']+=len(w.keys()-v.keys());voxels['removed']+=len(v.keys()-w.keys())
        need(changes==p['changedRegions'] and (voxels['added'],voxels['removed'])==(p['newBlocks'],p['removedNewSubstrateBlocks']),'Native chunk/voxel counts disagree')
        _,world=load((b,),BOX);cells=world[b]
        for x,y,z in foot:need(standable(cells,(x,y,z)),'Unclear dry native stance')
        for (x,y,z),(a,u,b) in zip(foot,foot[1:]):
            need(abs(x-a)+abs(z-b)==1 and abs(y-u)<=1,'Nonwalkable step')
            need(y==u or clear(cells,(x,y+2,z) if u>y else (a,y+1,b)),'Overhead stone blocks a grade')
        return {'independentNativeSteps':len(foot)-1,'unchangedRhyoliteEmbercrustOxidePackets':True,
            'changedRegions':dict(changes),'additions':voxels['added'],'removals':voxels['removed'],'activeLava':False}

def codec_fixture(parent,candidate,out):
    need((sha(parent.read_bytes()),sha(candidate.read_bytes()))==(PARENT,CANDIDATE),'Unreviewed codec inputs')
    with ZipFile(parent) as a,ZipFile(candidate) as b,ZipFile(out,'x') as dst:
        receipt=json.loads(b.read('geometry-receipt.json'));regions={}
        for name in sorted(receipt['composition']['cinderwakeScar']['changedRegions']):
            before=records(a.read(name));raw=b.read(name)
            changed={i:v for i,v in records(raw).items() if before[i]!=v}
            rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
            count=sum(len(parse_chunk(payload(v),rx*32+i%32,rz*32+i//32,
                persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})) for i,v in changed.items())
            only=rebuild_region(raw,changed)
            regions[name]={'sha256':sha(only),'dry_blocks':count,'chunks':len(changed)}
            zip_item(dst,name,only)
        receipt['regions']=regions;receipt['dry_blocks']=sum(v['dry_blocks'] for v in regions.values())
        receipt['terrain_chunks']=sum(v['chunks'] for v in regions.values())
        zip_item(dst,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'Confirmed changed packet decoder fixture only. Not installable.\n')

def routes(original,candidate,signed):
    need(sha(signed.read_bytes())==REFERENCE,'Unexpected signed campaign pin')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];graph=CompactGraph(original,candidate,CANDIDATE,allow_complex=True)
    distances=graph.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        entries=[w for w in rows if w['realm']==realm]
        home=next(tuple(w['feet']) for w in entries if w['category']=='sanctuary')
        low=graph.distances(home,{tuple(w['feet']) for w in entries})
        for w in entries:
            p=tuple(w['feet']);need(distances[p]==w['steps_from_archive'] and low[p]==w['steps_from_sanctuary'],'Prior signed route distance drift')
    return {'nativeClient':False,'signedDestinations':21,'preservedSignedDistances':42}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','candidate','signed'):p.add_argument(k,type=Path)
    p.add_argument('--local-only',action='store_true');p.add_argument('--codec-fixture',type=Path)
    a=p.parse_args()
    if a.codec_fixture:codec_fixture(a.parent,a.candidate,a.codec_fixture)
    print(json.dumps(local(a.original,a.parent,a.candidate) if a.local_only or a.codec_fixture else routes(a.original,a.candidate,a.signed),indent=2))
