"""Exposed Moltres mineral scree and dry proposed Larvitar Lv7 placement."""
from argparse import ArgumentParser
from collections import Counter,deque
from pathlib import Path
from zipfile import ZipFile
from math import hypot
import json

from articuno_moraine_ecology import OLD,digest,OPTS,noise
from poke_silhouette_tools import grid_trace
from galespine_lee_spall import records,payload
from zapdos_ecological_surface import need,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from windfold_stormfern_survey import standable,walking
from rimefold_basin import line

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
SOURCE='252c2180c28da9094141aa5532645bf9739597f50422775004465f57c42bbb27'
REGION='region/r.-3.4.mca'
HOME=(-896,104,673);BLACKGLASS=(-1208,101,2053);ASHEN=(132,162,2128)
KILNWARD=(-1102,133,2358);FUMAROLE=(-1129,135,2330);SEAM=(-1095,139,2352)
RETREAT=(-1093,140,2343);WATCH=(-1106,137,2334);SITE=(-1111,137,2327)
BOX=(-1155,2279,-1025,2408)
# Direction of former gas-weathering and split gravity deposits, not an
# earthen cone or underground chamber. Outer envelope narrows at toe.
BANDS=((2317,-1118,-1106),(2320,-1126,-1099),(2324,-1130,-1091),
       (2328,-1128,-1085),(2333,-1127,-1075),(2338,-1124,-1074),
       (2342,-1122,-1078),(2346,-1119,-1082),(2349,-1109,-1087),
       (2351,-1100,-1088))
# One differentiated scree fan. Subtle individual strata lean toward
# earlier fissures; these are asymmetric reef contours, not add-on piles.
RIBS=((-1119,2322,12,5,11,.55),(-1120,2327,10,6,12,.55),
 (-1118,2332,11,5,9,.65),(-1114,2337,11,5,8,.68),(-1106,2342,9,5,7,.6),
 (-1095,2324,8,5,7,-.7),(-1087,2331,7,6,9,-.6),(-1085,2337,8,6,8,-.44))
TRAIL=(SEAM,(-1095,139,2349),(-1094,140,2346),RETREAT,(-1095,140,2341),
       (-1098,139,2339),(-1102,138,2337),WATCH,(-1108,137,2331),SITE)
STEADY=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))

def xy(i):return -96+i%32,128+i//32
def decode(i,p):return parse_chunk(payload(p),*xy(i),**OPTS)

def read(chunks):
    X0,Z0,X1,Z1=BOX;out={}
    for i,p in chunks.items():
        x,z=xy(i)
        if x*16>X1 or x*16+15<X0 or z*16>Z1 or z*16+15<Z0:continue
        for (a,y,b),m in decode(i,p).items():
            a+=x*16;b+=z*16
            if X0<=a<=X1 and Z0<=b<=Z1:out[a,y,b]=m
    return out

def bed():
    selected=set()
    for a,b in zip(BANDS,BANDS[1:]):
        for z in range(a[0],b[0]+1):
            w=(z-a[0])/(b[0]-a[0])
            W,E=(round(a[i]+w*(b[i]-a[i])) for i in (1,2))
            selected.update((x,z) for x in range(W,E+1))
    return selected

def eye(world,feet,target):
    a=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    return next((p for p in grid_trace(a,target) if p in world),None)

