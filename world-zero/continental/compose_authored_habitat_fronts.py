"""Merge proven independent local native regions into Windfold landscape comparison, OFF."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,re,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform')]
from compose_realm_accesses import manifest,check,REFERENCE
from rimefold_basin import req,zip_item
from compare_landscape_routes import CENTRAL
from compact_realm_access_routes import CompactGraph
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk

PARENT='ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467'
CANDIDATES={
 'hushstone':('b5ca11c65c5619e6453b5968c8acf8c470a1f77755c9d03e5c8c9b059563718f','region/r.-4.-2.mca',3716,57407),
 'sedge_backswale':('85a317f46d36be5f0c59758fdcd92b354bc0899adeb4f24b170bb878d3a173e2','region/r.2.0.mca',3974,63838),
 'splitbasalt':('3bbe1042f324a03ba797965518c93be573a24e420f9634d4dafd47fb010e5dcd','region/r.-4.1.mca',3875,57460),
 'frostiron':('b24e016d37e6d3836f200a092e0f5d2453464c45a4ba98ed507d6542d9acdeb8','region/r.-4.-4.mca',1156,21933),
 # Oxide local archive contains both prior Embercrust den and Oxide workface.
 'oxide_and_den':('c6716f2b7ea36afaab31f68c26310c596ee782d79e09f6f5fca6ce2485f17ecb','region/r.-2.4.mca',0,484+1129),
}
REGION=re.compile(r'region/r\.(-?\d+)\.(-?\d+)\.mca\Z')

def digest(raw):return sha256(raw).hexdigest()

def additive_region(name,previous,current):
    rx,rz=map(int,REGION.fullmatch(name).groups())
    old,new=records(previous),records(current)
    req(old.keys()<=new.keys(),'Old native packet missing')
    req(previous[4096:8192]==current[4096:8192],'Old timestamp table changed')
    additions=cols=changed=0
    for i,p in new.items():
        if old.get(i)==p:continue
        changed+=1;cx,cz=rx*32+i%32,rz*32+i//32
        def decode(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
        before=decode(old[i]) if i in old else {}
        after=decode(p)
        req(all(after.get(k)==v for k,v in before.items()),'Old native voxel removed or changed')
        additions+=len(after)-len(before)
        cols+=len({(x,z) for x,y,z in after}-{(x,z) for x,y,z in before})
    return {'newColumns':cols,'newVoxels':additions,'changedPackets':changed,'oldPacketsPreserved':len(old)-sum(i in old and old[i]!=p for i,p in new.items()),'chunks':len(new)}

def compose(parent,candidates,out):
    check(parent,PARENT);req(set(candidates)==set(CANDIDATES),'Missing reviewed local terrain sibling')
    changed={};report={}
    with ZipFile(parent) as source:
        m=manifest(source)
        for key,(pin,region,wcols,wvox) in CANDIDATES.items():
            check(candidates[key],pin)
            with ZipFile(candidates[key]) as local:
                native=local.read(region)
            before=source.read(region)
            observed=additive_region(region,before,native)
            req((observed['newColumns'],observed['newVoxels'])==(wcols,wvox),'Local exact delta changed: '+key)
            prior=m['regions'][region]
            m['regions'][region]={'sha256':digest(native),'dry_blocks':prior['dry_blocks']+wvox,'chunks':observed['chunks']}
            changed[region]=native
            report[key]={**observed,'archive':pin,'region':region,'newRegion':digest(native)}
        m['terrain_chunks']=sum(v['chunks'] for v in m['regions'].values())
        m['dry_blocks']=sum(v['dry_blocks'] for v in m['regions'].values())
        m['composition']={'parent':PARENT,'localReviews':report,'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for n in sorted(m['regions']):zip_item(z,n,changed[n] if n in changed else source.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Native geometry review only, not a save, install or release.\n')
    return {'source':PARENT,'sha256':digest(out.read_bytes()),'regions':len(m['regions']),'unchangedRegions':len(m['regions'])-len(changed),
            'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],'localReviews':report,'visualApproval':False,'runtimeVerified':False}

def routes(old,new,reference,expected):
    check(reference,REFERENCE)
    rows=json.loads(reference.read_bytes())['candidateWaypoints']
    graph=CompactGraph(old,new,expected,allow_complex=True)
    found=graph.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        local=[w for w in rows if w['realm']==realm]
        start=next(tuple(w['feet']) for w in local if w['category']=='sanctuary')
        local_paths=graph.distances(start,{tuple(w['feet']) for w in local})
        for w in local:
            p=tuple(w['feet'])
            req(found[p]==w['steps_from_archive'] and local_paths[p]==w['steps_from_sanctuary'],'Changed old route to '+w['id'])
    return {'waypoints':len(rows),'exactDistances':2*len(rows),'newColumns':graph.newcount,'newMultilevelColumns':graph.newcomplex,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('old','parent',*CANDIDATES,'reference','out','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();result=compose(a.parent,{k:getattr(a,k) for k in CANDIDATES},a.out)
    result['routeProof']=routes(a.old,a.out,a.reference,result['sha256'])
    with a.proof.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
