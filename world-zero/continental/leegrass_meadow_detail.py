"""OFF additive sheltered vegetation detail for exact combined Leegrass candidate."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from hashlib import sha256
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import json
from leegrass_final_meadow import (REGION,HOME,records,load,native_decode,model,check,walk,rebuild,encode,chunk_nbt,need,zip_item)
from verify_leegrass_combined_scope import COMBINED,PARENT,REGION_PIN
from verify_leegrass_final_meadow import raw_states

# Localized plant patches: low meadow ears, clay runnel, scree shoulder.
PATCHES=((750,397,4,3,0.9),(752,409,4,3,1.0),(758,400,3,3,.85),(761,409,4,3,.8),
         (765,398,4,2,.8),(770,405,5,3,.7),(770,416,4,2,.65),(757,416,3,2,.75),
         (776,397,3,3,.65),(753,394,3,2,.65))
# Explicit lowered hanging branch clusters, aligned to existing spruce limbs.
CANOPIES=((765,395,78,2,2),(764,395,79,2,2),(775,403,80,3,2),
          (774,403,81,2,2),(768,414,78,2,3),(766,413,79,3,2),
          (757,416,77,2,2),(757,415,78,2,2))
def digest(v):return sha256(v).hexdigest()
def build(parent,source,out,codec):
    need(digest(parent.read_bytes())==PARENT and digest(source.read_bytes())==COMBINED,'wrong exact lineage')
    with ZipFile(parent) as a,ZipFile(source) as b:
        base=load(records(a.read(REGION)));raw=b.read(REGION);need(digest(raw)==REGION_PIN,'wrong exact F004 local region')
        packets=records(raw);current=load(packets);former={p:v for p,v in current.items() if p not in base}
        footprint={p[::2] for p in former};witness=check(base,former,footprint)
        floors={}
        for (x,y,z),m in former.items():
            if m in {'moss_block','clay','tuff'}:floors[x,z]=max(y,floors.get((x,z),-65))
        reserve={tuple(v) for v in witness['rayCells']}
        for t in witness['nativeTreads']:
            x,y,z,_=t;reserve|={(x,y+h,z) for h in range(-1,3)}
        # Keep both escape corridors uncluttered at eye/feet and preserve the
        # actual directional sprint footprint rather than hiding it in grass.
        for t in witness['north']+witness['south']:
            x,y,z=t;reserve|={(x,y+h,z) for h in range(-1,3)}
        reserve|={(x,y,z) for x in range(749,755) for y in range(71,75) for z in range(403,404)}
        additions={}
        for (x,z),y in sorted(floors.items()):
            p=x,y+1,z
            if p in current or p in reserve:continue
            weights=[q*(1-((x-a)/rx)**2-((z-b)/rz)**2) for a,b,rx,rz,q in PATCHES]
            chance=max(weights)
            if chance>.02 and ((x*37+z*59)%101)/100<chance:
                additions[p]='fern' if current[x,y,z]=='moss_block' and (x*3+z)%5<3 else 'short_grass'
        # Only attach leaves to existing native spruce voxel; canopy fringes
        # remain above every currently reachable standing headroom.
        _,before_ground=model(current)
        for cx,cz,y,rx,rz in CANOPIES:
            for x in range(cx-rx,cx+rx+1):
                for z in range(cz-rz,cz+rz+1):
                    p=x,y,z
                    if (x,z) not in footprint or p in current or p in reserve or ((x-cx)/rx)**2+((z-cz)/rz)**2>1:continue
                    if not any(current.get(q) in ('spruce_log','spruce_leaves') for q in ((x+1,y,z),(x-1,y,z),(x,y,z+1),(x,y,z-1),(x,y+1,z),(x,y-1,z))):continue
                    if any(abs(y-f)<=2 for f in before_ground.get((x,z),())):continue
                    additions[p]='spruce_leaves'
        need(len(additions)>=60 and not additions.keys()&current.keys(),'insufficient detail or overwrite')
        # Full local current-map stances and labels preserved including all
        # earlier meadow stances. Both old and candidate review witnesses exact.
        oldw,oldg=model(current);neww,newg=model(current|additions)
        _,before=walk(oldw,oldg,HOME);_,after=walk(neww,newg,HOME)
        need(all(after.get(p)==d for p,d in before.items()),'detail disturbed existing dry stance or distance')
        now=check(base,former|additions,footprint)
        for key in ('stand','bed','course','north','south','birdRetreat','nativeTreads','rayCells','homeToStand'):
            need(now[key]==witness[key],'detail disturbed F004 exact geometry '+key)
        bins=defaultdict(dict)
        for (x,y,z),v in additions.items():bins[x//16%32+32*(z//16%32)][x%16,y,z%16]='minecraft:'+v
        updated=dict(packets)
        for i,delta in sorted(bins.items()):
            prior=native_decode(i,packets[i]);need(not prior.keys()&delta.keys(),'existing native block overwritten')
            updated[i]=encode(chunk_nbt(32+i%32,i//32,prior|delta,persistent_spruce=True,wetland_plants=True))
            need(native_decode(i,updated[i])==prior|delta,'native state changed')
            astate,bstate=raw_states(packets[i]),raw_states(updated[i]);need(all(bstate.get(k)==v for k,v in astate.items()),'old raw palette state overwritten')
        region=rebuild(raw,updated);need(load(records(region))==current|additions,'new decoded state mismatch')
        receipt=json.loads(b.read('geometry-receipt.json'));regions=receipt['regions']
        regions[REGION]['sha256']=digest(region);regions[REGION]['dry_blocks']+=len(additions);receipt['dry_blocks']+=len(additions)
        detail=dict(parent=COMBINED,sourceRegion=REGION_PIN,newRegion=digest(region),details=dict(Counter(additions.values())),addedNativeBlocks=len(additions),existingLocalStancesPreserved=len(before),changedPackets=sorted(bins),nativeTreadsUnchanged=True,nativeRaysUnchanged=True,installed=False,visualApproval=False)
        receipt['composition']['leegrassVisualDetail']=detail
        with ZipFile(out,'x') as z:
            for r in sorted(regions):zip_item(z,r,region if r==REGION else b.read(r))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF separate Leegrass meadow visual detail. Not installed or authorized.\n')
        changed={i:updated[i] for i in bins};fixture=rebuild(raw,changed);n=len(load(changed))
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,fixture)
            zip_item(z,'geometry-receipt.json',json.dumps(dict(schema='origins.world-zero.offline-anvil-receipt.v1',terrain_chunks=len(changed),dry_blocks=n,regions={REGION:dict(chunks=len(changed),dry_blocks=n,sha256=digest(fixture))}),sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF changed-packet native codec fixture.\n')
    return dict(candidate=digest(out.read_bytes()),codec=digest(codec.read_bytes()),**detail)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','source','out','codec'):p.add_argument(n,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
