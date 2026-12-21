"""Ashford Channel: broad dry lower floodbench and off-road F070 ecology study (OFF)."""
from argparse import ArgumentParser
from collections import deque
from gzip import decompress
from hashlib import sha256
from math import exp,sin,cos,pi,dist,hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','qa','wildlife','moltres')]
from ashford_lower_wash import NUMEL,QUARRY,NORTH,SOUTH,BED as OLD_BED,STAND as OLD_STAND,read,REGIONS
from dove_gully_native_join import stance_graph,walk,reconstruct
from galespine_lee_spall import first_hit
from sparse_world import parse_masks
from stormlee_rainweir import rebuild,encode,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from galespine_lee_spall import records,payload
PARENT='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.-4.1.mca';SOURCE=REGIONS[(-4,1)]
CANDIDATE='9ba510028752f924a321832d5c49fd7173bbfc898de81540c1eb4ed245afd2e2'
CODEC='c9eed2684c10bc9705ecbcaf04905e4aab16ef8e59ba30d8e543d5b575b7f214'
BED=(-1582,86,745);STAND=(-1573,88,744)
D4=((1,0),(-1,0),(0,1),(0,-1));D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
OPTS=dict(persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
# Individual surveyed cross sections fan outward then narrow. Ridge
# crests move west with the meander; the lower basin bends around two
# old ash shelves rather than stretching the road in a rectangle.
PROFILE=((704,-1552,-1550,98),(708,-1573,-1561,100),(713,-1590,-1574,102),
         (719,-1609,-1592,106),(727,-1621,-1605,110),(735,-1637,-1617,114),
         (744,-1642,-1624,111),(752,-1645,-1625,113),(760,-1639,-1621,109),
         (765,-1624,-1607,105),(770,-1590,-1579,101),(774,-1551,-1549,93))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(b):return sha256(b).hexdigest()
def old_tops(w):
    t={}
    for x,y,z in w:t[x,z]=max(y,t.get((x,z),-255))
    return t
def profile(z):
    for (a,l,r,h),(b,L,R,H) in zip(PROFILE,PROFILE[1:]):
        if a<=z<=b:
            f=(z-a)/(b-a);return round(l+(L-l)*f),r+(R-r)*f,h+(H-h)*f
    raise ValueError(z)
def shape(old,m):
    t=old_tops(old);out={};types={};tops={}
    for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
        edges=[x for x,zz in t if zz==z and -1660<=x<=-1510]
        need(edges,'Old east bank missing')
        edge=min(edges);old_y=t[edge,z];lo,ridge,crest=profile(z)
        if lo>=edge:continue
        for x in range(lo,edge):
            need((x,z) not in t and -2048<=x<-1536 and 512<=z<1024,'Existing native column or wrong region')
            need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'Outside Moltres mask')
            d=edge-x
            # Old boundary grade fades through the first twelve columns.
            # A broader lower floor bends south and a broad eroded outer
            # watershed forms a continuous overhead backdrop.
            channel=-1581-5*sin((z-730)/25)
            floor=85+3.7*((z-746)/42)**2+1.6*sin((z-712)/19)
            base=floor+max(0,abs(x-channel)-13)*.075
            peak=(crest-base)*exp(-((x-ridge)/11.5)**2)
            # Eroded saddle and uneven leftward spur interrupt the old
            # overly even bowl silhouette. Only new western ridge moves.
            peak-=4.7*exp(-((z-740)/5.5)**2-((x-ridge)/8.5)**2)
            peak+=3.3*exp(-((z-727)/8.5)**2-((x-ridge+5)/12)**2)
            shape=base+peak+.90*sin((x+z*.39)/6.3)+.62*cos((z-x*.22)/7)
            blend=max(0,1-d/13)
            h=round((old_y-min(1,d*.1))*blend+shape*(1-blend))
            # Rock floor is 3×3 native supports. Broad gentle bench
            # around the floor and observer merges with the terrain.
            radius=hypot(x-BED[0],(z-BED[2])*1.14)
            if radius<=5:h=round((BED[1]-1)*max(0,1-(radius-1)/5)+h*min(1,max(0,(radius-1)/5)))
            r=hypot(x-STAND[0],(z-STAND[2])*1.12)
            if r<=4:h=round((STAND[1]-1)*max(0,1-r/4)+h*min(1,r/4))
            if max(abs(x-BED[0]),abs(z-BED[2]))<=1:h=BED[1]-1
            tops[x,z]=h
            # Broad correlated lithology zones, not diagonal modulo stripes.
            # Old orange road remains distinct; tuff and andesite dominate
            # the dry channel, with localized ochre wash pockets and exposed
            # black basalt fractured into weathered ribs on the watershed.
            cut=abs(x-channel)<7
            strata=sin((x+1601)/9.8+1.6*sin((z-720)/17))+.7*cos((z-731)/11.5+.43*sin(x/7))
            silt=((x+1569)/9)**2+((z-726)/12)**2<1 or ((x+1591)/10)**2+((z-758)/7)**2<1
            dark=peak>6.5
            if dark:
                face='blackstone' if strata>1.25 else 'smooth_basalt' if strata>.15 else 'basalt' if strata>-.93 else 'andesite'
            elif cut:
                face='tuff' if strata>-.7 else 'andesite'
            else:
                face='terracotta' if silt else 'andesite' if strata>.12 else 'tuff'
            low=max(62,min(78,h-9))
            for y in range(low,h+1):
                seam=76+round(2*sin((z-731)/19)+1.2*cos((x+1590)/24))
                if y==h:k=face
                elif y==seam and peak>5:k='tuff'
                elif y<h-4:k='basalt'
                elif y<h-2:k='smooth_basalt' if dark and strata>.4 else 'tuff'
                else:k='smooth_basalt' if dark else 'tuff'
                out[x,y,z]=k;types[k]=types.get(k,0)+1
    # Three local jagged blocks of collapsed basalt, spread in geology
    # groups alongside the warm F070 bed. Manual footprints slope back
    # into the terrain, preserving the clear east observation lane.
    for cx,cz,profile_ in (
        (-1591,744,((0,0,3),(-1,0,3),(0,-1,2),(-1,-1,2),(1,0,2),(0,1,2),(-2,0,2),(-2,-1,1),(0,-2,1),(1,1,1),(-1,2,1),(2,0,1),(1,-1,1),(-2,1,1))),
        (-1585,731,((0,0,2),(0,-1,2),(-1,0,2),(-1,1,1),(1,0,1),(1,-1,1))),
        (-1593,757,((0,0,3),(1,0,2),(0,1,2),(-1,1,2),(0,-1,1),(2,0,1),(-1,0,2),(-2,0,1),(1,1,1)))):
        for dx,dz,height in profile_:
            x,z=cx+dx,cz+dz;h=tops[x,z]
            for y in range(h+1,h+height+1):
                mat='smooth_basalt' if y==h+height and height<4 else 'blackstone' if y==h+height else 'basalt'
                out[x,y,z]=mat;types[mat]=types.get(mat,0)+1
            tops[x,z]+=height
    roots={p for p in out if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
    q=deque(roots);seen=set(roots)
    while q:
        p=q.popleft()
        for d in D6:
            v=tuple(a+b for a,b in zip(p,d))
            if v in out and v not in seen:seen.add(v);q.append(v)
    need(seen==out.keys() and bool(roots),'Disconnected bank or floating material')
    return out,tops,types,len(roots)
def check(old,add,tops):
    base=stance_graph(old);combined=old|add;g=stance_graph(combined)
    _,n0=walk(old,base,NUMEL);_,q0=walk(old,base,QUARRY)
    _,n=walk(combined,g,NUMEL);_,q=walk(combined,g,QUARRY)
    need((n0[QUARRY],n[QUARRY])==(1857,1857),'Old direct campaign route changed')
    need(all(n.get(k)==n0[k] for k in (NORTH,SOUTH,OLD_STAND,OLD_BED)),'Old signed wash approach shortened/blocked')
    need(all(n.get(k)==v for k,v in n0.items()) and all(q.get(k)==v for k,v in q0.items()),'An old reachable stance was shortened or blocked')
    need(700<=n[BED]<=1100 and 800<=q[BED]<=1250,'New habitat does not fill the progression gap')
    need(all(n.get((x,BED[1],z)) is not None and combined.get((x,BED[1]-1,z)) in ('tuff','andesite','terracotta','basalt','smooth_basalt') and all((x,BED[1]+y,z) not in combined for y in range(3)) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)),'Native proposed F070 bed not flat/dry/reachable')
    eye=(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5);aim=(BED[0]+.5,BED[1]+.65,BED[2]+.5)
    need(STAND in n and first_hit(combined,eye,aim) is None,'New approach lacks actual eye witness')
    occupied={p for p in n if dist(p,BED)<=4}
    p,A=walk(combined,g,STAND,occupied);a=reconstruct(p,NORTH)
    p,B=walk(combined,g,STAND,occupied|set(a[1:]));b=reconstruct(p,SOUTH)
    need(a and b and not set(a[1:])&set(b[1:]) and len(a)<100 and len(b)<100,'No independent dry retreat')
    _,north_return=walk(combined,g,NORTH,occupied|set(b[1:]));_,south_return=walk(combined,g,SOUTH,occupied|set(a[1:]))
    need(north_return.get(STAND)==len(a)-1 and south_return.get(STAND)==len(b)-1,'Retreat is not reciprocal with opposite lane blocked')
    near={(x,z) for x,y,z in n if (x,z) in tops}
    cover=sum(first_hit(combined,(BED[0]+.5,BED[1]+1.62,BED[2]+.5),(BED[0]+.5+25*cos(i*pi/8),BED[1]+1.62,BED[2]+.5+25*sin(i*pi/8))) is not None for i in range(16))
    return {'directNumelToCinderline':n[QUARRY],'NumelToNewBed':n[BED],'newBedToCinderline':q[BED],
            'viaBedExtra':n[BED]+q[BED]-n[QUARRY],'oldWashApproachDistances':{str(k):n[k] for k in (NORTH,SOUTH,OLD_STAND,OLD_BED)},
            'newReachableColumns':len(near),'newBed':BED,'oldObservationStand':OLD_STAND,'newObservationStand':STAND,
            'northRetreatEdges':len(a)-1,'southRetreatEdges':len(b)-1,'bedShelterRaysOf16':cover,'oldReachableSitesWithChangedDistance':sum(n.get(k)!=v for k,v in n0.items())}
