"""Exact additive Zapdos floodplain draft. Dry Anvil plus an inert retained-source blueprint."""
import argparse,json,sys
from collections import Counter,defaultdict,deque
from gzip import decompress
from math import exp,hypot,sin
from itertools import groupby
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/n) for n in ('platform','qa','wildlife')]
from rimefold_basin import MASK,pinned,req,line,write_packets,zip_item,digest
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk
from sparse_world import parse_masks,BUILT_CORE_EXCLUSIONS
from outwash_starter_habitats import sense
from gustbreak_private_habitats import CAT

TERRAIN='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
REGION='region/r.3.1.mca'
SOURCE='188f4098da64e4dc6a454bcba74eafb11843b7b2124c96d6ea1fa84f88c2287a'
MACRO='cabd4df4bd8ad78f486fd17db26fdb90f5c25b757510bde04f2cfbcbf7753430'
NAME='Fulgar Backwater'
WEST,EAST=(1867,74,901),(1944,77,892)
WEST_TRUNK=(1854,81,906)
EAST_TRUNK=(1902,83,920)
WEST_JOIN=(1867,74,899)
EAST_JOIN=(1944,77,890)
# West mudflats and the east basalt levee converge around the head of the
# scour, never by crossing its sharp downcut or passing through a puzzle.
LOW=(WEST,WEST_JOIN,(1867,74,887),(1876,73,874),(1869,71,861),
     (1877,70,845),(1887,70,828),(1896,71,810),(1912,73,801))
HIGH=(EAST,EAST_JOIN,(1944,77,875),(1957,79,858),(1948,80,846),
      (1942,79,831),(1935,77,817),(1927,75,805),LOW[-1])
RIM=(LOW[-1],(1897,74,794),(1879,75,801),(1860,75,814),(1845,75,832),
     (1846,74,849),(1859,72,851),(1869,71,861))
BANDS=((778,1888,1920),(786,1870,1941),(797,1851,1958),(813,1837,1968),
       (833,1828,1981),(853,1835,1981),(869,1850,1974),(885,1848,1964),
       (899,1861,1948),(901,1864,1937))
ADJ=((1,0),(-1,0),(0,1),(0,-1))
BED=(1885,70,828)
WATCH=(1880,70,828)
HUNT_LINK=(WATCH,(1882,70,828),BED,(1887,70,828))
RESOURCE_FEET=(1958,79,854)
RESOURCE_LENS=(1959,78,854)
RESOURCE_LINK=((1957,79,858),(1958,79,858),RESOURCE_FEET)
# Three irregular retained ponds indicate the decreasing head at a series of
# disconnected cutoff pools. Dry overbank between them; no claimed live river.
POOLS=((1909,826,8,11,66),(1915,850,9,8,65),(1909,875,10,11,64))


