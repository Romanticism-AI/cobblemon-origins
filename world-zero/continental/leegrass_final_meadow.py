"""Direct additive Leegrass moss seam on exact preferred V3 world; closed review."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from gzip import decompress
from hashlib import sha256
from math import exp,hypot,dist,sin
from pathlib import Path
from zipfile import ZipFile
import json,sys,zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','qa','wildlife','moltres')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
from sparse_world import DRY,parse_masks
from ashford_lower_wash import walk,reconstruct
from outwash_starter_habitats import sense
from build_exploration_save import zip_item
from zapdos_windfold_grove import tree
PARENT='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a'
PHYSICAL_PARENT='9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b'
SOURCE='4928e0b6f9a634801cab2c0c3ed9c6e614710404893bc575a7a812b16fa0a6a1'
REGION='region/r.1.0.mca';MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
HOME=(672,79,290);NORTH=(743,71,402);SOUTH=(741,72,408)
BED=(755,72,405);STAND=(749,72,403)
BIRD_RETREAT=(BED,(756,72,405),(757,72,405))
# The irregular meadow widens into its outwash toe, then closes in two
# curved ends. No rectangle or copied historical map packet.
BANDS=((390,754,760),(394,749,770),(398,747,777),(402,746,782),
       (408,746,784),(413,747,780),(418,749,771),(421,751,762))
TREES=((765,395,7,3,1,0,3,'flag'),(775,402,8,3,-1,1,4,'tall'),
       (768,414,7,3,-1,-1,3,'fork'),(757,416,6,2,0,-1,3,'flag'))
CARD=((1,0),(-1,0),(0,1),(0,-1))
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(raw):return sha256(raw).hexdigest()
def native_decode(i,packet):
    result=parse_chunk(payload(packet),32+i%32,i//32,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True)
    need(all(m.startswith('minecraft:') for m in result.values()),'unqualified native material')
    return result
def decode(i,packet):
    return {p:m.removeprefix('minecraft:') for p,m in native_decode(i,packet).items()}
def load(packets):
    return {(16*(32+i%32)+x,y,16*(i//32)+z):m for i,p in packets.items() for (x,y,z),m in decode(i,p).items()}
def model(blocks):
    q={p:m for p,m in blocks.items() if m not in ('fern','short_grass')}
    g=defaultdict(set)
    for (x,y,z),m in q.items():
        if m in DRY|{'moss_block'} and all((x,y+h,z) not in q for h in (1,2,3)):g[x,z].add(y+1)
    return q,g
def shape(old,mask):
    occupied={(x,z) for x,_,z in old}
    f={(x,z) for (a,lo,hi),(b,l,h) in zip(BANDS,BANDS[1:]) for z in range(a,b+1)
       for x in range(round(lo+(l-lo)*(z-a)/(b-a)),round(hi+(h-hi)*(z-a)/(b-a))+1)}
    # Actual north/south root contacts, with narrow hand-graded dry tongues.
    spur={(744,401):70,(744,402):70,(744,403):71,(745,401):70,(745,402):70,(745,403):71,
          (742,408):71,(743,408):71,(744,408):71,(745,408):71,
          (743,409):71,(744,409):71,(745,409):71}
    f|=spur.keys()
    need(not f&occupied and all(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in f),'reserved realm or old column overlap')
    need(650<len(f)<1400,'unbounded meadow footprint')
    h={}
    for x,z in sorted(f):
        # Shallow curved clay runnel, moss basin and low leeward hill, graded
        # from the known bank. Soil depth varies with the hill rather than
        # floating separated blocks.
        runnel=1.8*exp(-((x-751-.12*(z-404)**2)/3.4)**2)
        rib=3.5*exp(-((x-775)/8)**2-((z-407)/11)**2)
        shoulder=1.5*exp(-((x-759)/10)**2-((z-395)/6)**2)
        top=round(71+rib+shoulder-runnel+.35*sin((z-395)/5))
        h[x,z]=spur.get((x,z),top)
    for x in range(754,757):
        for z in range(404,407):h[x,z]=71
    for x,y,z in (STAND,*BIRD_RETREAT):h[x,z]=y-1
    # The viewing and voluntary retreat corridors read as open native moss
    # rather than a generic paved path.
    for x in range(746,758):
        for z in range(401,408):
            if (x,z) in h and (x,z) not in spur:h[x,z]=71
    add={}
    for (x,z),y in sorted(h.items()):
        clay=abs(x-751-.12*(z-404)**2)<2.2
        moss=hypot((x-757)*.8,z-405)<11.5
        material='moss_block' if moss else 'clay' if clay else 'tuff'
        if (x,z) in spur:material='clay'
        for yy in range(y-5,y):add[x,yy,z]='stone' if yy<y-2 else 'tuff'
        add[x,y,z]=material
    # Grounded root depth at both real bank contact tongues, preserving every
    # old voxel and never extending against the sanctuary court.
    flora={}
    closed={(x,z) for x in range(744,759) for z in range(400,411)}
    def block(x,y,z,m,_):
        if (x,z) not in f or (x,z) in closed:return
        if (x,y,z) in old:return
        if m=='spruce_log':flora[x,y,z]=m
        elif (x,y,z) not in flora:flora[x,y,z]=m
    for profile in TREES:tree(h,profile,block,closed)
    need(sum(m=='spruce_log' for m in flora.values())>=20,'missing individualized reeds/trees')
    # Sparse low reeds/fern follow wet margins, never the bed or approaches.
    for (x,z),y in sorted(h.items()):
        if (x,z) not in closed and (x*37+z*19)%31==0 and add[x,y,z] in ('clay','moss_block'):
            if (x,y+1,z) not in flora:flora[x,y+1,z]='fern' if (x+z)%2 else 'short_grass'
    add.update(flora)
    need(not add.keys()&old.keys(),'old native voxels touched')
    roots={p for p in add if any(tuple(v+i for v,i in zip(p,d)) in old for d in D6)}
    seen=set(roots);todo=deque(roots)
    while todo:
        p=todo.popleft()
        for d in D6:
            q=tuple(v+i for v,i in zip(p,d))
            if q in add and q not in seen:seen.add(q);todo.append(q)
    detached=add.keys()-seen
    need(all(add[t]=='spruce_leaves' for t in detached) and len(detached)<20,'detached terrain or trunk')
    for t in detached:del add[t]
    return add,h,len(roots)
def check(old,add,h):
    oldw,oldg=model(old);w,g=model(old|add)
    _,d0=walk(oldw,oldg,HOME);p,d=walk(w,g,HOME)
    need(all(d.get(k)==v for k,v in d0.items()),'old local stance or distance changed')
    need(BED in d and STAND in d and set(BIRD_RETREAT)<=d.keys(),'unreachable bed/stand/retreat')
    pa,_=walk(w,g,STAND);course=reconstruct(pa,BED)
    avoid={t for t in d if dist(t,BED)<=4}
    pa,_=walk(w,g,STAND,avoid);north=reconstruct(pa,NORTH)
    pa,_=walk(w,g,STAND,avoid|set(north[1:]));south=reconstruct(pa,SOUTH)
    _,a=walk(w,g,NORTH,avoid|set(south[1:]));_,b=walk(w,g,SOUTH,avoid|set(north[1:]))
    need(a.get(STAND)==len(north)-1 and b.get(STAND)==len(south)-1 and not set(north[1:])&set(south[1:]),'independent reciprocal exits failed')
    pad=[(x,72,z) for x in range(754,757) for z in range(404,407)]
    def strict(t):
        x,y,z=t;f=(old|add).get((x,y-1,z))
        need(f in DRY|{'moss_block'} and not any((x,y+i,z) in old|add for i in range(3)),'non-strict approved tread')
        return (*t,f)
    native=[strict(t) for t in dict.fromkeys(course+pad+list(BIRD_RETREAT))]
    need(all(strict(t)[3]=='moss_block' for t in pad+list(BIRD_RETREAT)),'non-moss bed/retreat')
    rays=list(dict.fromkeys(v for t in (STAND,*course[:-1]) for v in sense(t,BED)[1]))
    need(not any(v in old|add for v in rays),'blocked approach eye ray')
    return dict(oldStances=len(d0),newReachableColumns=len({(x,z) for x,y,z in d if (x,z) in h}),bed=BED,stand=STAND,
      homeToStand=d[STAND],course=course,north=north,south=south,birdRetreat=BIRD_RETREAT,nativeTreads=native,rayCells=rays,
      northEdges=len(north)-1,southEdges=len(south)-1,oldStancesPreserved=True,installed=False,visualApproval=False)
def rebuild(raw,p):
    sector=2;header=bytearray(4096);packets=[]
    for i,v in sorted(p.items()):
        n=len(v)//4096;header[4*i:4*i+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;packets.append(v)
    return bytes(header)+raw[4096:8192]+b''.join(packets)
def encode(nbt):
    c=zlib.compress(nbt,6);v=(len(c)+1).to_bytes(4,'big')+b'\x02'+c
    return v+bytes((-len(v))%4096)
def build(parent,mask,out,codec):
    parent_sha=digest(parent.read_bytes())
    need(parent_sha in (PARENT,PHYSICAL_PARENT) and digest(mask.read_bytes())==MASK,'wrong exact parent or mask')
    m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos']
    with ZipFile(parent) as master:
        raw=master.read(REGION);need(digest(raw)==SOURCE,'wrong exact current native region')
        packets=records(raw);old=load(packets);add,h,roots=shape(old,m)
        proof=check(old,add,h)
        bins={}
        for (x,y,z),v in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[(x%16,y,z%16)]=v
        cand=dict(packets)
        for i,delta in sorted(bins.items()):
            prior=native_decode(i,packets[i]) if i in packets else {}
            delta={p:'minecraft:'+m for p,m in delta.items()}
            need(not prior.keys()&delta.keys(),'old packet voxels touched')
            cand[i]=encode(chunk_nbt(32+i%32,i//32,prior|delta,persistent_spruce=True,wetland_plants=True))
            need(native_decode(i,cand[i])==prior|delta,'canonical namespaced nbt changed')
        result=rebuild(raw,cand)
        need(load(records(result))==old|add and records(result)==cand,'decoded native region mismatch')
        receipt=json.loads(master.read('geometry-receipt.json'))
        regions=receipt['regions'];n=len(cand)-len(packets);cols=len(h)
        regions[REGION]['sha256']=digest(result);regions[REGION]['dry_blocks']+=len(add);regions[REGION]['chunks']+=n
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=n
        if 'dry_columns' in receipt:receipt['dry_columns']+=cols
        review=dict(parent=parent_sha,sourceRegionSha256=SOURCE,newRegionSha256=digest(result),addedNativeBlocks=len(add),addedNativeColumns=cols,
                    changedPackets=sorted(bins),newPackets=n,rootContacts=roots,materials=dict(Counter(add.values())),**proof)
        receipt.setdefault('composition',{})['leegrassFinalMeadow']=review
        with ZipFile(out,'x') as z:
            for name in sorted(regions):zip_item(z,name,result if name==REGION else master.read(name))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Leegrass Meadow direct V3 additive candidate. No install or runtime.\n')
        changed={i:cand[i] for i in bins};codec_data=rebuild(raw,changed)
        fixture=dict(schema='origins.world-zero.offline-anvil-receipt.v1',terrain_chunks=len(changed),dry_blocks=len(load(changed)),
          regions={REGION:dict(chunks=len(changed),dry_blocks=len(load(changed)),sha256=digest(codec_data))})
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,codec_data);zip_item(z,'geometry-receipt.json',json.dumps(fixture,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF changed-packet native codec fixture.\n')
    return dict(candidate=digest(out.read_bytes()),codec=digest(codec.read_bytes()),**review)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','mask','out','codec'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
