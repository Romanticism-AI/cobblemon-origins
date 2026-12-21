"""Re-author the early Reedlock Fen bank on the exact final reviewed map (OFF)."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from math import exp,sin,cos,hypot,dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','qa','wildlife','moltres')]
from reedlock_fen_floodgate_bank import model,walk,reconstruct,local,REGION,OPTS
from sparse_world import parse_masks
from galespine_lee_spall import records,payload,first_hit
from offline_anvil import parse_chunk,chunk_nbt
from stormlee_rainweir import rebuild,encode,zip_item
from zapdos_windfold_grove import tree
PARENT='bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c'
SOURCE='3c9256cee7c9b37db28e98d88ef6196abb59f7b35d2f8343575a05679a2ddc7d'
CANDIDATE='24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9'
CODEC='9045c44eafb3ae9d513bf95d7ce5e89783c330f42b3996d38760f6c306cb5307'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
SPEAROW=(925,70,571);REEDGLASS=(1534,69,672)
NORTH=(1214,64,460);SOUTH=(1189,64,482)
ROAD_N=(1187,67,460);ROAD_S=(1171,67,480)
BED=(1247,63,478);STAND=(1241,64,474)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
# Exact final north bank stops around z449. The new shelf fans to south
# and east under the pre-existing steep lip, with no new shortcut into
# the already approved north plateau. Two dry ramp landings connect to
# actual old reachable feet at z460 and z482. These are explicit shapes
# re-authored to the later terrain, not a sliced copy of the sibling.
PROFILE=((450,1249,62),(454,1262,63),(460,1280,65),(467,1290,66),
         (475,1285,65),(481,1268,65),(487,1245,64),(494,1213,63),(500,1184,62))
TREES=((1248,455,7,3,1,0,3,'fork'),(1261,461,8,4,-1,0,3,'flag'),
       (1271,468,6,3,-1,1,2,'fork'),(1259,480,7,3,-1,-1,3,'fork'),
       (1243,484,8,3,1,-1,3,'flag'),(1233,484,6,3,1,1,2,'fork'),
       (1219,486,7,3,-1,0,3,'flag'))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(v):return sha256(v).hexdigest()
def profile(z):
    for (a,lo,h),(b,hi,H) in zip(PROFILE,PROFILE[1:]):
        if a<=z<=b:
            f=(z-a)/(b-a);return round(lo+(hi-lo)*f),h+(H-h)*f
    raise ValueError(z)
def read(parent):
    need(digest(parent.read_bytes())==PARENT,'wrong exact late parent')
    w={}
    with ZipFile(parent) as z:
        for n in z.namelist():
            if not n.startswith('region/'):continue
            rx,rz=map(int,n[9:-4].split('.'))
            if not 1<=rx<=3 or not 0<=rz<=1:continue
            raw=z.read(n)
            if n==REGION:need(digest(raw)==SOURCE,'wrong exact final west floodplain region')
            for i,p in records(raw).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not 51<=cx<=104 or not 15<=cz<=46:continue
                for (x,y,v),k in parse_chunk(payload(p),cx,cz,**OPTS).items():w[cx*16+x,y,cz*16+v]=k.removeprefix('minecraft:')
    return w
def shape(old,m):
    h0={}
    for x,y,z in old:h0[x,z]=max(y,h0.get((x,z),-255))
    out={};tops={}
    for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
        edge=max(x for x,Z in h0 if Z==z and 1100<=x<=1305);y0=h0[edge,z]
        far,crest=profile(z)
        for x in range(edge+1,far+1):
            need((x,z) not in h0 and 1024<=x<1536 and 0<=z<512,'new shelf overlaps old region')
            need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'new shelf outside Zapdos territory')
            d=x-edge
            # Low channel floor with broad dry flats and an open downstream
            # meadow. Outer ridge is low and varied, not a closed bowl.
            channel=1228+3*sin((z-468)/12.0);wet=abs(x-channel)<4.5
            plain=61+.8*sin((z-455)/12)+.6*cos((x-1240)/18)
            h=round(plain+max(0,crest-plain)*exp(-((x-(far-8))/17)**2)-2.8*exp(-((x-channel)/4.0)**2))
            # Geologically abrupt old eroded levee lip is preserved;
            # the naturally lower scour cannot create a new old-route
            # shortcut. Two authored stone-grade landing ramps alone
            # climb to the exact existing shore edge.
            if d<=4:
                if 459<=z<=461 or 481<=z<=483:
                    grade=63-max(0,d-1)
                    h=min(63,grade) if d<=4 else h
                else:
                    h=min(h,y0-3+max(0,d-2)//2)
            if z<=451 and (x,z-1) in h0:h=min(h,h0[x,z-1]-3)
            r=hypot(x-BED[0],(z-BED[2])*1.14)
            if r<=5:h=round((BED[1]-1)*max(0,1-(r-1)/5)+h*min(1,max(0,(r-1)/5)))
            if max(abs(x-BED[0]),abs(z-BED[2]))<=1:h=BED[1]-1
            r=hypot(x-STAND[0],z-STAND[2])
            if r<=4:h=round((STAND[1]-1)*max(0,1-r/4)+h*min(1,r/4))
            tops[x,z]=h
            green=sin((x-1247)/11+sin((z-475)/9))+.65*cos((z-468)/12)
            meadow=hypot(x-BED[0],(z-BED[2])*1.1)
            k='clay' if wet else 'moss_block' if green>.25 else 'tuff' if green>-.7 else 'andesite'
            if meadow<=3 and not wet:k='tuff' if meadow<2.1 else 'moss_block'
            for y in range(max(44,min(52,h-8)),h+1):
                out[x,y,z]=k if y==h else 'clay' if wet and y>=h-2 else 'tuff' if y>=h-3 else 'stone'
    def put(x,y,z,k):
        need((x,z) in tops and (x,y,z) not in old,'bridge or flora conflicts with preserved terrain')
        out[x,y,z]=k
    # Hand-laid trail along the lower newly authored bank. Short tuff
    # treads gently drop from the old north and south terrain; neither
    # uses an arbitrary new teleporter or old road overwrite.
    for z in (459,460,461,481,482,483):
        edge=max(x for x,Z in h0 if Z==z and 1100<=x<=1305)
        for d in range(1,5):
            x=edge+d
            if (x,z) in tops:put(x,tops[x,z],z,'polished_tuff')
    # Floodgate crossing is now at z467–471 within the actual unbuilt
    # southern shelf. Approach and exit form graded stone treads.
    for z in range(467,472):
        for x in range(1220,1240):
            if x<1223 or x>=1236:
                target=61 if x in (1220,1239) else 62 if x in (1221,1238) else 63
                for y in range(tops[x,z]+1,max(tops[x,z],target)+1):put(x,y,z,'tuff')
                put(x,max(tops[x,z],target),z,'polished_tuff');tops[x,z]=max(tops[x,z],target)
    # True masonry arch: side ribs, low depressed clay bed under an
    # intact deck. No hydrology enabled; the dry underpass has headroom.
    for z in (467,471):
        for x in range(1223,1237):
            soffit=58+min(5,(min(x-1223,1236-x)+1)//2+2)
            for y in range(min(tops[x,z]+1,soffit),64+1):
                if y>=soffit or x<=1224 or x>=1235:
                    put(x,y,z,'stone_bricks' if y==64 or x in (1223,1236) else 'tuff_bricks')
    for z in (468,469,470):
        for x in range(1223,1237):put(x,64,z,'polished_tuff')
    for x in range(1223,1237):
        for z in (467,471):
            if x not in (1225,1234):put(x,65,z,'stone_bricks' if x in (1223,1236,1228,1231) else 'polished_tuff')
    # Broader early medieval floodgate mechanism, with two battered
    # stone cheeks attached to the eastern deck abutment and one solid
    # arch-headed timber winch frame. It is not an active dungeon gate.
    for z in (467,471):
        for x in range(1235,1241):
            h=67 if x in (1237,1238,1239) else 66
            for y in range(tops[x,z]+1,h+1):put(x,y,z,'stone_bricks' if y in (65,h) else 'tuff_bricks')
    for x,z in ((1236,466),(1236,472),(1240,466),(1240,472)):
        for y in range(tops[x,z]+1,66):put(x,y,z,'moss_block' if y<64 else 'polished_tuff')
    for x in (1237,1238):
        for z,top in ((467,70),(468,69),(469,70),(470,69),(471,70)):
            if z in (467,471):
                for y in range(67,top+1):put(x,y,z,'stone_bricks')
            elif z in (468,470):
                for y in (68,69):put(x,y,z,'tuff_bricks')
            else:put(x,69,z,'dark_oak_planks');put(x,70,z,'stone_bricks')
        for z in range(467,472):put(x,70,z,'dark_oak_planks' if z in (468,469,470) else 'polished_tuff')
    for z in (468,469,470):put(1237,71,z,'stripped_spruce_log')
    put(1237,72,469,'copper_block')
    for x,y,z in ((1224,61,467),(1224,62,467),(1225,62,467),(1225,63,467)):put(x,y,z,'spruce_planks')
    # Dry approach and optional habitat tread, no artifact arena.
    for x,z in ((1240,469),(1241,470),(1241,471),(1241,472),(1241,473),(1241,474)):
        put(x,tops[x,z],z,'polished_tuff')
    closed={(x,z) for x in range(1219,1243) for z in range(465,474)}
    closed.update((x,z) for x in range(BED[0]-5,BED[0]+6) for z in range(STAND[2]-3,BED[2]+5))
    flora={};rank={}
    def block(x,y,z,k,p):
        need((x,z) in tops and (x,y,z) not in old,'canopy conflicts with preserved bank '+str((x,y,z)))
        if (x,y,z) in out:return
        if p>=rank.get((x,y,z),0):flora[x,y,z]=k;rank[x,y,z]=p
    for p in TREES:
        need(p[:2] in tops and p[:2] not in closed,'tree conflicts with bridge, old shelf or bed')
        tree(tops,p,block,closed)
    out.update(flora)
    # Low irregular bramble/root stools are manually sited on the dry
    # Weedle habitat edge; the pale center and observation ray are clear.
    for x,z,root in ((1251,478,True),(1252,478,False),(1251,477,False),(1252,479,False),
                     (1250,481,False),(1251,481,False),(1244,481,True),(1243,481,False),(1244,482,False),(1245,482,False)):
        h=tops[x,z];put(x,h,z,'moss_block');put(x,h+1,z,'spruce_log' if root else 'spruce_leaves')
        if root:put(x,h+2,z,'spruce_leaves')
    for x,z in ((1225,457),(1226,458),(1227,459),(1229,461),(1231,476),(1230,477),(1229,478),
                (1244,480),(1246,481),(1249,480),(1253,478),(1252,482),(1261,474),(1263,475),(1219,480)):
        if (x,z) in tops and (x,tops[x,z]+1,z) not in out:put(x,tops[x,z]+1,z,'fern' if abs(x-1228)<8 else 'short_grass')
    roots={p for p in out if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
    q=deque(roots);seen=set(roots)
    while q:
        p=q.popleft()
        for d in D6:
            a=tuple(v+i for v,i in zip(p,d))
            if a in out and a not in seen:seen.add(a);q.append(a)
    detached=out.keys()-seen
    need(all(out[k]=='spruce_leaves' for k in detached) and len(detached)<=5,'unsupported structure '+str(sorted(detached)[:12]))
    for k in detached:del out[k];del flora[k]
    need(seen==out.keys() and bool(roots),'unrooted native geometry')
    return out,tops,len(roots),len(flora)
def check(old,add,tops):
    a0,g0=model(old);w,g=model(old|add)
    _,d0=walk(a0,g0,SPEAROW);_,q0=walk(a0,g0,REEDGLASS)
    _,d=walk(w,g,SPEAROW);_,q=walk(w,g,REEDGLASS)
    need(d0[REEDGLASS]==d[REEDGLASS]==1542,'old direct campaign route changed')
    need(all(d.get(k)==v for k,v in d0.items()) and all(q.get(k)==v for k,v in q0.items()),'prior reachable stance shortened/blocked '+str([(k,v,d.get(k)) for k,v in d0.items() if d.get(k)!=v][:8]))
    need(500<=d[BED]<=850 and 800<=q[BED]<=1250,'new habitat no longer in intended gap')
    need(all((x,BED[1],z) in d and all((x,BED[1]+i,z) not in w for i in range(3)) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)),'bed not clear and reachable')
    need(STAND in d and first_hit(w,(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5),(BED[0]+.5,BED[1]+.67,BED[2]+.5)) is None,'habitat sightline blocked')
    avoid={p for p in d if dist(p,BED)<=4}
    p,h=walk(w,g,STAND,avoid);a=reconstruct(p,NORTH)
    p,h=walk(w,g,STAND,avoid|set(a[1:]));b=reconstruct(p,SOUTH)
    need(len(a)<130 and len(b)<130 and not set(a[1:])&set(b[1:]),'new independent escapes missing')
    _,n=walk(w,g,NORTH,avoid|set(b[1:]));_,s=walk(w,g,SOUTH,avoid|set(a[1:]));need(n.get(STAND)==len(a)-1 and s.get(STAND)==len(b)-1,'escape lanes not reciprocal')
    _,bridge=walk(w,g,STAND)
    need(bridge.get((1230,65,469)) is not None,'actual new bridge deck not reachable')
    p,over=walk(w,g,(1220,63,469));expected=[(x,63 if x<=1221 or x>=1238 else 64 if x in (1222,1237) else 65,469) for x in range(1220,1241)]
    need(over[(1240,63,469)]==20 and reconstruct(p,(1240,63,469))==expected,'the actual bridge approaches do not connect directly')
    p,under=walk(w,g,(1230,61,466));need(under[(1230,61,472)]==6 and reconstruct(p,(1230,61,472))==[(1230,61,z) for z in range(466,473)],'dry underpass not truly connected')
    for f in (ROAD_S,NORTH,SOUTH):
        need(first_hit(w,(f[0]+.5,f[1]+1.62,f[2]+.5),(1237.5,72.5,469.5))==(1237,72,469),'revised gate mechanism cannot be seen from real approach')
    return {'directSpearowToReedglass':d[REEDGLASS],'SpearowToBed':d[BED],'bedToReedglass':q[BED],'viaBedExtra':d[BED]+q[BED]-d[REEDGLASS],
            'northRetreat':len(a)-1,'southRetreat':len(b)-1,'oldStancesFromSpearow':len(d0),'oldStancesFromReedglass':len(q0),
            'newReachableColumns':len({(x,z) for x,y,z in d if (x,z) in tops}),'newBed':BED,'newObservationStand':STAND,'bridgeCenterSteps':bridge[(1230,65,469)]}
def export(parent,mask,catalog,out,codec):
    need(digest(mask.read_bytes())==MASK and digest(catalog.read_bytes())==CAT,'wrong mask/catalog')
    row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F062')
    need((row['species'],row['realms'],row['approval'])==('Weedle',['Zapdos'],'agent_reviewed'),'wrong ecology candidate')
    old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos'];add,tops,roots,flora=shape(old,m);review=check(old,add,tops)
    with ZipFile(parent) as base:
        raw=base.read(REGION);need(digest(raw)==SOURCE,'wrong final native region')
        prior=records(raw);cand=dict(prior);bins={}
        for (x,y,z),k in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]='minecraft:'+k
        for i,more in sorted(bins.items()):
            cx,cz=64+i%32,i//32;before=local(i,prior[i])[2] if i in prior else {}
            need(not before.keys()&more.keys(),'prior reviewed voxel replaced')
            if i in prior:need(chunk_nbt(cx,cz,before,persistent_spruce=True,wetland_plants=True)==payload(prior[i]),'prior native metadata cannot be faithfully reserialized')
            cand[i]=encode(chunk_nbt(cx,cz,before|more,persistent_spruce=True,wetland_plants=True))
            need(local(i,cand[i])[2]==before|more,'native packet readback changed')
        native=rebuild(raw,cand);need(records(native)==cand,'native record mismatch')
        receipt=json.loads(base.read('geometry-receipt.json'));regs=receipt['regions'];delta=len(cand)-len(prior)
        regs[REGION]['sha256']=digest(native);regs[REGION]['dry_blocks']+=len(add);regs[REGION]['chunks']+=delta
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=delta
        review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,'changedPackets':sorted(bins),'newPackets':delta,'treeBlocks':flora,'treeCount':len(TREES),
                      'materials':dict(Counter(add.values())),'species':'F062 Weedle L3 review only','installed':False,'visualApproval':False,'nativePlayer':False})
        prior_receipt=receipt.setdefault('composition',{});need('reedlockFenFinalBank' not in prior_receipt,'duplicate review');prior_receipt['reedlockFenFinalBank']=review
        with ZipFile(out,'x') as z:
            for n in sorted(regs):zip_item(z,n,native if n==REGION else base.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Reedlock Fen revised final reviewed bank, no runtime.\n')
        changed={i:cand[i] for i in bins};blob=rebuild(raw,changed);count=sum(len(local(i,p)[2]) for i,p in changed.items())
        r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(changed),'dry_blocks':count,'regions':{REGION:{'chunks':len(changed),'dry_blocks':count,'sha256':digest(blob)}}}
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet codec fixture.\n')
    need(digest(out.read_bytes())==CANDIDATE and digest(codec.read_bytes())==CODEC,'exact final review archive changed')
    return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
