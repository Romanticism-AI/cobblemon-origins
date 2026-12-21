"""Stormlee Rainweir: grounded windward enclosure and low bird altar surround, OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys,zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform'),str(ROOT/'continental')]
from offline_anvil import parse_chunk,chunk_nbt
from galespine_lee_spall import records,payload,first_hit
from stormlee_weather_feather import exact_walk,ALTAR,EXIT
from sparse_world import parse_masks
from rimefold_basin import zip_item
PARENT='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68'
REGION='region/r.1.0.mca'
CANDIDATE='f234d0490689c5bdc198ed854e8eecebb4f09074aeb9934b8f6b3caa07334b21'
CODEC='9ecfc9e110e3d5c1ea2eceb198cd884d00e06b3b389fc5ef36723b1d125d5d5a'
HOME=(672,79,290); SERVICES=((666,79,290),(677,79,289),(678,79,301),(672,76,320),(672,78,336))
EYE=(672.5,80.62,290.5)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
OPTS=dict(persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
# North-to-south actual carved catch bank, not a uniform box. Low runoff
# cut follows the right fork; the old wall is backed above the cut.
PROFILE=(
 (257,673,679,78,77,676),(258,670,681,79,77,678),(259,668,683,80,77,679),
 (260,666,684,80,77,681),(261,665,686,81,78,681),(262,664,687,82,78,682),
 (263,663,688,82,78,682),(264,662,689,83,79,683),(265,661,690,83,79,684),
 (266,661,690,83,79,684),(267,660,689,84,79,683),(268,660,688,84,80,682),
 (269,661,689,84,80,681),(270,661,687,83,80,680),(271,662,686,83,81,681),
 (272,663,685,84,82,681),(273,664,684,84,82,681))
# Old datum occupies the centre of relief. Two hand-authored feather fans
# frame its sides, behind every original front-face witness. The two fans
# differ in silhouette: the longer east point follows the storm drain.
FEATHERS={
 663:(84,85),664:(83,84,85),665:(83,84),666:(82,83,84),
 667:(82,83,84,85),668:(82,83,84),669:(82,83),670:(83,),
 674:(83,),675:(82,83),676:(82,83,84),677:(82,83,84),
 678:(83,84,85),679:(83,84),680:(84,85),681:(84,85),682:(85,)
}
GOLD={
 (663,85),(664,84),(665,83),(666,83),(667,84),(668,83),(669,82),
 (675,82),(676,83),(677,84),(678,84),(679,83),(680,84),(681,85)
}
SIGHT=((664,84,275),(667,84,275),(669,82,275),(675,82,275),(678,84,275),(681,85,275))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(b):return sha256(b).hexdigest()
def face(p,d):return tuple(a+b for a,b in zip(p,d))
def coords(i):return 32+i%32,i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)
def load(packets):
    w={}
    for i,p in packets.items():
        cx,cz=coords(i)
        for (x,y,z),m in decode(i,p).items():w[16*cx+x,y,16*cz+z]=m
    return w
def design(old,mask):
    add={};tag={}
    def put(x,y,z,m,t):
        p=x,y,z
        if p in old:return
        need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside Zapdos mask')
        add[p]='minecraft:'+m;tag[p]=t
    for z,lo,hi,crest,drain,fold in PROFILE:
        for x in range(lo,hi+1):
            # Edge shelves lower; the central scoured clay channel remains
            # dry and turns eastward around the solid rear masonry.
            rim=min(x-lo,hi-x)
            depth=max(0,3-abs(x-fold))
            top=min(crest,drain+min(7,rim+abs(x-fold)//2))-max(0,depth-1)
            for y in range(72+int(z<261),top+1):
                if y<top-2:k='basalt'
                elif y<top:k='smooth_basalt' if (x+2*z)%11<4 else 'tuff'
                elif depth>=2:k='tuff'
                elif (x-2*z)%13<3:k='blackstone'
                else:k='smooth_basalt' if rim>=4 else 'andesite'
                put(x,y,z,k,'north catchbank')
    # Recess backing: three coupled masonry courses, with a narrow copper
    # weather band at the lower edge. No broad gold wall or unrelated tower.
    for x in range(663,683):
        peak=86 if x in (663,664,667,678,680,681,682) else 85
        for y in range(79,peak+1):
            put(x,y,274,'polished_tuff' if y in (82,peak) else 'tuff_bricks','weathered altar backing')
    for x,levels in FEATHERS.items():
        for y in levels:
            put(x,y,275,'yellow_terracotta' if (x,y) in GOLD else 'copper_block','hand-laid bird feather inlay')
    # Raised centre feathers and the bent side head join both copper
    # fans to the preserved old altar. The compact ochre beak points right;
    # the ancient centre remains the actual weather datum.
    for x,y,z,k in ((670,85,275,'copper_block'),(671,85,275,'copper_block'),(672,85,275,'copper_block'),(673,85,275,'copper_block'),(674,85,275,'copper_block'),(675,85,275,'copper_block'),(669,84,276,'copper_block'),(670,84,276,'yellow_terracotta'),
                    (670,85,276,'copper_block'),(671,85,276,'yellow_terracotta'),
                    (673,85,276,'yellow_terracotta'),(674,85,276,'yellow_terracotta'),
                    (674,84,276,'copper_block'),(675,84,276,'yellow_terracotta'),
                    (675,85,276,'copper_block'),(676,84,276,'copper_block')):
        put(x,y,z,k,'central bird shoulder and beak')
    # Rear shoulder stone buttresses physically tie the fan backing into
    # the landform, below the sightline of the historical altar.
    for x,z,top in ((664,273,85),(665,273,84),(681,273,86),(682,272,84),(683,271,83)):
        for y in range(77,top+1):put(x,y,z,'polished_tuff' if y==top else 'blackstone','rear buttress')
    roots={p for p in add if any(face(p,d) in old for d in D6)}
    reached=set(roots);q=deque(roots)
    while q:
        for d in D6:
            p=face(q[0],d)
            if p in add and p not in reached:reached.add(p);q.append(p)
        q.popleft()
    need(reached==add.keys() and bool(roots),'unsupported additions')
    return add,dict(Counter(tag.values())),len(roots)
def check(old,add):
    w=old|add;before=exact_walk(old);after=exact_walk(w)
    need(not old.keys()&add.keys(),'original block overwritten')
    need(all(after.get(k)==n for k,n in before.items()),'old reachable stance removed or shortened')
    for x in range(670,675):
        for z in range(288,293):
            need(old[x,78,z]==w[x,78,z] and all((x,y,z) not in w for y in range(79,83)),'protected respawn changed')
    for t in ALTAR:
        target=tuple(q+.5 for q in t)
        need(first_hit(old,EYE,target)==first_hit(w,EYE,target)==t,'old altar sightline changed')
    for (x,y,z),t in EXIT:
        eye=x+.5,y+1.62,z+.5;target=tuple(v+.5 for v in t)
        need(first_hit(old,eye,target)==first_hit(w,eye,target)==t,'old exit ray changed or missing')
    seen=[p for p in SIGHT if first_hit(w,EYE,tuple(x+.5 for x in p))==p]
    need(any(p[0]<671 for p in seen) and any(p[0]>673 for p in seen),'wing sides not visible from original eye')
    need(all(p in after for p in SERVICES),'full native services missing')
    return {'oldStances':len(before),'newStances':len(after)-len(before),'services':{str(p):after[p] for p in SERVICES},'firstVisibleFeatherWitnesses':seen}
def rebuild(raw,p):
    sector=2;header=bytearray(4096);data=[]
    for i,packet in sorted(p.items()):
        n=len(packet)//4096;header[4*i:4*i+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;data.append(packet)
    return bytes(header)+raw[4096:8192]+b''.join(data)
def encode(nbt):
    compressed=zlib.compress(nbt,6);v=(len(compressed)+1).to_bytes(4,'big')+b'\x02'+compressed
    return v+bytes((-len(v))%4096)
def export(parent,mask,out,codec):
    need(digest(parent.read_bytes())==PARENT and digest(mask.read_bytes())==MASK,'wrong canonical geometry or ownership input')
    m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos']
    with ZipFile(parent) as base:
        raw=base.read(REGION);need(digest(raw)==SOURCE,'wrong canonical Stormlee region');packets=records(raw)
        old=load(packets);add,families,roots=design(old,m);proof=check(old,add)
        need(len(proof['services'])==len(SERVICES),'full native services missing')
        bins={}
        for (x,y,z),k in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]=k
        candidate=dict(packets)
        for i,delta in sorted(bins.items()):
            before=decode(i,packets[i]) if i in packets else {}
            need(not before.keys()&delta.keys(),'old data overwritten')
            candidate[i]=encode(chunk_nbt(*coords(i),before|delta,persistent_spruce=True,wetland_plants=True))
            need(decode(i,candidate[i])==before|delta,'native chunk mismatch')
        result=rebuild(raw,candidate);need(records(result)==candidate and load(candidate)==old|add,'native region mismatch')
        need(raw[4096:8192]==result[4096:8192],'old timestamps changed')
        receipt=json.loads(base.read('geometry-receipt.json'));regions=receipt['regions'];delta=len(candidate)-len(packets)
        regions[REGION]['sha256']=digest(result);regions[REGION]['dry_blocks']+=len(add);regions[REGION]['chunks']+=delta
        added_columns=len({(x,z) for x,_,z in add}-{(x,z) for x,_,z in old})
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=delta;receipt['dry_columns']+=added_columns
        review={'parent':PARENT,'sourceRegionSha256':SOURCE,'newNativeVoxels':len(add),'newNativeColumns':added_columns,'rootContacts':roots,
                'changedPackets':sorted(bins),'newPackets':delta,'families':families,**proof,
                'nativePlayer':False,'visualApproval':False,'installed':False}
        receipt['composition']={'stormleeRainweir':review}
        with ZipFile(out,'x') as z:
            for n in sorted(regions):zip_item(z,n,result if n==REGION else base.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Stormlee Rainweir review. No install, runtime, water or visual approval.\n')
        changed={i:candidate[i] for i in bins};codec_raw=rebuild(raw,changed)
        codec_receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(changed),
            'dry_blocks':len(load(changed)),'regions':{REGION:{'chunks':len(changed),'dry_blocks':len(load(changed)),'sha256':digest(codec_raw)}}}
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,codec_raw);zip_item(z,'geometry-receipt.json',json.dumps(codec_receipt,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Stormlee Rainweir changed-packet codec fixture only.\n')
    need(digest(out.read_bytes())==CANDIDATE and digest(codec.read_bytes())==CODEC,'generated archive pin changed')
    return {'candidateSha256':CANDIDATE,'codecSha256':CODEC,**review}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','mask','out','codec'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(export(**vars(a)),sort_keys=True,indent=2))