def flat_state(raw):
    out={};packets=records(raw)
    for i,p in packets.items():
        cx,cz=96+i%32,32+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True).items():
            out[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,out


def reach(blocks, start, bounds):
    x0,x1,z0,z1=bounds;floors=defaultdict(set)
    for (x,y,z),m in blocks.items():
        if x0<=x<=x1 and z0<=z<=z1 and m!='water' and all((x,y+i,z) not in blocks for i in (1,2,3)):
            floors[x,z].add(y+1)
    req(start[1] in floors[start[::2]],f'missing dry start {start}')
    costs={start:0};q=deque([start])
    while q:
        x,y,z=p=q.popleft()
        for dx,dz in ADJ:
            a,c=x+dx,z+dz
            for h in floors[a,c]:
                r=a,h,c
                if r in costs or abs(h-y)>1 or (h>y and (x,y+3,z) in blocks) or (h<y and (a,h+3,c) in blocks):
                    continue
                q.append(r);costs[r]=costs[p]+1
    return costs


def build(terrain,mask,macro,catalog,*,current_baseline=False):
    base='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95' if current_baseline else TERRAIN
    pinned(terrain.read_bytes(),base)
    reg=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['zapdos']
    author=json.loads(pinned(macro.read_bytes(),MACRO))
    track=set(map(tuple,author['route']))
    row=next(r for r in json.loads(pinned(catalog.read_bytes(),CAT))['registry'] if r['id']=='F088')
    req(row['species']=='Poliwag' and 'Zapdos' in row['realms'],'reviewed Stage I aquatic root not available')
    with ZipFile(terrain) as z:raw=pinned(z.read(REGION),SOURCE)
    packets,old=flat_state(raw)
    occupied={p[::2] for p in old}
    contacts={WEST[::2],EAST[::2]}
    seam={p for p in occupied if min(abs(p[0]-a)+abs(p[1]-b) for a,b in contacts)<=2}
    def neighbors(q):return {(q[0]+a,q[1]+b) for a,b in ADJ}
    def field_row(a,l,r,b,u,v):
        for z in range(a,b+1):
            for x in range(round(l+(u-l)*(z-a)/(b-a)),round(r+(v-r)*(z-a)/(b-a))+1):
                yield x,z
    routes=[line(p) for p in (LOW,HIGH,RIM,HUNT_LINK,RESOURCE_LINK)]
    pinned_foot={}
    for path in routes:
        for x,y,z in path:req(pinned_foot.setdefault((x,z),y)==y,'inconsistent trail grade')
    for x,z in contacts:del pinned_foot[x,z]
    def can_touch(p):
        return not (neighbors(p)&occupied) or (neighbors(p)&occupied)<=seam
    span={p for lo,hi in zip(BANDS,BANDS[1:]) for p in field_row(*lo,*hi)}
    field={p for p in span|pinned_foot.keys() if p not in occupied and can_touch(p)}
    req(pinned_foot.keys()<=field,f'path collides with old margin: {sorted(pinned_foot.keys()-field)}')
    req(all((x//512,z//512)==(3,1) and reg.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))
             and not any(a<=x<=c and b<=z<=d for a,b,c,d in BUILT_CORE_EXCLUSIONS) for x,z in field),
        'outside reviewed Zapdos reserve')
    component={LOW[-1][::2]};q=deque(component)
    while q:
        for n in (neighbors(q.popleft())&field)-component:component.add(n);q.append(n)
    req(field==component and 8300<=len(field)<=19000,'must be one substantial floodplain footprint')
    actual_seam={n for p in field for n in neighbors(p)&occupied}
    req(contacts<=actual_seam<=seam,'extra old-world seam')
    grade={}
    for (x,z),y in pinned_foot.items():
        for dx in range(-7,8):
            for dz in range(-7,8):
                p=x+dx,z+dz;d=hypot(dx,dz)
                if p in field and d<=7:grade[p]=min((d,y),grade.get(p,(100,0)))
    beds={(x,70,z) for x in range(1884,1887) for z in range(827,830)}
    wet={};bottom={};blocks={}
    for x,z in sorted(field):
        p=x,z
        centre=1910+5*sin((z-827)/19)
        channel=abs(x-centre)
        wash=6.5*exp(-(channel/10)**2)*min(1,max(0,(z-807)/12))
        levee=8*exp(-((x-1950)/19)**2-((z-849)/37)**2)
        broad=75-.028*(z-809)+levee-wash+1.3*sin(.073*x+.084*z)
        d,h=grade.get(p,(100,0));t=max(0,1-d/7)
        top=round(broad*(1-t)+(h-1)*t)
        # The depositional tongue ends in an incised scour downstream. Its
        # dark silt bar is actual lower terrain, not an artificial barrier.
        cut_axis=1913+round(3*sin((z-870)/15))
        if z>=860 and abs(x-cut_axis)<=5:top-=min(9,max(0,z-860))
        # Broad braided depositional bars: damp west toe, dry gravel islands,
        # rough exposed east flank. Keep coherent edges, not random stipple.
        seep=abs(x-(1881+7*sin((z-810)/21)))<10+3*sin(z/13) and z<884
        coarse_band=abs(x-(1930+7*sin(z/17)))<6 and z<871
        mat=('basalt' if levee>4 else 'andesite' if coarse_band else
             'moss_block' if seep else 'clay' if wash>2 else 'tuff' if channel>15 else 'moss_block')
        if p in pinned_foot:top=pinned_foot[p]-1;mat='andesite' if x>=1930 else 'tuff'
        if (x,70,z) in beds:top=69;mat='clay'
        for u,v,rx,rz,y in POOLS:
            ell=((x-u)/rx)**2+((z-v)/rz)**2
            if ell<=1:
                req(p not in pinned_foot and (x,70,z) not in beds,'pool overwrites exact footing')
                top=y-(2 if ell<.46 else 1);mat='clay'
                for wy in range(top+1,y+1):wet[x,wy,z]='water'
                break
            if ell<=1.42 and p not in pinned_foot and (x,70,z) not in beds:top=max(top,y);mat='clay'
        if p==RESOURCE_LENS[::2]:top=RESOURCE_LENS[1];mat='moss_block'
        bottom[p]=top
        for y in range(top-6,top+1):blocks[x,y,z]=mat if y==top else ('tuff' if y>=top-2 else 'basalt')
    # Add only solid one-height shoulders where a retained pond reaches a
    # curve; no imported or removed old blocks, no river feeding the road.
    rim={(a,y,b) for x,y,z in wet for a,b in neighbors((x,z)) if (a,y,b) not in wet}
    req(all((x,z) in field and (x,z) not in pinned_foot for x,y,z in rim),'water may reach outside private bowl or tread')
    for x,y,z in sorted(rim):
        if (x,y,z) not in blocks:
            top=bottom[x,z]
            for v in range(min(y,top+1),max(y,top)+1):blocks.setdefault((x,v,z),'clay')
            bottom[x,z]=max(y,top)
    req(all((x,y-1,z) in blocks or (x,y-1,z) in wet for x,y,z in wet)
        and not blocks.keys()&wet.keys() and all(p in blocks for p in rim),'retained source containment')
    # Hand-placed fragments of an old split wash deflector on the upper bank.
    # Heights deliberately trail off; no room, gate, node or trail obstruction.
    deflector=[]
    for x,z,n in ((1963,850,3),(1964,850,4),(1965,850,4),(1966,850,3),
                  (1967,851,2),(1968,851,1),(1961,855,2),(1962,855,2),(1963,856,1)):
        req((x,z) in field and grade.get((x,z),(100,0))[0]>2.5
            and (x,z)!=RESOURCE_LENS[::2],'deflector touches signed path or resource')
        t=bottom[x,z]
        for k in range(1,n+1):blocks[x,t+k,z]='polished_andesite' if k==n else 'basalt'
        deflector.append((x,t+n,z))
    req(not (set(p[::2] for p in blocks)&occupied),'edited original voxel column')
    original_bounds=(1780,2000,774,937)
    merged=old|blocks|wet
    old_d=reach(old,WEST,original_bounds);new_d=reach(merged,WEST,original_bounds)
    back=reach(merged,EAST,original_bounds)
    dry_preview=reach(old|blocks,WEST,original_bounds)
    req(EAST in old_d and any(p in old_d for p in track) and
        old_d[EAST]==new_d.get(EAST)==back.get(WEST)==dry_preview.get(EAST),f'shortcut or absent road seam: old {old_d.get(EAST)} wet {new_d.get(EAST)} back {back.get(WEST)} dry {dry_preview.get(EAST)} track {len(track&old_d.keys())}')
    req(WEST_TRUNK in track and EAST_TRUNK in track and WEST_TRUNK in old_d and EAST_TRUNK in old_d,
        'exact old macro road must reach both contacts')
    # Prove all old low/headroom states in both seam clusters, not just one
    # nominated pair. A neighbor in a wide socket cannot sneak a gain.
    old_seats=sorted((x,y+1,z) for x,y,z in old if (x,z) in actual_seam
                     and all((x,y+i,z) not in old for i in (1,2,3)))
    checked=0
    for source in old_seats:
        existing=reach(old,source,original_bounds)
        d1=reach(old|blocks,source,original_bounds)
        d2=reach(merged,source,original_bounds)
        for dest in old_seats:
            req(existing.get(dest)==d1.get(dest)==d2.get(dest),f'old seam pair changed: {source} to {dest}')
            checked+=1
    req(all(p in new_d and p in back for p in (WATCH,RESOURCE_FEET,*[p for r in routes for p in r])),
        f'no reciprocal grade/stand {sorted(set(p for r in routes for p in r)-new_d.keys())[:15]}')
    req(all(merged.get((x,y-1,z))=='clay' and all((x,y+i,z) not in merged for i in range(3)) for x,y,z in beds),
        'Poliwag bank is not 9 clay +27 dry air')
    length,ray=sense(WATCH,BED)
    req(4.9<length<7 and not any(p in merged for p in ray),'Poliwag bank ray obstructed')
    req(merged[RESOURCE_LENS]=='moss_block' and RESOURCE_FEET in back,'exact Stormfern resource reservation missing')
    for path in routes:
        req(all(abs(a-x)+abs(c-z)==1 and abs(y-h)<=1 and (x,min(y,h)+3,z) not in merged
             and (a,min(y,h)+3,c) not in merged for (x,y,z),(a,h,c) in zip(path,path[1:])),
             'signed step is not open')
    compiled,changed=write_packets(raw,packets,blocks)
    rp,rb=flat_state(compiled)
    req(rb==old|blocks and all(rp[k]==p for k,p in packets.items() if k not in
        {chunk_key(x//16,z//16) for x,z in field}),'lossy snapshot rewrite')
    proof=dict(site=NAME,terrain=base,oldRegion=SOURCE,candidateRegion=digest(compiled),
        oldOccupiedColumnsEdited=0,oldDryBlocks=len(old),newColumns=len(field),newDryBlocks=len(blocks),changedChunks=changed,
        exactOldSeamFootPairComparisons=checked,oldMacroFeet=[WEST_TRUNK,EAST_TRUNK],
        deflector=deflector,
        palette=dict(Counter(bottom_material for bottom_material in (blocks[x,y,z] for (x,z),y in bottom.items()))),
        oldContacts=[WEST,EAST],seamOldColumns=sorted(actual_seam),oldRouteDistance=old_d[EAST],distanceWithDryCandidate=dry_preview[EAST],
        distanceWithWetBlueprint=new_d[EAST],separateDryPaths=routes[:3],signedPathLengths=[len(r)-1 for r in routes],
        wetBlueprint=dict(levels=[p[-1] for p in POOLS],sourceBlocks=len(wet),sealedRim=len(rim),
                          exactSourceCoordinates=sorted(wet),automaticallyApplied=False),
        hunt=dict(species='Poliwag',family='F088',level=5,bed=BED,watch=WATCH,eyeDistance=round(length,3),
                  dryRetreatBothContacts=[new_d[WATCH],back[WATCH]],registered=False),
        resource=dict(name='Stormfern Fiber',proposedQuality=2,feet=RESOURCE_FEET,habitatMoss=RESOURCE_LENS,
                      dryRetreatBothContacts=[new_d[RESOURCE_FEET],back[RESOURCE_FEET]],extraStock=False),
        fixedWeather=False,nativeWaterApplied=False,registered=False,noDefault=True,gameStarted=False)
    return compiled,proof,bottom,blocks,wet

def render_plan(path,proof,floors,blocks,wet):
    """Exact orthographic voxel plan; emphatically not a Minecraft screenshot."""
    palette={'andesite':'#88948d','basalt':'#302b3c','polished_andesite':'#c2b5a1',
             'moss_block':'#667744','clay':'#857772','tuff':'#6b656b','water':'#347a9c'}
    x0,x1=min(x for x,z in floors),max(x for x,z in floors)
    z0,z1=min(z for x,z in floors),max(z for x,z in floors)
    X=lambda x:(x-x0)*4+38
    Z=lambda z:(z-z0)*4+91
    top={(x,z):[y,blocks[x,y,z]] for (x,z),y in floors.items()}
    for x,y,z in blocks|wet:
        if y>=top[x,z][0]:top[x,z]=[y,wet.get((x,y,z),blocks.get((x,y,z)))]
    D=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="688" viewBox="0 0 720 688">',
       '<rect width="720" height="688" fill="#191d2b"/>',
       '<text x="38" y="42" fill="#ece6ce" font-family="sans-serif" font-size="28">FULGAR BACKWATER</text>',
       '<text x="38" y="67" fill="#9fb4c6" font-family="sans-serif" font-size="13">Exact authored top blocks • wet preview only • north up • not a game view</text>']
    for z in range(z0,z1+1):
        def color(x):
            if (x,z) not in top:return None
            y,m=top[x,z]
            return (palette[m],round((y-68)/5))
        for color_key,group in groupby(range(x0,x1+1),color):
            xs=list(group)
            if color_key:
                pigment,shade=color_key
                D.append(f'<rect x="{X(xs[0])}" y="{Z(z)}" width="{4*len(xs)}" height="4" fill="{pigment}" opacity="{max(.56,min(.99,.8+shade*.027))}"/>')
    def points(steps):return ' '.join(f'{X(x)+2},{Z(z)+2}' for x,y,z in steps)
    for route,c in zip(proof['separateDryPaths'],('#e2cc87','#94cee0','#ddd6bf')):
        D.append(f'<polyline points="{points(route)}" stroke="{c}" stroke-width="1.4" fill="none" opacity=".92"/>')
    for pt,c,label in ((proof['hunt']['watch'],'#ffe6b2','Poliwag watch'),
                       (proof['resource']['feet'],'#dddd8e','Stormfern reserve'),(WEST,'#fff','West seam'),(EAST,'#fff','East seam')):
        x,y,z=pt;u,v=X(x)+2,Z(z)+2
        D.append(f'<circle cx="{u}" cy="{v}" r="4" fill="{c}" stroke="#161d2d" stroke-width="2"/>')
        D.append(f'<text x="{u+7}" y="{v-5}" fill="{c}" font-size="11" font-family="sans-serif" paint-order="stroke" stroke="#151827" stroke-width="2">{label}</text>')
    D+=['<text x="38" y="634" fill="#9fb4c6" font-family="sans-serif" font-size="13">Ochre: low shelf • blue line: high bank • ivory: rim loop</text>',
        '<text x="38" y="657" fill="#9fb4c6" font-family="sans-serif" font-size="13">Three sealed cutoffs; nine ruin fragments. Existing roads omitted from this crop.</text>','</svg>']
    with path.open('x') as f:f.write('\n'.join(D)+'\n')


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for n in ('terrain','mask','macro','catalog','out'):a.add_argument('--'+n,type=Path,required=True)
    for n in ('wet-out','dry-audit','wet-audit','plan-svg'):a.add_argument('--'+n,type=Path)
    a.add_argument('--current-baseline',action='store_true')
    args=vars(a.parse_args());out=args.pop('out')
    wet_out=args.pop('wet_out');dry_audit=args.pop('dry_audit');wet_audit=args.pop('wet_audit');plan_svg=args.pop('plan_svg')
    if wet_audit and not wet_out:a.error('Wet audit needs its separate wet snapshot')
    region,proof,floor,blocks,wet=build(**args)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,region)
        zip_item(z,'Fulgar-Backwater-Proof.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
    if plan_svg:render_plan(plan_svg,proof,floor,blocks,wet)
    def audit_pack(path,region,water_cells=0):
        chunks=len(records(region));count=proof['oldDryBlocks']+proof['newDryBlocks']+water_cells
        doc=dict(schema='origins.world-zero.offline-anvil-receipt.v1',terrain_chunks=chunks,dry_blocks=count,
            regions={REGION:dict(chunks=chunks,dry_blocks=count,sha256=digest(region))})
        with ZipFile(path,'x') as z:
            zip_item(z,REGION,region)
            zip_item(z,'geometry-receipt.json',json.dumps(doc).encode())
            zip_item(z,'README.txt',b'Offline parser-only input. dry_blocks is the native audited non-air count; wet snapshot includes explicit source-only blocks.')
    if dry_audit:audit_pack(dry_audit,region)
    if wet_out:
        from fulgar_backwater_wet import write_wet
        wet_region,wet_chunks=write_wet(region,wet)
        wet_readback=dict(wetRegion=digest(wet_region),dryRegion=digest(region),changedWetChunks=wet_chunks,
                          offlineLevelZeroSourceBlocks=len(wet),queuedTicks=False,installed=False,
                          fluidSimulationTested=False)
        with ZipFile(wet_out,'x') as z:
            zip_item(z,REGION,wet_region)
            zip_item(z,'Fulgar-Backwater-Wet-Readback.json',json.dumps(wet_readback,indent=2).encode())
        if wet_audit:audit_pack(wet_audit,wet_region,len(wet))
    print(json.dumps({k:proof[k] for k in ('site','candidateRegion','newColumns','oldRouteDistance','distanceWithWetBlueprint','signedPathLengths','hunt','resource')},indent=2))
