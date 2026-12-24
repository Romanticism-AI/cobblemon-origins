"""Independently verify actual partial block state geometry and dry reach."""
from frostpine_wayfarer_shelter import *
BEFORE='3a6233531c29778a57119169b3b6aaa2b14f95638524ac0ebdb48da7e8e31859'
AFTER='6b8149d0382586fbd392cab60fe0f0d648957a2cccdfb365f2f14da8bb8e528a'
def audit(before,after):
    need((h(before.read_bytes()),h(after.read_bytes()))==(BEFORE,AFTER),'wrong exact shaped roof archives')
    with ZipFile(before)as a,ZipFile(after)as b:r=wide(a,*C,R);n=wide(b,*C,R)
    desired={}
    half=set()
    for v in range(-4,5):
        for u in range(-5,6):
            x,y,z=-1693+u,91-abs(v),-660+v
            mat='dark_oak'if abs(u)==5 or abs(v)==4 else'spruce'
            desired[x,y,z]={'Name':'minecraft:'+mat+('_slab'if v==0 else'_stairs'),'Properties':{'type':'bottom','waterlogged':'false'}if v==0 else{'facing':'south'if v<0 else'north','half':'bottom','shape':'straight','waterlogged':'false'}}
            for dx in (0,1):
                for dy in (0,1):
                    for dz in (0,1):
                        if dy==0 or(v!=0 and dz==int(v<0)):half.add((2*x+dx,2*y+dy,2*z+dz))
    need(len(desired)==99 and len(half)==572 and all(n.get(p)==v for p,v in desired.items()),'independent exact native stair/slab shapes differ')
    removed=r.keys()-n.keys()
    need(len(removed)==14 and all(r[p]['Name']=='minecraft:snow_block'and(p[0],p[1]-1,p[2])in desired for p in removed),'unrelated material removed')
    need(n.keys()<=r.keys()and all(n.get(p)==v for p,v in r.items()if p not in desired and p not in removed),'unrelated native raw change')
    # Actual half-cells—not solid stand-ins—must each belong to a
    # connected component touching an original existing full-block gable,
    # wall or other stable support.
    anchors={p for p in half if any(tuple((p[k]+d[k])//2 for k in range(3))in n and tuple((p[k]+d[k])//2 for k in range(3))not in desired for d in D6)}
    seen=set(anchors);queue=deque(seen)
    while queue:
        p=queue.popleft()
        for d in D6:
            q=tuple(p[k]+d[k]for k in range(3))
            if q in half and q not in seen:seen.add(q);queue.append(q)
    need(seen==half,'actual disconnected half roof component')
    g=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d=distances(g,START);e=distances(b,START)
    need(d==e and len(e)==34961,'actual conservative native foot-state graph changed')
    # No player currently reaches any roof-adjacent stance with less than
    # 2 full world blocks vertical gap to any newly shaped stair base.
    q=defaultdict(list)
    for x,y,z in e:q[x,z].append(y)
    clearances=[]
    for x,y,z in desired:
        local=[y-p for i,j in D8+((0,0),)for p in q.get((x+i,z+j),[])]
        if local:clearances.append(min(local))
    need(min(clearances)>=2,'new shaped roof accessible from high stance')
    return {'schema':'origins/frostpine-wayfarer-shaped-roof-independent-native/1','archive':AFTER,'actualExactRoofStateCount':len(desired),'actualRoofHalfVoxels':len(half),'actualHalfVoxelsConnectedToFullStructure':len(seen),'actualIndependentRootHalfVoxels':len(anchors),'actualUnrelatedRawStatesExact':len(r)-len(desired)-len(removed),'actualRetainedDryDistances':len(e),'actualMinimumClearanceToExistingStand':min(clearances),'actualHistoricalOrTerrainChanges':0,'activation':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
