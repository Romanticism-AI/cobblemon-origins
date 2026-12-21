"""Refuse to treat three independently reviewed sibling maps as additive to bdada."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
FINAL='bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c'
BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
DC8='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
LANES=(
 ('Articuno','west lee woodland','region/r.-4.-2.mca',-4,-2,BASE,'2403d0bb4c15849ab2471623727f72f699e5fcdad5780448aae5dd8fcc73ebbf',(-1642,93,-573),(-1641,92,-583)),
 ('Moltres','Ashford lower floodbench','region/r.-4.1.mca',-4,1,BASE,'9ba510028752f924a321832d5c49fd7173bbfc898de81540c1eb4ed245afd2e2',(-1582,86,745),(-1573,88,744)),
 ('Zapdos','Reedlock Fen old sibling','region/r.2.0.mca',2,0,DC8,'9b580347b744c28c5c33d4201fe62603a29fb53141564143bec85c927e7947c8',(1257,65,460),(1250,65,456)),
)
OPTS=dict(persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def local(i,p,rx,rz):
    if p is None:return {}
    cx,cz=rx*32+i%32,rz*32+i//32
    return {(cx*16+x,y,cz*16+z):m for (x,y,z),m in parse_chunk(payload(p),cx,cz,**OPTS).items()}
def run(final,baseline,dc8,articuno,moltres,zapdos):
    need((digest(final),digest(baseline),digest(dc8))==(FINAL,BASE,DC8),'wrong exact predecessors')
    result={}
    with ZipFile(final) as f:
        for info,candidate in zip(LANES,(articuno,moltres,zapdos),strict=True):
            realm,title,region,rx,rz,source,pin,bed,stand=info
            need(digest(candidate)==pin,'wrong exact sibling '+realm)
            parent=baseline if source==BASE else dc8
            with ZipFile(parent) as a,ZipFile(candidate) as b:
                old,review,current=(records(z.read(region)) for z in (a,b,f))
                need(old.keys()<=review.keys(),'sibling deleted old packet')
                changed={i for i,v in review.items() if old.get(i)!=v};delta={};target={};old_material_changes=0;old_missing=0;bad_metadata=[];overlap_rows=[]
                for i in sorted(changed):
                    x=local(i,old.get(i),rx,rz);y=local(i,review.get(i),rx,rz);w=local(i,current.get(i),rx,rz)
                    need(x.keys()<=y.keys() and all(y[k]==v for k,v in x.items()),'sibling is not additive')
                    old_material_changes+=sum(k in w and w[k]!=x[k] for k in x);old_missing+=sum(k not in w for k in x)
                    add={p:y[p] for p in y.keys()-x.keys()};delta.update(add);target.update(w)
                    overlap=add.keys()&w.keys()
                    if overlap:overlap_rows.append([i,len(overlap)])
                    if i in current:
                        cx,cz=rx*32+i%32,rz*32+i//32
                        raw={(X%16,Y,Z%16):v for (X,Y,Z),v in w.items()}
                        if chunk_nbt(cx,cz,raw,persistent_spruce=True,wetland_plants=True)!=payload(current[i]):bad_metadata.append(i)
                overlap=delta.keys()&target.keys();same=sum(delta[k]==target[k] for k in overlap)
                result[realm]={'title':title,'candidate':pin,'commonAncestor':source,'region':region,'candidateChangedPackets':len(changed),
                    'laterParentChangedSamePackets':sum(old.get(i)!=current.get(i) for i in changed),'newNativeVoxels':len(delta),'overlapVoxels':len(overlap),
                    'sameMaterialOverlap':same,'differentMaterialOverlap':len(overlap)-same,'commonAncestorMaterialsChangedByLaterParent':old_material_changes,
                    'commonAncestorVoxelsMissing':old_missing,'targetMetadataRoundTripFailures':bad_metadata,'overlapPackets':overlap_rows,
                    'candidateBed':bed,'bedFeetAlreadyOccupiedByLaterParent':bed in target,'candidateObservationStand':stand,'observationFeetAlreadyOccupiedByLaterParent':stand in target,
                    'compositionDecision':'HOLD exact sibling; re-author directly on final parent instead of overwriting or clipping'}
    return {'finalParent':FINAL,'lanes':result,'composed':False,'runtimeVerified':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('final','baseline','dc8','articuno','moltres','zapdos'):p.add_argument(n,type=Path)
 print(json.dumps(run(**vars(p.parse_args())),sort_keys=True,indent=2))