def sculpt(old):
    n={(x,z) for x,y,z in old}
    route=line(TRAIL)
    adj=((1,0),(-1,0),(0,1),(0,-1))
    wide=bed()|{(x+dx,z+dz) for (x,y,z) in route[1:] for dx,dz in adj}
    field={p for p in wide if p not in n and (hypot(p[0]-SEAM[0],p[1]-SEAM[2])<2.8
           or not any((p[0]+x,p[1]+z) in n for x,z in adj))}
    need({(x,z) for x,y,z in route[1:]}<=field,'Dry descent crosses older signed coordinates')
    height={};ridge={};mantle={}
    for x,z in field:
        rib=max((p*max(0.,1-((x-X-a*(z-Z))/rx)**2-((z-Z)/rz)**2)**.66 for X,Z,rx,rz,p,a in RIBS),default=0)
        y=137+.05*(z-2336)+max(0,.06*(x+1108))-.08*abs(x+1101)+.81*(noise(x,z,11)-.5)
        d,Y=min((hypot(x-X,z-Z),Y) for X,Y,Z in route)
        t=max(0.,1-d/5)
        top=round((y+rib)*(1-t)+(Y-1)*t)
        height[x,z]=top;ridge[x,z]=rib;mantle[x,z]=noise(x,z,7)
    # Coarse scree splits from the solid pale mineral band into more
    # compressible yellow-tuff lenses closer to the foot. No ore block,
    # harvest, vegetation, cave roof, player obstruction, or fluid.
    new={}
    veins=set();caps=Counter()
    for (x,z),top in sorted(height.items()):
        r=ridge[x,z];p=mantle[x,z]
        seam=abs((x+1111)-.74*(z-2328)-2.4*(p-.50))
        if seam<2.1:veins.add((x,z))
        for y in range(min(121,top-13),top+1):
            if seam<1.4 and top-5<=y<=top:
                m='calcite' if p>.42 else 'granite'
            elif y>=top-1 and 1.4<=seam<4.2:
                m='granite' if p>.59 else 'tuff'
            elif y==top and r<2.7 and p>.47:
                m='yellow_terracotta' if p>.64 and ((-1098<=x<=-1087 and 2330<=z<=2334) or (-1118<=x<=-1109 and 2320<=z<=2326)) else 'tuff'
            elif y>=top-4 and r>5:
                m='smooth_basalt' if p<.55 else 'blackstone'
            elif y>=top-2 and p>.48:
                m='andesite'
            else:m='basalt'
            new[x,y,z]='minecraft:'+m
            if y==top:caps[m]+=1
    trail_clearance={(x,y+i,z) for x,y,z in route for i in (0,1,2)}
    # The mineral sheet thrusts outward here, leaving a dogleg on the
    # safe lee. It continues the same geological strike as the large fan;
    # this is a connected elbow, not a visual blocker post.
    for x,z,h in ((-1097,2340,140),(-1098,2339,141),(-1098,2338,142),(-1099,2337,143),
                  (-1100,2337,143),(-1100,2336,143),(-1101,2336,142),(-1102,2335,141),
                  (-1103,2335,140),(-1101,2337,141),(-1102,2336,141),(-1100,2338,142),(-1101,2338,141),(-1102,2339,140),
                  (-1102,2338,140),(-1103,2339,139),(-1104,2340,138),
                  (-1098,2340,140),(-1099,2340,140),(-1100,2340,139),
                  (-1099,2339,141),(-1099,2341,139),(-1100,2341,139)):
        b=height.get((x,z))
        if b is None:continue
        for y in range(b+1,h+1):
            if (x,y,z) not in trail_clearance:
                new[x,y,z]='minecraft:calcite' if x in (-1099,-1100) and z in (2336,2337) and y==h else ('minecraft:smooth_basalt' if y==h else 'minecraft:basalt')
    joined=old|new
    target=(SITE[0]+.5,SITE[1]+.9,SITE[2]+.5)
    need(eye(joined,WATCH,target) is None and eye(joined,RETREAT,target) in new,
         'Candidate mineral fan fails visible approach or real retreat screening')
    need(all(standable(joined,p) for p in route),'A real dry scree step lacks support')
    legs=[]
    for a,b in ((KILNWARD,SEAM),(SEAM,RETREAT),(RETREAT,WATCH),(WATCH,SITE)):
        legs.append(len(walking(joined,a,b))-1)
    need(legs[0]==len(walking(old,KILNWARD,SEAM))-1==13,'Earlier Kilnward edge trail length changed')
    roots={p for p in new if any((p[0]+a,p[1]+b,p[2]+c) in old for a,b,c in STEADY)}
    q=deque(roots);seen=set(roots)
    while q:
        x,y,z=q.popleft()
        for a,b,c in STEADY:
            p=x+a,y+b,z+c
            if p in new and p not in seen:seen.add(p);q.append(p)
    need(new.keys()==seen,'Mineral fan contains disconnected floating deposits')
    return new,route,legs,veins,caps,len(roots)

def build(previous,parent,out):
    need(tuple(digest(p.read_bytes()) for p in (previous,parent))==(OLD,PARENT),'Wrong exact Cindervein terrain source')
    with ZipFile(parent) as q:
        raw=q.read(REGION);need(digest(raw)==SOURCE,'Unexpected Cindervein native region')
        base=records(raw);old=read(base);new,route,legs,veins,caps,roots=sculpt(old)
        packets={}
        for (x,y,z),m in new.items():
            need((x//512,z//512)==(-3,4),'Candidate crosses a different authored region')
            packets.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]=m
        outp=dict(base)
        for i,add in sorted(packets.items()):
            a=decode(i,base[i]) if i in base else {}
            need(not a.keys()&add.keys(),'Old voxel altered by Cindervein')
            b=chunk_nbt(*xy(i),a|add,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(b,*xy(i),**OPTS)==a|add,'Native file exact readback failed')
            outp[i]=encode(b)
        region=rebuild_region(raw,outp);need(records(region)==outp and read(outp)==old|new,'Native scree delta drift')
        hdr=json.loads(q.read('geometry-receipt.json'));m=hdr['regions']
        d=len(outp)-len(base);m[REGION]['sha256']=digest(region)
        m[REGION]['chunks']+=d;hdr['terrain_chunks']+=d;m[REGION]['dry_blocks']+=len(new);hdr['dry_blocks']+=len(new)
        p={'parent':PARENT,'region':REGION,'proposal':'Cindervein Scree · Larvitar L7','oldNativeVoxelsAltered':0,
           'addedDryVoxels':len(new),'newNativeColumns':len({(x,z) for x,y,z in new}),
           'alignedExposedVeinColumns':len(veins),'surfaceTypes':dict(caps),
           'retouchedNativePackets':len(packets),'newPackets':d,'oldSupportContacts':roots,
           'existingRouteFeet':KILNWARD,'existingSeamFeet':SEAM,'watchFeet':WATCH,'retreatFeet':RETREAT,
           'habitatFeet':SITE,'shortestLegs':legs,'plannedRouteFeet':route,'caveExcavated':False,
           'miningNodesAdded':False,'nativeClient':False,'visualApproval':False,'runtimeEnabled':False}
        hdr['composition']['cinderveinScree']=p
        with ZipFile(out,'x') as z:
            for name,r in sorted(m.items()):
                b=region if name==REGION else q.read(name);need(digest(b)==r['sha256'],'Nonlocal region bytes changed')
                zip_item(z,name,b)
            zip_item(z,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Exposed Cindervein dry habitat geometry only. No spawning, item drops or mining.')
    return {**p,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('previous','parent','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
