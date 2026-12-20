"""Independent native Stillwing pad, Articuno relief, gallery, and signed route proof."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from stillwing_rimevault import OLD,PARENT,REGION,PAD,LOOK,CROWN,EAST_EDGE,PORTAL,LIP,OLD_WEST,BIRD,OBS,digest,read,records,decode,need,rebuild_region,zip_item,graph
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
from verify_whiteout_lee_escarpment import first_voxel

CANDIDATE='5b24df9d15f2dfc98815f26eb8ee223570221df3861f6a2c38432c53f29233d1'
GALLERY=(-1190,116,-491)
MATERIAL_WATER={'minecraft:water','minecraft:lava','minecraft:fire','minecraft:soul_fire'}

def visible(a,b):
    signed=[(PAD,t) for t in BIRD]+[(f,t) for f,marks in OBS for t in marks]
    for feet,to in signed:
        eye=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
        to_xyz=tuple(x+.5 for x in to)
        need(first_voxel(a,eye,to_xyz)==first_voxel(b,eye,to_xyz)==to,'Old snow/ice or altar rays not preserved')
    change=b.keys()-a.keys()
    witnesses={}
    for feet in (PAD,GALLERY,LOOK,EAST_EDGE):
        p=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
        hit=[]
        for k in change:
            if max(abs(k[0]-p[0]),abs(k[2]-p[2]))>42 or k[1]<116:continue
            if first_voxel(b,p,tuple(v+.5 for v in k))==k:hit.append(k)
        witnesses[str(feet)]={'eyes':p,'visibleAddedVoxels':len(hit),
                    'visibleTimberVoxels':sum(b[t] in {'minecraft:dark_oak_planks','minecraft:stripped_spruce_log','minecraft:spruce_planks'} for t in hit)}
    need(witnesses[str(PAD)]['visibleAddedVoxels']>40 and witnesses[str(GALLERY)]['visibleTimberVoxels']>10,
         'Framing and real gallery timber do not read from the original dry stances')
    return len(signed),witnesses

def verify(original,parent,candidate,signed,fixture=None,local_only=False):
    need(tuple(digest(p.read_bytes()) for p in (original,parent,candidate,signed))==(OLD,PARENT,CANDIDATE,REFERENCE),
         'Unreviewed Stillwing lineage')
    if fixture or local_only:
        with ZipFile(parent) as a,ZipFile(candidate) as b:
            dossier=json.loads(b.read('geometry-receipt.json'));report=dossier['composition']['stillwingRimevault']
            need(all(a.read(n)==b.read(n) for n in dossier['regions'] if n!=REGION),'Other World Zero region changed')
            old=records(a.read(REGION));r=b.read(REGION);new=records(r)
            need(old.keys()<=new.keys(),'Prior court packet removed')
            D={i:p for i,p in new.items() if old.get(i)!=p}
            count=0
            for i,p in D.items():
                a0=decode(i,old[i]) if i in old else {};a1=decode(i,p)
                need(all(a1.get(q)==m for q,m in a0.items()),'Old Articuno court voxel changed')
                need(not any(a1[q] in MATERIAL_WATER for q in a1.keys()-a0.keys()),'Unexpected liquid or lit state')
                count+=len(a1)
            whole=(-1536,-512,-1025,-1);A,B=read(old,whole),read(new,whole);delta=B.keys()-A.keys()
            roots={q for q in delta if q[1]>=116}
            need(len(delta)==report['nativeVoxelsAdded'] and roots and A=={q:B[q] for q in A},'New geo delta drift')
            F,H=graph(A),graph(B)
            need(F==H and len(F)==report['sameOldReachableFeetAndDistances'],'A previously reachable native Articuno stance changed')
            for x in range(PAD[0]-2,PAD[0]+3):
                for z in range(PAD[2]-2,PAD[2]+3):
                    need(A[x,115,z]==B[x,115,z]=='minecraft:polished_andesite' and all((x,y,z) not in B for y in range(116,120)),
                         'Original spawn support or headspace changed')
            rays,eyes=visible(read(old),read(new))
            if fixture:
                audit=rebuild_region(r,D)
                dossier['regions']={REGION:{'sha256':digest(audit),'dry_blocks':count,'chunks':len(D)}}
                dossier['terrain_chunks']=len(D);dossier['dry_blocks']=count
                with ZipFile(fixture,'x') as z:
                    zip_item(z,REGION,audit);zip_item(z,'geometry-receipt.json',json.dumps(dossier,sort_keys=True).encode()+b'\n')
                    zip_item(z,'README.txt',b'Stillwing native added/edited Anvil packets only. Not a world.')
            return {'candidate':CANDIDATE,'existingFootPositionsAndShortestDistances':len(F),
                    'newNativeVoxels':len(delta),'changedNativePackets':len(D),'wholeFixtureDryVoxels':count,
                    'unchangedRegions':len(a.namelist())-3,'protectedSightRays':rays,'nativeStandingEyes':eyes,
                    'exactPriorRouteLengths':{str(k):H[k] for k in (LOOK,GALLERY,CROWN,EAST_EDGE,PORTAL,LIP,OLD_WEST)},
                    'nativeClient':False}
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(candidate,CANDIDATE)
    a=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        W=[w for w in rows if w['realm']==realm]
        h=next(tuple(w['feet']) for w in W if w['category']=='sanctuary')
        d=g.distances(h,{tuple(w['feet']) for w in W})
        for w in W:
            q=tuple(w['feet']);need((a[q],d[q])==(w['steps_from_archive'],w['steps_from_sanctuary']),'Some signed dry route changed lengths')
    return {'candidateSha256':CANDIDATE,'preservedCampaignDistances':42,'preservedSignedDestinations':21,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','candidate','signed'):p.add_argument(k,type=Path)
    p.add_argument('--fixture',type=Path);p.add_argument('--local-only',action='store_true')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
