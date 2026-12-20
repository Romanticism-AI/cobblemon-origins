"""Verify exact reviewed Rimeglass Kettle and its unchanged signed campaign."""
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
from rimeglass_kettle import BOX,OLD,PARENT,REGION,load,sha,records,payload,parse_chunk,rebuild_region,zip_item,need
from windfold_stormfern_survey import clear,standable,walking

CANDIDATE='dcc2ad04d20a5469435ea4e692f0c4dabe266127066f635f37e4afdc867676c4'

def local(original,parent,candidate):
    need(tuple(sha(p.read_bytes()) for p in (original,parent,candidate))==(OLD,PARENT,CANDIDATE),'Unreviewed sources')
    with ZipFile(original) as old,ZipFile(parent) as a,ZipFile(candidate) as b:
        g=json.loads(b.read('geometry-receipt.json'));p=g['composition']['rimeglassKettle']
        foot=[tuple(r) for r in p['trailFeet']]
        need(all(a.read(n)==b.read(n) for n in g['regions'] if n!=REGION),'Another native realm or root bank was altered')
        ex=records(old.read(REGION)) if REGION in old.namelist() else {}
        f=records(a.read(REGION));q=records(b.read(REGION))
        need(f.keys()==q.keys() and all(f[k]==q[k] for k in ex),'Inherited native chunk changed')
        edits=Counter();packets=0
        for i in f:
            if f[i]==q[i]:continue
            packets+=1;cx,cz=-128+i%32,-160+i//32
            options={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
            v=parse_chunk(payload(f[i]),cx,cz,**options);w=parse_chunk(payload(q[i]),cx,cz,**options)
            edits['add']+=len(w.keys()-v.keys());edits['cut']+=len(v.keys()-w.keys())
            need(all(m not in {'minecraft:water','minecraft:lava'} for m in w.values()),'Unexpected fluid')
        need(packets==p['changedPackets'] and (edits['add'],edits['cut'])==(p['newVoxels'],p['removedNewSubstrateVoxels']), 'Unexpected Anvil delta')
        _,native=load((b,),BOX);cells=native[b]
        need(all(standable(cells,pos) for pos in foot),'Native foot stance blocked')
        for (x,y,z),(u,v,t) in zip(foot,foot[1:]):
            need(abs(x-u)+abs(z-t)==1 and abs(y-v)<=1,'Non-ordinary move')
            need(y==v or clear(cells,(x,y+2,z) if v>y else (u,y+1,t)),'Moraine ascent headroom')
        del native,cells
        # Only the unchanged approach region plus the top of the checked
        # extension needed to establish entry. Do not flatten the ice foot.
        _,approach=load((b,),(-1694,-2054,-1536,-1836))
        marked=walking(approach[b],(-1609,136,-1854),foot[0])
        return {'independentProtectedTreadSteps':len(foot)-1,'independentIceglassApproachSteps':len(marked)-1,
                'nativeVoxelsAdded':edits['add'],'nativeSubstrateRemoved':edits['cut'],'modifiedPackets':packets,
                'preservedOtherRegionBytes':len(g['regions'])-1,'liquidWater':False,'nativeClient':False}

def codec_fixture(parent,candidate,out):
    need((sha(parent.read_bytes()),sha(candidate.read_bytes()))==(PARENT,CANDIDATE),'Unreviewed codec inputs')
    with ZipFile(parent) as a,ZipFile(candidate) as b,ZipFile(out,'x') as dst:
        receipt=json.loads(b.read('geometry-receipt.json'));regions={}
        for name in sorted((REGION,)):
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
