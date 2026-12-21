"""Reedlock Fen dry floodgate bank: native early Zapdos F062 review, OFF."""
from argparse import ArgumentParser
from collections import Counter,deque,defaultdict
from gzip import decompress
from hashlib import sha256
from math import exp,sin,cos,hypot,dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','qa','wildlife','moltres')]
from dove_gully_native_join import walk,reconstruct
from sparse_world import parse_masks,DRY
from galespine_lee_spall import records,payload,first_hit
from offline_anvil import parse_chunk,chunk_nbt
from stormlee_rainweir import rebuild,encode,zip_item
from zapdos_windfold_grove import tree
PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.2.0.mca';SOURCE='1720f2ee1037248a58862fe2beb3f8ce3a7768ff23bb58d8d381942d9dafe8b6'
CANDIDATE='9b580347b744c28c5c33d4201fe62603a29fb53141564143bec85c927e7947c8'
CODEC='8297ddffcff210c972a4291d3f14d683b2ae7c30cd2c0e48fbb66768e54e45ee'
SPEAROW=(925,70,571);REEDGLASS=(1534,69,672);NORTH=(1205,68,425);SOUTH=(1187,67,460)
BED=(1257,65,460);STAND=(1250,65,456)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
OPTS=dict(persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
# Hand-located raised eastern bank lobes, open towards the existing road.
# No enclosing perimeter hill. A low dry channel threads the old levee
# and broader leafy bank; z slices taper naturally into old terrain.
PROFILE=((410,1215,63),(418,1233,65),(429,1257,67),(438,1278,69),
         (450,1290,70),(460,1295,71),(471,1288,70),(483,1265,67),
         (492,1232,66),(499,1186,64))
# Individual short, spreading wind-bent trees on drained bank, not a pine
# forest copied from Articuno. Small separated shrub groups in their shade.
TREES=((1238,432,7,3,1,0,3,'fork'),(1248,438,8,4,1,-1,3,'flag'),
       (1260,443,6,3,-1,0,2,'fork'),(1271,452,8,4,-1,1,3,'fork'),
       (1269,466,7,3,-1,1,3,'flag'),(1260,473,6,3,0,-1,2,'fork'),
       (1248,477,8,4,1,-1,3,'fork'),(1227,480,6,3,0,1,2,'flag'))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(v):return sha256(v).hexdigest()
def profile(z):
    for (a,lo,h),(b,hi,H) in zip(PROFILE,PROFILE[1:]):
        if a<=z<=b:
            f=(z-a)/(b-a);return round(lo+(hi-lo)*f),h+(H-h)*f
    raise ValueError(z)
def read(parent):
    need(digest(parent.read_bytes())==PARENT,'wrong exact habitat successor')
    w={}
    with ZipFile(parent) as z:
        for n in z.namelist():
            if not n.startswith('region/'):continue
            rx,rz=map(int,n[9:-4].split('.'))
            if not 1<=rx<=3 or not 0<=rz<=1:continue
            raw=z.read(n)
            if n==REGION:need(digest(raw)==SOURCE,'old floodgate region differs')
            for i,p in records(raw).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not 51<=cx<=104 or not 15<=cz<=46:continue
                for (x,y,v),k in parse_chunk(payload(p),cx,cz,**OPTS).items():w[cx*16+x,y,cz*16+v]=k.removeprefix('minecraft:')
    return w
def model(blocks):
    # Actual fern and grass are passable but may never support feet.
    w={p:k for p,k in blocks.items() if k not in ('fern','short_grass')}
    g=defaultdict(set)
    for (x,y,z),k in w.items():
        if k in DRY|{'moss_block'} and all((x,y+i,z) not in w for i in (1,2)):g[x,z].add(y+1)
    return w,g
def shape(old,m):
    tops0={}
    for x,y,z in old:tops0[x,z]=max(y,tops0.get((x,z),-255))
    out={};tops={}
    for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
        edge=max(x for x,Z in tops0 if Z==z and 1100<=x<=1305);y0=tops0[edge,z];far,crest=profile(z)
        for x in range(edge+1,far+1):
            need((x,z) not in tops0 and 1024<=x<1536 and 0<=z<512,'old column or region overlap')
            need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside Zapdos mask')
            d=x-edge
            # The channel is a dry geomorphological depression, no live
            # water. Clay follows its meander and green cover drains into
            # the sheltered gentle outer shelf instead of a ring wall.
            channel=1236+4*sin((z-447)/16.5)
            low=62.7+1.2*sin((z-419)/15)
            rise=(crest-low)*exp(-((x-(far-8))/17)**2)
            cut=2.2*exp(-((x-channel)/4.2)**2)
            f=min(1,d/10);h=round((y0-d*.10)*(1-f)+(low+rise-cut+.65*sin(x/11+z/14))*f)
            radius=hypot(x-BED[0],(z-BED[2])*1.1)
            if radius<=5:h=round((BED[1]-1)*max(0,1-(radius-1)/5)+h*min(1,max(0,(radius-1)/5)))
            if max(abs(x-BED[0]),abs(z-BED[2]))<=1:h=BED[1]-1
            radius=hypot(x-STAND[0],z-STAND[2])
            if radius<=4:h=round((STAND[1]-1)*max(0,1-radius/4)+h*min(1,radius/4))
            tops[x,z]=h
            damp=abs(x-channel)<4.3
            green=sin((x-1245)/14+sin((z-448)/9))+.6*cos((z-462)/8)
            floor='clay' if damp else 'moss_block' if green>.55 else 'tuff' if green>-.85 else 'andesite'
            # A dry, sunlit tuff opening grades into the mossy bramble
            # floor, rather than one flat green carpet around the bed.
            meadow=hypot(x-BED[0],(z-BED[2])*1.15)
            if meadow<=3 and not damp:floor='tuff' if meadow<2.2 else 'moss_block'
            for y in range(max(45,min(54,h-8)),h+1):
                out[x,y,z]=floor if y==h else 'clay' if damp and y>=h-2 else 'tuff' if y>=h-3 else 'stone'
    def put(x,y,z,k):
        need((x,z) in tops and (x,y,z) not in old,'gate/bridge beyond new bank')
        out[x,y,z]=k
    # The actual new crossing approaches the old levee at its lower
    # east lip. We preserve old road and slope, add supported timber
    # treads into an old stone culvert deck with open dry arch beneath.
    for z in (448,449,450,451,452):
        for x in range(1226,1245):
            if (x,z) not in tops:continue
            if x<=1229 or x>=1242:
                target=(65 if x>=1229 else 64)
                h=max(tops[x,z],target)
                for y in range(tops[x,z]+1,h+1):put(x,y,z,'tuff')
                put(x,h,z,'polished_tuff' if z in (449,450,451) else 'andesite');tops[x,z]=h
    # Two stepped masonry arch bands at the outer edges of the deck,
    # real connected supports at both banks; no floating bridge pixels.
    for z in (448,452):
        for x in range(1230,1243):
            soffit=61+min(4,(min(x-1230,1242-x)+1)//2+1)
            for y in range(min(tops[x,z]+1,soffit),66+1):
                if y>=soffit or x<=1231 or x>=1241:
                    put(x,y,z,'stone_bricks' if y==66 or x in (1230,1242) else 'tuff_bricks')
    for z in (449,450,451):
        for x in range(1230,1243):put(x,66,z,'polished_tuff')
    for x in range(1230,1243):
        for z in (448,452):
            if x not in (1232,1240):put(x,67,z,'stone_bricks' if x in (1230,1242,1235,1237) else 'polished_tuff')
    # Ruined low floodgate mechanism. Two battered masonry cheeks
    # carry a proper cross-arch above the dry passage; wall thickness,
    # dark oak axle and the small copper casing read as an engineered
    # structure, not four generic isolated tall pillars.
    for z in (448,452):
        for x in range(1241,1247):
            h=69 if x in (1243,1244,1245) else 68
            for y in range(tops[x,z]+1,h+1):
                put(x,y,z,'stone_bricks' if y in (67,h) or x%3==0 else 'tuff_bricks')
    for x,z in ((1242,447),(1242,453),(1246,447),(1246,453)):
        for y in range(tops[x,z]+1,68):put(x,y,z,'tuff_bricks' if y<67 else 'polished_tuff')
    for x in (1243,1244):
        for z,top in ((448,72),(449,71),(450,72),(451,71),(452,72)):
            if z in (448,452):
                for y in range(69,top+1):put(x,y,z,'stone_bricks')
            elif z in (449,451):
                for y in (70,71):put(x,y,z,'tuff_bricks')
            else:
                put(x,71,z,'polished_tuff');put(x,72,z,'stone_bricks')
        # Raised arch cap and surviving timber winch cradle.
        for z in range(448,453):put(x,72,z,'dark_oak_planks' if z in (449,450,451) else 'polished_tuff')
    for z in (449,450,451):put(1243,73,z,'stripped_spruce_log')
    put(1243,74,450,'copper_block')
    # Actual wetland aging and the old dark winch lintel are curated
    # as coherent material patches, not random masonry noise. Every
    # marked cell already belongs to this new solid structure.
    for x,y,z in ((1242,65,447),(1242,66,447),(1242,65,453),(1242,66,453),
                  (1246,65,447),(1246,66,447),(1246,65,453),(1246,66,453),
                  (1241,65,448),(1241,66,448),(1241,65,452),(1241,66,452),
                  (1230,64,448),(1230,65,448),(1230,64,452),(1230,65,452)):
        if (x,y,z) in out:put(x,y,z,'moss_block')
    for x in (1243,1244):
        for z in (449,450,451):put(x,71,z,'dark_oak_planks')
    for x,z in ((1241,448),(1241,452),(1246,448),(1246,452)):
        put(x,68,z,'andesite')
    # The old shutter timbers hang off one arch wing rather than block
    # the dry underpass. They are weathered noninteractive decoration.
    for x,y,z in ((1231,64,448),(1231,65,448),(1232,65,448),(1232,66,448)):
        put(x,y,z,'spruce_planks')
    # Worn stone tread leads off the dry deck to observation bank;
    # hand-placed protective edges follow the channel not an artificial arena.
    path=((1246,450),(1247,450),(1248,451),(1248,452),(1249,453),(1250,454),(1250,455),(1250,456))
    for x,z in path:
        put(x,tops[x,z],z,'polished_tuff')
    closed={(x,z) for x in range(1224,1253) for z in range(446,454)}
    closed.update((x,z) for x in range(BED[0]-5,BED[0]+6) for z in range(STAND[2]-3,BED[2]+5))
    flora={};rank={}
    def block(x,y,z,k,p):
        need((x,z) in tops and (x,y,z) not in old,'tree beyond new ground')
        if (x,y,z) in out:return
        if p>=rank.get((x,y,z),0):flora[x,y,z]=k;rank[x,y,z]=p
    for p in TREES:
        need(p[:2] in tops and p[:2] not in closed,'tree conflicts with crossing or glade')
        tree(tops,p,block,closed)
    out.update(flora)
    # Moss-covered root nooks beside the dry glade: hand-placed low
    # dense leaf clusters, no random repetition or exposed stump towers.
    # The observer line and the 3×3 bed remain clear.
    for x,z,kind in (
      (1261,459,'root'),(1262,459,'leaf'),(1261,458,'leaf'),(1262,460,'leaf'),
      (1260,462,'leaf'),(1261,462,'leaf'),(1262,463,'leaf'),
      (1254,463,'root'),(1253,463,'leaf'),(1254,464,'leaf'),(1255,464,'leaf'),
      (1261,456,'leaf'),(1262,456,'leaf')):
        h=tops[x,z]
        put(x,h,z,'moss_block');put(x,h+1,z,'spruce_log' if kind=='root' else 'spruce_leaves')
        if kind=='root':put(x,h+2,z,'spruce_leaves')
    # Hand-selected fern bunches on the moist clay edge, grass on drained
    # moss shelf. The proposal does not add new extractable herb stock.
    plants=((1232,439),(1233,440),(1234,441),(1236,443),(1238,445),(1240,455),
            (1237,458),(1236,459),(1242,464),(1244,465),(1246,466),
            (1259,448),(1261,449),(1263,450),(1264,472),(1265,473),(1266,473),
            (1230,476),(1232,477),(1228,475),(1224,474),
            (1254,461),(1255,462),(1257,463),(1258,462),(1263,461),(1262,464),(1261,455),(1256,457))
    for x,z in plants:
        if (x,z) in tops and ((x,z) not in closed or max(abs(x-BED[0]),abs(z-BED[2]))>=3 and z>=BED[2]) and (x,tops[x,z]+1,z) not in out:
            put(x,tops[x,z]+1,z,'fern' if abs(x-1236)<9 else 'short_grass')
    roots={p for p in out if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
    q=deque(roots);seen=set(roots)
    while q:
        p=q.popleft()
        for d in D6:
            a=tuple(v+i for v,i in zip(p,d))
            if a in out and a not in seen:seen.add(a);q.append(a)
    detached=out.keys()-seen
    need(all(out[k]=='spruce_leaves' for k in detached) and len(detached)<=5,'unsupported masonry or terrain '+str(sorted(detached)[:20]))
    for k in detached:del out[k];del flora[k]
    need(seen==out.keys() and bool(roots),'unsupported native terrain')
    return out,tops,len(roots),len(flora)
def check(old,add,tops):
    a0,g0=model(old);w,g=model(old|add)
    _,d0=walk(a0,g0,SPEAROW);_,q0=walk(a0,g0,REEDGLASS)
    _,d=walk(w,g,SPEAROW);_,q=walk(w,g,REEDGLASS)
    need(d0[REEDGLASS]==d[REEDGLASS]==1542,'old direct campaign route changed')
    need(all(d.get(k)==v for k,v in d0.items()) and all(q.get(k)==v for k,v in q0.items()),'old reachable stance shortened or blocked')
    need(500<=d[BED]<=850 and 800<=q[BED]<=1250,'new L3 habitat does not fill intended gap')
    need(all((x,BED[1],z) in d and w.get((x,BED[1]-1,z)) in DRY|{'moss_block'} and all((x,BED[1]+i,z) not in w for i in range(3)) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)),'bed is not dry and clear')
    need(STAND in d and first_hit(w,(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5),(BED[0]+.5,BED[1]+.67,BED[2]+.5)) is None,'bed lacks real witness')
    avoid={p for p in d if dist(p,BED)<=4}
    p,h=walk(w,g,STAND,avoid);a=reconstruct(p,NORTH)
    p,h=walk(w,g,STAND,avoid|set(a[1:]));b=reconstruct(p,SOUTH)
    need(len(a)<130 and len(b)<130 and not set(a[1:])&set(b[1:]),'independent dry retreats missing')
    _,n=walk(w,g,NORTH,avoid|set(b[1:]));_,s=walk(w,g,SOUTH,avoid|set(a[1:]))
    need(n.get(STAND)==len(a)-1 and s.get(STAND)==len(b)-1,'return lanes not reciprocal')
    _,bridge=walk(w,g,STAND)
    need(bridge.get((1236,67,450)) is not None and bridge.get((1236,63,449)) is not None,'missing real deck or dry channel under arch')
    p,across=walk(w,g,(1226,65,450));route=reconstruct(p,(1245,65,450))
    expected=[(x,65 if x<=1228 or x==1245 else 66 if x in (1229,1243,1244) else 67,450) for x in range(1226,1246)]
    need(route==expected and across[(1245,65,450)]==19,'old-bank approach cannot actually walk directly across deck')
    p,under=walk(w,g,(1236,63,447));need(under[(1236,63,453)]==6 and reconstruct(p,(1236,63,453))==[(1236,63,z) for z in range(447,454)],'dry arch underpass is not directly traversable')
    for f in (NORTH,SOUTH,(1227,63,440)):
        need(first_hit(w,(f[0]+.5,f[1]+1.62,f[2]+.5),(1243.5,74.5,450.5))==(1243,74,450),'old signed road cannot see intended gate mechanism')
    return {'directSpearowToReedglass':d[REEDGLASS],'SpearowToBed':d[BED],'bedToReedglass':q[BED],
            'viaBedExtra':d[BED]+q[BED]-d[REEDGLASS],'northRetreat':len(a)-1,'southRetreat':len(b)-1,
            'oldSpearowStances':len(d0),'oldReedglassStances':len(q0),'newReachableColumns':len({(x,z) for x,y,z in d if (x,z) in tops}),
            'newBed':BED,'newObservationStand':STAND,'bridgeCenterFeet':bridge.get((1236,67,450)),
            'oldRoadAnchorDistances':{str(k):d[k] for k in (NORTH,SOUTH)}}
def local(i,p):
    cx,cz=64+i%32,i//32
    return cx,cz,parse_chunk(payload(p),cx,cz,**OPTS)
def export(parent,mask,catalog,out,codec):
    need(digest(mask.read_bytes())==MASK and digest(catalog.read_bytes())==CAT,'wrong exact inputs')
    row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F062')
    need((row['species'],row['realms'],row['approval'])==('Weedle',['Zapdos'],'agent_reviewed'),'wrong ecology candidate')
    old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos'];add,tops,roots,flora=shape(old,m);review=check(old,add,tops)
    with ZipFile(parent) as base:
        raw=base.read(REGION);need(digest(raw)==SOURCE,'wrong parent native region')
        prior=records(raw);cand=dict(prior);bins={}
        for (x,y,z),k in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]='minecraft:'+k
        for i,more in sorted(bins.items()):
            cx,cz=64+i%32,i//32;before=local(i,prior[i])[2] if i in prior else {}
            need(not before.keys()&more.keys(),'old voxel replaced');cand[i]=encode(chunk_nbt(cx,cz,before|more,persistent_spruce=True,wetland_plants=True))
            need(local(i,cand[i])[2]==before|more,'native packet readback changed')
        native=rebuild(raw,cand);need(records(native)==cand,'native record drift')
        receipt=json.loads(base.read('geometry-receipt.json'));regs=receipt['regions'];delta=len(cand)-len(prior)
        regs[REGION]['sha256']=digest(native);regs[REGION]['dry_blocks']+=len(add);regs[REGION]['chunks']+=delta
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=delta
        if 'dry_columns' in receipt:receipt['dry_columns']+=len(tops)
        review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,
            'newPackets':delta,'changedPackets':sorted(bins),'treeCount':len(TREES),'treeBlocks':flora,'materials':dict(Counter(add.values())),
            'species':'F062 Weedle L3, review-only','installed':False,'nativePlayer':False,'visualApproval':False})
        previous=receipt.setdefault('composition',{})
        need(isinstance(previous,dict) and 'reedlockFenFloodgateBank' not in previous,'unexpected existing review receipt')
        previous['reedlockFenFloodgateBank']=review
        with ZipFile(out,'x') as z:
            for n in sorted(regs):zip_item(z,n,native if n==REGION else base.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Reedlock Fen floodgate bank review only.\n')
        changed={i:cand[i] for i in bins};blob=rebuild(raw,changed);count=sum(len(local(i,p)[2]) for i,p in changed.items())
        r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(changed),'dry_blocks':count,'regions':{REGION:{'chunks':len(changed),'dry_blocks':count,'sha256':digest(blob)}}}
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet reader fixture.\n')
    need(digest(out.read_bytes())==CANDIDATE and digest(codec.read_bytes())==CODEC,'native archive pin changed')
    return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
    print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
