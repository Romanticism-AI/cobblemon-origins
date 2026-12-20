"""Rimeglass Kettle: native glacial landform north of the existing Iceglass approach."""
from argparse import ArgumentParser
from collections import Counter,deque
from pathlib import Path
from zipfile import ZipFile
import json

from windfold_tread_review import load,sha,chunk,encode,rebuild_region,zip_item
from windfold_stormfern_survey import walking,standable
from zapdos_windfold_grove import tree,segment
from zapdos_ecological_surface import need
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import records,payload

PARENT='a22a5e31abd3ba66beb77ebe8599490ccfb4de3c401cf4a65a57ecbb09891206'
OLD='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
REGION='region/r.-4.-5.mca'
BOX=(-1701,-2277,-1558,-2048)
# Dry kettle head, deflected wall, wide hanging pocket and scalloped
# discharge toe. Manually spaced z, center X, west/east reaches, depth.
BANDS=((-2269,-1631,3,4,1),(-2259,-1627,6,8,4),(-2247,-1623,9,11,6),
 (-2233,-1620,12,13,7),(-2218,-1616,14,15,9),(-2203,-1614,13,15,10),
 (-2189,-1612,12,17,10),(-2175,-1608,13,14,10),(-2161,-1604,11,15,9),
 (-2146,-1603,10,14,8),(-2131,-1607,12,12,8),(-2117,-1610,11,13,7),
 (-2102,-1616,11,12,6),(-2088,-1622,10,11,5),(-2072,-1619,7,6,4),
 (-2058,-1616,3,3,2))
# Offset scallops on the inherited east scarp, shallow rounded till on
# the west. Each rim head has independently chosen size and strike.
RIDGES=((-1599,-2238,11,12,10,.33),(-1590,-2221,12,14,14,-.27),
 (-1588,-2198,16,16,19,.32),(-1591,-2176,14,13,17,.25),
 (-1580,-2154,15,14,16,-.27),(-1586,-2134,11,11,12,.34),
 (-1592,-2114,9,10,10,.44),(-1600,-2098,8,12,8,.32),
 (-1634,-2225,11,10,6,-.37),(-1636,-2205,10,10,6,.23),
 (-1626,-2186,9,10,4,-.39),(-1627,-2154,8,13,5,.24),
 (-1640,-2106,11,12,6,.48),(-1641,-2089,8,9,5,-.42))
# Exposed frozen remnants follow the three protected hollows, not a
# flat sheet and never surface liquid. Tuple x,z,side reach,length.
ICE=((-1619,-2231,5,8),(-1611,-2209,7,13),(-1607,-2185,7,14),
     (-1604,-2156,5,7),(-1610,-2126,5,11),(-1618,-2097,4,7))
TRAIL=((-1610,-2050),(-1630,-2068),(-1646,-2091),(-1645,-2120),
       (-1636,-2150),(-1635,-2173),(-1648,-2199),(-1650,-2223),(-1649,-2247))
FIRS=((-1628,-2064,7,3,-1,-1,3,'flag'),(-1641,-2072,9,4,-1,0,3,'fork'),
 (-1647,-2104,8,3,-2,0,3,'flag'),(-1642,-2117,10,4,-1,0,4,'tall'),
 (-1637,-2129,7,3,-1,-1,3,'fork'),(-1641,-2146,9,4,-2,0,4,'tall'),
 (-1640,-2180,8,4,-2,-1,3,'flag'),(-1653,-2190,9,4,-1,-1,4,'fork'),
 (-1645,-2212,10,4,-2,0,4,'tall'),(-1661,-2224,7,3,-2,0,3,'flag'))
DRY={'snow_block','calcite','tuff','andesite','stone','granite','cobblestone','packed_ice','blue_ice','basalt','blackstone','terracotta','polished_andesite','smooth_basalt','moss_block','deepslate','clay'}
SOLIDS={'minecraft:'+m for m in DRY}
PLANTS={'minecraft:fern','minecraft:short_grass'}

def tops(world):
    out={}
    for (x,y,z),m in world.items():
        if m in SOLIDS:out[x,z]=max(y,out.get((x,z),-65))
    return out

def bands():
    for a,b in zip(BANDS,BANDS[1:]):
        for z in range(a[0],b[0]):
            t=(z-a[0])/(b[0]-a[0])
            yield z,*(a[i]+t*(b[i]-a[i]) for i in range(1,5))
    yield BANDS[-1]