def local(i,p):
    cx,cz=-128+i%32,32+i//32
    return cx,cz,parse_chunk(payload(p),cx,cz,**OPTS)
def export(parent,mask,catalog,out,codec):
    need(digest(parent.read_bytes())==PARENT and digest(mask.read_bytes())==MASK and digest(catalog.read_bytes())==CAT,'wrong exact inputs')
    c=json.loads(catalog.read_bytes());rows=c['registry']
    # Canonical catalog shape varies by project producer; verify family row,
    # species, Moltres assignment and review-only approval explicitly.
    if isinstance(rows,dict):rows=rows.values()
    row=next((r for r in rows if isinstance(r,dict) and r.get('id')=='F070'),None)
    if row is None:
        row=next((r for r in rows if isinstance(r,dict) and r.get('family_id')=='F070'),None)
    need(row is not None and row.get('species')=='Ekans' and 'Moltres' in row.get('realms',[]) and row.get('approval')=='agent_reviewed','wrong ecology row')
    old,_=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres'];add,tops,mats,roots=shape(old,m);review=check(old,add,tops)
    with ZipFile(parent) as base:
        raw=base.read(REGION);need(digest(raw)==SOURCE,'wrong exact Ashford native region')
        prior=records(raw);candidate=dict(prior);bins={}
        for (x,y,z),k in add.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]='minecraft:'+k
        for i,more in sorted(bins.items()):
            cx,cz=-128+i%32,32+i//32;before=local(i,prior[i])[2] if i in prior else {}
            need(not before.keys()&more.keys(),'old native voxel replaced')
            candidate[i]=encode(chunk_nbt(cx,cz,before|more,persistent_spruce=True,wetland_plants=True))
            need(local(i,candidate[i])[2]==before|more,'native packet readback changed')
        result=rebuild(raw,candidate);need(records(result)==candidate,'native record mismatch')
        receipt=json.loads(base.read('geometry-receipt.json'));regs=receipt['regions'];delta=len(candidate)-len(prior)
        regs[REGION]['sha256']=digest(result);regs[REGION]['dry_blocks']+=len(add);regs[REGION]['chunks']+=delta
        receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=delta;receipt['dry_columns']+=len(tops)
        review.update({'source':PARENT,'region':REGION,'newDeepRootedColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,
            'newPackets':delta,'changedPackets':sorted(bins),'materials':mats,'species':'F070 Ekans, review-only, L3',
            'installed':False,'visualApproval':False,'nativePlayer':False})
        receipt['composition']={'ashfordChannelFloodbench':review}
        with ZipFile(out,'x') as z:
            for n in sorted(regs):zip_item(z,n,result if n==REGION else base.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Ashford Channel lower floodbench geometry only.\n')
        changed={i:candidate[i] for i in bins};blob=rebuild(raw,changed);count=sum(len(local(i,p)[2]) for i,p in changed.items())
        r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(changed),'dry_blocks':count,'regions':{REGION:{'chunks':len(changed),'dry_blocks':count,'sha256':digest(blob)}}}
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed packet reader fixture.\n')
    need(digest(out.read_bytes())==CANDIDATE and digest(codec.read_bytes())==CODEC,'exact generated output changed')
    return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
    print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
