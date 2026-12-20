"""One inert Psyduck L3 terrain proposal on the exact early Zapdos route."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from math import exp,floor,sin,sqrt
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'qa').is_dir():sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'continental'),str(ROOT/'platform')]
from compare_landscape_routes import ADJ,OFF,feet_masks,distances
from compose_landscape_review import h,zip_item
from fulgar_floodplain_reach import write_region
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk
from sparse_world import parse_masks

PARENT='bed78e7a9ccd2d4cafb18865d7a23aebcf5e8800fffd898477a6069b4099da8a'
REG='region/r.2.0.mca'
OLD_REGION='c5477ca94afef49c360053c0c77159ece0f74888a384d991969926d5d1ce2f89'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
SPEAR=(925,70,571)
SLUICE=(1534,69,672)
TIE=(1296,69,298)
BED=(1315,344)
LOOK=(1305,337)
WIDTH=((306,1291,1307),(315,1288,1316),(326,1286,1326),(337,1288,1343),
       (350,1295,1354),(363,1300,1355),(377,1306,1349),(389,1315,1344),(400,1325,1339),(405,1330,1336))
TREES=((1295,328,4),(1300,331,4),(1313,329,5),(1325,338,4),(1336,345,6),(1341,351,5),
       (1337,360,4),(1343,363,5),(1338,371,5),(1331,379,4),(1321,382,4),(1315,372,4))
PLANTS={'short_grass','fern'}


def need(ok,reason):
    if not ok:raise ValueError(reason)


def neighbors(p):
    x,z=p
    for dx,dz in ADJ:yield x+dx,z+dz


def local(packets,chunks):
    ans={}
    for cx,cz in sorted(chunks):
        key=chunk_key(cx,cz)
        if key not in packets:continue
        for (x,y,z),m in parse_chunk(payload(packets[key]),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'}).items():
            ans[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return ans


def top(vox):
    d={}
    for (x,y,z),m in vox.items():
        if m not in PLANTS:d[x,z]=max(y,d.get((x,z),-65))
    return d


def dims():
    return {(x//16,z//16) for z in range(276,426) for x in range(1252,1367)}


def envelope(old,mask):
    area=set()
    for (za,xl,xr),(zb,yl,yr) in zip(WIDTH,WIDTH[1:]):
        for z in range(za,zb):
            span=(z-za)/(zb-za)
            lo=round(xl+(yl-xl)*span+1.9*sin(z/4.0))
            hi=round(xr+(yr-xr)*span+1.1*sin(z/5.3))
            for x in range(lo,hi+1):
                if (x,z) in old:continue
                bit=mask.get((x//16,z//16),(0,)*16)[z%16]
                need(bit&(1<<(x%16)),'landform leaves pinned Zapdos reserve')
                area.add((x,z))
    need(3100<len(area)<6600,'unexpected seasonal bank footprint')
    pos=min(area);visited={pos};q=deque([pos])
    while q:
        for p in neighbors(q.popleft()):
            if p in area and p not in visited:visited.add(p);q.append(p)
    need(visited==area,'bank becomes multiple disconnected pieces')
    return area


def heights(area,old):
    boundary={}
    for p in sorted(area):
        ys=sorted(old[q] for q in neighbors(p) if q in old)
        if ys:boundary[p]=ys[len(ys)//2],0
    need(boundary,'habitat is detached from old road')
    walk=deque(boundary)
    while walk:
        p=walk.popleft();y,d=boundary[p]
        if d>=12:continue
        for q in neighbors(p):
            if q in area and q not in boundary:
                boundary[q]=y,d+1;walk.append(q)
    d={}
    for x,z in sorted(area):
        channel=1314+.21*(z-346)+4.2*sin((z-337)/9.5)
        steep=4.9*exp(-((x-(1297+.24*(z-333)))/7.3)**2-((z-337)/21)**2)
        lee=7.2*exp(-((x-(1341+.07*(z-353)))/10)**2-((z-355)/27)**2)
        toe=3.7*exp(-((x-1320)/12)**2-((z-382)/13)**2)
        dry=62.6 + steep + lee + toe - 2.5*exp(-((x-channel)/9.5)**2)
        dry+=.8*sin((x+z*.45)/6)+.56*sin((z-x*.3)/8)
        if (x,z) in boundary:
            y,k=boundary[x,z];a=min(1,k/12);a=a*a*(3-2*a);dry=(1-a)*y+a*dry
        # Sink the mud stance into the existing low swale instead of
        # raising a square testing slab above its surroundings.
        lobe=((x-1315+.13*(z-344))/7.0)**2+((z-345)/8.5)**2
        if lobe<1:
            a=(1-lobe)**1.5
            dry=dry*(1-a)+60*a
        if abs(x-BED[0])<=1 and abs(z-BED[1])<=1:dry=60
        if (x,z)==LOOK:dry=64
        d[x,z]=round(dry)
    return d


def author(existing,mask):
    old=top(existing);area=envelope(old,mask);H=heights(area,old)
    new={};mats=Counter()
    for (x,z),y in H.items():
        channel=1314+.21*(z-346)+4.2*sin((z-337)/9.5)
        sinu=abs(x-channel)
        ripple=sin(x/7+z/11)+.43*sin(x/4-z/8)
        wet=323<z<378 and sinu<9+1.6*sin(z/7)
        lobe=((x-1315+.13*(z-344))/(6.6+.7*sin(z/5)))**2+((z-345)/8.8)**2
        apron=abs(x-BED[0])<=1 and abs(z-BED[1])<=1 or lobe<.74
        grade=max(abs(H.get(q,old.get(q,y))-y) for q in neighbors((x,z)))
        if apron or (wet and ripple>.09):mat='clay'
        elif grade>=2 and ripple>.48:mat='basalt'
        elif (wet or (sinu<18 and z>325)) and ripple<.37:mat='moss_block'
        elif y>=67 and ripple>.3:mat='andesite'
        else:mat='tuff'
        mats[mat]+=1
        depth=15+max(0,min(6,(y-62)//2))
        for dy in range(depth):
            new[x,y-dy,z]=mat if dy==0 else 'tuff' if dy<4 else 'andesite'
        if mat in ('moss_block','tuff') and grade<=1 and abs(z-BED[1])+abs(x-BED[0])>5:
            if (x*19+z*31+x*z)%29<4:new[x,y+1,z]='fern' if sinu<15 else 'short_grass'
    for i,(x,z,h) in enumerate(TREES):
        y=H[x,z]
        for dy in range(1,h):new[x,y+dy,z]='spruce_log'
        for dy in range(2,h+1):
            radius=0 if dy==h else 1 if dy>=h-1 else 2
            for dx in range(-radius,radius+1):
                for dz in range(-radius,radius+1):
                    p=x+dx,y+dy,z+dz
                    if abs(dx)+abs(dz)>radius+1 or p[::2] not in H or p in new:continue
                    new[p]='spruce_leaves'
    need(not any(p[::2] in old for p in new),'old occupied column touched')
    return new,H,mats


def support(vox):
    b={}
    for (x,y,z),m in vox.items():
        if m not in PLANTS:b[x,z]=b.get((x,z),0)|(1<<(y+OFF))
    return b,feet_masks(b)


def ray(vox,feet,bed):
    eye=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    target=(bed[0]+.5,bed[1]+.42,bed[2]+.5)
    v=tuple(t-o for t,o in zip(target,eye))
    a=[floor(o) for o in eye];sgn=[1 if d>0 else -1 for d in v]
    dt=[abs(1/u) if u else float('inf') for u in v]
    t=[(b+(s>0)-o)/d if d else float('inf') for b,s,o,d in zip(a,sgn,eye,v)]
    for _ in range(136):
        if vox.get(tuple(a),'air') not in PLANTS|{'air'}:return False
        n=min(range(3),key=t.__getitem__)
        if t[n]>1:return True
        a[n]+=sgn[n];t[n]+=dt[n]
    return False


def creature_witness(vox,H):
    bed=(BED[0],H[BED]+1,BED[1]);look=(LOOK[0],H[LOOK]+1,LOOK[1])
    pads=[(bed[0]+a,bed[1],bed[2]+b) for a in (-1,0,1) for b in (-1,0,1)]
    need(all(vox.get((x,y-1,z))=='clay' and all((x,y+d,z) not in vox for d in (0,1,2))
             for x,y,z in pads),'clay bed footprint or body clearance differs')
    need(ray(vox,look,bed),'grounded observation is blocked')
    b,f=support(vox)
    target={(x,y+1,z) for (x,z),y in H.items() if 1290<=x<=1310 and 314<=z<=331
            and f.get((x,z),0)&(1<<((y+1)+OFF))}
    from_e,_=distances(b,f,look,target)
    retreats=[(n,p) for p,n in from_e.items() if 8<=n<=24 and not ray(vox,p,bed)]
    need(retreats,'no short covered withdrawal on the dry bank')
    n,q=min(retreats)
    d,_=distances(b,f,q,{look,TIE})
    need(d[look]==n,'withdrawal is one-way')
    return bed,look,q,n,d[TIE]


def build(parent,mask_path,catalog,out):
    need(h(parent.read_bytes())==PARENT and h(mask_path.read_bytes())==MASK and h(catalog.read_bytes())==CAT,'exact early terrain, mask, and catalogue required')
    row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F005')
    need((row['species'],row['types'],row['approval'])==('Psyduck',['Water'],'user_approved') and 'Zapdos' in row['realms'],
         'wrong candidate or unapproved Zapdos species')
    mask=parse_masks(json.loads(decompress(mask_path.read_bytes())))['zapdos']
    with ZipFile(parent) as a:
        raw=a.read(REG);need(h(raw)==OLD_REGION,'wrong exact early-road native region')
        p=records(raw);old=local(p,dims());new,H,mats=author(old,mask)
        rev=write_region(raw,new);q=records(rev);after=local(q,dims())
        need(after==old|new,'native dry readback differs')
        touched={chunk_key(x//16,z//16) for x,z in H}
        need(all(q.get(k)==v for k,v in p.items() if k not in touched),'unexpected packet change outside rooted bank')
        bed,look,retreat,n,k=creature_witness(after,H)
        receipt=json.loads(a.read('geometry-receipt.json'));r=receipt['regions']
        need(len(r)==55 and set(a.namelist())==set(r)|{'geometry-receipt.json','README.txt'},'unexpected input regions')
        receipt['terrain_chunks']+=len(q)-len(p);receipt['dry_blocks']+=len(new)
        r[REG]={'chunks':len(q),'dry_blocks':r[REG]['dry_blocks']+len(new),'sha256':h(rev)}
        receipt['composition']={'parentFourAccesses':PARENT,'region':REG,'occupiedPriorColumnsChanged':0,'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for name in sorted(r):
                page=rev if name==REG else a.read(name)
                need(h(page)==r[name]['sha256'],'wrong inherited archive member '+name)
                zip_item(z,name,page)
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode())
            zip_item(z,'README.txt',b'Rushwater seasonal-backswale geometry only. No entity or resource provider.')
    return {'parent':PARENT,'archive':h(out.read_bytes()),'catalog':CAT,'region':REG,'oldRegion':OLD_REGION,'newRegion':h(rev),
            'unchangedRegions':54,'oldOccupiedColumnsChanged':0,'newColumns':len(H),'newVoxels':len(new),'touchChunks':len(touched),
            'nativeChunks':receipt['terrain_chunks'],'dryBlocks':receipt['dry_blocks'],'floorMaterials':dict(mats),
            'realm':'Zapdos','family':'F005','speciesProposal':'Psyduck','proposedLevel':3,
            'bedFeet':bed,'lookFeet':look,'signedOldTie':TIE,'withdrawalFeet':retreat,'dryWithdrawalBothWays':n,
            'withdrawalToOldTieEdges':k,'bedClayFootprint':9,'bodyAirCells':27,'visibleEyeDistance':round(sqrt((look[0]-bed[0])**2+(look[1]-bed[1]+1.20)**2+(look[2]-bed[2])**2),3),
            'occupiedBed':False,'fluidsPlaced':False,'resourceNodesPlaced':False,'spawnEnabled':False,
            'runtimeVerified':False,'visualApproval':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','mask-path','catalog','out'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
