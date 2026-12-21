"""Re-author the Articuno lee woodland onto the exact sequential final map (OFF)."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from math import hypot,exp,sin,cos,dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','qa','wildlife','moltres')]
from moraine_shelf_lee_woodland import CHINGLING,DUNGEON,OLD_STAND,local,REGION,OPTS
from dove_gully_native_join import stance_graph,walk,reconstruct
from sparse_world import parse_masks
from galespine_lee_spall import records,payload,first_hit
from offline_anvil import parse_chunk,chunk_nbt
from stormlee_rainweir import rebuild,encode,zip_item
from zapdos_windfold_grove import tree
PARENT='24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9'
SOURCE='37dde62f1217a18816bf463431ffadda3326c699cbdbb3da1a14cd37e23c96e2'
CANDIDATE='e993a7348ad6efa087432d34cc76c6fa9ea31a81c3a65ffb6c7af13aaf74e2b0'
CODEC='3b48f31ef096e7fae7dec2f61b057639a99201832352378c7950fc5bd0fe5653'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
NORTH=(-1604,107,-555);SOUTH=(-1619,107,-539)
BED=(-1567,104,-542);STAND=(-1572,105,-547);SHELTER=(-1583,105,-546)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
# Final glacial shoulder's existing surface is high and extends farther
# than the earlier sibling. This new eastern lee follows its tapered
# native east edge; a comparatively open lower spur is shaped rather
# than an enclosed circular hill or clipped earlier volume.
PROFILE=((-563,-1587,104),(-559,-1568,105),(-555,-1549,107),
         (-550,-1541,106),(-543,-1541,105),(-536,-1551,106),
         (-530,-1571,106),(-524,-1610,107))
TREES=((-1586,-557,10,3,1,0,4,'fork'),(-1577,-554,12,4,-1,1,5,'tall'),
       (-1563,-552,8,3,1,0,3,'flag'),(-1553,-546,11,4,-1,1,4,'fork'),
       (-1558,-537,9,3,-1,0,4,'tall'),(-1576,-535,12,4,1,-1,4,'fork'),
       (-1588,-538,8,3,-1,0,3,'flag'),(-1600,-535,7,3,1,1,3,'tall'),(-1559,-542,7,3,1,0,3,'fork'))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(v):return sha256(v).hexdigest()
def profile(z):
    for (a,l,h),(b,L,H) in zip(PROFILE,PROFILE[1:]):
        if a<=z<=b:
            f=(z-a)/(b-a);return round(l+(L-l)*f),h+(H-h)*f
    raise ValueError(z)
def read(parent):
    need(digest(parent.read_bytes())==PARENT,'wrong sequential reviewed parent')
    w={}
    with ZipFile(parent) as z:
        for n in z.namelist():
            if not n.startswith('region/'):continue
            rx,rz=map(int,n[9:-4].split('.'))
            if not -5<=rx<=-3 or not -3<=rz<=-1:continue
            raw=z.read(n)
            if n==REGION:need(digest(raw)==SOURCE,'wrong final Articuno native shoulder')
            for i,p in records(raw).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not -135<=cx<=-69 or not -94<=cz<=-22:continue
                for (x,y,v),k in parse_chunk(payload(p),cx,cz,**OPTS).items():w[cx*16+x,y,cz*16+v]=k.removeprefix('minecraft:')
    return w
def shape(old,m):
    h0={}
    for x,y,z in old:h0[x,z]=max(y,h0.get((x,z),-255))
    out={};tops={}
    for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
        edge=max(x for x,Z in h0 if Z==z and -1660<=x<=-1540);y0=h0[edge,z]
        far,crest=profile(z)
        for x in range(edge+1,far+1):
            need((x,z) not in h0 and -2048<=x<-1536 and -1024<=z<-512,'new terrain overlaps old glacial shoulder')
            need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'new shelf outside Articuno territory')
            d=x-edge
            # Open lower glacial spur beneath the existing high west
            # shoulder. Snow aloft and dry mineral layers downwind.
            plain=103.5+1.1*sin((z+549)/9)+.8*cos((x+1576)/10)
            rise=(crest-plain)*exp(-((x-(far-12))/14)**2)
            h=round(plain+rise-.55*hypot((x+1572)/22,(z+543)/18))
            # Existing ridge's old eastern edge remains inaccessible
            # except two real grade ties. No shortened old circuit.
            if d<=4:
                if -556<=z<=-554 or -540<=z<=-538:
                    h=min(y0,y0-max(0,d-1))
                else:h=min(h,y0-3+max(0,d-2)//2)
            if z<=-562 and (x,z-1) in h0:h=min(h,h0[x,z-1]-3)
            r=hypot(x-BED[0],(z-BED[2])*1.2)
            if r<=5:h=round((BED[1]-1)*max(0,1-(r-1)/5)+h*min(1,max(0,(r-1)/5)))
            if max(abs(x-BED[0]),abs(z-BED[2]))<=1:h=BED[1]-1
            r=hypot(x-STAND[0],z-STAND[2])
            if r<=4:h=round((STAND[1]-1)*max(0,1-r/4)+h*min(1,r/4))
            if -1587<=x<=-1580 and -549<=z<=-544:h=104
            tops[x,z]=h
            freeze=sin((x+1582)/9+sin((z+547)/8))+.65*cos((z+542)/7)
            snow=freeze>.35
            floor='snow_block' if snow else 'calcite' if freeze<-.92 and x<-1580 else 'tuff' if freeze<-.1 else 'andesite'
            # Sheltered dry glade is a deliberately irregular thaw
            # opening with a mineral floor, visually distinct from
            # the surrounding snow rather than a blank white pit.
            meadow=hypot((x-BED[0])*1.04,(z-BED[2])*1.2)
            if meadow<=4.5:floor='tuff' if meadow<3.3 else 'andesite' if z<BED[2]+1 else 'calcite'
            for y in range(max(71,min(91,h-10)),h+1):
                k=floor if y==h else 'packed_ice' if y==101 and -1588<=x<=-1578 and -561<=z<=-552 else 'stone' if y<h-4 else 'tuff' if y<h-1 else 'andesite'
                out[x,y,z]=k
    def put(x,y,z,k):
        need((x,z) in tops and (x,y,z) not in old,'lookout or flora conflicts with final old slope')
        out[x,y,z]=k
    # Old ridge lookout remnant re-sited to exact empty terrace. The
    # west stone backwall braces a snow-loaded pitched timber roof,
    # north/south openings lead to the actual glade. All legs on floor.
    for x in range(-1587,-1579):
        for z in range(-549,-543):put(x,104,z,'polished_andesite' if (x+z)%7 else 'tuff')
    for z in range(-549,-543):
        for y in range(105,108):put(-1587,y,z,'tuff_bricks' if y==105 else 'andesite')
    for x in range(-1586,-1583):
        for y in range(105,107):put(x,y,-549,'stone_bricks')
    for x,z,h in ((-1587,-549,111),(-1587,-544,110),(-1580,-549,111),(-1580,-544,110)):
        for y in range(105,h+1):put(x,y,z,'spruce_log' if y>105 else 'polished_tuff')
    for z in (-549,-544):
        y=111 if z==-549 else 110
        for x in range(-1587,-1579):put(x,y,z,'stripped_spruce_log')
        for x in (-1586,-1581):put(x,y-1,z,'spruce_log')
    for z in range(-550,-542):
        for x in range(-1588,-1578):
            if x>=-1580 and z in (-544,-543):continue
            y=114-abs(x+1584)
            put(x,y,z,'dark_oak_planks' if z in (-550,-543) or x in (-1588,-1579) else 'spruce_planks')
            put(x,y-1,z,'spruce_planks')
            if x in (-1588,-1587,-1586) and z<=-546 or x in (-1585,-1584) and -549<=z<=-547:put(x,y+1,z,'snow_block')
    for x in range(-1586,-1581):
        for y in range(112,114-abs(x+1584)):put(x,y,-549,'dark_oak_planks' if x==-1584 else 'spruce_planks')
    for x in (-1586,-1585,-1584):put(x,105,-547,'spruce_planks')
    put(-1585,105,-545,'polished_tuff');put(-1585,106,-545,'calcite')
    closed={(x,z) for x in range(BED[0]-5,BED[0]+6) for z in range(STAND[2]-4,BED[2]+5)}
    closed.update((x,z) for x in range(-1589,-1578) for z in range(-551,-542))
    flora={};rank={}
    def block(x,y,z,k,p):
        need((x,z) in tops and (x,y,z) not in old,'canopy conflicts with old final terrain '+str((x,y,z)))
        if (x,y,z) in out:return
        if p>=rank.get((x,y,z),0):flora[x,y,z]=k;rank[x,y,z]=p
    for p in TREES:
        need(p[:2] in tops and p[:2] not in closed,'tree stem intersects old or focal route '+str(p[:2]))
        tree(tops,p,block,closed)
    out.update(flora)
    # Low wind-packed bramble/root clusters behind the clear bird glade.
    # Hand-sited only on the new shelf, outside the observation ray.
    for x,z,root in ((-1563,-539,True),(-1562,-539,False),(-1563,-538,False),
                     (-1561,-542,True),(-1560,-542,False),(-1561,-541,False),
                     (-1569,-537,False),(-1570,-537,False)):
        y=tops[x,z]
        if (x,y+1,z) not in out:
            put(x,y+1,z,'spruce_log' if root else 'spruce_leaves')
            if root and (x,y+2,z) not in out:put(x,y+2,z,'spruce_leaves')
    roots={p for p in out if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
    q=deque(roots);seen=set(roots)
    while q:
        p=q.popleft()
        for d in D6:
            a=tuple(v+i for v,i in zip(p,d))
            if a in out and a not in seen:seen.add(a);q.append(a)
    detached=out.keys()-seen
    need(all(out[k]=='spruce_leaves' for k in detached) and len(detached)<=5,'unrooted terrain/architecture '+str(sorted(detached)[:20]))
    for k in detached:del out[k];del flora[k]
    need(seen==out.keys() and bool(roots),'unrooted native geometry')
    return out,tops,len(roots),len(flora)
def check(old,add,tops,paint=False):
    b=stance_graph(old);w=old|add;g=stance_graph(w)
    _,d0=walk(old,b,CHINGLING);_,q0=walk(old,b,DUNGEON)
    _,d=walk(w,g,CHINGLING);_,q=walk(w,g,DUNGEON)
    need(d0[DUNGEON]==d[DUNGEON]==1972,'prior direct campaign distance changed')
    need(all(d.get(k)==v for k,v in d0.items()) and all(q.get(k)==v for k,v in q0.items()),'prior reachable stance shortened/blocked '+str([(k,v,d.get(k)) for k,v in d0.items() if d.get(k)!=v][:8]))
    need(600<=d[BED]<=950 and 1000<=q[BED]<=1600,'new bed not in campaign gap')
    need(all((x,BED[1],z) in d and all((x,BED[1]+i,z) not in w for i in range(3)) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)),'new dry bed not clear or reachable')
    need(STAND in d and first_hit(w,(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5),(BED[0]+.5,BED[1]+.67,BED[2]+.5)) is None,'bed observation blocked')
    avoid={p for p in d if dist(p,BED)<=4}
    p,h=walk(w,g,STAND,avoid);a=reconstruct(p,NORTH)
    p,h=walk(w,g,STAND,avoid|set(a[1:]));b=reconstruct(p,SOUTH)
    need(len(a)<120 and len(b)<120 and not set(a[1:])&set(b[1:]),'no separate dry retreats')
    _,n=walk(w,g,NORTH,avoid|set(b[1:]));_,s=walk(w,g,SOUTH,avoid|set(a[1:]));need(n.get(STAND)==len(a)-1 and s.get(STAND)==len(b)-1,'withdrawal is not reciprocal')
    p,look=walk(w,g,STAND);need(SHELTER in look and all((SHELTER[0],SHELTER[1]+i,SHELTER[2]) not in w for i in range(3)),'actual lookout floor not accessible')
    if paint:
        # Paint the actual newly traversed grade, never earlier old
        # surface, and do not create a second graph via decoration.
        paths=(a,b,reconstruct(p,SHELTER),reconstruct(p,BED))
        count=0
        for route in paths:
            for j,(x,y,z) in enumerate(route):
                k=(x,y-1,z)
                if (x,z) in tops and k in add and add[k] in ('tuff','andesite','snow_block','calcite') and j%3!=1:
                    add[k]='polished_andesite';count+=1
        need(count>20,'actual trail too sparse')
    return {'oldDirectChinglingToMoraine':d[DUNGEON],'ChinglingToBed':d[BED],'bedToMoraine':q[BED],'viaBedExtra':d[BED]+q[BED]-d[DUNGEON],
            'northRetreat':len(a)-1,'southRetreat':len(b)-1,'oldStancesFromChingling':len(d0),'oldStancesFromMoraine':len(q0),
            'newReachableColumns':len({(x,z) for x,y,z in d if (x,z) in tops}),'newBed':BED,'newObservationStand':STAND,'newLookoutFeet':SHELTER,
            'lookoutStepsFromObserver':look[SHELTER]}
def export(parent,mask,catalog,out,codec):
    need(digest(mask.read_bytes())==MASK and digest(catalog.read_bytes())==CAT,'wrong source catalogue')
    row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F027')
    need((row['species'],row['realms'],row['approval'])==('Starly',['Articuno'],'agent_reviewed'),'wrong F027')
    old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['articuno'];add,tops,roots,flora=shape(old,m)
    check(old,add,tops,paint=True);review=check(old,add,tops)
    with ZipFile(parent) as base:
        raw=base.read(REGION);need(digest(raw)==SOURCE,'wrong region')
        prior=records(raw);cand=dict(prior);bins={}
        for (x,y,z),k in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]='minecraft:'+k
        for i,more in sorted(bins.items()):
            cx,cz=-128+i%32,-64+i//32;before=local(i,prior[i])[2] if i in prior else {}
            need(not before.keys()&more.keys(),'old material overwritten')
            if i in prior:need(chunk_nbt(cx,cz,before,persistent_spruce=True,wetland_plants=True)==payload(prior[i]),'prior packet metadata cannot be reserialized')
            cand[i]=encode(chunk_nbt(cx,cz,before|more,persistent_spruce=True,wetland_plants=True))
            need(local(i,cand[i])[2]==before|more,'native packet readback changed')
        native=rebuild(raw,cand);need(records(native)==cand,'native record changed')
        receipt=json.loads(base.read('geometry-receipt.json'));regs=receipt['regions'];delta=len(cand)-len(prior)
        regs[REGION]['sha256']=digest(native);regs[REGION]['dry_blocks']+=len(add);regs[REGION]['chunks']+=delta
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=delta
        review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,'changedPackets':sorted(bins),'newPackets':delta,
            'treeBlocks':flora,'treeCount':len(TREES),'materials':dict(Counter(add.values())),'species':'F027 Starly L3 review only','installed':False,'nativePlayer':False,'visualApproval':False})
        previous=receipt.setdefault('composition',{});need('moraineShelfFinalLee' not in previous,'duplicate review');previous['moraineShelfFinalLee']=review
        with ZipFile(out,'x') as z:
            for n in sorted(regs):zip_item(z,n,native if n==REGION else base.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Moraine Shelf final sequential lee woodland.\n')
        changed={i:cand[i] for i in bins};blob=rebuild(raw,changed);count=sum(len(local(i,p)[2]) for i,p in changed.items())
        r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(changed),'dry_blocks':count,'regions':{REGION:{'chunks':len(changed),'dry_blocks':count,'sha256':digest(blob)}}}
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet native codec.\n')
    need(digest(out.read_bytes())==CANDIDATE and digest(codec.read_bytes())==CODEC,'exact sequential review archive changed')
    return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
