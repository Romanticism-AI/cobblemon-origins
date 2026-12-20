"""Articuno glacial ecotones on the exact previously unbuilt Whiteout lee."""
from argparse import ArgumentParser
from collections import Counter,deque
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json


import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from rimeglass_kettle import OLD,PARENT,SOLIDS,chunk_nbt,parse_chunk,rebuild_region,zip_item,need,records,payload,encode
from zapdos_windfold_grove import tree

REGION='region/r.-3.-5.mca'
SOURCE='526e44589aa5dcd57e1a6c8298f16fb4e11599c556d6bf3efb57ef25c9801f3d'
RX,RZ=-3,-5
X0,Z0=RX*512,RZ*512
H0=-1024
OPTS={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
MATS=('andesite','tuff','moss_block','snow_block','calcite','stone')
# Mapped as a curved slope system, not planted at fixed stride.
# Coordinates mark northwestern melt pocket, major lee at the foot of
# Whiteout ridge, and southward maturing woodland belts respectively.
STANDS=((-1441,-2471,41,30,.72),(-1389,-2448,38,47,.95),
 (-1406,-2269,37,42,1.10),(-1365,-2230,43,32,.90),
 (-1323,-2305,48,43,.90),(-1276,-2309,49,36,.91),
 (-1358,-2149,53,49,1.23),(-1290,-2183,42,57,1.16),
 (-1190,-2305,36,38,.78),(-1221,-2152,52,34,.94),
 (-1422,-2075,41,28,.74),(-1120,-2211,43,39,.86),
 (-1221,-2401,43,31,.87))
# Independently outlined snow pockets and wind corridors. Keep these open
# all the way through the lee woodland, not just around hand-picked cameras.
GLADES=((-1383,-2258,17,11),(-1344,-2293,15,10),(-1401,-2219,10,22),
        (-1332,-2180,16,13),(-1359,-2128,19,13),(-1275,-2171,12,17),
        (-1228,-2310,14,12),(-1412,-2472,13,11),(-1450,-2444,8,16))
ADJ=((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0))

def digest(raw):return sha256(raw).hexdigest()

def prng(x,z,salt=0):
    n=((x*0x1f123bb5)^(z*0x5f356495)^(salt*0x45d9f3b))&0xffffffff
    n=((n^(n>>16))*0x7feb352d)&0xffffffff
    n=((n^(n>>15))*0x846ca68b)&0xffffffff
    return ((n^(n>>16))&0xffffffff)/4294967296

def noise(x,z,k):
    x,z=int(x),int(z);a=x//k;b=z//k;u=(x%k)/k;v=(z%k)/k;u=u*u*(3-2*u);v=v*v*(3-2*v)
    return (1-v)*((1-u)*prng(a,b,k)+u*prng(a+1,b,k))+v*((1-u)*prng(a,b+1,k)+u*prng(a+1,b+1,k))

def coords(i):
    return RX*32+i%32,RZ*32+i//32

def decode(i,blob):
    return parse_chunk(payload(blob),*coords(i),**OPTS)

def read(a,raw,older):
    h=np.full((512,512),H0,dtype=np.int16); mats=np.full(h.shape,-1,dtype=np.int8)
    fresh=a.keys()-older.keys()
    need(all(a.get(i)==p for i,p in older.items()),'Exact inherited authored packet changed')
    need(all(a.get(i)==p for i,p in raw.items()) and len(fresh)==868,'Iceglass/Whiteout substrate lineage changed')
    for i,p in sorted(a.items()):
        x0,z0=i%32*16,i//32*16
        for (x,y,z),m in decode(i,p).items():
            if m in SOLIDS and y>h[z+z0,x+x0]:
                h[z+z0,x+x0]=y
                mats[z+z0,x+x0]=(MATS.index(m[10:]) if i in fresh else -1)
    return h,mats,fresh

def eco(h,mats):
    valid=h!=H0; editable=mats>=0
    nearest=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    ground=h[tuple(nearest)].astype(np.float32)
    fine=gaussian_filter(ground,3.4)
    rawgrad=np.gradient(gaussian_filter(ground,1.4))
    dz,dx=np.gradient(fine)
    slope=np.hypot(dx,dz)
    rough=np.hypot(*rawgrad)
    relief=gaussian_filter(ground,20)-fine
    row,col=np.indices(h.shape)
    # Winter prevailing winds enter from NW. Higher terrain directly upwind
    # gives lee protection; radially concave land collects drift/snowmelt.
    wind=np.maximum.reduce([(np.roll(fine,(off,off),axis=(0,1))-fine)/(off*1.414)
                              for off in (8,17,34)])
    outside=np.minimum.reduce([col,row,511-col,511-row])
    wind[outside<35]=0
    ground_edge=distance_transform_edt(valid)
    setback=distance_transform_edt(~(valid&~editable))
    canopy_field=np.zeros(h.shape,dtype=np.float32)
    for x,z,sx,sz,density in STANDS:
        a,b=col+X0-x,row+Z0-z
        canopy_field+=density*np.exp(-2*((a-.24*b)/sx)**2-2*(b/sz)**2)
    cloud=np.zeros(h.shape,dtype=np.float32)
    scatter=np.zeros(h.shape,dtype=np.float32)
    for j,i in zip(*np.nonzero(editable)):
        x,z=i+X0,j+Z0
        cloud[j,i]=.68*noise(x,z,23)+.32*noise(x,z,51)
        scatter[j,i]=.63*noise(x,z,7)+.37*noise(x,z,3)
    # Two sheltered aspects develop firs/snowpack at different elevations.
    # Snow/rock boundary is controlled by actual warm open slope, ledges,
    # and drift capture rather than e.g. a height-110 flood fill.
    snow=(h-122)*.046+1.16*wind+.20*relief-.95*slope+(cloud-.50)*1.8
    snowcover=(snow>.25)&(rough<.70)
    forest=canopy_field+.24*relief+wind*.97-np.maximum(h-97,0)*.026-.72*slope+(cloud-.45)*.96
    for x,z,rx,rz in GLADES:
        a,b=col+X0-x,row+Z0-z
        forest-=1.65*np.exp(-1.5*((a+.35*b)/rx)**2-1.5*(b/rz)**2)
    low_terrain=(h<120)&(snow<.41)&(slope<.53)
    cap=mats.copy()
    cap[editable & ((.65*slope+.18*relief+.83*scatter)>.64)]=1
    cap[editable & (forest>.59)&low_terrain&(scatter>.29)]=2
    cap[editable & snowcover]=3
    # White vertical mineral seams only on genuinely steep exposed
    # moraine faces; connected weathering varies coherently with strike.
    strike=np.sin((col+.39*row)/16.5)+(cloud-.48)*2.5
    ribs=editable&(slope>.48)&(rough>.51)&(relief<1.2)&(strike>.47)
    cap[ribs&(scatter>.44)]=4
    cap[ribs&(scatter<=.44)]=5
    # Feather into the independent unmodified region at outside boundaries.
    # Do not invent a perfectly straight line of trees/coarse materials.
    feather=(outside < (5+cloud*43)) | ((ground_edge<7)&(outside<58))
    cap[~editable|feather]=mats[~editable|feather]
    # Distinct woodlands share terrain but leave wet draws, old ground,
    # steep ribs and upper apparent snowline open. Each actual tree must
    # fit supported native terrain and no constructed old packets.
    growth=editable&(~feather)&(ground_edge>7)&(setback>11)&(h<120)&(h>74)&(slope<.34)&(rough<.44)&(forest>.53)
    return cap,growth,forest,feather,ribs

def grow(h,cap,growth,forest):
    j,i=np.nonzero(growth);forest_keys=[(int(x),int(z)) for z,x in zip(j,i)]
    forest_keys.sort(key=lambda p:(-float(forest[p[1],p[0]])*.55-prng(*p,53),p))
    ground={(int(x)+X0,int(z)+Z0):int(h[z,x]) for z,x in zip(*np.nonzero(h!=H0))}
    planted=[];anchors={};placement={};used=set()
    def closed(x,z):
        a,b=x-X0,z-Z0
        return not (0<=a<512 and 0<=b<512 and cap[b,a]>=0)
    for a,b in forest_keys:
        x,z=a+X0,b+Z0
        height=h[b,a]
        spacing=7+round(4*prng(x,z,7))+max(0,min(4,round((height-87)*.16)))
        if len(planted)>=720:break
        if any((x+u,z+v) in used for u in range(-spacing,spacing+1) for v in range(-spacing,spacing+1)
              if u*u+v*v<spacing*spacing):continue
        if any(closed(x+u,z+v) or abs(ground.get((x+u,z+v),-900)-height)>2
              for u,v in ((1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(0,2),(0,-2))):continue
        # Short flagged trees on the creep track and upper snowline, taller
        # forked/narrow leaders in protected deep gravel. Repeated seeds do
        # not alter growth trials or any previous native block.
        el=(height-82)/33;f=prng(x,z,44)
        mode=('flag' if el+f*.38>.70 else ('fork' if f<.33 else 'tall'))
        tall=int(7+4*prng(x,z,19)+(1.4 if mode=='tall' else -0.2))
        broad=3+int(prng(x,z,3)>.67 and mode!='flag')
        lean=1+int(prng(x,z,93)>.65)
        def block(X,Y,Z,kind,priority):
            if closed(X,Z) or Y<=ground.get((X,Z),999):return
            p=X,Y,Z
            if priority>=placement.get(p,('',-1))[1]:placement[p]='minecraft:'+kind,priority
        profile=(x,z,tall,broad,lean,1 if mode=='flag' else int(f>.63),6 if mode=='tall' else (5 if mode=='fork' else 4),mode)
        tree(ground,profile,block,set())
        anchor=x,int(height)+1,z
        need(placement.get(anchor,('',0))[0]=='minecraft:spruce_log','Conifer root is not above exact supporting floor')
        anchors[anchor]=mode;planted.append(profile);used.add((x,z))
    # Trim decoupled edge leaves caused by exact clipping. Verify every
    # remaining voxel connects by face to an actually supported root/log.
    roots={p for p,(m,_) in placement.items() if ground.get((p[0],p[2]))==p[1]-1 and m=='minecraft:spruce_log'}
    reached=set(roots);queue=deque(roots)
    while queue:
        x,y,z=queue.popleft()
        for dx,dy,dz in ADJ:
            p=x+dx,y+dy,z+dz
            if p in placement and p not in reached:reached.add(p);queue.append(p)
    need(set(anchors)<=reached and all(placement[p][0]=='minecraft:spruce_leaves' for p in placement.keys()-reached),'Floating custom wood')
    return {p:placement[p][0] for p in reached},anchors

def build(old,host,source,out,diagnostic=None):
    need(tuple(digest(p.read_bytes()) for p in (old,host,source))==(OLD,PARENT,SOURCE),'Wrong Articuno ancestry')
    with ZipFile(old) as o,ZipFile(host) as z,ZipFile(source) as s:
        rcpt=json.loads(z.read('geometry-receipt.json'));r=z.read(REGION);a=records(r);older=records(o.read(REGION));primary=records(s.read(REGION))
        h,m,fresh=read(a,primary,older)
        cap,growth,forest,feather,ribs=eco(h,m)
        plants,anchors=grow(h,cap,growth,forest);group={}
        for (x,y,zz),kind in plants.items():
            X,Z=x-X0,zz-Z0;i=(X//16)+32*(Z//16)
            need(i in fresh,'Woodland extends into an inherited packet')
            group.setdefault(i,{})[X%16,y,Z%16]=kind
        stats=Counter();edited={};allchanged=dict(a)
        for i in sorted(fresh):
            x0,z0=i%32*16,i//32*16
            oldv=decode(i,a[i]);v=oldv.copy();cx,cz=coords(i)
            for (x,y,zz),fromm in oldv.items():
                c,d=x+x0,zz+z0;Y=h[d,c]
                target=cap[d,c]
                if y==Y and m[d,c]!=target:
                    new='minecraft:'+MATS[target];v[x,y,zz]=new;stats['cap:'+new[10:]]+=1
                elif (target in (4,5) and y<Y and y>=Y-3 and fromm=='minecraft:andesite'
                      and 0<c<511 and 0<d<511 and min(h[d-1,c],h[d+1,c],h[d,c-1],h[d,c+1])<y):
                    v[x,y,zz]='minecraft:'+MATS[target];stats['exposedFace:'+MATS[target]]+=1
            extras=group.get(i,{})
            need(not oldv.keys()&extras.keys(),'Forest attempts to overwrite original support')
            v.update(extras)
            if v==oldv:continue
            packed=chunk_nbt(cx,cz,v,**{k:t for k,t in OPTS.items() if k!='extra_dry'})
            need(parse_chunk(packed,cx,cz,**OPTS)==v,'Native packet readback mismatch')
            packet=encode(packed);edited[i]=packet;allchanged[i]=packet
        native=rebuild_region(r,allchanged)
        need(records(native)==allchanged and all(allchanged[i]==oldp for i,oldp in older.items()),'Older native packets not exact')
        rcpt['regions'][REGION]['sha256']=digest(native);rcpt['regions'][REGION]['dry_blocks']+=len(plants);rcpt['dry_blocks']+=len(plants)
        receipt={'label':'Whiteout Lee Ecotones','parent':PARENT,'substrate':SOURCE,'region':REGION,
             'freshColumnsSurveyed':int(np.count_nonzero(m>=0)),'capAndFaceReplacements':dict(stats),
             'changedNativePackets':len(edited),'exactInheritedPackets':len(older),'coniferForms':dict(Counter(anchors.values())),
             'treeVoxelAdditions':len(plants),'terrainSupportHeightsUnchanged':True,'noPriorAuthoredVoxelChanged':True,
             'runtimeEnabled':False,'visualApproval':False,'nativeClient':False,'freezeMechanicsCreated':False}
        rcpt['composition']['whiteoutLeeEcotones']=receipt
        if diagnostic:
            np.savez_compressed(diagnostic,H=h,K=m,C=cap,A=np.array(list(anchors)),forest=forest)
        with ZipFile(out,'x') as result:
            for member,row in sorted(rcpt['regions'].items()):
                raw=native if member==REGION else z.read(member)
                need(digest(raw)==row['sha256'],'Unmodified region bytes changed')
                zip_item(result,member,raw)
            zip_item(result,'geometry-receipt.json',json.dumps(rcpt,sort_keys=True).encode()+b'\n')
            zip_item(result,'README.txt',b'Whiteout lee terrain ecology review only; no installation or active world.\n')
    return {**receipt,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('old','host','source','out'):p.add_argument(key,type=Path)
    p.add_argument('--diagnostic',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
