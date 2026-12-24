"""Independent final native historic route, actual chimney and porch half-shape proof."""
from frostpine_wayfarer_shelter import *
OLD='171ded9458a7d158fc3e749c95d86c459b7057a22a46f9ee2567a5444affe109'
BEFORE='6b8149d0382586fbd392cab60fe0f0d648957a2cccdfb365f2f14da8bb8e528a'
INTER='4dbd6304ccec118524b04fc130ac9403b9c4de6f0255cdbd7ed646f4d2b512d5'
AFTER='b2482e347ccbee2f95e45cd162cbd10f3ea1927d02f825196f29c47869e2bbbc'
TRAIL='7302bcf7302ecc4697309b8c5780add6074708c3745fa93ec30c6678c3c50156'
def states():
    result={};half=set()
    def put(p,m,stair=None,top=False):
        result[p]={'Name':'minecraft:'+m+('_stairs'if stair else'_slab'),'Properties':{'facing':stair,'half':'bottom','shape':'straight','waterlogged':'false'}if stair else{'type':'top'if top else'bottom','waterlogged':'false'}}
        for i in(0,1):
            for j in(0,1):
                for k in(0,1):
                    if j==int(top) or stair and k==int(stair=='south'):half.add((2*p[0]+i,2*p[1]+j,2*p[2]+k))
    for u in range(-5,6):
        for v in range(-4,5):
            if u in(-5,-4)and v in(-3,-2,-1):continue
            put((-1693+u,91-abs(v),-660+v),'dark_oak'if abs(u)==5 or abs(v)==4 else'spruce',None if v==0 else'south'if v<0 else'north')
    for u in(-2,-1,0):put((-1693+u,84,-662),'dark_oak')
    for u in(0,1,2,3):put((-1693+u,84,-658),'dark_oak')
    put((-1696,85,-660),'spruce',top=True)
    for u in(6,7):
        for v in range(-2,3):put((-1693+u,88,-660+v),'dark_oak')
    for y in(85,87):put((-1696,y,-658),'spruce',top=True)
    return result,half
def audit(old,before,inter,after,trail):
    need(tuple(h(p.read_bytes())for p in(old,before,inter,after,trail))==(OLD,BEFORE,INTER,AFTER,TRAIL),'wrong exact native ancestor/after or signed trail')
    with ZipFile(old)as a,ZipFile(before)as b,ZipFile(inter)as c,ZipFile(after)as f:hist=wide(a,*C,R);r=wide(b,*C,R);middle=wide(c,*C,R);n=wide(f,*C,R)
    need(all(n.get(p)==v for p,v in hist.items()),'historical native state changed')
    edits={p for p in r.keys()|n.keys()if r.get(p)!=n.get(p)}
    need(all(-6<=p[0]-CX<=12 and abs(p[2]-CZ)<=4 for p in edits)and not edits&hist.keys(),'unrelated native state changed')
    added=n.keys()-middle.keys();removed=middle.keys()-n.keys()
    need((len(added),len(removed),sum(n[p]!=v for p,v in middle.items()if p in n))==(88,3,16),'exact V10 raw delta differs')
    desired,half=states();need(len(desired)==113 and len(half)==616 and all(n.get(p)==v for p,v in desired.items()),'actual independently expected partial states differ')
    # Physical half geometry: every partial cell connected to a retained
    # full masonry/timber/floor block using true 1/2-m face contacts.
    anchors={p for p in half if any(tuple((p[k]+d[k])//2 for k in range(3))in n and tuple((p[k]+d[k])//2 for k in range(3))not in desired for d in D6)}
    seen=set(anchors);queue=deque(seen)
    while queue:
        p=queue.popleft()
        for d in D6:
            q=tuple(p[k]+d[k]for k in range(3))
            if q in half and q not in seen:seen.add(q);queue.append(q)
    need(seen==half,'actual partial roof/bench/shelves/porch have a detached geometry island')
    s=solids(n);g=native_dry_graph(s);d=distances(g,START);d0=distances(native_dry_graph(solids(hist)),START)
    need(len(d0)==26447 and all(d.get(p)==v for p,v in d0.items())and len(d)==34952,'historical route distance changed')
    t=[tuple(p)for p in json.loads(trail.read_bytes())['actualNativeReciprocalTrailPositions']]
    need(len(t)==117 and all(p in d for p in t)and all(p in g[q]and q in g[p]for p,q in zip(t,t[1:])),'actual prior trail changed')
    for y in range(84,94):
        need((-1698,y,-662)not in s,'actual flue air shaft blocked')
        for x,z in ((-1699,-662),(-1698,-663),(-1698,-661),(-1697,-662)):
            if(y,x,z)==(84,-1697,-662):continue
            need((x,y,z)in s,'actual flue wall missing')
    need((-1698,84,-662)not in d and (-1698,85,-662)not in d,'actual hazardous flue accessible from player path')
    lamps=[(-1689,87,-660),(-1697,86,-660)]
    need(all(n.get(p)=={'Name':'minecraft:sea_lantern'}for p in lamps),'native light-bearing crystal absent')
    exact=[(-1693,84,-660),(-1691,84,-659),(-1695,84,-659),(-1688,84,-660)]
    need([d[p]for p in exact]==[49,46,50,44],'actual exact interior approach changed')
    probes=0
    for x,y,z in d:
        if abs(x-CX)>12 or abs(z-CZ)>9:continue
        for i,j in D8:
            xx,zz=x+i,z+j;probes+=1
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,y0,zz)in s for y0 in range(y-4,y)),'actual native unsafe fall')
    return {'schema':'origins/frostpine-wayfarer-portico-independent-native/1','archive':AFTER,'actualHistoricalRawStatesExact':len(hist),'actualHistoricalDryDistancesExact':len(d0),'actualNativeTrailReciprocalPositionsExact':len(t),'actualCurrentDryConservativeReachableStances':len(d),'actualFinalPartialBlockStates':len(desired),'actualFinalPartialHalfVoxelsRooted':len(seen),'actualAnchoredHalfCells':len(anchors),'actualRoofFootpathAndHearthD8Probes':probes,'actualUnsafeFalls':0,'actualFlueAirCells':10,'actualFlueNotPlayerAccessible':True,'actualNativeLightBearingBlocks':lamps,'nativeLightingVerified':False,'visualApproval':False,'runtimeActivated':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','before','inter','after','trail'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
