"""Independent native packet and all campaign route checks for Whiteout Lee."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from articuno_moraine_ecology import REGION,OLD,PARENT,digest,records,decode,need,rebuild_region,zip_item
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE

CANDIDATE='818b5666fc55277ea1354937716686c1fa0e6086285e9e00c9f4d15a78383f1f'
CANOPY={'minecraft:spruce_leaves','minecraft:spruce_log'}
CAPS={'minecraft:andesite','minecraft:calcite','minecraft:stone','minecraft:tuff','minecraft:moss_block','minecraft:snow_block'}
def local(old,parent,candidate,fixture=None):
    ck=digest(candidate.read_bytes())
    need((digest(old.read_bytes()),digest(parent.read_bytes()),ck)==(OLD,PARENT,CANDIDATE),'Incorrect exact layer lineage')
    with ZipFile(old) as historical,ZipFile(parent) as base,ZipFile(candidate) as out:
        m=json.loads(out.read('geometry-receipt.json'));p=m['composition']['whiteoutLeeEcotones'];preserved=len(m['regions'])-1
        need(all(base.read(n)==out.read(n) for n in m['regions'] if n!=REGION),'Nonlocal native region modified')
        old=records(historical.read(REGION));a=records(base.read(REGION));r=out.read(REGION);b=records(r)
        need(a.keys()==b.keys() and all(a[k]==v==b[k] for k,v in old.items()),'Region changed protected authored geometry')
        cnt=Counter();modified={}
        for i in sorted(a):
            if a[i]==b[i]:continue
            f,g=decode(i,a[i]),decode(i,b[i]);modified[i]=b[i]
            new=g.keys()-f.keys()
            need(not f.keys()-g.keys(),'Terrain support removed')
            need(all(g[j] in CANOPY for j in new),'Unreviewed solid added')
            need(all(g[j] in CAPS for j in f if f[j]!=g[j]),'Unreviewed type replacing terrain')
            cnt['changedExistingMaterials']+=sum(f[j]!=g[j] for j in f)
            cnt['newCanopyCells']+=len(new)
            cnt['allNonAirInChangedPackets']+=len(g)
        need(len(modified)==p['changedNativePackets'] and cnt['newCanopyCells']==p['treeVoxelAdditions']
             and cnt['changedExistingMaterials']==sum(p['capAndFaceReplacements'].values()),'Independent voxel count mismatch')
        if fixture:
            small=rebuild_region(r,modified)
            m['regions']={REGION:{'sha256':digest(small),'dry_blocks':cnt['allNonAirInChangedPackets'],'chunks':len(modified)}}
            m['dry_blocks']=cnt['allNonAirInChangedPackets'];m['terrain_chunks']=len(modified)
            with ZipFile(fixture,'x') as out:
                zip_item(out,REGION,small)
                zip_item(out,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
                zip_item(out,'README.txt',b'Offline decoder fixture of candidate edited packets only. Not installable.\n')
        return {'candidate':ck,**cnt,'nativePacketsChanged':len(modified),'unchangedRegions':preserved,
                'oldPacketsUnchanged':len(old),'nativeClient':False}

def routes(old,candidate,signed):
    ck=digest(candidate.read_bytes());need(digest(old.read_bytes())==OLD and ck==CANDIDATE and digest(signed.read_bytes())==REFERENCE,'Wrong signed routes or candidate')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];graph=PooledNativeRouteGraph(candidate,ck)
    distances=graph.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        entries=[w for w in rows if w['realm']==realm]
        home=next(tuple(w['feet']) for w in entries if w['category']=='sanctuary')
        low=graph.distances(home,{tuple(w['feet']) for w in entries})
        for w in entries:
            p=tuple(w['feet']);need(distances[p]==w['steps_from_archive'] and low[p]==w['steps_from_sanctuary'],'Prior signed route distance drift')
    return {'candidate':ck,'nativeClient':False,'signedDestinations':21,'preservedSignedDistances':42}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','parent','candidate','signed'):p.add_argument(k,type=Path)
    p.add_argument('--local-only',action='store_true');p.add_argument('--codec-fixture',type=Path)
    a=p.parse_args()
    print(json.dumps(local(a.old,a.parent,a.candidate,a.codec_fixture) if a.local_only or a.codec_fixture
                     else routes(a.old,a.candidate,a.signed),indent=2))
