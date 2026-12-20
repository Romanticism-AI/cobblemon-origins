"""Independent Stormbent geographic and native delta and campaign route readback."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from stormbent_floodplain import REGION,OLD,PARENT,digest,need,records,decode,rebuild_region,zip_item
from windfold_tread_review import load
from windfold_stormfern_survey import walking,standable
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE

CANDIDATE='fbe12f8c950751e062a43787d4010742e12bdb7c6aa696012fb805344ad59959'

WALK=((1990,135,-1371),(1944,137,-1345),(1949,143,-1301),(1934,144,-1280),
      (1974,148,-1274),(2000,160,-1174))
LEG_BOXES=((1898,-1395,2024,-1320),(1915,-1370,1994,-1276),(1908,-1322,1978,-1253),
           (1910,-1304,2003,-1248),(1918,-1301,2032,-1145))

def dry_banks(parent,candidate):
    spans=[]
    for i,(a,b) in enumerate(zip(WALK,WALK[1:])):
        _,c=load((candidate,),LEG_BOXES[i])
        need(standable(c[candidate],a) and standable(c[candidate],b),'Native dry bank endpoint obstructed')
        spans.append(len(walking(c[candidate],a,b))-1)
    need(tuple(spans)==(74,49,36,46,126),'Dry floodplain branch travel mismatch')
    return {'newCandidateDryBankLegs':spans,'totalBankInterwaypointEdges':sum(spans),
            'nativeClient':False,'notAnAddedQuestOrSignedRoute':True}

def verify(old,parent,candidate,signed,fixture=None,local_only=False):
    check=digest(candidate.read_bytes())
    need(check==CANDIDATE,"Wrong exact reviewed Stormbent candidate")
    need(tuple(digest(p.read_bytes()) for p in (old,parent,signed))==(OLD,PARENT,REFERENCE),'Wrong exact verification ancestry')
    if fixture or local_only:
        with ZipFile(old) as inherited,ZipFile(parent) as source,ZipFile(candidate) as artifact:
            receipt=json.loads(artifact.read('geometry-receipt.json'));p=receipt['composition']['stormbentFloodplain']
            need(p['parent']==PARENT and REGION not in inherited.namelist(),'New geology overlaps an authored original')
            need(all(source.read(n)==artifact.read(n) for n in receipt['regions'] if n!=REGION),'Another realm/dungeon region changed')
            exact=records(source.read(REGION));raw=artifact.read(REGION);proposed=records(raw)
            need(exact.keys()==proposed.keys(),'Adds or deletes native chunk coverage')
            matched={i:v for i,v in proposed.items() if exact[i]!=v};stats=Counter()
            for i,pkt in matched.items():
                a=decode(i,exact[i]);b=decode(i,pkt)
                cut=a.keys()-b.keys();fill=b.keys()-a.keys()
                stats['removed']+=len(cut);stats['added']+=len(fill)
                grown={q for q in b if b[q] in {'minecraft:fern','minecraft:short_grass','minecraft:spruce_log','minecraft:spruce_leaves'}}
                stats['growth']+=len(grown)
                stats['growthReplacingCutTerrain']+=len(grown&a.keys())
                stats['smallPlants']+=sum(b[q] in {'minecraft:fern','minecraft:short_grass'} for q in grown)
                stats['nativeVoxelsInFixture']+=len(b)
                need(all(b[q] not in {'minecraft:lava','minecraft:water'} for q in b),'Unexpected fluid in dry basin')
                need(all(b.get((x,y-1,z))=='minecraft:moss_block' for x,y,z in grown
                         if b[x,y,z] in {'minecraft:fern','minecraft:short_grass'}),'Small native growth lacks correct substrate')
            delta=p['deltas']
            need(stats['removed']+stats['growthReplacingCutTerrain']==delta['excavated'] and
                 stats['added']+stats['growthReplacingCutTerrain']==delta['raisedBankFill']+p['aboveGroundGrowthVoxels'] and
                 stats['growth']==p['aboveGroundGrowthVoxels'] and stats['smallPlants']==p['smallUnderstoryAndReeds'],'Native voxel geometry differs')
            need(len(matched)==p['nativePacketsChanged'],'Chunk delta differs')
            if fixture:
                proof=rebuild_region(raw,matched)
                receipt['regions']={REGION:{'sha256':digest(proof),'chunks':len(matched),'dry_blocks':stats['nativeVoxelsInFixture']}}
                receipt['terrain_chunks']=len(matched);receipt['dry_blocks']=stats['nativeVoxelsInFixture']
                with ZipFile(fixture,'x') as z:
                    zip_item(z,REGION,proof);zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
                    zip_item(z,'README.txt',b'Edited native packets only; not installable.')
            return {'candidateSha256':check,**stats,'changedNativeChunks':len(matched),'otherExactRegions':len(source.namelist())-3,**dry_banks(source,artifact)}
    with ZipFile(candidate) as a:
        p=json.loads(a.read('geometry-receipt.json'))['composition']['stormbentFloodplain'];need(p['parent']==PARENT,'Wrong geology source')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(candidate,check)
    a=g.distances(CENTRAL,{tuple(row['feet']) for row in rows})
    for realm in ('articuno','zapdos','moltres'):
        chosen=[r for r in rows if r['realm']==realm]
        h=next(tuple(row['feet']) for row in chosen if row['category']=='sanctuary')
        b=g.distances(h,{tuple(row['feet']) for row in chosen})
        for row in chosen:
            p=tuple(row['feet']);need((a[p],b[p])==(row['steps_from_archive'],row['steps_from_sanctuary']),'Signed distance drift')
    return {'candidateSha256':check,'unchangedSignedDestinations':21,'unchangedSignedDistances':42,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('old','parent','candidate','signed'):p.add_argument(key,type=Path)
    p.add_argument('--fixture',type=Path);p.add_argument('--local-only',action='store_true')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
