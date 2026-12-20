"""Hushstone Fold: early Articuno quiet lee between Frostpine and Moraine."""
from argparse import ArgumentParser
from collections import Counter
from gzip import decompress
import json
from math import exp,hypot,sin
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'wildlife'),str(ROOT/'platform'),str(ROOT/'qa')]
from rimecross_valley import (MASK,ADJ,broken_rock,digest,distances,floors,line,neighbors,
    parse_masks,pinned,read,req,top,write_packets,zip_item)
from outwash_starter_habitats import MOD,sense
from gustbreak_private_habitats import CAT

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='c9e01edb61e79c5fa278859fc037afd2da78e38cdd8e474585e44cc70f94319d'
REGION='region/r.-4.-2.mca'
CHINGLING=(-1352,110,-384)
MORAINE=(-1791,84,-1092)
ROAD=(-1951,91,-642)
OLD=ROAD
TOE=(-1951,91,-641)
BEND=(-1951,91,-623)
STAND=(-1953,90,-618)
BED=(-1956,88,-611)
SAFE=(-1967,94,-620)
OUTBOUND=(TOE,(-1951,90,-635),(-1949,90,-630),BEND,STAND,
          (-1953,89,-614),(-1954,88,-612),(-1955,88,-611),BED,
          (-1957,88,-609),(-1963,89,-605),(-1970,92,-604))
RETURN=(STAND,(-1956,91,-618),(-1960,92,-620),SAFE,
        (-1967,94,-623),(-1961,93,-627),(-1956,92,-627),(-1951,91,-625),BEND)
BANDS=((-642,-1952,-1950),(-639,-1959,-1946),(-635,-1968,-1941),(-628,-1980,-1933),
       (-622,-1987,-1928),(-613,-1991,-1926),(-605,-1997,-1927),(-597,-1998,-1929),
       (-588,-1992,-1934),(-580,-1982,-1940),(-572,-1974,-1949),(-568,-1963,-1956))
VIEWS={'from-moraine-road':(OLD,(-1964.5,106,-588.5)),
       'quiet-crystal-bed':(STAND,(-1955.5,89,-610.5)),
       'regroup-behind-scarp':(SAFE,(-1984.5,100,-590.5))}


def footprint():
    return {(x,z) for (a,l,q),(b,r,s) in zip(BANDS,BANDS[1:])
            for z in range(a,b+1)
            for x in range(round(l+(r-l)*(z-a)/(b-a)),round(q+(s-q)*(z-a)/(b-a))+1)}