def frag(x,z):
    # Material variation is keyed to connected rock fragments and narrow
    # till lenses; height is never a repeated global material band.
    return ((x*37+z*23+(x*z)%31)%29)/29

def lip(x,z,rel,pore):
    if rel>3 and pore<.28:return 'minecraft:calcite'
    if rel>6 and pore>.48:return 'minecraft:snow_block'
    if pore<.53:return 'minecraft:tuff'
    return 'minecraft:andesite'

def sculpt(w):
    h=tops(w);path=[]
    for a,b in zip(TRAIL,TRAIL[1:]):
        q=segment(h,a,b);path.extend(q if not path else q[1:])
    protect={(x+u,z+v) for x,z in path for u in (-2,-1,0,1,2) for v in (-2,-1,0,1,2) if abs(u)+abs(v)<=2}
    terrain=h.copy();removed=set();edit={};channel={};inside={};rims={}
    for z,x0,wl,er,deep in bands():
        mid=round(x0)
        for x in range(mid-round(wl)-2,mid+round(er)+3):
            p=x,z
            if p not in h or p in protect:continue
            reach=wl if x<x0 else er;ratio=abs(x-x0)/reach
            if ratio>1.0:continue
            depth=round(deep*(1-ratio**1.5))
            if ratio<.26 and (2*x+z)%19<6:depth+=1
            y=h[p]-depth
            for k in range(y+1,h[p]+1):
                need(w.get((x,k,z)) in SOLIDS,'Glacial cut would erase protected prior form')
                removed.add((x,k,z))
            pocket=next((j for j,(a,b,rx,rz) in enumerate(ICE)
                if ((x-a)/rx)**2+((z-b)/rz)**2<.94),None)
            q=frag(x,z)
            if pocket is not None and ratio<.67 and q>.16:
                use='minecraft:blue_ice' if q>.63 else 'minecraft:packed_ice'
            elif ratio>.54 and q>.60:use='minecraft:calcite'
            elif ratio>.71 and q>.38:use='minecraft:snow_block'
            else:use='minecraft:tuff' if q<.52 else 'minecraft:andesite'
            edit[x,y,z]=use;inside[p]=ratio;channel[p]=y;terrain[p]=y
    for x,z,rx,rz,height,skew in RIDGES:
        for dz in range(-rz,rz+1):
            for dx in range(-rx,rx+1):
                p=x+dx,z+dz
                if p not in h or p in protect or inside.get(p,100)<.64:continue
                r=((dx-skew*dz)/rx)**2+(dz/rz)**2
                if r>1.04:continue
                rise=round(height*max(0.,1-r)**.57)
                if rise>=1:rims[p]=max(rims.get(p,-65),h[p]+rise)
    for (x,z),top in rims.items():
        y0=terrain[x,z];material=frag(x//3,z//3)
        for y in range(y0+1,top+1):
            m=lip(x,z,y-y0,material+.08*((y+x)%4-1))
            if y<top and m=='minecraft:snow_block':m='minecraft:andesite' if material>.52 else 'minecraft:tuff'
            edit[x,y,z]=m
        terrain[x,z]=top
    for i,(x,z) in enumerate(path):
        if i%29 in range(9,17):
            top=h[x,z]
            edit[x,top,z]='minecraft:calcite' if i%7==4 else 'minecraft:andesite'
    understory={}
    def grow(x,y,z,m,priority):
        p=x,z;k=x,y,z
        if p not in terrain or p in protect or inside.get(p,100)<.5 or y<=terrain[p] or k in edit or (k in w and k not in removed):return
        if m=='spruce_log' or k not in understory:understory[k]='minecraft:'+m
    planted=0
    for row in FIRS:
        p=row[0],row[1]
        if p in protect or p not in terrain or inside.get(p,100)<.65:continue
        tree(terrain,row,grow,protect);planted+=1
    for x,z,*_ in FIRS:
        for u,v in ((1,0),(0,-2),(-2,1),(2,2),(-2,-2),(3,1),(1,3)):
            a,b=x+u,z+v;p=a,b
            if p in protect or p not in terrain or inside.get(p,100)<.70:continue
            y=terrain[p]
            if (a,y+1,b) in w or (a,y+1,b) in edit or (a,y+1,b) in understory:continue
            edit[a,y,b]='minecraft:moss_block'
            grow(a,y+1,b,'fern' if (u*v)%3 else 'short_grass',1)
    dry={p:m for p,m in w.items() if p not in removed}|edit
    anchors={p for p in understory if (p[0],p[1]-1,p[2]) in dry}
    q=deque(anchors);seen=set(anchors)
    while q:
        x,y,z=q.popleft()
        for u,v,k in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
            p=x+u,y+v,z+k
            if p in understory and p not in seen:seen.add(p);q.append(p)
    need(all(understory[p]=='minecraft:spruce_leaves' for p in understory.keys()-seen),'Floating wood')
    dry.update({p:understory[p] for p in seen})
    feet=[(x,h[x,z]+1,z) for x,z in path]
    need(all(standable(dry,p) for p in feet),'Blocked dry moraine route')
    need(all(abs(x-X)+abs(z-Z)==1 and abs(y-Y)<=1 for (x,y,z),(X,Y,Z) in zip(feet,feet[1:])), 'Unsafe snow ascent')
    need(200<=len(feet)<=270,'Moraine trail outside review scale')
    return dry,{'name':'Rimeglass Kettle','entryFeet':list(feet[0]),'trailSteps':len(feet)-1,'trailFeet':[list(p) for p in feet],
        'scourColumns':sum(h[p]!=y for p,y in channel.items()),'moraineColumns':len(rims),'maxScourDepth':max(h[p]-y for p,y in channel.items()),
        'maxRimHeight':max(y-h[p] for p,y in rims.items()),'nativeFrozenCropColumns':sum(m in {'minecraft:blue_ice','minecraft:packed_ice'} for m in edit.values()),
        'coverConiferForms':planted,'newVoxels':len(dry.keys()-w.keys()),'removedNewSubstrateVoxels':len(w.keys()-dry.keys()),
        'liquidWater':False,'nativeClient':False,'runtimeEnabled':False,'visualApproval':False}

def build(inherited,host,out):
    need((sha(inherited.read_bytes()),sha(host.read_bytes()))==(OLD,PARENT),'Wrong exact kettle lineage')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(inherited) as original,ZipFile(host) as z:
        hdr=json.loads(z.read('geometry-receipt.json'));selected,worlds=load((z,),BOX);before=worlds[z]
        dry,proof=sculpt(before)
        grouped={}
        for p in before.keys()|dry.keys():
            if before.get(p)==dry.get(p):continue
            x,y,zz=p;member,i=chunk(x//16,zz//16)
            need(member==REGION,'Candidate intrudes into another authoring region')
            grouped.setdefault(i,{})[x%16,y,zz%16]=dry.get(p)
        raw_old=z.read(REGION);prior=selected[z][REGION];final=dict(prior);net=0
        protected=records(original.read(REGION)) if REGION in original.namelist() else {}
        for i,p in grouped.items():
            need(i not in protected,'Original signed field lock')
            cx,cz=-128+i%32,-160+i//32
            a=parse_chunk(payload(prior[i]),cx,cz,**opts);b=a.copy()
            for q,m in p.items():
                if m is None:del b[q]
                else:b[q]=m
            packed=chunk_nbt(cx,cz,b,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(packed,cx,cz,**opts)==b,'Kettle packet readback drift')
            final[i]=encode(packed);net+=len(b)-len(a)
        r=rebuild_region(raw_old,final)
        need(records(r)==final and net==len(dry)-len(before),'Kettle native totals drift')
        members=hdr['regions'];members[REGION]['sha256']=sha(r);members[REGION]['dry_blocks']+=net;hdr['dry_blocks']+=net
        proof.update({'parent':PARENT,'region':REGION,'changedPackets':len(grouped),'regionSha256':sha(r),
                      'protectedEarlierPackets':len(protected),'deltaDryVoxels':net})
        hdr['composition']['rimeglassKettle']=proof
        with ZipFile(out,'x') as dst:
            for n,row in sorted(members.items()):
                stream=r if n==REGION else z.read(n)
                need(sha(stream)==row['sha256'],'Nonlocal native region ancestry drift')
                zip_item(dst,n,stream)
            zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
            zip_item(dst,'README.txt',b'Off glacial dry terrain and solid ice only; native world not installed.\n')
    return {**proof,'sha256':sha(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('inherited','host','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
