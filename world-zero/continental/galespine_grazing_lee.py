"""Hand-shaped Galespine pasture shoulder for a candidate passive Mareep bed.

All signed walk occupancy is conserved. Polished road and built controls
are never recolored; no actual resource, spawn, reward or water.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'platform'),str(ROOT/'qa')]
from windfold_tread_review import load,chunk,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from galespine_lee_spall import records,payload
PARENT='6b8bf520bcbcfc4f00de21cf991384bf358f2f73eb9f3398bc35fb046edc7661'
BOX=(2244,-614,2293,-564)
REGION='region/r.4.-2.mca'
BED=(2265,145,-588)
POLYGON=((2255,-596),(2259,-606),(2268,-608),(2276,-603),(2284,-605),(2288,-596),
         (2284,-587),(2287,-580),(2279,-575),(2271,-578),(2267,-571),(2259,-577),(2255,-586))
# Hand-placed short grass botanical groups anchored in the grass, not a noise scatter.
CLUMPS=((2262,-596),(2263,-596),(2262,-595),(2268,-601),(2269,-601),(2269,-600),
        (2275,-592),(2276,-593),(2277,-592),(2280,-586),(2280,-587),(2279,-587),
        (2260,-583),(2261,-583),(2261,-584),(2270,-579),(2271,-580),(2272,-580))
SOIL={'minecraft:tuff','minecraft:andesite'};PASS={None,'minecraft:air','minecraft:fern','minecraft:short_grass'}
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def inside(x,z):
    hit=False
    for (a,b),(c,d) in zip(POLYGON,POLYGON[1:]+POLYGON[:1]):
        if (b>z)!=(d>z) and x<(c-a)*(z-b)/(d-b)+a:hit=not hit
    return hit
def highest(w):
    h={}
    for (x,y,z),m in w.items():
        if m not in PASS:h[x,z]=max(y,h.get((x,z),-65))
    return h
def design(w):
    h=highest(w);edits={};stats=Counter()
    for (x,z),y in h.items():
        if not inside(x,z) or w[x,y,z] not in SOIL:continue
        if any(w.get((x,y+i,z)) not in PASS for i in range(1,4)):continue
        around=[h.get((x+dx,z+dz),y) for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))]
        grade=max(abs(t-y) for t in around)
        if grade>1:continue
        # Grass is concentrated on the actual gentle lee shelf; moss fades
        # toward exposed rock. A coherent core, no alternating rock pattern.
        near=sum(inside(x+dx,z+dz) for dx,dz in ((-3,0),(3,0),(0,-3),(0,3)))
        if near<2:continue
        material='moss_block'
        p=(x,y,z);edits[p]='minecraft:'+material;stats[material]+=1
    x,y,z=BED
    need(all(edits.get((x+dx,y-1,z+dz))=='minecraft:moss_block' for dx in (-1,0,1) for dz in (-1,0,1)),'Natural candidate bed no longer on grass')
    for x,z in CLUMPS:
        y=h.get((x,z),-65)
        if edits.get((x,y,z)) !='minecraft:moss_block' or w.get((x,y+1,z)) is not None:continue
        edits[x,y+1,z]='minecraft:short_grass';stats['short_grass']+=1
    need(stats['moss_block']>=100 and stats['short_grass']>=6,'Insufficient physically authored grazing meadow')
    return edits,dict(stats)
def compose(parent,out):
    need(sha(parent.read_bytes())==PARENT,'exact current sanctuary terrain')
    opt={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        meta=json.loads(z.read('geometry-receipt.json'));patches,worlds=load((z,),BOX)
        edits,stats=design(worlds[z]);local={}
        for (x,y,t),m in edits.items():
            n,i=chunk(x//16,t//16);need(n==REGION,'Meadow crosses authorized native region')
            local.setdefault(i,{})[x%16,y,t%16]=m
        raw=z.read(REGION);old=records(raw);new=dict(old);added=0
        for i,p in local.items():
            cx,cz=4*32+i%32,-2*32+i//32;before=parse_chunk(payload(old[i]),cx,cz,**opt);after=dict(before);after.update(p)
            # Exact collision occupancy (thin native plants are passable)
            # cannot change, including every signed old floor and head cell.
            need({k for k,v in before.items() if v not in PASS}=={k for k,v in after.items() if v not in PASS},'solid occupancy changed')
            nbt=chunk_nbt(cx,cz,after,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(nbt,cx,cz,**opt)==after,'Native encode mismatch')
            new[i]=encode(nbt);added+=len(after)-len(before)
        native=rebuild_region(raw,new);need(records(native)==new,'native packet mismatch')
        meta['regions'][REGION]['sha256']=sha(native);meta['regions'][REGION]['dry_blocks']+=added;meta['dry_blocks']+=added
        proof={'parent':PARENT,'region':REGION,'candidateBed':list(BED),'grassAndMoss':stats,'addedDryPlants':added,
               'changedNativePackets':len(local),'solidOccupancyUnchanged':True,'oldRoadMaterialsUntouched':True,
               'nativeClient':False,'visualApproval':False,'actualSpawnApproved':False}
        meta['composition']={'galespineGrazingLee':proof,'runtimeVerified':False}
        with ZipFile(out,'x') as a:
            for n in sorted(meta['regions']):zip_item(a,n,native if n==REGION else z.read(n))
            zip_item(a,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(a,'README.txt',b'OFF native grazing meadow review only; no live hunt.\n')
    return {'archive':sha(out.read_bytes()),**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('parent',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    print(json.dumps(compose(a.parent,a.out),indent=2,sort_keys=True))