def sector(old,owned):
    surface=top(old)
    area=footprint()-surface.keys()
    legs=[line(p) for p in (OUTBOUND,RETURN)]
    grade={(x,z):y for p in legs for x,y,z in p}
    req(grade.keys()<=area and len(area)>3100,'Lost terrain, or tread overlaps existing column')
    req(all(grade[x,z]==y for p in legs for x,y,z in p),'Path heights cross incorrectly')
    req(all(owned.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) and
            (x//512,z//512)==(-4,-2) for x,z in area),'Outside reserved Articuno landscape')
    blend={}
    for (x,z),y in grade.items():
        for a in range(x-6,x+7):
            for b in range(z-6,z+7):
                d=hypot(a-x,b-z)
                if (a,b) in area and d<7:blend[a,b]=min((d,y),blend.get((a,b),(7,0)))
    ground={};out={};types={}
    for x,z in sorted(area):
        # Glacial compression exposes a slanted pale stratum from a
        # folded bedrock shoulder. A broad dark lee ramp protects the
        # way back. The quiet hollow is loose tuff, never moving water.
        v=z+620; u=x+1956-.29*v-3*sin(v/9)
        trough=7*exp(-(u/10)**2)*exp(-((v-9)/24)**2)
        fold=23*exp(-((u+19)/12)**2-((v-13)/29)**2)
        seam=19*exp(-((u-17)/13)**2-((v-19)/22)**2)
        high=26*exp(-((v-33-.013*u*u)/13)**2-(u/31)**2)
        grain=2.3*broken_rock(x,z,19,3318)+1.1*broken_rock(x,z,8,23151)
        natural=92+fold+seam+high-trough+grain
        d,h=blend.get((x,z),(7,0));w=max(0,1-d/7)**1.08
        y=grade.get((x,z),round(natural*(1-w)+w*h))-1
        if abs(x-BED[0])<=1 and abs(z-BED[2])<=1:y=BED[1]-1
        lip=[surface[x+a,z+b] for a,b in ADJ if (x+a,z+b) in surface]
        if lip and (x,z) not in grade:
            y=max(max(lip)+4,y) if natural>max(lip)+4 else min(min(lip)-4,y)
        ground[x,z]=y
        fracture=abs(u+11-.35*v+2*broken_rock(x,z,15,6135))
        mat=('andesite' if d<1.3 else 'calcite' if fracture<4.2 and fold+seam+high>9 else
             'packed_ice' if u>7 and u<12 and v>16 and seam>7 and y<110 else
             'snow_block' if y>115+4*broken_rock(x,z,20,611) else
             'tuff' if trough>3 else 'stone' if fold>6 else 'andesite')
        if abs(x-BED[0])<=1 and abs(z-BED[2])<=1:mat='calcite'
        types[x,z]=mat
        for k in range(y-14-int(high/8),y+1):
            rock=mat if y-k<=2 else 'andesite'
            if mat=='calcite' and y-k<=5:rock='calcite'
            if mat=='stone' and y-k<=6:rock='stone'
            out[x,k,z]=rock
    # Unequal strata along a natural fold, away from the exact paths.
    for x,z,n in ((-1962,-617,3),(-1961,-617,4),(-1960,-617,4),(-1959,-617,3),
                  (-1963,-616,2),(-1962,-616,3),(-1961,-616,4),(-1960,-616,5),
                  (-1959,-616,4),(-1958,-616,3),(-1959,-615,3),(-1960,-615,2)):
        if (x,z) in grade:continue
        req((x,z) in ground,'Regroup rib would be unsupported')
        for k in range(ground[x,z]+1,ground[x,z]+n+1):
            out[x,k,z]='stone' if k<ground[x,z]+n-1 else 'calcite'
    result=old|out
    before=distances(old,floors(old),ROAD)
    f=floors(result)
    reach=distances(result,f,ROAD)
    for leg in legs:
        req(all(p in reach for p in leg) and all(
            b in neighbors(result,f,a) and a in neighbors(result,f,b) for a,b in zip(leg,leg[1:])),
            f'Unreachable reversible signed tread: {[p for p in leg if p not in reach]}, {[a for a,b in zip(leg,leg[1:]) if b not in neighbors(result,f,a)]}')
    crossings=set()
    for x,z in area:
        if not any((x+a,z+b) in surface for a,b in ADJ):continue
        for y in f.get((x,z),()):
            crossings.update((n,(x,y,z)) for n in neighbors(result,f,(x,y,z)) if n[::2] in surface)
    req(crossings=={(OLD,TOE)},f'Unplanned connection to road: {sorted(crossings)[:6]}')
    req(all(reach.get(k)==v for k,v in before.items()),'Earlier route shortened')
    x,y,z=BED
    pads=[(a,y,b) for a in range(x-1,x+2) for b in range(z-1,z+2)]
    req(all(p[1] in f.get(p[::2],()) and (p[0],p[1]+2,p[2]) not in result and
            result.get((p[0],p[1]-1,p[2]))=='calcite' for p in pads),'No clear 3x3 crystalline bed')
    eye,ray=sense(STAND,BED)
    hit=next((k for k in sense(SAFE,BED)[1] if k in result),None)
    req(5<eye<9 and not any(k in result for k in ray) and hit in out,
        f'Hunt line or regroup cover failed: {eye}, {hit}')
    # The return from the viewing stance is physically continuous around
    # the rib and does not enter the bed or use teleport/force movement.
    regroup=legs[1][:legs[1].index(SAFE)+1]
    req(not set(regroup)&set(pads),'Regroup crosses the hunt')
    return out,dict(areaColumns=len(area),newBlocks=len(out),previousStances=len(before),
        nativeCrossings=sorted(crossings),reachableGround=sum((x,h+1,z) in reach for (x,z),h in ground.items()),
        materialColumns=dict(Counter(types.values())),huntBed=BED,huntStand=STAND,
        eyeDistance=round(eye,3),regroup=regroup,regroupSteps=len(regroup)-1,cover=hit,
        dryRoadToStand=reach[STAND],nativeClient=False)


def build(host,mask,catalog,mod,out,codec=None):
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:raw=pinned(z.read(REGION),NATIVE)
    owned=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['articuno']
    profile=next(r for r in json.loads(pinned(catalog.read_bytes(),CAT))['registry'] if r['id']=='F007')
    pinned(mod.read_bytes(),MOD)
    with ZipFile(mod) as j:species=json.loads(j.read('data/cobblemon/species/generation1/abra.json'))
    req(profile['species']=='Abra' and profile['class']=='Mage' and profile['approval']=='user_approved'
        and 'Articuno' in profile['realms'] and species['implemented'] and species['name']=='Abra'
        and species['primaryType']=='psychic' and species.get('secondaryType') is None,'Wrong canonical Abra')
    a,old=read(raw,(-4,-2));extra,pro=sector(old,owned)
    native,n=write_packets(raw,a,extra);b,new=read(native,(-4,-2))
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in extra}
    req(new==old|extra and n==len(touched) and
        all(b[k]==v for k,v in a.items() if k not in touched),'Unexpected native edit')
    pro.update(schema='origins/hushstone-fold-offline/1',host=HOST,sourceRegion=NATIVE,
        candidateRegion=digest(native),species='Abra',family='F007',levelProposal=3,baseForm='Psychic',
        role='Mage',roleApproval='user_approved',shelter='calcite bench in a quiet crossed glacial fold',
        defaultOff=True,installed=False,newSpawns=False,gate=False,reward=False,serverStarted=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Hushstone-Fold-Proof.json',json.dumps(pro,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',
                    regions={REGION:dict(sha256=digest(native),chunks=len(b),dry_blocks=len(new))},
                    terrain_chunks=len(b),dry_blocks=len(new),has_world_metadata=False)
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'No server, spawns, installation or active world metadata.\n')
    return pro


def route_review(host,proof):
    from compare_landscape_routes import load_bits,feet_masks,distances as dry
    blocks=load_bits(host,HOST)
    feet=feet_masks(blocks)
    from_ching,_=dry(blocks,feet,CHINGLING,{ROAD,MORAINE})
    back,_=dry(blocks,feet,MORAINE,{ROAD})
    req(from_ching[ROAD]+back[ROAD]==from_ching[MORAINE],'Not on a shortest campaign route')
    detour=proof['dryRoadToStand']
    return dict(chinglingDirectToMoraine=from_ching[MORAINE],chinglingToHunt=from_ching[ROAD]+detour,
                huntToMoraine=detour+back[ROAD],chinglingToRoad=from_ching[ROAD],roadToMoraine=back[ROAD],
                allOriginalPathsPreservedByOneSoleSeam=True,noWaypointGate=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','mask','catalog','mod','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    p.add_argument('--route-proof',type=Path)
    a=p.parse_args()
    report=build(a.host,a.mask,a.catalog,a.mod,a.out,a.codec)
    print(json.dumps(report,indent=2))
    if a.route_proof:
        review=route_review(a.host,report)
        with a.route_proof.open('x') as f:json.dump(review,f,indent=2);f.write('\n')
