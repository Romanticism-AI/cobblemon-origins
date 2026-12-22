"""Three substantial rooted mid-corridor side landscapes, exact review only.

No old blocks touched. Individually shaped glacier, alluvial and volcanic
profiles, broad walkable interior behind real old road gates, naturally
steep perimeter crests. Not a reserve-wide fill or extra primary hunt bed.
"""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from hashlib import sha256
from math import exp,sin,cos,hypot
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','continental','qa','platform','moltres','wildlife','economy','zapdos')]
from sparse_world import parse_masks
from offline_anvil import parse_chunk,chunk_nbt
from galespine_lee_spall import records,payload
from stormlee_rainweir import rebuild,encode,zip_item
from verify_leegrass_final_meadow import raw_states
BASE='634e863b772e1933a68f5a5699ff2c46e35365c79398818dcf4c0e770924f601'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
D4=((1,0),(-1,0),(0,1),(0,-1))
D8=D4+((1,1),(1,-1),(-1,1),(-1,-1))
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
FLORA={'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}
# z, left shore, right shoulder, natural base terrain datum.
# These individually selected long profiles fit actual available native
# reserve around the old thin corridors; no square fill.
SITES={
'articuno':dict(name='Hangingwater Moraine Valley',bounds=(-2130,-1625,-1530,-1120),reverse=False,
profile=((-1518,-1838,-1812,104),(-1497,-1900,-1754,103),(-1472,-2018,-1670,104),(-1445,-2074,-1682,102),
(-1417,-2082,-1720,100),(-1384,-2065,-1681,97),(-1352,-2059,-1666,95),(-1313,-2022,-1713,96),
(-1278,-2001,-1732,92),(-1242,-1981,-1689,92),(-1210,-1940,-1737,88),(-1181,-1875,-1741,84),
(-1155,-1812,-1749,86),(-1138,-1777,-1763,87)),
gate=((-2054,98,-1368),(-2053,97,-1367),(-2053,98,-1366),(-2052,96,-1365),(-2052,96,-1364),(-2051,95,-1363),(-2051,95,-1362),(-2050,95,-1361),(-2050,95,-1360),(-2049,95,-1359),(-2049,95,-1358),(-2048,96,-1357),(-2047,97,-1356),(-2047,97,-1355),(-2046,97,-1354),(-2046,97,-1353),(-2045,96,-1352)),
eye=(-2050,95,-1360),oldAnchor=(-1791,84,-1092),
places=(('Glacial Runoff Meadow',-1905,-1375),('Upper Moraine Shoulder',-1760,-1300),('North Driftwood Grove',-1835,-1435)),
trees=((-1930,-1415),(-1902,-1410),(-1860,-1435),(-1882,-1427),(-1810,-1420),(-1845,-1360),(-1825,-1358),(-1770,-1360),(-1890,-1305),(-1867,-1315),(-1790,-1270),(-1845,-1220),(-1745,-1255),(-1940,-1270),(-1930,-1292),(-1790,-1435),(-1850,-1275))),
'zapdos':dict(name='Fulgar Alluvial March',bounds=(1940,2480,285,745),reverse=True,
profile=((302,2300,2322,96),(328,2197,2328,94),(356,2110,2320,96),(382,2072,2308,97),
(411,2027,2310,95),(443,2064,2302,96),(471,2005,2290,94),(508,2013,2280,91),
(548,1971,2268,91),(580,2016,2250,89),(611,2056,2323,90),(640,2106,2380,89),
(675,2272,2409,90),(705,2380,2421,89),(720,2400,2417,89)),
gate=((2280,97,457),(2280,98,458),(2281,98,456),(2282,98,455),(2283,98,453),(2283,98,454),(2284,98,451),(2284,98,452),(2285,96,448),(2285,97,449),(2285,98,450),(2286,94,444),(2286,95,445),(2286,96,446),(2286,97,447),(2287,94,442),(2287,95,443)),
eye=(2285,96,448),oldAnchor=(1534,69,672),
places=(('Sedge Terrace',2140,430),('Dry Floodplain Channel',2070,530),('Windbank Grove',2190,610)),
trees=((2170,385),(2194,396),(2160,430),(2134,430),(2080,445),(2120,490),(2095,477),(2050,515),(2077,530),(2135,555),(2111,547),(2090,590),(2115,584),(2180,625),(2156,617),(2250,640),(2227,630),(2210,365),(2182,355),(2130,398),(2158,474),(2071,565),(2215,544),(2195,570),(2260,650))),
'moltres':dict(name='Cinderline Ashen Ravine',bounds=(-2330,-1810,1275,1805),reverse=True,
profile=((1285,-1888,-1844,84),(1310,-1951,-1845,82),(1345,-2071,-1894,85),(1380,-2155,-1937,89),
(1415,-2197,-1984,91),(1451,-2266,-2048,90),(1487,-2280,-2064,88),(1522,-2288,-2069,87),
(1556,-2257,-2050,85),(1594,-2291,-2012,89),(1630,-2238,-1980,95),(1666,-2242,-2000,97),
(1704,-2194,-2001,87),(1742,-2153,-1983,84),(1770,-2070,-1940,90),(1790,-1957,-1931,93)),
gate=((-2052,92,1440),(-2051,92,1440),(-2050,92,1439),(-2054,93,1441),(-2053,93,1441),(-2058,93,1442),(-2057,93,1442),(-2056,93,1442),(-2055,93,1442),(-2063,93,1443),(-2062,93,1443),(-2061,93,1443),(-2060,93,1443),(-2059,93,1443),(-2066,93,1444),(-2065,93,1444),(-2064,93,1444),(-2068,92,1445),(-2067,92,1445),(-2070,91,1446),(-2069,92,1446),(-2071,91,1447),(-2072,91,1448),(-2073,91,1449),(-2074,91,1450),(-2075,90,1451),(-2075,90,1452),(-2076,90,1453),(-2077,90,1454),(-2078,90,1455),(-2078,90,1456)),
eye=(-2066,93,1444),oldAnchor=(-1755,96,1249),
places=(('Ash Scour Floor',-2160,1455),('Basalt Dike Shoulder',-2210,1535),('Cooled Clinker Shelf',-2125,1640)),
trees=())
}
def h(raw):return sha256(raw).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def region(cx,cz):return f'region/r.{cx//32}.{cz//32}.mca'
def opts(cx,cz):
    return dict(extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,
        commercial_shelf=(cx//32,cz//32) in {(-4,-4),(-2,1),(-3,1)},stormfern_hosts=(cx//32,cz//32)==(1,1),
        meltwater_sources=(cx,cz)==(-81,-28),rimewood_pool_sources=(cx,cz)==(-105,-96),
        rushwater_marsh_sources=(cx,cz) in {(57,34),(57,35),(58,34),(58,35)})
def read_tops(z,bounds):
    xa,xb,za,zb=bounds;occupied=set();top={};cache={}
    for cz in range(za//16,zb//16+1):
        for cx in range(xa//16,xb//16+1):
            n=region(cx,cz)
            if n not in z.namelist():continue
            if n not in cache:cache[n]=records(z.read(n))
            p=cache[n].get(cx%32+32*(cz%32))
            if p is None:continue
            for (x,y,z0),m in parse_chunk(payload(p),cx,cz,**opts(cx,cz)).items():
                X,Z=cx*16+x,cz*16+z0
                if xa<=X<=xb and za<=Z<=zb:
                    occupied.add((X,Z))
                    if m not in FLORA:top[X,Z]=max(y,top.get((X,Z),-999))
    return occupied,top
def profile(cfg,z):
    rows=cfg['profile']
    for i,(A,B) in enumerate(zip(rows,rows[1:])):
        za,xa,Xa,ya=A;zb,xb,Xb,yb=B
        if za<=z<=zb:
            t=(z-za)/(zb-za);d=z-rows[0][0];span=rows[-1][0]-rows[0][0]
            C=rows[max(0,i-1)];D=rows[min(len(rows)-1,i+2)]
            def hermite(k):
                a,b=A[k],B[k];m0=(B[k]-C[k])*(zb-za)/(B[0]-C[0]);m1=(D[k]-A[k])*(zb-za)/(D[0]-A[0])
                return (2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b+(t**3-t*t)*m1
            taper=sin(3.141592653589793*d/span)
            le=round(hermite(1)+taper*(9*sin(d/23)+5*sin(d/61)+3*sin(d/13)))
            ri=round(hermite(2)+taper*(14*sin(d/29+.4)+8*sin(d/73)+3*cos(d/16)))
            return min(le,ri-1),ri,hermite(3)
    raise ValueError('outside authored long profile')
def largest(foot):
    remain=set(foot);best=set();discard=[]
    while remain:
        start=remain.pop();group={start};q=deque([start])
        while q:
            x,z=q.popleft()
            for dx,dz in D4:
                c=x+dx,z+dz
                if c in remain:remain.remove(c);group.add(c);q.append(c)
        if len(group)>len(best):
            if best:discard.append(len(best))
            best=group
        else:discard.append(len(group))
    return best,sorted(discard,reverse=True)
def nearest(seeds,domain):
    dist={p:0 for p in sorted(seeds)};origin={p:p for p in dist};q=deque(dist)
    while q:
        x,z=p=q.popleft()
        for dx,dz in D4:
            c=x+dx,z+dz
            if c in domain and c not in dist:dist[c]=dist[p]+1;origin[c]=origin[p];q.append(c)
    return dist,origin
def terrain(cfg,realm,x,z,edge_distance):
    lo,hi,base=profile(cfg,z);u=(x-lo)/max(1,hi-lo)
    if cfg['reverse']:u=1-u
    v=(z-cfg['profile'][0][0])/(cfg['profile'][-1][0]-cfg['profile'][0][0])
    if realm=='articuno':
        channel=.28+.05*sin(z/37)+.025*sin(z/17)
        ridge=(23+8*sin(v*9+1.2))*exp(-((u-.82)/.22)**2)+15*exp(-((u-.58)/.16)**2-((v-.24)/.16)**2)+13*exp(-((u-.71)/.19)**2-((v-.68)/.17)**2)-7*exp(-((u-.59-.065*sin(v*8))/.06)**2)
        floor=-5*exp(-((u-channel)/.10)**2)+5*sin(v*5.8+u*2.4)
        detail=1.9*sin(x/13+z/17)+1.2*cos(x/9-z/21)
        height=base+ridge+floor+detail
    elif realm=='zapdos':
        channel=.37+.09*sin(z/49)+.035*sin(z/23)
        ridge=(17+6*sin(v*8+.5))*exp(-((u-.88)/.25)**2)+9*exp(-((u-.63)/.15)**2-((v-.40)/.19)**2)+5*exp(-((u-.22)/.14)**2-((v-.74)/.18)**2)
        floor=-4.8*exp(-((u-channel)/.09)**2)+4*exp(-((u-.13)/.10)**2)+2.5*sin(v*7+u*5)
        detail=1.0*sin(x/12-z/16)+.7*cos(x/7+z/22)
        height=base+ridge+floor+detail
    else:
        channel=.36+.07*sin(z/44)+.04*sin(z/19)
        ridge=(27+9*sin(v*9+.6))*exp(-((u-.81)/.23)**2)+18*exp(-((u-.53)/.17)**2-((v-.67)/.17)**2)+13*exp(-((u-.60)/.15)**2-((v-.22)/.13)**2)-9*exp(-((u-.68-.07*sin(v*6))/.065)**2)
        floor=-9*exp(-((u-channel)/.08)**2)+7*sin(v*7.5+u*6.4)
        detail=2.3*sin(x/13-z/18)+1.5*cos(x/8+z/19)
        height=base+ridge+floor+detail
    # Broad outer ridge shoulder raised before the final inaccessible
    # crest; old road gate taper is handled separately.
    height+=8*exp(-((edge_distance-10)/18)**2)
    return round(height)
def material(realm,x,z,y,top,barrier=False):
    depth=top-y;cfg=SITES[realm];lo,hi,base=profile(cfg,z);u=(x-lo)/max(1,hi-lo)
    if cfg['reverse']:u=1-u
    v=(z-cfg['profile'][0][0])/(cfg['profile'][-1][0]-cfg['profile'][0][0])
    phase=y-(base+.032*(x-lo)+2.2*sin(z/43))
    if realm=='articuno':
        channel=.28+.05*sin(z/37)+.025*sin(z/17)
        if depth>9:return 'stone'
        if depth in (6,7,8):return 'andesite' if phase%6<3 else 'stone'
        if depth in (3,4,5):return 'packed_ice' if abs(u-channel)<.065 else 'tuff' if phase%5<2 else 'stone'
        if depth:return 'tuff' if abs(u-channel)>.045 else 'packed_ice'
        exposure=sin(x/25+z/34+1.1*sin(z/49))+.62*cos(x/47-z/31)+.28*sin(x/9-z/17)
        winddrift=exp(-((u-.58)/.24)**2-((v-.64)/.24)**2)+.7*exp(-((u-.81)/.13)**2-((v-.19)/.18)**2)
        if abs(u-channel)<.016:return 'packed_ice' if sin(z/19)+.4*cos(x/13)>.1 else 'blue_ice' if sin(z/8)>.7 else 'andesite'
        if abs(u-channel)<.036:return 'andesite' if exposure>.0 else 'tuff'
        if barrier:return 'snow_block' if top>base+9 and exposure<.15 else 'andesite' if exposure>.0 else 'tuff'
        if (top>base+10 and exposure<.34) or winddrift>.59 or (top<=base+10 and exposure<-.44):return 'snow_block'
        return 'andesite' if exposure>.32 else 'stone' if top>base+22 and exposure>.04 else 'tuff'
    if realm=='zapdos':
        channel=.37+.09*sin(z/49)+.035*sin(z/23)
        if depth>9:return 'stone'
        if depth in (6,7,8):return 'andesite' if phase%6<2.5 else 'tuff'
        if depth in (3,4,5):return 'clay' if abs(u-channel)<.09 else 'tuff'
        if depth:return 'clay' if abs(u-channel)<.04 else 'tuff'
        moisture=sin(x/36+z/49+.7*sin(z/31))+.62*cos(x/23-z/39)+.31*sin(x/11+z/17)
        if abs(u-channel)<.023:return 'clay' if moisture>.0 else 'tuff'
        if abs(u-channel)<.058:return 'moss_block' if moisture>-.45 else 'clay'
        if barrier:return 'andesite' if moisture>.32 else 'tuff' if moisture>-.65 else 'moss_block'
        if abs(u-channel)<.31 and moisture>-.25 or exp(-((u-.71)/.18)**2-((v-.72)/.26)**2)>.52:return 'moss_block'
        return 'andesite' if u>.64 and moisture>.30 else 'clay' if abs(u-channel)<.19 and moisture<-.53 else 'tuff'
    channel=.36+.07*sin(z/44)+.04*sin(z/19)
    if depth>9:return 'basalt' if phase%9>2 else 'stone'
    if depth in (6,7,8):return 'blackstone' if phase%7>2.6 else 'basalt'
    if depth in (3,4,5):return 'smooth_basalt' if abs(u-channel)<.085 else 'basalt' if phase%6<4 else 'terracotta'
    if depth:return 'tuff' if abs(u-channel)<.045 else 'blackstone' if phase%5>2.2 else 'basalt'
    vein=sin(x/39+z/47+1.3*sin(z/61))+.58*cos(x/21-z/33)+.24*sin(x/8+z/19)
    if abs(u-channel)<.018:return 'terracotta' if vein>.4 else 'tuff'
    if abs(u-channel)<.047:return 'smooth_basalt' if vein>-.32 else 'tuff'
    if barrier or top>base+19:return 'blackstone' if vein>.4 else 'basalt' if vein>-.45 else 'smooth_basalt'
    if u<.54:return 'terracotta' if vein>.53 else 'tuff' if vein>-.36 else 'smooth_basalt'
    return 'blackstone' if vein>.32 else 'basalt' if vein>-.45 else 'tuff'
def design(realm,cfg,occupied,top,mask):
    p=cfg['profile'];foot=set()
    for z in range(p[0][0],p[-1][0]+1):
        l,r,_=profile(cfg,z)
        for x in range(l,r+1):
            if (x,z) in occupied:continue
            if mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):foot.add((x,z))
    foot,discarded=largest(foot);need(len(foot)>=70000,'broad reserve acreage too small '+realm)
    gate_old={p[:1]+p[2:]:p[1]-1 for p in cfg['gate']}
    need(all(top.get(p)==y for p,y in gate_old.items()),'exact known gate top changed')
    gate_refs=defaultdict(list)
    for (x,z),y in gate_old.items():
        for dx,dz in D4:
            q=x+dx,z+dz
            if q in foot:gate_refs[q].append(y)
    gates=set(gate_refs);need(len(gates)>=15,'broad actual old gate omitted')
    gate_height={p:round(sum(v)/len(v)) for p,v in gate_refs.items()}
    need(all(max(v)-min(v)<=2 for v in gate_refs.values()),'old gate heights incompatible')
    # Exact old gate band excluded from otherwise naturally steep rim.
    # Every other old boundary is raised beyond both old and inner standable
    # top levels, so there can be no unintended dry shortcut under it.
    oldrim={p for p in foot if any((p[0]+dx,p[1]+dz) in occupied for dx,dz in D8)}-gates
    domain=foot|occupied
    newrim={p for p in foot if any((p[0]+dx,p[1]+dz) not in domain for dx,dz in D8)}-gates
    rim=oldrim|newrim
    interior=foot-rim
    reachable,_=nearest(gates,interior);rim|=interior-reachable.keys();interior=set(reachable)
    need(len(interior)>len(foot)*.80,'too little broad walkable interior')
    edges,_=nearest(rim,foot);gdist,gsource=nearest(gates,interior)
    H={}
    for x,z in interior:
        p=x,z;y=terrain(cfg,realm,x,z,edges[p]);d=gdist[p];anchor=gate_height[gsource[p]]
        if d<22:y=round(anchor+(y-anchor)*d/22)
        H[p]=y
    H.update(gate_height)
    # Enforce continuous gentle neighboring slopes in all traversable
    # new terrain (D4 change at most one; D8 implied at most two).
    # Multi-source monotone relaxation never changes a pinned gate height.
    q=deque(sorted(H));inq=set(H)
    while q:
        p=q.popleft();inq.discard(p);y=H[p];x,z=p
        for dx,dz in D4:
            n=x+dx,z+dz
            if n not in H:continue
            if H[n]>y+1:
                if n in gates:
                    need(p not in gates,'incompatible adjacent pinned gate heights')
                    H[p]=H[n]-1
                    if p not in inq:q.append(p);inq.add(p)
                else:
                    H[n]=y+1
                    if n not in inq:q.append(n);inq.add(n)
            elif H[n]<y-1 and p in gates:
                need(n not in gates,'incompatible adjacent pinned gate heights')
                H[n]=y-1
                if n not in inq:q.append(n);inq.add(n)
    need(all(H[p]==v for p,v in gate_height.items()) and all(abs(y-H[q])<=1 for p,y in H.items() for dx,dz in D4 if (q:=(p[0]+dx,p[1]+dz)) in H),'gentle interior slope constraint failed')
    # High broken natural perimeter. Greater than every nearby lower
    # interior or original top, not a uniform visible man-made wall.
    for x,z in rim:
        p=x,z;base=terrain(cfg,realm,x,z,edges[p]);adj=[H[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in H and q in interior]
        adj += [top[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in top]
        H[p]=max([base+5+round(3*sin(x/21-z/29))]+[y+3+round(2*max(0,sin(x/13+z/21))) for y in adj])
    need(H.keys()==foot,'profile heights incomplete')
    # Hand-sited local reference destinations are actual plain dry cells
    # selected within the individual profile, not registered landmarks.
    endpoints={}
    for name,x,z in cfg['places']:
        options=[(hypot(X-x,Z-z),X,Z) for X,Z in interior if abs(X-x)<=10 and abs(Z-z)<=10 and edges[X,Z]>=5]
        need(options,'missing intended broad destination '+name)
        _,X,Z=min(options);endpoints[name]=(X,H[X,Z]+1,Z)
    protected={p[::2] for p in endpoints.values()}|gates
    features={}
    # Separate rooted wind-shaped custom trees. Each manually chosen
    # grove center expands into irregular nearby individual sites;
    # no procedural noise-spam or tree at any gate/outer crest.
    if realm!='moltres':
        offsetsets=(
            ((-8,-3,1),(2,-8,2),(9,1,3),(-2,7,2)),
            ((-5,-9,2),(6,-3,1),(3,6,3),(-8,3,2),(0,0,1)),
            ((-9,0,3),(0,-6,1),(8,5,2),(-1,9,2)),
            ((-8,-6,1),(5,-7,3),(10,3,1),(-5,8,2),(1,0,2)),
            ((-4,-10,2),(7,-4,1),(6,7,3),(-6,5,1)),
            ((-10,-2,3),(1,-8,1),(8,-1,2),(4,10,1),(-6,7,2)))
        for grove,(cx,cz) in enumerate(cfg['trees']):
            for dx,dz,variant in offsetsets[grove%len(offsetsets)]:
                x,z=cx+dx,cz+dz;p=x,z
                if p not in interior or gdist[p]<14 or edges[p]<8 or any(hypot(x-X,z-Z)<6 for X,Z in protected):continue
                area={(x+a,z+b) for a in range(-4,7) for b in range(-4,5)}
                if not area<=interior or max(H[q] for q in area)-min(H[q] for q in area)>5:continue
                base=H[p];height={1:9,2:11,3:14}[variant];tree={}
                def put(x0,y0,z0,k):
                    if (x0,z0) in interior and y0>H[x0,z0]:tree[x0,y0,z0]=k
                for i in range(1,height+1):
                    shift=int(i>=5)+int(i>=9);put(x+shift,base+i,z,'spruce_log')
                    if i in (5,9):put(x+shift-1,base+i,z,'spruce_log')
                tip=x+int(height>=5)+int(height>=9);Y=base+height
                for k,(dx0,dz0) in enumerate(((-1,0),(1,1),(2,-1),(0,-2))):
                    for i in range(1,3):put(tip+dx0*i//2,Y-3+k%2,z+dz0*i//2,'spruce_log')
                for j,rx,rz in ((-5,3,3),(-4,4,3),(-3,3,4),(-2,3,2),(-1,2,2),(0,1,2),(1,1,1)):
                    for ax in range(-rx,rx+1):
                        for az in range(-rz,rz+1):
                            if (ax/rx)**2+(az/rz)**2>1.16 or (ax*3+az*5+j)%11==0:continue
                            q=(tip+ax+int(j>=-2),Y+j,z+az)
                            if tree.get(q)!='spruce_log':put(*q,'spruce_leaves')
                root=(x,base+1,z);seen={root};queue=deque([root])
                while queue:
                    q=queue.popleft()
                    for d in D6:
                        n=tuple(a+b for a,b in zip(q,d))
                        if n in tree and n not in seen:seen.add(n);queue.append(n)
                # Only face-connected living branches retained. Reject tree
                # overlaps, rather than paste duplicate crowns.
                tree={q:tree[q] for q in seen}
                if features.keys()&tree.keys() or len(tree)<50:continue
                features.update(tree);protected.add((x,z))
    # Low flora patches follow actual moist soil mass and existing
    # surface grades; no planted logs/ferns anywhere on the access gate.
    if realm=='zapdos':
        for x,z in sorted(interior):
            p=x,z;y=H[p]
            if gdist[p]<12 or edges[p]<6 or (x,z) in protected:continue
            if material(realm,x,z,y,y)!='moss_block':continue
            if sin(x/8+z/17)+cos(x/19-z/8)<1.18 or (x*3+z*7)%11 not in (0,1):continue
            q=x,y+1,z
            if q not in features:features[q]='fern' if (x+z)%3==0 else 'short_grass'
    # Exact native rooted volume bottom chosen to overlap every
    # adjacent lower column (including original old contacts). Avoid
    # deep generic towers under every terrain column.
    floors={}
    for x,z in foot:
        p=x,z;adj=[H[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in H]
        adj += [top[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in top]
        floors[p]=min([H[p]-14]+[y-8 for y in adj])
    need(all(any((p[0]+dx,p[1]+dz) in occupied for dx,dz in D4) or any((p[0]+dx,p[1]+dz) in foot for dx,dz in D4) for p in foot),'isolated new column')
    # Preview-only native selected location proofs carried in receipt.
    report={'name':cfg['name'],'authoredColumns':len(foot),'prospectiveInteriorColumns':len(interior),'perimeterCrestColumns':len(rim),
            'oldGateVertices':cfg['gate'],'newGateColumns':sorted(gates),'oldAnchor':cfg['oldAnchor'],'oldEye':cfg['eye'],
            'broadDestinations':endpoints,'discardedDetachedFootprintComponents':discarded,'newFeatures':dict(Counter(features.values())),
            'heightSpan':[min(H.values()),max(H.values())],'minimumRootY':min(floors.values()),
            'noOldOccupiedColumnsRewritten':True,'visualApproval':False,'runtimeActivated':False}
    return H,floors,rim,features,report

def build(parent,mask,out):
    need(h(parent.read_bytes())==BASE and h(mask.read_bytes())==MASK,'wrong exact previous world/mask')
    masks=parse_masks(json.loads(decompress(mask.read_bytes())))
    with ZipFile(parent) as old:
        meta=json.loads(old.read('geometry-receipt.json'));reg=meta['regions'];need(len(reg)==55 and set(old.namelist())==set(reg)|{'README.txt','geometry-receipt.json'},'wrong native region roster')
        additions=defaultdict(dict);features_all=defaultdict(dict);reports={};occupied_cols=set()
        for realm,cfg in SITES.items():
            occupied,top=read_tops(old,cfg['bounds'])
            H,floors,rim,features,report=design(realm,cfg,occupied,top,masks[realm]);need(not(set(H)&occupied_cols),'realm authored occupancy overlap');occupied_cols.update(H)
            for (x,z),height in H.items():
                cx,cz=x//16,z//16;n=region(cx,cz);need(n in reg,'landform extends beyond existing region roster')
                additions[n].setdefault(cx%32+32*(cz%32),[]).append((realm,x,z,height,floors[x,z],(x,z) in rim))
            for (x,y,z),m in features.items():
                cx,cz=x//16,z//16;n=region(cx,cz);features_all[n].setdefault(cx%32+32*(cz%32),{})[(x%16,y,z%16)]='minecraft:'+m
            reports[realm]=report;print(realm,report['authoredColumns'],report['prospectiveInteriorColumns'],report['heightSpan'],flush=True,file=sys.stderr)
        changed={};proofs={};total=0
        for n,by in sorted(additions.items()):
            raw=old.read(n);need(h(raw)==reg[n]['sha256'],'old region integrity');oldpack=records(raw);pack=dict(oldpack)
            rx,rz=map(int,n[9:-4].split('.'));added=0;witness=0;features=features_all[n]
            for i,cols in sorted(by.items()):
                cx,cz=rx*32+i%32,rz*32+i//32;options=opts(cx,cz);before=parse_chunk(payload(oldpack[i]),cx,cz,**options) if i in oldpack else {}
                new={}
                for realm,x,z,top,bottom,crest in cols:
                    for y in range(bottom,top+1):
                        new[x%16,y,z%16]='minecraft:'+material(realm,x,z,y,top,crest)
                for p,m in features.get(i,{}).items():need(p not in new,'feature overlapped authored soil');new[p]=m
                need(not before.keys()&new.keys(),'preexisting native cell overlap')
                chosen=dict(options);chosen.pop('extra_dry')
                data=chunk_nbt(cx,cz,before|new,**chosen);packed=encode(data)
                need(parse_chunk(data,cx,cz,**options)==before|new,'native readback differs')
                if i in oldpack:
                    a,b=raw_states(oldpack[i]),raw_states(packed)
                    need(all(b.get(p)==m for p,m in a.items()),'old native block properties changed')
                    witness+=len(a)
                pack[i]=packed;added+=len(new)
            native=rebuild(raw,pack);need(records(native)==pack,'region header changed packet table unexpectedly')
            need(all(pack[i]==v for i,v in oldpack.items() if i not in by),'old unrelated packet altered')
            row=reg[n];net=len(pack)-len(oldpack);row.update(sha256=h(native),chunks=row['chunks']+net,dry_blocks=row['dry_blocks']+added)
            meta['terrain_chunks']+=net;meta['dry_blocks']+=added;changed[n]=native;total+=added
            proofs[n]={'changedPackets':sorted(by),'newPackets':net,'newDryBlocks':added,'oldRawNativeStatesExact':witness,'sourceRegionSha256':h(raw)}
            print(n,len(by),net,added,file=sys.stderr,flush=True)
        review={'schema':'origins/mid-corridor-broad-landforms/2','base':BASE,'signedReserveMask':MASK,'realms':reports,'regions':proofs,
                'newTerrainColumns':len(occupied_cols),'newDryBlocks':total,'oldOccupiedCellsRemoved':0,'oldOccupiedCellsChanged':0,'rootDepthUsesDiagonalNeighborSupport':True,
                'sourceWaterPreserved':meta['source_water'],'unchangedRegions':len(reg)-len(changed),'newPrimaryHuntBeds':0,
                'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['midCorridorLandformInfill']=review
        with ZipFile(out,'x') as dest:
            for n,row in sorted(reg.items()):
                v=changed.get(n)
                if v is None:v=old.read(n)
                need(h(v)==row['sha256'],'region receipt differs');zip_item(dest,n,v)
            zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(dest,'README.txt',b'OFF three broad mid-corridor natural landforms, no extra hunt slots or runtime.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**review}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
