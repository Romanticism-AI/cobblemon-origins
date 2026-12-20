"""Offline Zapdos lee catchment on the exact extended broad comparison."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from gzip import decompress
from hashlib import sha256
import json
from math import cos, exp, sin
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'continental'),str(ROOT/'platform')]
from compose_landscape_review import REGION, decoded, zip_item
from fulgar_floodplain_reach import write_region
from sparse_world import parse_masks

PARENT='46eb862fe1d49961944d3a7fad944d9139a51bd64da01fae2e6be5a9cddc6a95'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REG='region/r.4.-1.mca'
# Hand-keyed ridge contour in the lee, irregular inlets between fingers.
BANDS=((-423,2207,2256),(-412,2168,2337),(-396,2138,2389),(-371,2119,2438),
       (-346,2107,2444),(-321,2117,2450),(-292,2132,2459),(-263,2138,2469),
       (-238,2124,2475),(-214,2117,2482),(-186,2139,2489),(-159,2160,2490),
       (-134,2196,2478),(-116,2251,2417),(-104,2301,2349))
D4=((-1,0),(1,0),(0,-1),(0,1))
MOUTHS=((2428,-328),(2468,-174))


def h(data):return sha256(data).hexdigest()


def require(ok, reason):
    if not ok:raise ValueError(reason)


def neighbors(p):
    x,z=p
    for dx,dz in D4:yield x+dx,z+dz


def top(voxels):
    floor={}
    for x,y,z in voxels:floor[x,z]=max(y,floor.get((x,z),-65))
    return floor


def owned(mask,x,z):
    return bool(mask.get((x//16,z//16),(0,)*16)[z%16] & (1<<(x%16)))


def envelope(old,mask):
    target=set()
    for (za,xa,ra),(zb,xb,rb) in zip(BANDS,BANDS[1:]):
        for z in range(za,zb):
            a=(z-za)/(zb-za)
            left=round(xa+(xb-xa)*a+4*sin(z/8)+3*sin(z/17))
            right=round(ra+(rb-ra)*a+3*cos(z/11))
            for x in range(left,right+1):
                if (x,z) not in old and owned(mask,x,z):target.add((x,z))
    require(target,'no new columns')
    largest=component(target,next(iter(sorted(target))))
    require(50_000<=len(largest)<=90_000,'sited volume outside brief')
    return largest


def component(cells,start):
    seen={start};queue=deque([start])
    while queue:
        for p in neighbors(queue.popleft()):
            if p in cells and p not in seen:seen.add(p);queue.append(p)
    return seen


def old_contacts(area,old):
    # Detach a transition from old height roughness unless it is a true contact.
    frontier={}
    for p in sorted(area):
        hs=sorted(old[q] for q in neighbors(p) if q in old)
        if hs:frontier[p]=(hs[len(hs)//2],0)
    require(frontier,'no old physical contacts')
    queue=deque(frontier)
    while queue:
        p=queue.popleft();y,d=frontier[p]
        if d==25:continue
        for q in neighbors(p):
            if q in area and q not in frontier:
                frontier[q]=(y,d+1);queue.append(q)
    return frontier


def landform(x,z):
    # A high convex windward spine to the west shelters an oblique lee-floor
    # wash. Two wide wash shelves make room for traversable rather than
    # staircase-like topography. Lower tongues are the depositional toes.
    ridge=2204+0.18*(z+270)+13*sin((z+316)/42)
    channel=2298+0.31*(z+265)+10*sin((z+249)/36)
    d=x-channel
    by=0.45*sin((z+350)/57)+0.32*sin(z/27)+0.22*cos(z/13)
    spine=(30+7*sin(z/53)+4*cos(z/24))*exp(-((x-ridge)/54)**2)
    north=8*exp(-((z+370)/47)**2-((x-2240)/99)**2)
    secondary=11*exp(-((z+176)/48)**2-((x-2270)/57)**2)
    bed=4.8*exp(-(d/14)**2)
    east=18/(1+exp(-(d-47)/17))
    rib=3.2*sin((x+0.69*z)/18)+1.8*cos((x-1.3*z)/25)+0.85*sin((z+0.3*x)/7)
    return 112+5*by+spine+north+secondary+east+rib-bed,d,ridge


def levels(area,old):
    near=old_contacts(area,old)
    floors={}
    for x,z in sorted(area):
        draft,_,_=landform(x,z)
        info=near.get((x,z))
        if info:
            y,d=info
            blend=min(1,d/24)
            blend=blend*blend*(3-2*blend)
            draft=(1-blend)*y+blend*draft
        # A wide double apron opens eye lines from the old road into the
        # shelter, rather than leaving an interpolated grass wall at the lip.
        # Width tapers as each apron blends into its own tributary.
        for x0,z0,y0,slope,span in ((2431,-328,119,-.15,105),(2468,-169,113,.14,102)):
            dist=x0-x
            if not 1<=dist<span:continue
            axis=z0+slope*dist+1.8*sin(dist/13)
            breadth=17+14*sin(3.14159*dist/span)
            grade=y0-0.068*dist+1.2*sin(dist/34)
            a=abs(z-axis)/breadth
            b=min(1,(span-dist)/40)*min(1,dist/5)
            if a<1:
                blend=b*(1-a*a)**2
                draft=(1-blend)*draft+blend*grade
        floors[x,z]=round(draft)
    return floors


def footing(voxels,floors):
    return {p:y for p,y in floors.items()
            if all(voxels.get((p[0],y+d,p[1]),'air') in PASSABLE for d in (1,2))}


def paths(surface,start):
    via={start:None};todo=deque([start])
    while todo:
        p=todo.popleft()
        for q in neighbors(p):
            if q not in via and q in surface and abs(surface[q]-surface[p])<=1:
                via[q]=p;todo.append(q)
    return via


def route(via,end):
    out=[]
    while end is not None:out.append(end);end=via[end]
    return out[::-1]


def route_pins(old,prep,vox):
    old_s=footing(vox,old)
    result=[]
    for aim in MOUTHS:
        options=[]
        for p,y in old_s.items():
            if abs(p[0]-aim[0])+abs(p[1]-aim[1])>27:continue
            for q in neighbors(p):
                if q in prep and abs(y-prep[q])<=1:
                    options.append((abs(p[0]-aim[0])+abs(p[1]-aim[1]),p,q))
        require(options,'no valid old-road approach at '+str(aim))
        _,p,q=min(options);result.append((p,q))
    return result


def layers(floors,old):
    blocks={};mats=Counter();wet=0
    for (x,z),y in floors.items():
        _,d,ridge=landform(x,z)
        local=max(abs(floors.get(q,old.get(q,y))-y) for q in neighbors((x,z)))
        clay=abs(d)<14+4*sin(z/10)
        fringe=abs(d)<31+5*sin(z/21)
        wet+=clay
        stripe=sin(x/13+z/31)+0.62*cos(x/29-z/28)+0.27*sin(x/4-z/9)+0.14*cos(x/2+z/4)
        rock=abs(x-ridge)<39 and (local>=2 or stripe>.66)
        if clay:
            cap='clay' if stripe>-.33 else 'moss_block' if stripe>-.95 else 'tuff'
        elif fringe:
            cap='moss_block' if stripe>-.67 else 'tuff'
        elif rock:
            cap='andesite' if stripe>.55 else 'tuff'
        elif x<ridge-32 and stripe>.07:
            cap='tuff'
        else:
            cap='moss_block' if stripe<.39 else 'tuff' if stripe<.77 else 'andesite'
        depth=9+max(0,min(20,(y-116)//2))
        mats[cap]+=1
        for j in range(depth):
            blocks[x,y-j,z]=cap if j==0 else 'tuff' if j<3 or (j+x//13+z//18)%12<3 else 'andesite'
        if fringe and not clay and cap=='moss_block' and local<=1:
            stem=(x*31+z*17+x*z*3)%61
            if stem<4:blocks[x,y+1,z]='fern' if stem==0 else 'short_grass'
    return blocks,mats,wet


# Ground courses for two breached rock deflectors. The seep remains open.
WALLS=(((2260,-281),(2268,-282),(2274,-284),(2280,-286)),
       ((2302,-289),(2310,-290),(2315,-292),(2320,-294),(2328,-294)))
LEE_SPRUCE=((2228,-335,8),(2236,-328,9),(2244,-339,11),(2248,-324,8),
            (2254,-333,10),(2260,-321,8),(2265,-331,9),(2251,-311,11),
            (2226,-274,9),(2238,-271,11),(2233,-261,8),(2245,-254,9),
            (2250,-266,11),(2256,-253,8),(2259,-275,9),(2266,-261,8),
            (2251,-225,8),(2259,-229,10),(2266,-218,9),(2275,-224,8),
            (2270,-208,10),(2281,-210,8),(2256,-188,9),(2267,-186,10),
            (2276,-193,9),(2283,-183,8),(2291,-188,10),(2273,-174,8),
            (2333,-315,11),(2341,-322,8),(2346,-308,10),(2353,-319,8),
            (2361,-310,9),(2355,-299,8),(2366,-299,9),
            (2361,-241,9),(2369,-252,10),(2373,-240,8),(2380,-246,9),
            (2377,-226,10),(2386,-237,8))
PASSABLE={'short_grass','fern','air'}


def detail(blocks,floors):
    def put(x,y,z,mat):
        require((x,z) in floors,'detail escapes the new footprint')
        p=x,y,z
        if y>floors[x,z] and blocks.get(p,'air') in PASSABLE:
            blocks[p]=mat
    stone=0
    for wing,corners in enumerate(WALLS):
        for piece,((x0,z0),(x1,z1)) in enumerate(zip(corners,corners[1:])):
            for x in range(x0,x1+(piece==len(corners)-2)):
                z=round(z0+(z1-z0)*(x-x0)/(x1-x0))
                d=abs(x-(2261 if wing==0 else 2327))
                crest=4 if d<3 else 2 if d<10 else 1 if d<15 else 0
                width=3 if d<6 else 2 if d<13 else 1
                for j in range(width):
                    if j==2 and x%4==1:continue
                    floor=floors[x,z+j]
                    for k in range(1,crest+2-(j>0)):
                        mat='tuff_bricks' if k>=2 and (x+j)%5<3 else 'polished_tuff' if k==1 and x%5==0 else 'tuff'
                        put(x,floor+k,z+j,mat);stone+=1
                if d in (2,4,7) and (x,z+3) in floors:
                    put(x,floors[x,z+3]+1,z+3,'tuff');stone+=1
    for i,(x,z,height) in enumerate(LEE_SPRUCE):
        y=floors[x,z]
        for k in range(1,height):put(x,y+k,z,'spruce_log')
        for k in range(3,height+2):
            r=0 if k>=height else 1 if k>=height-3 else 2 if k>=height-5 or k%2==0 else 3
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    if abs(dx)+abs(dz)>r+1 or (r>0 and abs(dx)==r and abs(dz)==r and (i+k+dx)%3==0):
                        continue
                    put(x+dx,y+k,z+dz,'spruce_leaves')
    return stone


def build(geometry,mask_path,out,proof):
    require(h(geometry.read_bytes())==PARENT,'wrong exact parent archive')
    rawmask=mask_path.read_bytes();require(h(rawmask)==MASK,'wrong reserve mask')
    mask=parse_masks(json.loads(decompress(rawmask)))['zapdos']
    with ZipFile(geometry) as source:
        receipt=json.loads(source.read('geometry-receipt.json'))
        regions=receipt['regions']
        require(len(regions)==42 and set(source.namelist())==set(regions)|{'README.txt','geometry-receipt.json'},'wrong parent inventory')
        oldraw=source.read(REG);oldpack,oldvox=decoded(oldraw,4,-1,plants=True);old=top(oldvox)
        area=envelope(old,mask);floors=levels(area,old)
        added,palette,damp=layers(floors,old)
        walls=detail(added,floors)
        accessible=footing(added,floors)
        ((oa,a),(ob,b))=route_pins(old,accessible,oldvox)
        inner=paths(accessible,a);require(b in inner,'two road contacts do not connect on catchment')
        require(len(inner)>=.87*len(area),'too much shelves unreachable by ordinary dry walking')
        # Measure all new route travel against actual Anvil top surfaces.
        oldvia=paths(old,oa);require(ob in oldvia,'original old route is not grounded')
        newvia=paths(footing(oldvox,old)|accessible,oa);require(ob in newvia,'route becomes unreachable')
        low=min((p for p in inner if -349<=p[1]<=-193 and abs(landform(*p)[1])<=12),key=lambda p:(floors[p],p))
        ledge=max((p for p in inner if 2170<=p[0]<=2245 and -365<=p[1]<=-222),key=lambda p:(floors[p],p))
        oldlen=len(route(oldvia,ob))-1;newlen=len(route(newvia,ob))-1
        require(newlen>=oldlen*.65,'new land unduly collapses broad movement')
        require(not {p[::2] for p in added}&old.keys(),'prior occupied columns touched')
        changed=write_region(oldraw,added)
        newpack,read=decoded(changed,4,-1,plants=True)
        require(read==oldvox|added,'independent region decoder differs')
        touched={((z//16)%32)*32+(x//16)%32 for x,z in area}
        require(all(newpack.get(k)==v for k,v in oldpack.items() if k not in touched),'unaffected chunk packet drift')
        regions[REG]={'chunks':len(newpack),'dry_blocks':len(read),'sha256':h(changed)}
        receipt['terrain_chunks']+=len(newpack)-len(oldpack);receipt['dry_blocks']+=len(added)
        receipt['composition']={'parent':PARENT,'changedRegions':[REG],'oldVoxelsChanged':0,'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as target:
            for n in sorted(regions):
                raw=changed if n==REG else source.read(n)
                require(h(raw)==regions[n]['sha256'],'unexpected region bytes: '+n)
                zip_item(target,n,raw)
            zip_item(target,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode())
            zip_item(target,'README.txt',b'Private Thunderhead lee catchment geometry comparison; do not install.')
    result={'parent':PARENT,'archive':h(out.read_bytes()),'changedRegion':REG,'oldRegion':h(oldraw),'newRegion':h(changed),
            'authoredColumns':len(area),'reachableColumns':len(inner),'blocksAdded':len(added),'oldColumnChanges':0,
            'unchangedRegions':41,'literalUntouchedPackets':sum(k not in touched for k in oldpack),
            'oldDryRoadStepsBetweenContacts':oldlen,'newShortestStepsBetweenContacts':newlen,
            'catchmentOnlyStepsBetweenContacts':len(route(inner,b))+1,
            'feet':{name:[p[0],(old|floors)[p]+1,p[1]] for name,p in [('northRoad',oa),('southRoad',ob),('leeClayReach',low),('windbreakHighPoint',ledge)]},
            'pathStepsToClay':[len(route(inner,low)),len(route(paths(accessible,b),low))],
            'dampCoreColumns':damp,'legacyDeflectorAboveGroundBlocks':walls,'shelteredSpruceTrees':len(LEE_SPRUCE),'floorMaterials':dict(palette),'visualApproval':False,'runtimeVerified':False,
            'fluids':False,'population':False,'resourcePlacements':False}
    proof.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','mask-path','out','proof'):p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
