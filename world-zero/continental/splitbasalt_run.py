"""Splitbasalt Run: optional early Moltres hunt between Scoria and Cinderline."""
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
NATIVE='cde6a924a01cb3c4332399b4dca2a71ade3c484f3c578bf2185ab81600769016'
REGION='region/r.-4.1.mca'
SCORIA=(-1040,94,661)
QUARRY=(-1755,96,1249)
ROAD=(-1561,88,828)
OLD=(-1562,87,828)
TOE=(-1563,88,828)
STAND=(-1586,87,828)
BED=(-1593,85,828)
SAFE=(-1580,88,840)
BEND=(-1580,86,828)
# Regroup sits behind a bent basalt curtain above the streamward view,
# not on or across the campaign route.
OUTBOUND=(TOE,(-1564,88,828),(-1569,86,828),BEND,STAND,(-1591,85,828),BED,(-1604,86,827),(-1611,89,824))
RETURN=(STAND,(-1586,87,834),(-1583,88,839),SAFE,(-1577,88,837),(-1577,87,831),(-1573,86,828),BEND)
BANDS=((798,-1622,-1604),(803,-1634,-1597),(814,-1641,-1578),(821,-1645,-1569),
       (827,-1648,-1561),(832,-1650,-1561),(840,-1645,-1568),(850,-1641,-1576),
       (859,-1628,-1588),(865,-1619,-1604))
VIEWS={'road-to-basin':(OLD,(-1611.5,102,824.5)),
       'low-bed':(STAND,(-1593.5,85.5,828.5)),
       'regroup-behind-rib':(SAFE,(-1601.5,96,837.5))}


def footprint():
    return {(x,z) for (a,l,q),(b,r,s) in zip(BANDS,BANDS[1:])
            for z in range(a,b+1)
            for x in range(round(l+(r-l)*(z-a)/(b-a)),round(q+(s-q)*(z-a)/(b-a))+1)}


