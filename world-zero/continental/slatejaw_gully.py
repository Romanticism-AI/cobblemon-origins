"""Lv8 Gible habitat review: native Moltres burrow off the existing Kilnward road."""
from argparse import ArgumentParser
from collections import Counter,deque
from pathlib import Path
from zipfile import ZipFile
from math import hypot
import json

from articuno_moraine_ecology import OLD,digest,OPTS,noise
from zapdos_ecological_surface import need,records,payload,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from windfold_stormfern_survey import standable,walking
from rimefold_basin import line
from poke_silhouette_tools import grid_trace

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
REGION_SHA='283ba655692c3b210a843c020458cb9117258d4dd1bcd91dc46bbf5639aaf596'
REGION='region/r.-2.4.mca'
ARCHIVE=(-90,76,-101);HOME=(-896,104,673);BLACKGLASS=(-1208,101,2053);ASHEN=(132,162,2128)
OLD_ROAD=(-732,150,2317);SEAM=(-732,139,2304)
SITE=(-774,133,2289);WATCH=(-766,134,2292);RETREAT=(-750,137,2303)
CHAMBER=(-786,131,2287)
BOX=(-805,2269,-705,2343)
# Curved descent to a clay/tuff creek head. Past the offset watch stance
# the low route leads into a real, dark, enclosed cave rather than an open
# prop arch. The exact old edge is left intact.
TRAIL=(SEAM,(-738,139,2304),(-744,138,2306),(-750,137,2303),
       (-757,136,2298),(-762,135,2297),WATCH,(-771,134,2292),SITE,
       (-778,132,2289),(-781,131,2287),CHAMBER)
# Cross-sections of irregular main land mass, not a rectangular mound.
# Z north–south, far W and near E extents. Tail tapers into the old edge.
BANDS=((2274,-785,-775),(2277,-795,-765),(2281,-798,-753),
 (2285,-798,-746),(2290,-797,-742),(2295,-794,-738),
 (2300,-791,-734),(2304,-786,-733),(2308,-780,-735),
 (2313,-773,-742),(2317,-768,-748),(2321,-758,-750))
# Long frozen lava ribs shelter the mouth without a generic ringwall.
RIBS=((-783,2282,15,8,12,-.28),(-790,2289,8,11,16,.41),
      (-784,2297,11,9,13,-.3),(-772,2284,11,5,8,-.34),
      (-770,2299,10,5,10,-.36),(-761,2305,9,6,8,.28),
      (-751,2309,6,5,5,.35),(-758,2288,9,5,7,-.46))
ADJ=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
MOUTH_THROAT={
 -773:(2288,2291,133,136),-774:(2287,2291,133,137),-775:(2287,2291,133,136),
 -776:(2288,2291,132,136),-777:(2288,2291,132,135),-778:(2288,2290,132,135),
 -779:(2287,2289,132,135),-780:(2286,2288,131,135),-781:(2285,2289,131,135),
 -782:(2284,2290,131,135),-783:(2283,2290,131,136),-784:(2283,2291,131,136),
 -785:(2282,2291,131,136),-786:(2282,2291,131,136),-787:(2283,2291,131,135),
 -788:(2283,2290,131,135),-789:(2284,2289,131,134),-790:(2285,2289,131,134),
}

def coords(i):return -64+i%32,128+i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)

def load(chunks):
    x0,z0,x1,z1=BOX;out={}
    for i,p in chunks.items():
        cx,cz=coords(i)
        if cx*16>x1 or cx*16+15<x0 or cz*16>z1 or cz*16+15<z0:continue
        for (x,y,z),m in decode(i,p).items():
            X,Z=cx*16+x,cz*16+z
            if x0<=X<=x1 and z0<=Z<=z1:out[X,y,Z]=m
    return out

def area():
    out=set()
    for a,b in zip(BANDS,BANDS[1:]):
        for z in range(a[0],b[0]+1):
            t=(z-a[0])/(b[0]-a[0])
            W,E=(round(a[i]+t*(b[i]-a[i])) for i in (1,2))
            out.update((x,z) for x in range(W,E+1))
    return out

def sight(world,feet,target):
    eye=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    return next((p for p in grid_trace(eye,target) if p in world),None)

