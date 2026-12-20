"""Hand-built two joined wind-shaped foliage forms at the grazed lee edge."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from collections import deque
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'platform'),str(ROOT/'qa')]
from windfold_tread_review import load,chunk,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from galespine_grazing_lee import highest
from galespine_lee_spall import records,payload
PARENT='f2d84f4dce5baeb78a98acaaec41625627dca80c177b56e910c5932e2d510635'
REGION='region/r.4.-2.mca'
BOX=(2250,-617,2302,-570)
# Original hand-set branch paths and individual layered canopy footprints.
# Two wind-aligned trees form one shelter rather than evenly-spaced props.
TRUNKS=(
 ((2277,145,-600),((0,1,0),(0,2,0),(0,3,0),(1,3,0),(1,4,0),(1,4,1),(2,4,1),(2,5,1),(3,5,1),(1,3,-1),(2,3,-1),(2,4,-1),(3,4,-1))),
 ((2283,146,-601),((0,1,0),(0,2,0),(1,2,0),(1,3,0),(1,3,-1),(2,3,-1),(2,4,-1),(1,2,1),(2,2,1))),
)
# Each layer uses offset z, x-start and hand-authored occupied run.
LEAVES=(
 ((2,3,-1),((0,-1,'xxx'),(1,-1,'xxxx'),(-1,-1,'.xxx'))),
 ((2,4,0),((-2,-1,'.xx'),(-1,-2,'xxxxx'),(0,-2,'xxxxxx'),(1,-1,'xxxxx'),(2,0,'xxx'))),
 ((2,5,1),((-1,-1,'xxxx'),(0,-2,'xxxxx'),(1,-1,'xxxx'),(2,0,'xx'))),
 ((3,6,1),((-1,-1,'.xx'),(0,-1,'xxx'),(1,0,'xx'))),
)
SECOND=(
 ((1,3,0),((-1,-1,'xxx'),(0,-1,'xxxx'),(1,-1,'.xxx'))),
 ((2,4,-1),((-1,-1,'xxx'),(0,-1,'xxxx'),(1,-1,'xxx'))),
 ((2,5,-1),((0,0,'xx'),(1,0,'x'))),
)
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def design(w):
    edits={}
    def put(p,m):
        if p in edits and edits[p]=='minecraft:spruce_log':return
        need(w.get(p) in (None,'minecraft:short_grass','minecraft:fern'),'Existing geometry collision '+str(p))
        edits[p]='minecraft:'+m
    for idx,(anchor,branches) in enumerate(TRUNKS):
        x,y,z=anchor;need(w[x,y,z]=='minecraft:moss_block','Root not in authored moss soil')
        for a,b,c in branches:put((x+a,y+b,z+c),'spruce_log')
        for (a,b,c),rows in (LEAVES if idx==0 else SECOND):
            for dz,dx,row in rows:
                for i,ch in enumerate(row):
                    if ch=='x':put((x+a+dx+i,y+b,z+c+dz),'spruce_leaves')
    # Every visible voxel must connect to a real root (no floating leaves).
    q=deque((x,y+1,z) for (x,y,z),_ in TRUNKS);seen=set(q)
    while q:
        x,y,z=q.popleft()
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            p=(x+dx,y+dy,z+dz)
            if p in edits and p not in seen:seen.add(p);q.append(p)
    need(seen==edits.keys(),'Floating tree lobe')
    # Actual existing stone/polished road is left a minimum 3-block radius away.
    top=highest(w)
    road={(x,z) for (x,z),y in top.items() if w[x,y,z].startswith('minecraft:polished')}
    need(all((x+dx,z+dz) not in road for x,y,z in edits for dx in range(-3,4) for dz in range(-3,4)),'Tree intersects protected road routing')
    return edits
def compose(parent,survey,out):
    need(sha(parent.read_bytes())==PARENT,'exact original meadow')
    prior=json.loads(survey.read_bytes());need(prior['geometry']==PARENT,'exact surveyed bed')
    site=next(x for x in prior['sitedCandidates'] if x['species']=='Mareep')
    protected={(p[0]+dx,p[1]+dy,p[2]+dz) for p in [site['bed'],site['firstVisibleApproach'],*site['retreatFeet']] for dx in range(-1,2) for dz in range(-1,2) for dy in (-1,0,1,2)}
    opt={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        meta=json.loads(z.read('geometry-receipt.json'));patches,worlds=load((z,),BOX);edits=design(worlds[z])
        need(not protected.intersection(edits),'New shelter obstructs actual protected bed or retreat')
        local={}
        for (x,y,t),m in edits.items():
            n,i=chunk(x//16,t//16);need(n==REGION,'Wrong region');local.setdefault(i,{})[x%16,y,t%16]=m
        raw=z.read(REGION);old=records(raw);new=dict(old);added=0
        for i,d in local.items():
            cx,cz=4*32+i%32,-2*32+i//32;before=parse_chunk(payload(old[i]),cx,cz,**opt);after=dict(before);after.update(d)
            nbt=chunk_nbt(cx,cz,after,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(nbt,cx,cz,**opt)==after,'Native encode mismatch')
            new[i]=encode(nbt);added+=len(after)-len(before)
        native=rebuild_region(raw,new);need(records(native)==new,'Native rebuild mismatch')
        meta['regions'][REGION]['sha256']=sha(native);meta['regions'][REGION]['dry_blocks']+=added;meta['dry_blocks']+=added
        proof={'parent':PARENT,'region':REGION,'windShelterTrees':2,'handPlacedGrowthVoxels':len(edits),'addedDryVoxels':added,'changedPackets':len(local),
               'protectedBedAndDryRetreatCells':len(protected),'nativeClient':False,'visualApproval':False,'actualSpawnApproved':False}
        meta['composition']={'galespineGrazingShelter':proof,'runtimeVerified':False}
        with ZipFile(out,'x') as a:
            for n in sorted(meta['regions']):zip_item(a,n,native if n==REGION else z.read(n))
            zip_item(a,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(a,'README.txt',b'OFF hand-shaped wind shelter at candidate passive meadow. No native gameplay.\n')
    return {'archive':sha(out.read_bytes()),**proof}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','survey','out'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(compose(a.parent,a.survey,a.out),indent=2,sort_keys=True))
