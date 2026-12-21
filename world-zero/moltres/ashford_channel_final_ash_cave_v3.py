"""Re-author Ashford's early F070 habitat into a real additive ash cave, OFF."""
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
from ashford_lower_wash import NUMEL,QUARRY
from dove_gully_native_join import stance_graph,walk,reconstruct
from sparse_world import parse_masks
from galespine_lee_spall import records,payload,first_hit
from offline_anvil import parse_chunk,chunk_nbt
from stormlee_rainweir import rebuild,encode,zip_item
PARENT='e993a7348ad6efa087432d34cc76c6fa9ea31a81c3a65ffb6c7af13aaf74e2b0'
SOURCE='35e026ccad364e5dde16c427c1339b3c6875f3bee17d4100fb586ada73967d04'
CANDIDATE='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a'
CODEC='3e120c18101daaefc382401e83e2f0af4f40797b0b57f6e6b9b097314343f3e3'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.-4.1.mca'
NORTH=(-1631,95,739);SOUTH=(-1629,94,757)
BED=(-1663,90,747);STAND=(-1654,90,748)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
SKY={( -1668,746),(-1668,747),(-1667,746),(-1667,747),(-1667,748),(-1666,747)}
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
RIM={(x+dx,z+dz) for x,z in SKY for dx,dz in D8}-SKY
OUTSIDE={(x+dx,z+dz) for x,z in RIM for dx,dz in D8}-RIM-SKY
OPTS=dict(persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
# A new westward ash-bank spur shaped from the actual already widened
# drainage slope; not the buried older wash candidate. The far basalt
# rib contains an authored dry cavity and tapers around its southern
# open fissure, not a bowl built of repeated isolated rubble.
PROFILE=((729,-1632,94),(733,-1648,96),(739,-1665,99),
         (744,-1681,102),(750,-1689,104),(756,-1684,101),
         (763,-1668,98),(770,-1642,96),(777,-1616,95))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(v):return sha256(v).hexdigest()
def profile(z):
    for (a,l,h),(b,L,H) in zip(PROFILE,PROFILE[1:]):
        if a<=z<=b:
            f=(z-a)/(b-a);return round(l+(L-l)*f),h+(H-h)*f
    raise ValueError(z)
def read(parent):
    need(digest(parent.read_bytes())==PARENT,'wrong exact sequential Articuno parent')
    w={}
    with ZipFile(parent) as z:
        for n in z.namelist():
            if not n.startswith('region/'):continue
            rx,rz=map(int,n[9:-4].split('.'))
            if not -4<=rx<=-2 or not 1<=rz<=2:continue
            raw=z.read(n)
            if n==REGION:need(digest(raw)==SOURCE,'wrong exact final Ashford native region')
            for i,p in records(raw).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not -122<=cx<=-55 or not 31<=cz<=80:continue
                for (x,y,v),k in parse_chunk(payload(p),cx,cz,**OPTS).items():
                    X,Z=cx*16+x,cz*16+v
                    if -1950<=X<=-875 and 510<=Z<=1287:w[X,y,Z]=k.removeprefix('minecraft:')
    return w
# Cross-sections of an actual 15-block cavity, wider in the chamber
# than at the entrance; second exit turns south into a dry fissure.
CAVE_ROWS={
 -1671:(746,749,92),-1670:(745,750,93),-1669:(744,751,93),
 -1668:(743,752,94),-1667:(743,753,94),-1666:(743,754,94),
 -1665:(743,755,94),-1664:(744,755,93),-1663:(744,753,93),
 -1662:(745,751,93),-1661:(745,750,92),-1660:(746,750,92),
 -1659:(746,749,92),-1658:(747,749,92),-1657:(747,749,92)}
def cave(x,z):
    lo,hi,h=CAVE_ROWS.get(x,(999,-999,0));return h if lo<=z<=hi else 0
def shape(old,m):
    h0={}
    for x,y,z in old:h0[x,z]=max(y,h0.get((x,z),-255))
    out={};tops={}
    # Two escape arms must diverge at the actual mouth, not share the
    # southern slope. This modest grade rounds the north edge of the
    # eastern apron and meets the existing north landing's new collar.
    north_tread={(-1654,747):89,(-1654,746):90,(-1654,745):90}
    north_tread.update({(x,745):90 for x in range(-1653,-1644)})
    north_tread.update({(x,744):90 for x in range(-1645,-1639)})
    north_tread.update({(-1640,743):90,(-1639,743):90,(-1638,743):90,
                        (-1638,742):90,(-1637,742):90,(-1636,742):90,(-1635,742):90,
                        (-1635,741):90})
    for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
        edge=min(x for x,Z in h0 if Z==z and -1670<=x<=-1510);y0=h0[edge,z]
        far,crest=profile(z)
        for x in range(far,edge):
            need((x,z) not in h0 and -2048<=x<-1536 and 512<=z<1024,'new ash spur overlaps earlier geometry')
            need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'ash spur outside Moltres mask')
            d=edge-x
            low=89+1.0*cos((z-747)/12)+.6*sin((x+1665)/8)
            rib=(crest-low)*exp(-((x-(far+10))/13)**2)
            h=round(low+rib)
            # Maintain the old exposed ash-bank lip. The new low shelf
            # climbs at only two actual surveyed old edge contacts.
            if d<=4:
                if 738<=z<=740 or 756<=z<=758:h=min(y0,y0-max(0,d-1))
                else:h=min(h,y0-3+max(0,d-2)//2)
            hole=cave(x,z)
            if hole:
                # Roof mass physically rises above the authored cavity;
                # a sloping entry east and south opens to the new floor.
                h=max(h,hole+2 if x<=-1660 else hole+1)
                if x in (-1658,-1657):h=max(h,hole+1)
            if -1656<=x<=-1652 and 746<=z<=750:h=89
            if x in (-1665,-1664) and 756<=z<=759:h=89
            if (x,z) in north_tread:h=north_tread[x,z]
            tops[x,z]=h
            lith=sin((x+1670)/12+sin((z-746)/8))+.6*cos((z-746)/10)
            floor='basalt' if rib>7 and lith>.2 else 'smooth_basalt' if rib>6 else 'tuff' if lith<.1 else 'andesite'
            for y in range(max(59,min(78,h-10)),h+1):
                # Entire cave is new material omitted by design: never
                # carve the preserved prior review. Native floor y89,
                # headroom up to ceiling from the exact row profile.
                if hole and 90<=y<=hole:continue
                if hole and (x,z) in SKY and y>hole:continue
                if hole and y==89:k='tuff' if (x+z)%4 else 'andesite'
                elif y==h:
                    k=floor
                    if 731<=z<=766 and 7<=d<=15 and abs(z-(744+.22*(x+1650)))>4:k='smooth_basalt' if lith>.1 else 'blackstone'
                    if h>=95 and z<753 and (y+round(2*sin((x+1668)/9)))%8 in (1,2):k='blackstone'
                    if 743<=z<=749 and -1655<=x<=-1642:k='andesite' if abs(z-(747+.5*sin((x+1653)/5)))<1.5 else k
                elif y==94 and rib>7:k='tuff' # narrow old mineral seam
                elif y<h-4:k='basalt'
                else:k='tuff' if rib<5 else 'smooth_basalt'
                if y<h and y>=h-4 and h>=95 and z<753 and (y+round(2*sin((x+1668)/9)))%8 in (1,2):k='blackstone'
                out[x,y,z]=k
    def put(x,y,z,k):
        need((x,z) in tops and (x,y,z) not in old,'entrance props overlap final map')
        if cave(x,z) and 90<=y<=cave(x,z):raise ValueError('blocked authored cave interior')
        out[x,y,z]=k
    # East mouth: two battered basal stone cheeks and a single dark
    # timber weather brace under existing new cliff. Grounded into
    # actual cliff mass; central mouth remains three blocks clear.
    for z in (746,750):
        for x in (-1656,-1657):
            for y in range(90,93):put(x,y,z,'tuff_bricks' if y==90 else 'polished_tuff')
    for z in range(746,751):
        put(-1656,94,z,'dark_oak_planks' if z in (746,750) else 'stripped_spruce_log')
    # Tie brace physically into western basalt lip (not floating).
    for z in (746,750):
        for y in (93,94):put(-1656,y,z,'spruce_log')
        put(-1657,94,z,'basalt')
    # Lower stone trail leads to mouth, warm ash crossing and existing
    # surveyed old side contacts. No placeables/stock/mining nodes.
    for x in (-1655,-1654,-1653,-1652):
        put(x,89,748,'polished_tuff')
    for x,z in ((-1656,745),(-1655,745),(-1654,746),(-1652,750),(-1653,751),(-1667,757)):
        h=tops[x,z]
        if (x,h+1,z) not in out:put(x,h+1,z,'blackstone' if h>90 else 'basalt')
    # A rooted narrow basalt outcrop rings the inaccessible fissure.
    # Its minimum crest is three blocks above every one-step approach,
    # including diagonals; no accessible high edge can drop through.
    rim_base=max(tops[p] for p in OUTSIDE)+3
    for x,z in sorted(RIM):
        old_top=max(y for X,y,Z in out if X==x and Z==z)
        cap=rim_base+(1 if (x+z)%3==0 else 0)
        for y in range(old_top+1,cap+1):
            put(x,y,z,'blackstone' if y==cap else 'basalt')
    roots={p for p in out if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
    q=deque(roots);seen=set(roots)
    while q:
        p=q.popleft()
        for d in D6:
            a=tuple(v+i for v,i in zip(p,d))
            if a in out and a not in seen:seen.add(a);q.append(a)
    need(seen==out.keys() and bool(roots),'unrooted rock or mining brace '+str(sorted(out.keys()-seen)[:15]))
    return out,tops,len(roots)
def check(old,add,tops,paint=False):
    g0=stance_graph(old);w=old|add;g=stance_graph(w)
    _,d0=walk(old,g0,NUMEL);_,q0=walk(old,g0,QUARRY)
    _,d=walk(w,g,NUMEL);_,q=walk(w,g,QUARRY)
    need(d0[QUARRY]==d[QUARRY]==1857,'old direct campaign route changed')
    need(all(d.get(k)==v for k,v in d0.items()) and all(q.get(k)==v for k,v in q0.items()),'prior reachable stance changed '+str([(k,v,d.get(k)) for k,v in d0.items() if d.get(k)!=v][:8]))
    need(800<=d[BED]<=1250 and 800<=q[BED]<=1350,'new habitat outside early hunt gap')
    need(all((x,BED[1],z) in d and all((x,BED[1]+i,z) not in w for i in range(3)) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)),'authored cave bed not dry and clear')
    need(STAND in d and first_hit(w,(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5),(BED[0]+.5,BED[1]+.67,BED[2]+.5)) is None,'cave mouth observation blocked')
    # No ordinary dry path on the regional network reaches a roof
    # rim, and no cardinal or diagonal rim approach is a one-block step.
    tops_live={}
    for x,y,z in add:tops_live[x,z]=max(y,tops_live.get((x,z),-255))
    need(all(tops_live[p]==89 for p in SKY),'skylight not open')
    rim_min=min(tops_live[p] for p in RIM)
    outside_max=max(tops_live[p] for p in OUTSIDE)
    need(rim_min-outside_max>=3,'unguarded skylight cliff')
    need(all((x,tops_live[x,z]+1,z) not in d and (x,tops_live[x,z]+1,z) not in q for x,z in RIM),'reachable skylight rim')
    # Two actual cavity exits, independent when bed is excluded; then
    # two regional dry retreats from the mouth into earlier road network.
    upper=(-1657,90,748);lower=(-1665,90,755)
    p,paths=walk(w,g,BED);need(upper in paths and lower in paths,'missing actual chamber exits')
    first=reconstruct(p,upper);p,paths2=walk(w,g,BED,set(first[1:]));second=reconstruct(p,lower)
    need(not set(first[1:])&set(second[1:]),'cave exits merge')
    avoid={p for p in d if dist(p,BED)<=4}
    p,h=walk(w,g,STAND,avoid);a=reconstruct(p,NORTH)
    p,h=walk(w,g,STAND,avoid|set(a[1:]));b=reconstruct(p,SOUTH)
    need(len(a)<130 and len(b)<130 and not set(a[1:])&set(b[1:]),'two separate dry returns missing')
    _,n=walk(w,g,NORTH,avoid|set(b[1:]));_,s=walk(w,g,SOUTH,avoid|set(a[1:]));need(n.get(STAND)==len(a)-1 and s.get(STAND)==len(b)-1,'retreat not reciprocal')
    if paint:
        count=0
        for route in (a,b):
            for j,(x,y,z) in enumerate(route):
                k=(x,y-1,z)
                if k in add and add[k] in ('tuff','andesite','basalt') and not cave(x,z) and j%3==0:
                    add[k]='polished_tuff';count+=1
        need(count>12,'walkable route treads too sparse')
    return {'oldDirectNumelToCinderline':d[QUARRY],'NumelToBed':d[BED],'bedToCinderline':q[BED],'viaBedExtra':d[BED]+q[BED]-d[QUARRY],
            'oldStancesFromNumel':len(d0),'oldStancesFromCinderline':len(q0),'northRetreat':len(a)-1,'southRetreat':len(b)-1,
            'newReachableColumns':len({(x,z) for x,y,z in d if (x,z) in tops}),'newBed':BED,'newObservationStand':STAND,
            'eastMouth':upper,'southFissure':lower,'eastCaveExitSteps':len(first)-1,'southIndependentExitSteps':len(second)-1}
def local(i,p):
    cx,cz=-128+i%32,32+i//32
    return cx,cz,parse_chunk(payload(p),cx,cz,**OPTS)
def export(parent,mask,catalog,out,codec):
    need(digest(mask.read_bytes())==MASK and digest(catalog.read_bytes())==CAT,'wrong exact mask/catalogue')
    row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F070')
    need((row['species'],row['realms'],row['approval'])==('Ekans',['Moltres'],'agent_reviewed'),'wrong F070 ecology')
    old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres'];add,tops,roots=shape(old,m)
    check(old,add,tops,paint=True);review=check(old,add,tops)
    with ZipFile(parent) as base:
        raw=base.read(REGION);need(digest(raw)==SOURCE,'wrong final region')
        prior=records(raw);cand=dict(prior);bins={}
        for (x,y,z),k in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]='minecraft:'+k
        for i,more in sorted(bins.items()):
            cx,cz=-128+i%32,32+i//32;before=local(i,prior[i])[2] if i in prior else {}
            need(not before.keys()&more.keys(),'old native voxel changed')
            if i in prior:need(chunk_nbt(cx,cz,before,persistent_spruce=True,wetland_plants=True)==payload(prior[i]),'prior native metadata cannot be reproduced')
            cand[i]=encode(chunk_nbt(cx,cz,before|more,persistent_spruce=True,wetland_plants=True))
            need(local(i,cand[i])[2]==before|more,'native packet readback changed')
        native=rebuild(raw,cand);need(records(native)==cand,'native region packet mismatch')
        receipt=json.loads(base.read('geometry-receipt.json'));regs=receipt['regions'];delta=len(cand)-len(prior)
        regs[REGION]['sha256']=digest(native);regs[REGION]['dry_blocks']+=len(add);regs[REGION]['chunks']+=delta
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=delta
        review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,'guardedSkylightColumns':len(SKY),'guardRimColumns':len(RIM),'guardOutsideColumns':len(OUTSIDE),'minRimHeightAboveOutside':3,'guardRimReachableFromEitherAnchor':False,'changedPackets':sorted(bins),'newPackets':delta,
             'materials':dict(Counter(add.values())),'species':'F070 Ekans L3 review only','installed':False,'nativePlayer':False,'visualApproval':False})
        previous=receipt.setdefault('composition',{});need('ashfordChannelFinalAshCaveV3' not in previous,'duplicate review');previous['ashfordChannelFinalAshCaveV3']=review
        with ZipFile(out,'x') as z:
            for n in sorted(regs):zip_item(z,n,native if n==REGION else base.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF sequential Ashford final ash cave review.\n')
        changed={i:cand[i] for i in bins};blob=rebuild(raw,changed);count=sum(len(local(i,p)[2]) for i,p in changed.items())
        r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(changed),'dry_blocks':count,'regions':{REGION:{'chunks':len(changed),'dry_blocks':count,'sha256':digest(blob)}}}
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet native codec fixture.\n')
    need(digest(out.read_bytes())==CANDIDATE and digest(codec.read_bytes())==CODEC,'exact sequential review archive changed')
    return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