def sculpt(old):
    known={(x,z) for x,y,z in old}
    card=((1,0),(-1,0),(0,1),(0,-1))
    route=line(TRAIL)
    # True one-mouth field. Border cuffs touch the older world only
    # adjacent to the original low shoulder; no hidden second entrance.
    candidate=area()|{(x+u,z+v) for x,y,z in route[1:] for u,v in card if x<-735}
    def near_mouth(p):
        return hypot(p[0]-SEAM[0],p[1]-SEAM[2])<2.5
    field={p for p in candidate if p not in known and (near_mouth(p) or not any((p[0]+a,p[1]+b) in known for a,b in card))}
    need({(x,z) for x,y,z in route[1:]}<=field,'Grade bridge needs a protected earlier column')
    heights={}
    contour={}
    for x,z in field:
        y=133+min(6,max(0,(x+765)//5))
        rim=max((int(h*max(0,1-((x-X-skew*(z-Z))/rx)**2-((z-Z)/rz)**2)**.72)
                for X,Z,rx,rz,h,skew in RIBS),default=0)
        ratio=min((hypot(x-X,z-Z),Y) for X,Y,Z in route)
        if ratio[0]<=5:
            t=max(0,1-ratio[0]/5.5);y=round((y+rim)*(1-t)+(ratio[1]-1)*t)
        else:y+=rim
        # Assimilate actual flank below the cave jar, while the mouth has
        # a substantial fissured roof and doesn't look like a boxed doorway.
        profile=MOUTH_THROAT.get(x)
        if profile and profile[0]-2<=z<=profile[1]+2:
            if x==-773:y=max(y,141)
            elif x<-773:y=max(y,143+int(noise(x,z,7)>.48))
        hnext=next((Y-1 for X,Y,Z in route if (X,Z)==(x,z) and x>-773),None)
        if hnext is not None:y=hnext
        heights[x,z]=y;contour[x,z]=rim
    added={};carved=0
    for (x,z),y in sorted(heights.items()):
        lower=min(y-13,122)
        branch=MOUTH_THROAT.get(x)
        for k in range(lower,y+1):
            upper=branch[3] if branch else -999
            if branch and x>=-775:
                center=(branch[0]+branch[1])/2
                if abs(z-center)>=1.5:upper-=1
                if x==-774 and z==2287:upper-=1
            if branch and branch[0]<=z<=branch[1] and (branch[2]+int(x==-773 and z==2291))<=k<=upper:
                carved+=1;continue
            # Cavern ceiling zones have black basalt core, orange packing
            # lenses near the break, and pale worn tunnel-mouth scree.
            f=noise(x,z,5)
            if branch and branch[0]-1<=z<=branch[1]+1 and k==branch[2]-1:
                m='clay' if f>.64 else 'tuff'
            elif k>=y-2 and contour[x,z]<4:m='terracotta' if f>.55 else 'tuff'
            elif k>=y-3 and contour[x,z]>6:m='blackstone' if f<.60 else 'smooth_basalt'
            elif y-7<=k<y-3 and f>.55:m='terracotta'
            else:m='basalt'
            added[x,k,z]='minecraft:'+m
    # Peaked coping rock to N and on opposite side of the approach,
    # hand shaped with heights to obscure the chamber past the retreat turn.
    for x,z,lim in ((-759,2294,140),(-760,2294,141),(-761,2293,142),(-762,2293,142),
                    (-763,2293,141),(-763,2294,139),(-762,2294,140),(-761,2295,138),
                    (-760,2295,138),(-759,2295,137),(-756,2300,137),(-757,2299,138),(-758,2299,137),(-767,2286,141),(-768,2286,140)):
        h=heights.get((x,z))
        if h is None:continue
        for k in range(h+1,lim+1):added[x,k,z]='minecraft:blackstone' if k==lim else 'minecraft:basalt'
    # A weathered overhang above the asymmetric slit, and non-coincident
    # talus fragments lean away from the walking clearance rather than
    # repeating an even portal surround.
    route_guard={(x,y+i,z) for x,y,z in route for i in (0,1,2)}
    for x,z,a,b,material in ((-772,2287,134,141,'basalt'),(-771,2287,135,138,'tuff'),
        (-772,2288,137,139,'blackstone'),(-771,2289,138,140,'basalt'),
        (-772,2290,137,140,'smooth_basalt'),(-772,2292,135,140,'blackstone'),
        (-771,2293,134,138,'basalt'),(-773,2292,136,139,'tuff')):
        if (x,z) not in field:continue
        for y in range(max(a,heights[x,z]+1),b+1):
            if (x,y,z) not in route_guard:added[x,y,z]='minecraft:'+material
    for x,y,z in ((-773,138,2288),(-773,139,2288),(-773,138,2289),
                  (-772,138,2292),(-772,137,2292),(-771,140,2287)):
        if y<heights.get((x,z),0):added.pop((x,y,z),None)
    final=old|added
    mouth=(SITE[0]+.5,SITE[1]+.85,SITE[2]+.5)
    need(sight(final,WATCH,mouth) is None and sight(final,RETREAT,mouth) in added,'Mouth is not simultaneously discoverable and screened by the retreat rib')
    need(all(standable(final,p) for p in route),str([p for p in route if not standable(final,p)]))
    for a,b in zip(route,route[1:]):
        need(abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1,'Invalid route grade')
    paths={}
    for a,b in ((OLD_ROAD,SEAM),(SEAM,RETREAT),(RETREAT,WATCH),(WATCH,SITE),(SITE,CHAMBER),(CHAMBER,OLD_ROAD)):
        paths[str((a,b))]=len(walking(final,a,b))-1
    need(paths[str((OLD_ROAD,SEAM))]==len(walking(old,OLD_ROAD,SEAM))-1==17,'Old Kilnward shoulder trail no longer exact')
    return added,route,paths,carved

def build(earlier,parent,out):
    need(tuple(digest(p.read_bytes()) for p in (earlier,parent))==(OLD,PARENT),'Wrong signed native Kilnward source')
    with ZipFile(parent) as a:
        raw=a.read(REGION);need(digest(raw)==REGION_SHA,'Wrong exact Kilnward region')
        base=records(raw);old=load(base);delta,route,legs,carved=sculpt(old)
        changed={}
        for (x,y,z),m in delta.items():
            need(x//512==-2 and z//512==4,'Slatejaw crossed into a neighboring protected region')
            changed.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]=m
        outp=dict(base)
        for i,p in sorted(changed.items()):
            q=decode(i,base[i]) if i in base else {}
            need(not(q.keys()&p.keys()),'Slatejaw changed an earlier signed voxel')
            rawp=chunk_nbt(*coords(i),q|p,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(rawp,*coords(i),**OPTS)==q|p,'Exact native mouth decode differs')
            outp[i]=encode(rawp)
        native=rebuild_region(raw,outp);need(records(native)==outp and load(outp)==old|delta,'Native burrow file readback drift')
        header=json.loads(a.read('geometry-receipt.json'));regions=header['regions']
        d=len(outp)-len(base);regions[REGION]['chunks']+=d;header['terrain_chunks']+=d
        regions[REGION]['sha256']=digest(native);regions[REGION]['dry_blocks']+=len(delta);header['dry_blocks']+=len(delta)
        proof={'parent':PARENT,'region':REGION,'proposal':'Slatejaw Gully · Gible L8','existingNativeVoxelsChanged':0,
            'addedDryVoxels':len(delta),'addedTerrainColumns':len({(x,z) for x,y,z in delta}),'carvedDryCavityCells':carved,
            'changedNativePackets':len(changed),'newNativePackets':d,'sealedPriorRoadContact':OLD_ROAD,'entranceShoulder':SEAM,
            'proposedHabitatFeet':SITE,'exteriorSightStance':WATCH,'retreatDecision':RETREAT,'innerBurrow':CHAMBER,
            'nativeDryLinks':legs,'plannedFeet':route,'runtimeEnabled':False,'nativePokemonBehavior':False,'nativeClient':False,'visualApproval':False}
        header['composition']['slatejawGully']=proof
        with ZipFile(out,'x') as z:
            for n,row in sorted(regions.items()):
                b=native if n==REGION else a.read(n)
                need(digest(b)==row['sha256'],'Other existing region altered')
                zip_item(z,n,b)
            zip_item(z,'geometry-receipt.json',json.dumps(header,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Slatejaw Gully geometry-only Gible Lv8 siting candidate. Not installed; no spawns or battles.')
    return {**proof,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('earlier','parent','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
