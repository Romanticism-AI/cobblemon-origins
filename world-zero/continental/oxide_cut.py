"""An unmounted Blackglass Copper workface on exact Rhyolite terrain."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'moltres'),str(ROOT/'wildlife'),str(ROOT/'platform'),str(ROOT/'qa')]
from rhyolite_saddle import MASK,REGION,records,write_packets
from rimecross_valley import digest,distances,floors,neighbors,pinned,req,top,zip_item
from sparse_world import parse_masks
from blackglass_copper_hosts import read_profile
from outwash_starter_habitats import voxels_between

BASE='fd91a550b7f833b32dcdf0c3ca5c2ff6c8648e80ff1c1d2b815b597b06695c02'
NATIVE='2f4c33a73e9ffa5f408bb790d1e4e7b94bbbc5e9e3549a1438d88196d0229f55'
ECONOMY='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'
SADDLE=(-667,145,2253)
DEN=(-651,137,2237)
HOST=(-685,140,2239)
STANCE=(-684,140,2239)
BACK=(-686,140,2239)
VIEWS={'from-saddle-flank':((-670,143,2245),(-687.5,145.2,2237.5)),
       'apron-into-face':((-679,141,2240),(-685.5,142.5,2238.5)),
       'return-down-shoulder':((-679,143,2244),(-685.5,141.5,2238.5))}
# North-to-south uneven footprint and explicitly shaped western crest.
# Each tuple is z, left shoulder, cut lip, maximum lift. Eastern lip
# stays close to the old slope; the rear broadens into the existing sheet.
LEDGE=((2228,-688,-686,3),(2229,-690,-685,4),(2230,-691,-684,6),
       (2231,-692,-683,7),(2232,-692,-682,7),(2233,-693,-683,9),
       (2234,-694,-683,11),(2235,-695,-684,12),(2236,-695,-684,13),
       (2237,-695,-685,13),(2238,-695,-686,12),(2239,-695,-686,12),
       (2240,-694,-686,11),(2241,-693,-685,10),(2242,-692,-684,9),
       (2243,-692,-684,8),(2244,-691,-683,7),(2245,-690,-683,6),
       (2246,-689,-684,5),(2247,-688,-685,4),(2248,-688,-686,2))
RUBBLE=((-680,2230,1),(-679,2231,2),(-680,2232,1),(-681,2233,2),
        (-682,2234,1),(-681,2235,1),(-678,2243,1),(-679,2245,2),
        (-680,2246,1),(-681,2247,2),(-682,2248,2),(-684,2249,1))


def surface_window(packets):
    from offline_anvil import parse_chunk
    from galespine_lee_spall import payload
    cells={}
    for i,packet in packets.items():
        cx,cz=-64+i%32,128+i//32
        if -44<=cx<=-41 and 139<=cz<=142:
            for (x,y,z),m in parse_chunk(payload(packet),cx,cz,persistent_spruce=True,
                                         wetland_plants=True,extra_dry={'moss_block'}).items():
                cells[x+cx*16,y,z+cz*16]=m.removeprefix('minecraft:')
    return cells


def create(old,owned):
    t=top(old)
    added={}
    def emit(x,y,z,material):
        req(owned.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'Wrong terrain scope')
        req((x,y,z) not in old,'Prior native block would change')
        added[x,y,z]=material
    for z,lo,hi,height in LEDGE:
        for x in range(lo,hi+1):
            # Fault face is exposed on the right; opposite side falls back
            # into the flow as low rounded shoulders. This is one geological
            # surface rather than independently scattered resource props.
            fall=round(max(0,(hi-x-3))*1.08)
            lip=hi-x
            # Split the upper fault retreat into asymmetric ledges. The
            # calcite toe stays intact but the cap no longer rises as one
            # uninterrupted extrusion along every east-facing section.
            cap_loss=(4+((z+1)%4) if lip==0 else 2+(z%3) if lip==1 else (z%3==0))
            cap_loss=min(cap_loss,max(0,height-3))
            ext=max(2,height-fall-cap_loss)
            y0=t[x,z]
            for y in range(y0+1,y0+ext+1):
                d=y-(139+(2240-z)//4+(hi-x)//6)
                if d in (1,2) and 2233<=z<=2244: m='calcite'
                elif d==0 or d==-1:m='terracotta'
                elif d<0:m='blackstone' if d<-3 else 'tuff'
                elif d in (4,5) and 2234<=z<=2238 and (x+z)%5!=0:m='andesite'
                elif y==y0+ext and ((x+z)%6<2 or height<5):m='tuff'
                else:m='basalt'
                emit(x,y,z,m)
    for x,z,n in RUBBLE:
        for w in range(1,n+1):
            emit(x,t[x,z]+w,z,'tuff' if n==1 else 'blackstone')
    return added


def examine(original,addition):
    joined=original|addition
    oldfeet=floors(original); contacts=floors(joined)
    before=distances(original,oldfeet,SADDLE)
    after=distances(joined,contacts,SADDLE)
    req(before[DEN]==after[DEN],'Extraction workface altered the existing den approach')
    req(STANCE in after and STANCE[1] in contacts.get(STANCE[::2],()),'No dry mining stance')
    x,y,z=HOST
    req(y in contacts.get(HOST[::2],()) and BACK in addition and (x,y+1,z) not in joined,
        'Physical host must remain an empty loaded slot beside a solid backed face')
    future=joined|{HOST:'copper_ore'}
    h=floors(future)
    available=distances(future,h,SADDLE)
    req(available.get(STANCE)==after[STANCE] and available.get(DEN)==after[DEN],
        'Reserved mineral position would block progression')
    # Reach one distinct traverse away from the ore side, without using
    # the proposed host or climbing the rock face.
    from collections import deque
    history={STANCE:None};steps={STANCE:0};q=deque([STANCE])
    safety=None
    while q:
        p=q.popleft()
        if 7<=steps[p]<=13 and p[0]>=-678 and p[2]>=2241:
            safety=p;break
        if steps[p]>=13:continue
        for e in neighbors(future,h,p):
            if e not in history and e[0]>HOST[0] and p in neighbors(future,h,e):
                history[e]=p;steps[e]=steps[p]+1;q.append(e)
    req(safety is not None,'No reversible walk away from the face')
    retreat=[safety]
    while history[retreat[-1]] is not None:retreat.append(history[retreat[-1]])
    retreat.reverse()
    # Exact 162-centimetre standing eyes to the exposed east side. The
    # future ore is in-memory hypothetical only; no ore block is exported.
    a,b,c=STANCE
    ray=voxels_between((a+.5,b+1.62,c+.5),(x+.99,y+.72,z+.5))
    req(ray[-1]==HOST and all(k not in joined for k in ray),'No unobstructed exposed face')
    req(all(p[0]<=-678 and p[2]<2251 for p in addition),'Cut touches saddle or den')
    return dict(site='Oxide Cut',reservedHost=HOST,face='east',physicalOreExported=False,
        stance=STANCE,hostSupport=joined[x,y-1,z],stanceSupport=joined[a,b-1,c],
        backing=(*BACK,joined[BACK]),walkFromSaddle=after[STANCE],retreat=retreat,
        retreatEdges=len(retreat)-1,standingEyeRay=ray,denDistancePreserved=before[DEN],
        touchedTerrainColumns=len({k[::2] for k in addition}),addedVoxels=len(addition),
        resource='blackglass_copper',base='raw_copper',profession='Miner',commodityTier=1,
        lateLandscapeDoesNotSetResourceTier=True,registered=False,harvest=False,
        drops=False,gradesChanged=False,currency=False,nativePlayer=False)


def build(terrain,mask,economy,policy,out,codec):
    commodity=json.loads(pinned(economy.read_bytes(),ECONOMY))['items']['blackglass_copper']
    req((commodity['base'],commodity['tier'],commodity['realm'],commodity['producer'])==
        ('raw_copper',1,'moltres','Miner'),'Canonical resource would change')
    profile=read_profile(policy)
    reserve=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    pinned(terrain.read_bytes(),BASE)
    with ZipFile(terrain) as z:raw=pinned(z.read(REGION),NATIVE)
    a=records(raw);old=surface_window(a)
    addition=create(old,reserve);proof=examine(old,addition)
    material,n=write_packets(raw,a,addition);b=records(material)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in addition}
    req(surface_window(b)==old|addition and n==len(touched) and
        all(b[k]==v for k,v in a.items() if k not in touched),'Non-additive native writing')
    proof.update(schema='origins/oxide-cut-offline/1',host=BASE,priorRegion=NATIVE,
                 newRegion=digest(material),region=REGION,realmHarvestProfile=profile,
                 serverStarted=False,installed=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,material)
        zip_item(z,'Oxide-Cut-Proof.json',json.dumps(proof,sort_keys=True).encode()+b'\n')
    if codec:
        from offline_anvil import parse_chunk
        from galespine_lee_spall import payload
        blocks=sum(len(parse_chunk(payload(p),-64+i%32,128+i//32,persistent_spruce=True,
                   wetland_plants=True,extra_dry={'moss_block'})) for i,p in b.items())
        record=dict(sha256=digest(material),chunks=len(b),dry_blocks=blocks)
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',regions={REGION:record},
                    terrain_chunks=len(b),dry_blocks=blocks,has_world_metadata=False)
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,material)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Offline geometry only. No material yields or installation.\n')
    return proof


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for key in ('terrain','mask','economy','policy','out'):a.add_argument(key,type=Path)
    a.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(a.parse_args())),indent=2))
