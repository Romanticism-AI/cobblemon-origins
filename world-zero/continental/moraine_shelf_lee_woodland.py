"""Articuno Moraine Shelf lee woodland: early F027/level-three terrain review only."""
from argparse import ArgumentParser
from collections import deque,Counter
from gzip import decompress
from hashlib import sha256
from math import hypot,exp,sin,cos,dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','qa','wildlife','moltres')]
from frostpine_starter_habitats import SITES
from dove_gully_native_join import stance_graph,walk,reconstruct
from sparse_world import parse_masks
from galespine_lee_spall import records,payload,first_hit
from offline_anvil import parse_chunk,chunk_nbt
from stormlee_rainweir import rebuild,encode,zip_item
from zapdos_windfold_grove import tree
PARENT='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.-4.-2.mca';SOURCE='558dcfab6027e298305cd11d326ae09658df7eccd8667d67b961dd20f0c58e35'
CANDIDATE='2403d0bb4c15849ab2471623727f72f699e5fcdad5780448aae5dd8fcc73ebbf'
CODEC='6c3a6aa98e5e943ec60849007df09a26222fe41c9ec66f3c0bfb62feb3c55e7e'
CHINGLING=SITES['snow-ledge']['stand'];DUNGEON=(-1792,91,-1120)
OLD_STAND=(-1637,95,-606);EAST=(-1625,89,-618);WEST=(-1660,90,-618)
BED=(-1642,93,-573);STAND=(-1641,92,-583)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
OPTS=dict(persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
# West-to-east authored glacial terrace cross-sections. The southern
# nose grows from shallow old foothill, broadens into a low protected
# snow-shadow pocket, then recedes. Ridge and outer bounds are separate.
PROFILE=((-1690,-617,-618,97),(-1683,-598,-608,99),(-1675,-578,-588,103),
         (-1664,-555,-570,107),(-1652,-530,-544,103),(-1640,-520,-536,97),
         (-1628,-527,-544,98),(-1616,-550,-570,98),(-1605,-579,-591,99),
         (-1596,-600,-603,95))
# Wind-sheltered clusters have old mature trees down in the lee, not
# regular cone silhouettes aligned on a perimeter ridge.
TREES=(
 (-1670,-588,11,4,1,0,4,'tall'),
 (-1665,-583,13,4,-1,1,5,'fork'),
 (-1662,-574,9,3,-1,0,4,'tall'),
 (-1658,-589,12,4,1,-1,4,'flag'),
 (-1657,-566,14,4,-1,1,5,'fork'),
 (-1650,-554,10,4,1,0,4,'tall'),
 (-1646,-548,8,3,-1,-1,3,'flag'),
 (-1632,-558,11,4,-1,0,4,'fork'),
 (-1628,-566,13,4,1,-1,5,'tall'),
 (-1625,-577,10,3,0,1,4,'flag'),
 (-1619,-582,11,4,-1,0,4,'fork'),
 (-1615,-590,7,2,0,1,3,'flag'),
)

def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(v):return sha256(v).hexdigest()
def profile(x):
    for (a,s,r,c),(b,S,R,C) in zip(PROFILE,PROFILE[1:]):
        if a<=x<=b:
            f=(x-a)/(b-a);return round(s+(S-s)*f),r+(R-r)*f,c+(C-c)*f
    raise ValueError(x)
def read(parent):
    need(digest(parent.read_bytes())==PARENT,'wrong original native baseline')
    w={}
    with ZipFile(parent) as z:
        for n in z.namelist():
            if not n.startswith('region/'):continue
            rx,rz=map(int,n[9:-4].split('.'))
            if not -5<=rx<=-3 or not -3<=rz<=-1:continue
            raw=z.read(n)
            if n==REGION:need(digest(raw)==SOURCE,'old Moraine native region differs')
            for i,p in records(raw).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not -135<=cx<=-69 or not -94<=cz<=-22:continue
                for (x,y,v),k in parse_chunk(payload(p),cx,cz,**OPTS).items():w[cx*16+x,y,cz*16+v]=k.removeprefix('minecraft:')
    return w
def shape(old,m):
    t={}
    for x,y,z in old:t[x,z]=max(y,t.get((x,z),-255))
    out={};tops={}
    for x in range(PROFILE[0][0],PROFILE[-1][0]+1):
        edge=max(z for X,z in t if X==x and -656<=z<=-530);old_y=t[x,edge]
        far,ridge,crest=profile(x)
        for z in range(edge+1,far+1):
            need((x,z) not in t and -2048<=x<-1536 and -1024<=z<-512,'overlap or region escape')
            need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside Articuno mask')
            d=z-edge
            # Glacial lee floor under the old road level. A changing
            # outer saddle and two linked snow shoulders screen the horizon;
            # wind-facing cut sheds melt into the lower side without water.
            hollow=89.5+2.4*cos((x+1638)/18)+.7*sin((z+573)/10)
            hump=(crest-hollow)*exp(-((z-ridge)/13.0)**2)
            hump-=2.7*exp(-((x+1635)/7)**2-((z-ridge)/9.5)**2)
            h=round((old_y-d*.14)*max(0,1-d/15)+(hollow+hump+1.1*sin(x/13+z/21))*min(1,d/15))
            r=hypot(x-BED[0],(z-BED[2])*1.12)
            if r<=6:h=round((BED[1]-1)*max(0,1-(r-1)/6)+h*min(1,max(0,(r-1)/6)))
            if max(abs(x-BED[0]),abs(z-BED[2]))<=1:h=BED[1]-1
            r=hypot(x-STAND[0],(z-STAND[2])*1.1)
            if r<=4:h=round((STAND[1]-1)*max(0,1-r/4)+h*min(1,r/4))
            tops[x,z]=h
            # Exposed ridge crest holds snow in connected geographical
            # patches. Sheltered dry mineral till remains visible below.
            freeze=sin((x+1641)/13+sin((z+570)/15))+.6*cos((z+576)/8)
            snow=hump>6 or freeze>1.0
            floor='snow_block' if snow else 'calcite' if hump>3 and freeze<-.5 else 'tuff' if freeze<.15 else 'andesite'
            for y in range(max(67,min(79,h-9)),h+1):
                if y==h:k=floor
                elif y==h-1 and snow:k='packed_ice' if -1665<=x<=-1652 and -565<=z<=-550 and y in (98,99,100) else 'stone'
                elif y<h-4:k='stone'
                else:k='tuff' if y<h-1 else 'andesite'
                out[x,y,z]=k
    # Old human glacial-weather lookout: raised stone foot, weathered
    # west windwall and a genuinely braced half roof open east/south to
    # the new dry glade. It is attached to this new slope, not scattered
    # posts. A narrow worn trail joins the already reachable old shoulder.
    def build(x,y,z,k):
        need((x,z) in tops and (x,y,z) not in old,'Shelter or trail outside new bank')
        out[x,y,z]=k
    for z in range(-599,-582):
        for x in (-1642,-1641):
            if (x,z) in tops:
                build(x,tops[x,z],z,'spruce_planks' if -598<=z<=-593 else 'polished_andesite' if z in (-591,-588,-585) or x==-1641 else 'andesite')
    for x,z in ((-1642,-583),(-1643,-583),(-1644,-583),(-1645,-582),(-1645,-581),(-1646,-581),(-1647,-581)):
        build(x,tops[x,z],z,'polished_andesite')
    # The stone terrace preserves the slope under it and allows walk-in
    # from two openings. Its irregular outer stones form a short step.
    for x in range(-1653,-1646):
        for z in range(-581,-575):
            for y in range(tops[x,z]+1,93):build(x,y,z,'tuff')
            build(x,92,z,'polished_andesite' if (x+z)%6 else 'tuff')
            tops[x,z]=92
    for z in range(-581,-575):
        for y in range(93,96):build(-1653,y,z,'tuff_bricks' if y==93 else 'andesite')
    for x in range(-1652,-1649):
        for y in range(93,95):build(x,y,-581,'andesite')
    # Frame and knee braces. East face has no connecting low wall.
    for x,z,h in ((-1653,-581,98),(-1653,-576,97),(-1647,-581,98),(-1647,-576,97)):
        for y in range(93,h+1):build(x,y,z,'spruce_log' if y>=94 else 'polished_tuff')
    for z in (-581,-576):
        y=98 if z==-581 else 97
        for x in range(-1653,-1646):build(x,y,z,'stripped_spruce_log')
        for x in (-1652,-1648):build(x,y-1,z,'spruce_log')
    # North-facing pitched gable: the dark spruce eaves remain low;
    # a continuous stepped roof rises to a ridge with visible timber
    # fascia and partial snow accumulation. A small broken southeast
    # corner records age without turning it into unsupported posts.
    for z in range(-582,-574):
        for x in range(-1654,-1645):
            if (x>-1649 and z in (-575,-576)) or (x==-1646 and z==-577):continue
            y=101-abs(x+1650)
            build(x,y,z,'dark_oak_planks' if z in (-582,-575) or x in (-1654,-1646) else 'spruce_planks')
            if x not in (-1654,-1646) and z in (-581,-578,-576):
                build(x,y-1,z,'stripped_spruce_log')
            # The diagonal courses are attached on both sides to
            # the rafters; narrow dark trim tells the roof shape.
            build(x,y-1,z,'spruce_planks')
            if x in (-1654,-1653,-1652) and z<=-578 or x in (-1651,-1650) and -581<=z<=-579:
                build(x,y+1,z,'snow_block')
    for x in range(-1653,-1646):
        for y in range(99,101-abs(x+1650)):
            build(x,y,-581,'dark_oak_planks' if x in (-1652,-1648,-1650) else 'spruce_planks')
    # A single old weather-frame stands at the true lee turnout rather
    # than a generic waypoint: short wide masonry cheeks, footings that
    # follow the new slope, cross-beam and the former copper weather vane.
    # The target is deliberately above the old foreground ridge and has
    # a native first-hit sightline from both signed road directions.
    for x in (-1651,-1647):
        for z in (-602,-601,-600):
            for y in range(tops[x,z]+1,98):build(x,y,z,'tuff_bricks' if y==97 else 'andesite')
        for y in range(98,101):build(x,y,-601,'spruce_log')
    for x in range(-1651,-1646):build(x,100,-601,'stripped_spruce_log')
    for x in (-1650,-1648):build(x,99,-601,'spruce_log')
    build(-1649,101,-601,'copper_block')
    build(-1648,100,-601,'calcite')
    # Two low trail-edge survey stones, oriented to the compacted treads.
    # These are static remains of the same lookout, not new quest props.
    for x,z in ((-1639,-597),(-1645,-586)):
        y=tops[x,z]
        build(x,y+1,z,'tuff_bricks');build(x,y+2,z,'calcite')
    # Broken instrument bench under the surviving roof and original stone
    # plinth nose; nothing is interactive or counted as a resource node.
    for x in (-1652,-1651,-1650):build(x,93,-579,'spruce_planks')
    for y in (93,94):build(-1652,y,-577,'polished_tuff')
    build(-1652,95,-577,'calcite')
    closed={(x,z) for x in range(BED[0]-5,BED[0]+6) for z in range(STAND[2]-4,BED[2]+5)}
    closed.update((x,z) for x in range(-1655,-1644) for z in range(-583,-574))
    flora={};priority={}
    def block(x,y,z,kind,rank):
        need((x,z) in tops and (x,y,z) not in old,'Tree leaves spill across old/unauthored ground')
        if (x,y,z) in out:return
        if rank>=priority.get((x,y,z),0):flora[x,y,z]=kind;priority[x,y,z]=rank
    for p in TREES:
        need(p[:2] in tops and p[:2] not in closed,'Tree stem off the lee bank')
        tree(tops,p,block,closed)
    out.update(flora)
    roots={p for p in out if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
    q=deque(roots);seen=set(roots)
    while q:
        p=q.popleft()
        for d in D6:
            a=tuple(v+i for v,i in zip(p,d))
            if a in out and a not in seen:seen.add(a);q.append(a)
    detached=out.keys()-seen
    need(detached=={(-1662,95,-591)} and out[-1662,95,-591]=='spruce_leaves','Detached ground/tree geometry')
    # Hand-prune this single isolated leaf tip; all structural and trunk
    # blocks have actual face-connected roots.
    del out[-1662,95,-591];del flora[-1662,95,-591]
    need(seen==out.keys() and bool(roots),'Detached native terrain')
    return out,tops,len(roots),len(flora)
def check(old,add,tops):
    b=stance_graph(old);w=old|add;g=stance_graph(w)
    _,a0=walk(old,b,CHINGLING);_,q0=walk(old,b,DUNGEON)
    _,a=walk(w,g,CHINGLING);_,q=walk(w,g,DUNGEON)
    need(a0[DUNGEON]==a[DUNGEON]==1972,'Earlier campaign route changed')
    need(all(a.get(k)==v for k,v in a0.items()) and all(q.get(k)==v for k,v in q0.items()),'Old reachability or distances changed from at least one anchor')
    need(600<=a[BED]<=900 and 1000<=q[BED]<=1500,'New habitat no longer fills early gap')
    need(all((x,BED[1],z) in a and w.get((x,BED[1]-1,z)) in ('tuff','andesite','snow_block','calcite') and all((x,BED[1]+i,z) not in w for i in range(3)) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)),'Bed is not clear, grounded and reachable')
    need(STAND in a and first_hit(w,(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5),(BED[0]+.5,BED[1]+.75,BED[2]+.5)) is None,'No new bed witness')
    _,shelter=walk(w,g,STAND);_,from_old=walk(w,g,OLD_STAND)
    for f,d in (((-1649,93,-578),13),((-1647,93,-579),10),((-1649,93,-576),15)):
        need(shelter.get(f)==d and from_old.get(f)==d+27 and all((f[0],f[1]+i,f[2]) not in w for i in range(3)),'Lookout opening, interior or safe approach changed')
    for f in (EAST,WEST,OLD_STAND):
        need(first_hit(w,(f[0]+.5,f[1]+1.62,f[2]+.5),(-1648.5,101.5,-600.5))==(-1649,101,-601),'Weather frame does not read from signed approach')
    frame=(-1649,96,-601)
    _,east_to_frame=walk(w,g,EAST);_,west_to_frame=walk(w,g,WEST)
    need((east_to_frame.get(frame),west_to_frame.get(frame),from_old.get(frame),shelter.get(frame))==(41,28,17,26)
         and all((frame[0],frame[1]+i,frame[2]) not in w for i in range(3)),'Visible intentional frame is not a real reachable turnout')
    avoid={p for p in a if dist(p,BED)<=4}
    p,d=walk(w,g,STAND,avoid);east=reconstruct(p,EAST)
    p,d=walk(w,g,STAND,avoid|set(east[1:]));west=reconstruct(p,WEST)
    need(len(east)<110 and len(west)<110 and not set(east[1:])&set(west[1:]),'Independent retreats missing')
    _,e=walk(w,g,EAST,avoid|set(west[1:]));_,f=walk(w,g,WEST,avoid|set(east[1:]))
    need(e.get(STAND)==len(east)-1 and f.get(STAND)==len(west)-1,'Independent returns not reciprocal')
    return {'oldChinglingToMoraine':a[DUNGEON],'ChinglingToBed':a[BED],'bedToMoraine':q[BED],
            'viaBedExtra':a[BED]+q[BED]-a[DUNGEON],'eastRetreat':len(east)-1,'westRetreat':len(west)-1,
            'oldChinglingStances':len(a0),'oldMoraineStances':len(q0),'newReachableColumns':len({(x,z) for x,y,z in a if (x,z) in tops}),
            'newBed':BED,'newObservationStand':STAND,'oldStarlySurveyStand':OLD_STAND,
            'oldSignedApproachDistances':{str(k):a[k] for k in (OLD_STAND,EAST,WEST)}}
def local(i,p):
    cx,cz=-128+i%32,-64+i//32
    return cx,cz,parse_chunk(payload(p),cx,cz,**OPTS)
def export(parent,mask,catalog,out,codec):
    need(digest(mask.read_bytes())==MASK and digest(catalog.read_bytes())==CAT,'wrong mask or ecology source')
    row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F027')
    need((row['species'],row['realms'],row['approval'])==('Starly',['Articuno'],'agent_reviewed'),'wrong F027 proposal')
    old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['articuno']
    add,tops,roots,flora=shape(old,m);review=check(old,add,tops)
    with ZipFile(parent) as base:
        raw=base.read(REGION);need(digest(raw)==SOURCE,'wrong native region')
        prior=records(raw);cand=dict(prior);bins={}
        for (x,y,z),k in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]='minecraft:'+k
        for i,more in sorted(bins.items()):
            cx,cz=-128+i%32,-64+i//32;before=local(i,prior[i])[2] if i in prior else {}
            need(not before.keys()&more.keys(),'old voxel replaced');cand[i]=encode(chunk_nbt(cx,cz,before|more,persistent_spruce=True,wetland_plants=True))
            need(local(i,cand[i])[2]==before|more,'native packet readback mismatch')
        native=rebuild(raw,cand);need(records(native)==cand,'native record drift');receipt=json.loads(base.read('geometry-receipt.json'))
        regs=receipt['regions'];delta=len(cand)-len(prior)
        regs[REGION]['sha256']=digest(native);regs[REGION]['dry_blocks']+=len(add);regs[REGION]['chunks']+=delta
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=delta;receipt['dry_columns']+=len(tops)
        review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,
            'newPackets':delta,'changedPackets':sorted(bins),'treeCount':len(TREES),'treeBlocks':flora,'materials':dict(Counter(add.values())),
            'species':'F027 Starly L3, review-only','visualApproval':False,'nativePlayer':False,'installed':False})
        receipt['composition']={'moraineShelfLeeWoodland':review}
        with ZipFile(out,'x') as z:
            for n in sorted(regs):zip_item(z,n,native if n==REGION else base.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Moraine Shelf lee woodland geometry review only.\n')
        changed={i:cand[i] for i in bins};blob=rebuild(raw,changed);count=sum(len(local(i,p)[2]) for i,p in changed.items())
        r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(changed),'dry_blocks':count,'regions':{REGION:{'chunks':len(changed),'dry_blocks':count,'sha256':digest(blob)}}}
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet reader fixture.\n')
    need(digest(out.read_bytes())==CANDIDATE and digest(codec.read_bytes())==CODEC,'exact review archive changed')
    return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
    print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
