"""Optional Zapdos Gustbreak Moor: two connected contours and a split gauge."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from gzip import decompress
from hashlib import sha256
import json
from math import dist,exp,floor,hypot,sin
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import zlib

SIX='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
SPLIT='275706f612aeaf04b0a8506fb156722c606f6c76dcc0ee56d341dba43aa4c6df'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
R='region/r.4.-2.mca'
BASE='4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
N=(2166,146,-919)
S=(2239,142,-711)
STABLE=(2252,143,-672)
NW=(2200,146,-919)
SW=(2254,144,-711)
GAUGE=(2332,169,-839)
SECTIONS=((-948,2249,2293),(-931,2200,2328),(-912,2197,2355),(-889,2206,2381),
 (-861,2220,2398),(-830,2231,2418),(-804,2250,2402),(-779,2254,2410),
 (-752,2262,2390),(-730,2261,2345),(-710,2250,2309),(-696,2270,2293))
HIGH=(NW,(2243,156,-913),(2281,162,-889),(2310,167,-865),GAUGE,(2351,168,-821),
      (2345,163,-791),(2328,154,-761),(2290,146,-729),SW)
LOW=(NW,(2226,145,-899),(2256,141,-875),(2281,136,-852),(2270,136,-827),
     (2285,137,-795),(2291,138,-763),(2281,140,-743),(2268,142,-727),SW)
LEES=(
 ('North outwash toe',((2234,-882,6),(2241,-888,7),(2246,-881,5),(2244,-873,6))),
 ('Inner enclosed pocket',((2294,-846,7),(2301,-842,8),(2305,-833,6),(2297,-836,5),(2296,-827,7))),
 ('South boulder lee',((2305,-747,6),(2314,-745,7),(2310,-737,5),(2301,-741,6))),
)
NEAR=((1,0),(-1,0),(0,1),(0,-1))


def require(ok,s):
    if not ok:
        raise ValueError(s)


def digest(b):
    return sha256(b).hexdigest()


def pin(p,h):
    raw=p.read_bytes()
    require(digest(raw)==h,'Unpinned input '+p.name)
    return raw


def read(raw):
    from galespine_lee_spall import records,payload,parse_chunk
    packets=records(raw); cells={}
    for i,packet in packets.items():
        cx,cz=128+i%32,-64+i//32
        for (x,y,z),m in parse_chunk(payload(packet),cx,cz,extra_dry={'moss_block'},
                                     persistent_spruce=True).items():
            cells[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,cells


def sweep(old,mask):
    from rimefold_basin import line
    original={(x,z) for x,y,z in old}
    routes=[line(k) for k in ((N,NW),(S,SW),HIGH,LOW)]
    require(not ({(x,z) for x,y,z in routes[2][3:-3]} &
                 {(x,z) for x,y,z in routes[3][3:-3]}),'High and low contours merged outside forks')
    track={}
    for r in routes:
        for x,y,z in r:
            require(track.setdefault((x,z),y)==y,'Ambiguous shared grade')
    track.pop((N[0],N[2]));track.pop((S[0],S[2]))
    core={(x,z) for (z0,l,r),(z1,i,j) in zip(SECTIONS,SECTIONS[1:])
          for z in range(z0,z1+1)
          for x in range(round(l+(i-l)*(z-z0)/(z1-z0)),round(r+(j-r)*(z-z0)/(z1-z0))+1)}
    access=set()
    for r in routes[:2]:
        for idx,(x,y,z) in enumerate(r[1:],1):
            radius=min(5,idx//3)
            for u in range(-radius,radius+1):
                for v in range(-radius,radius+1):
                    if abs(u)+abs(v)<=radius and (x+u,z+v) not in original:
                        access.add((x+u,z+v))
    require(not (core|set(track))&original,'Candidate touches occupied columns')
    area=core|access|set(track)
    require(25000<=len(area)<=38000 and all((x//512,z//512)==(4,-2) and
        mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in area),'Out of verified Zapdos region or size')
    seams={(x,z) for x,z in area if any((x+u,z+v) in original for u,v in NEAR)}
    require(all(min(hypot(x-a,z-c) for a,b,c in (N,S))<=4 for x,z in seams),'Unexpected older-road interface')
    shade={}
    for (x,z),y in track.items():
        for dx in range(-10,11):
            for dz in range(-10,11):
                at=x+dx,z+dz; d=hypot(dx,dz)
                if d<=10 and at in area:
                    shade[at]=min((d,y),shade.get(at,(999,0)))
    lee_centers=((2241,-882),(2297,-837),(2308,-742))
    low={(x,z) for x,y,z in routes[3]}
    base={};tops={};zones={}
    for x,z in sorted(area):
        # Ground response uses large bedrock contours rather than random bumps.
        # Iron-dark scoured seams converge on the dry tuff cleft, while frost is
        # deliberately absent from this low-elevation Zapdos wind moor.
        ridge_axis=2338+.0023*(z+835)**2
        ridge=26*exp(-((x-ridge_axis)/37)**2-((z+843)/92)**2)
        scoured_axis=2280+15*sin((z+850)/41)
        cleft=10*exp(-((x-scoured_axis)/16)**2-((z+822)/89)**2)
        toe=5*exp(-((x-2208)/44)**2-((z+899)/60)**2)
        bluff=7*exp(-((x-2386)/28)**2-((z+790)/38)**2)
        ground=142+ridge-cleft+toe+bluff+1.75*sin((x+.4*z)/31)+(z+810)*.016
        lee=min(hypot(x-u,z-v) for u,v in lee_centers)
        pale=abs(x-(ridge_axis-12))<2.4 and ridge>14
        if lee<12 and ridge<17: mat,zone='moss_block','Sheltered moss pockets'
        elif pale: mat,zone='calcite','Exposed mineral rib'
        elif ridge>13 or bluff>4: mat,zone=('smooth_basalt' if ridge>16 and sin((z-.35*x)/13)>.35 else 'basalt'),'Wind-scoured dark shoulder'
        elif cleft>4.4: mat,zone='tuff','Dry eroded cleft'
        else: mat,zone=('tuff' if toe>1.7 else 'andesite'),'Mineral moor'
        d,y=shade.get((x,z),(999,0))
        weight=max(0,1-d/10)
        h=track.get((x,z),round(ground*(1-weight)+y*weight))-1
        if (x,z) in track:
            mat='tuff' if (x,z) in low else 'polished_andesite'
            zone='Graded dry tread'
        tops[x,z]=h;zones[x,z]=zone
        for v in range(h-4,h+1):
            base[x,v,z]=mat if v==h else 'tuff' if v==h-1 else 'stone'
    # Individual rooted wind-short trees in the three named sheltered pockets;
    # species palette is pinned native spruce with explicit dry persistent leaf states.
    trees=[]
    for region,rows in LEES:
        for i,(x,z,h) in enumerate(rows):
            if (x,z) not in area or shade.get((x,z),(999,0))[0]<4 or zones[x,z]!='Sheltered moss pockets':
                continue
            root=tops[x,z]
            for v in range(1,h+1):
                base[x,root+v,z]='spruce_log'
            offset=-1 if region=='North outwash toe' else 1
            for dy,w in ((h-3,2),(h-2,1),(h-1,2 if i%2==0 else 1),(h,1),(h+1,0)):
                for u in range(-w,w+1):
                    for v in range(-w,w+1):
                        a,b=x+u+(offset if dy>=h else 0),z+v
                        if (a,b) not in area or abs(u)+abs(v)>w+1 or shade.get((a,b),(999,0))[0]<3:
                            continue
                        if root+dy>tops[a,b]+3:
                            base.setdefault((a,root+dy,b),'spruce_leaves')
            trees.append((region,x,root,z,h))
    require(len(trees)>=7 and len(set(t[0] for t in trees))>=2,'Sheltered tree placements thinned excessively')
    # Split Gauge: two deliberate, carved basalt cleats. One sits on the exposed
    # bank, one on the lee wing. Inlaid tip is the target from the existing high
    # contour. This is scenery, not a generic building or new gathering node.
    fins={
      (2325,-843):5,(2326,-843):7,(2327,-843):6,(2328,-843):4,
      (2325,-842):4,(2326,-842):6,(2327,-842):5,(2328,-842):3,
      (2327,-836):5,(2328,-836):6,(2329,-836):4,(2330,-836):3,
      (2327,-835):4,(2328,-835):5,(2329,-835):4,(2330,-835):2,
    }
    ornaments={}
    for (x,z),h in fins.items():
        x-=4
        require((x,z) not in track and shade.get((x,z),(999,0))[0]>=2,'Split Gauge blocks trail margin')
        foot=tops[x,z]
        for j in range(1,h+1):
            m='calcite' if j==h and h>=6 else 'smooth_basalt' if j>=h-2 else 'basalt'
            ornaments[x,foot+j,z]=m
    for x,z in ((2322,-841),(2323,-841),(2323,-840)):
        floor_=tops[x,z]
        require((x,z) not in track and shade.get((x,z),(999,0))[0]>=2,'Instrument escaped side perch')
        ornaments[x,floor_+1,z]='stone_bricks'
        ornaments[x,floor_+2,z]='stripped_spruce_log' if z!=-840 else 'polished_andesite'
        if z==-840:ornaments[x,floor_+3,z]='copper_block'
    require(not (ornaments.keys()&base.keys()),'Gauge overlaps other authored voxels')
    base.update(ornaments)
    return base,tops,zones,trees,ornaments,routes,seams


def check(old,add,tops,routes,ornaments):
    from galespine_lee_spall import walk
    b=old|add
    originals=[walk(old,STABLE,p) for p in (N,S)]
    require(all(all(b.get((x,y-1,z))==old.get((x,y-1,z)) and (x,y,z) not in b and (x,y+1,z) not in b
                    for x,y,z in p) for p in originals),'Existing approach path changed')
    trail=set()
    for path in routes:
        trail.update((x,z) for x,y,z in path if (x,z) in tops)
        for x,y,z in path:
            require((x,y-1,z) in b and not any((x,y+i,z) in b for i in range(3)),'New signed stance lacks support/air')
        for (x,y,z),(a,h,c) in zip(path,path[1:]):
            require(abs(x-a)+abs(z-c)==1 and abs(y-h)<=1 and
                    all((u,min(y,h)+2,v) not in b for u,v in ((x,z),(a,c))),'New path step obstructed')
    start=(GAUGE[0],GAUGE[2]);seen={start};q=deque([start])
    while q:
        x,z=q.popleft()
        for u,v in NEAR:
            p=x+u,z+v
            if p in seen or p not in tops:
                continue
            h=tops[p];g=tops[x,z]
            if abs(g-h)<=1 and all((p[0],h+k,p[1]) not in b for k in (1,2)) and all(
                    (a,min(h,g)+3,d) not in b for a,d in (p,(x,z))):
                seen.add(p);q.append(p)
    require(trail<=seen and len(seen)>=22000,'Moor floor failed wide-area exploration check')
    # Positive first-solid visual witness from real signed ridge posture.
    eye=tuple(n+.5 for n in GAUGE);eye=(eye[0],GAUGE[1]+1.62,eye[2])
    def hit(target):
        n=max(1,int(dist(eye,target)*64))
        for i in range(1,n+1):
            p=tuple(floor(a+(t-a)*i/n) for a,t in zip(eye,target))
            if p in b:return p
    seen_orn=[]
    for p,m in ornaments.items():
        if m not in ('calcite','copper_block'):continue
        target=tuple(v+.5 for v in p)
        other=tuple(2*a-t for a,t in zip(eye,target))
        if hit(target)==p and hit(other)!=p:
            seen_orn.append((p,round(dist(eye,target),3),m))
    require(bool(seen_orn),'No sightline to hand-authored Split Gauge')
    return len(seen),[len(p)-1 for p in originals],seen_orn


def encode(raw,packets,add):
    from galespine_lee_spall import records,payload,parse_chunk,chunk_nbt,SECTOR,chunk_key
    group=defaultdict(dict)
    for (x,y,z),m in add.items():group[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    out=dict(packets)
    for (cx,cz),delta in sorted(group.items()):
        i=chunk_key(cx,cz)
        if i in packets:
            source=payload(packets[i]);base=parse_chunk(source,cx,cz,extra_dry={'moss_block'},persistent_spruce=True)
            require(chunk_nbt(cx,cz,base,persistent_spruce=True)==source,'Old metadata cannot be retained')
        else:
            base={}
        require(not (base.keys()&delta.keys()),'Native voxel collision')
        comp=zlib.compress(chunk_nbt(cx,cz,base|delta,persistent_spruce=True),9)
        packet=(len(comp)+1).to_bytes(4,'big')+b'\x02'+comp
        out[i]=packet+bytes((-len(packet))%SECTOR)
    head=bytearray(SECTOR);n=2
    for i,packet in sorted(out.items()):
        i0=4*i;s=len(packet)//SECTOR
        head[i0:i0+4]=n.to_bytes(3,'big')+bytes([s]);n+=s
    return bytes(head)+raw[SECTOR:2*SECTOR]+b''.join(p for _,p in sorted(out.items())),len(group)


def write(path,files):
    with ZipFile(path,'x') as z:
        for n,value in sorted(files.items()):
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),value,compress_type=ZIP_DEFLATED,compresslevel=9)


def main(a):
    sys.path[:0]=[str(a.world.resolve()/n) for n in ('continental','platform','')]
    from sparse_world import parse_masks
    pin(a.six,SIX);pin(a.splitreed,SPLIT)
    mask=parse_masks(json.loads(decompress(pin(a.mask,MASK))))['zapdos']
    with ZipFile(a.six) as z,ZipFile(a.splitreed) as q:
        require(R not in q.namelist() and 'region/r.1.1.mca' in q.namelist(),'Splitreed is not disjoint')
        raw=z.read(R)
    require(digest(raw)==BASE,'Exact old Gustbreak region required')
    packets,old=read(raw)
    blocks,tops,zones,trees,ornaments,routes,seams=sweep(old,mask)
    reach,old_steps,rays=check(old,blocks,tops,routes,ornaments)
    new,changes=encode(raw,packets,blocks)
    new_packets,decoded=read(new)
    same=sum(new_packets[i]==p for i,p in packets.items())
    require(decoded==old|blocks and len(new_packets)-same==changes and new[4096:8192]==raw[4096:8192],
            'Exact native block diff or packet locality failed')
    result={'schema':'origins/gustbreak-moor-private/1','name':'Gustbreak Moor','poi':'Split Gauge',
            'sourceSix':SIX,'separateSplitreed':SPLIT,'mask':MASK,'region':R,
            'sourceRegion':BASE,'candidateRegion':digest(new),'newColumns':len(tops),'oldColumnsChanged':0,
            'newBlocks':len(blocks),'addedChunks':len(new_packets)-len(packets),'unchangedOldPackets':same,
            'changedOrAddedPackets':changes,'connectedDryGroundColumns':reach,'groundBands':dict(Counter(zones.values())),
            'exactContacts':[N,S],'oldRoutesFromGalespineSteps':old_steps,'dryTrailSteps':[len(p)-1 for p in routes],
            'routePoints':routes,'oldInterfaceColumns':sorted(seams),'windShortSpruce':trees,
            'splitGaugeEyeStance':GAUGE,'surveyFirstHitWitnesses':rays,
            'noFluidOrResourceMarkers':True,'nativeWalkVerified':False,'serverStarted':False}
    write(a.out,{R:new,'Gustbreak-Moor-Proof.json':(json.dumps(result,indent=2)+'\n').encode()})
    receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(new_packets),
             'dry_blocks':len(decoded),'regions':{R:{'chunks':len(new_packets),'dry_blocks':len(decoded),'sha256':digest(new)}}}
    write(a.audit_out,{R:new,'geometry-receipt.json':(json.dumps(receipt,indent=2)+'\n').encode(),
        'README.txt':b'Exact private Gustbreak dry region only for official offline decoding. Not a saved world.\n'})
    print(json.dumps({k:v for k,v in result.items() if k!='routePoints'},indent=2))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','six','splitreed','mask','out','audit-out'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    require(a.out.resolve()!=a.audit_out.resolve() and not a.out.exists() and not a.audit_out.exists(),
            'Only new, distinct outputs are allowed')
    main(a)
