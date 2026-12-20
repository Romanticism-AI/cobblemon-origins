"""Merge separately reviewed, non-overlapping realm access regions. Offline only."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform')]
from rimefold_basin import zip_item, req
from compare_landscape_routes import CENTRAL
from compact_realm_access_routes import CompactGraph

PARENT='5bd3ecb106764be5ded388132850e2f3ecec9fbc11c4d2b8a39eedf440d5f32b'
SIBLINGS={
    'articuno':('b52e5629fd9c324d354edeaa5705c6afa5979099db0d0710f9ab2bc0989d1359','region/r.-4.-4.mca',70,980),
    'zapdos':('144e073490947cb3201c1aead6144bacbcf89ab35c53e789961aa91a576a0657','region/r.4.-2.mca',33,462),
    'moltres':('26138fcd4b795c13fc9f1b1ba4c0520f87301289c43fca59289cd219c0857d3f','region/r.-2.4.mca',52,677),
}
ARTICUNO_TWO_TIES=('5ee09b910ce76bd92a55dae98b03233ba44449297b399028980d82c8f8f611c6','region/r.-4.-4.mca',121,1609)
REFERENCE='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'

def digest(raw):return sha256(raw).hexdigest()

def check(file,expected):
    req(digest(file.read_bytes())==expected,'Unreviewed archive: '+file.name)

def manifest(container):
    names=container.namelist()
    req(len(names)==len(set(names)),'Duplicate archive members')
    m=json.loads(container.read('geometry-receipt.json'))
    req(set(m['regions'])=={n for n in names if n.startswith('region/')},'Manifest does not cover all regions')
    for name,state in m['regions'].items():
        req(digest(container.read(name))==state['sha256'],'Native region digest disagreement: '+name)
    req(sum(s['chunks'] for s in m['regions'].values())==m['terrain_chunks'],'Chunk total disagreement')
    req(sum(s['dry_blocks'] for s in m['regions'].values())==m['dry_blocks'],'Dry block total disagreement')
    return m

def compose(parent,candidates,out,articuno_two=False):
    check(parent,PARENT)
    req(set(candidates)==set(SIBLINGS),'Exactly three separately reviewed access archives required')
    modified={}; proof={}
    with ZipFile(parent) as base:
        initial=manifest(base)
        variants=dict(SIBLINGS)
        if articuno_two:variants['articuno']=ARTICUNO_TWO_TIES
        for realm,(pin,region,columns,voxels) in variants.items():
            path=candidates[realm];check(path,pin)
            with ZipFile(path) as child:
                state=manifest(child)
                req(state['regions'].keys()==initial['regions'].keys(),'Changed region inventory')
                req({n for n in initial['regions'] if initial['regions'][n]!=state['regions'][n]}=={region},'Unexpected region changes')
                old,new=initial['regions'][region],state['regions'][region]
                req(new['chunks']==old['chunks'] and new['dry_blocks']==old['dry_blocks']+voxels,'Unexpected reviewed voxel delta')
                modified[region]=(new,child.read(region))
                proof[realm]={'source':pin,'region':region,'newColumns':columns,'newVoxels':voxels,'sha256':new['sha256']}
        for region,(state,_) in modified.items():initial['regions'][region]=state
        initial['dry_blocks']=sum(x['dry_blocks'] for x in initial['regions'].values())
        initial['composition']={'parent':PARENT,'accesses':proof,'visualApproval':False,'nativePlayer':False,'notAPlayableSave':True}
        with ZipFile(out,'x') as target:
            for name in sorted(initial['regions']):
                raw=modified[name][1] if name in modified else base.read(name)
                zip_item(target,name,raw)
            zip_item(target,'geometry-receipt.json',json.dumps(initial,sort_keys=True).encode()+b'\n')
            zip_item(target,'README.txt',b'Offline geometry comparison only. DO NOT INSTALL. No runtime or visual approval.\n')
    return {'sha256':digest(out.read_bytes()),'realms':proof,'unchangedRegions':len(initial['regions'])-len(modified),
            'newColumns':sum(x['newColumns'] for x in proof.values()),'newVoxels':sum(x['newVoxels'] for x in proof.values()),
            'chunks':initial['terrain_chunks'],'dryBlocks':initial['dry_blocks']}

def verify_routes(old,candidate,reference,expected):
    check(reference,REFERENCE)
    rows=json.loads(reference.read_bytes())['candidateWaypoints']
    graph=CompactGraph(old,candidate,expected)
    central=graph.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in SIBLINGS:
        home=next(tuple(w['feet']) for w in rows if w['realm']==realm and w['category']=='sanctuary')
        local=[w for w in rows if w['realm']==realm]
        found=graph.distances(home,{tuple(w['feet']) for w in local})
        for w in local:
            pos=tuple(w['feet'])
            req(central[pos]==w['steps_from_archive'] and found[pos]==w['steps_from_sanctuary'],'Signed route changed: '+w['id'])
    return {'waypoints':len(rows),'exactDistances':2*len(rows),'newColumns':graph.newcount,'nativePlayer':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('old','parent','articuno','zapdos','moltres','reference','out','proof'):p.add_argument(n,type=Path)
    p.add_argument('--articuno-two-ties',action='store_true')
    a=p.parse_args();result=compose(a.parent,{r:getattr(a,r) for r in SIBLINGS},a.out,a.articuno_two_ties)
    result['routeProof']=verify_routes(a.old,a.out,a.reference,result['sha256'])
    with a.proof.open('x') as output:json.dump(result,output,sort_keys=True,indent=2);output.write('\n')