def sector(old,owned):
    surface=top(old)
    area=footprint()-surface.keys()
    legs=[line(p) for p in (OUTBOUND,RETURN)]
    grade={(x,z):y for p in legs for x,y,z in p}
    req(grade.keys()<=area and len(area)>3600,'Lost terrain, or tread overlaps existing column')
    req(all(grade[x,z]==y for p in legs for x,y,z in p),'Path heights cross incorrectly')
    req(all(owned.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) and
            (x//512,z//512)==(-4,1) for x,z in area),'Outside reserved Moltres landscape')
    blend={}
    for (x,z),y in grade.items():
        for a in range(x-6,x+7):
            for b in range(z-6,z+7):
                d=hypot(a-x,b-z)
                if (a,b) in area and d<7:blend[a,b]=min((d,y),blend.get((a,b),(7,0)))
    ground={};out={};types={}
    for x,z in sorted(area):
        # Low breach in a bent lava flow. Broad dark lips wrap a tuff
        # drainage floor; the high western tier is never a central dome.
        channel=z-(827+3*sin((x+1590)/12)+.12*(x+1590))
        head=32*exp(-((x+1621-.10*(z-828))/16)**2-((z-827)/33)**2)
        south=21*exp(-((channel-16)/8)**2-((x+1604)/23)**2)
        north=22*exp(-((channel+16)/9)**2-((x+1610)/29)**2)
        creek=5*exp(-(channel/7.8)**2-((x+1593)/26)**2)
        micro=2.1*broken_rock(x,z,17,52519)+.9*broken_rock(x,z,7,30363)
        natural=88+head+south+north-creek+micro
        d,h=blend.get((x,z),(7,0));w=max(0,1-d/7)**1.08
        y=grade.get((x,z),round(natural*(1-w)+w*h))-1
        if abs(x+1593)<=1 and abs(z-828)<=1:y=BED[1]-1
        lip=[surface[x+a,z+b] for a,b in ADJ if (x+a,z+b) in surface]
        if lip and (x,z) not in grade:
            y=max(max(lip)+4,y) if natural>max(lip)+4 else min(min(lip)-4,y)
        ground[x,z]=y
        fracture=(x+z*.72+2.4*broken_rock(x,z,26,26219))%23
        pale=fracture<3.5 and head+south+north>14 and abs(channel)>7
        freeze=99+2.6*broken_rock(x,z,22,8893)+.17*(z-824)
        mat=('tuff' if d<1.3 or abs(channel)<5 else 'calcite' if pale else
             'basalt' if y>freeze+3 else 'andesite' if y>freeze-2 or north+south>10 else 'terracotta')
        if abs(x+1593)<=1 and abs(z-828)<=1:mat='tuff'
        types[x,z]=mat
        for k in range(y-13-int(head/9),y+1):
            rock=mat if y-k<=2 else 'andesite'
            if mat=='basalt' and (x+z)%7<2 and k<y-2 and k>y-6:rock='blackstone'
            if y-k<=5 and mat=='andesite':rock='andesite'
            out[x,k,z]=rock
    # A low broken flow rib is grounded in the new terrain and physically
    # makes the high regroup stance lose sight without a barrier across tread.
    for x,z,n in ((-1585,835,4),(-1584,835,4),(-1583,835,5),(-1582,835,4),
                  (-1581,834,4),(-1582,834,3),(-1583,834,4),(-1584,834,3),
                  (-1585,834,3),(-1585,836,2),(-1584,836,3),(-1582,836,2)):
        if (x,z) in grade:continue
        req((x,z) in ground,'Regroup rib would be unsupported')
        for k in range(ground[x,z]+1,ground[x,z]+n+1):
            out[x,k,z]='basalt' if k<ground[x,z]+n else 'tuff'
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
            result.get((p[0],p[1]-1,p[2]))=='tuff' for p in pads),'No clear 3x3 friable tuff bed')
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
    owned=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    profile=next(r for r in json.loads(pinned(catalog.read_bytes(),CAT))['registry'] if r['id']=='F083')
    pinned(mod.read_bytes(),MOD)
    with ZipFile(mod) as j:species=json.loads(j.read('data/cobblemon/species/generation1/sandshrew.json'))
    req(profile['species']=='Sandshrew' and profile['class']=='Guardian' and profile['approval']=='agent_reviewed'
        and 'Moltres' in profile['realms'] and species['implemented'] and species['name']=='Sandshrew'
        and species['primaryType']=='ground' and species.get('secondaryType') is None,'Wrong canonical base Sandshrew')
    a,old=read(raw,(-4,1));extra,pro=sector(old,owned)
    native,n=write_packets(raw,a,extra);b,new=read(native,(-4,1))
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in extra}
    req(new==old|extra and n==len(touched) and
        all(b[k]==v for k,v in a.items() if k not in touched),'Unexpected native edit')
    pro.update(schema='origins/splitbasalt-run-offline/1',host=HOST,sourceRegion=NATIVE,
        candidateRegion=digest(native),species='Sandshrew',family='F083',levelProposal=3,baseForm='Ground (non-Alolan)',
        role='Guardian',roleApproval='agent_reviewed',shelter='friable tuff floor beneath volcanic runout',
        defaultOff=True,installed=False,newSpawns=False,gate=False,reward=False,serverStarted=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Splitbasalt-Run-Proof.json',json.dumps(pro,sort_keys=True).encode()+b'\n')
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
    e=(-1009,87,614)
    blocks=load_bits(host,HOST)
    feet=feet_masks(blocks)
    from_scoria,_=dry(blocks,feet,SCORIA,{ROAD,QUARRY})
    from_scrape,_=dry(blocks,feet,e,{ROAD,QUARRY})
    from_quarry,_=dry(blocks,feet,QUARRY,{ROAD})
    req(from_scoria[ROAD]+from_quarry[ROAD]==from_scoria[QUARRY],'Not on a shortest campaign route')
    detour=proof['dryRoadToStand']
    return dict(scoriaDirectToCinderline=from_scoria[QUARRY],emberScrapeDirectToCinderline=from_scrape[QUARRY],
                scoriaToHunt=from_scoria[ROAD]+detour,emberScrapeToHunt=from_scrape[ROAD]+detour,
                huntToCinderline=detour+from_quarry[ROAD],scoriaToRoad=from_scoria[ROAD],
                roadToCinderline=from_quarry[ROAD],allOriginalPathsPreservedByOneSoleSeam=True,
                noWaypointGate=True)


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
