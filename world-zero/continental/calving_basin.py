"""Calving Basin: above-treeline cirque behind the Iceglass campaign ridge."""
from argparse import ArgumentParser
from collections import Counter
from gzip import decompress
import json
from math import exp, hypot, sin
from pathlib import Path
from zipfile import ZipFile

from rimecross_valley import (ADJ, MASK, SECTOR, broken_rock, digest, distances,
    first_hit, floors, line, neighbors, parse_masks, pinned, read, req, top,
    write_packets, zip_item)

HOST='46eb862fe1d49961944d3a7fad944d9139a51bd64da01fae2e6be5a9cddc6a95'
REGION='region/r.-4.-4.mca'
SOURCE='c08a400948fe4c7d681d692874602c341bd351bedbc6a23d1487758de5979469'
APPROACH=(-1746,123,-1608)
RIM=(-1755,138,-1830)
TOE=(-1756,138,-1830)
FORK=(-1795,125,-1829)
NORTH=(-1896,124,-1888)
OUTWASH=(TOE,(-1773,131,-1824),FORK,(-1818,115,-1819),(-1849,109,-1822),
         (-1868,110,-1841),(-1883,113,-1860),NORTH)
TERRACE=(FORK,(-1816,134,-1853),(-1847,143,-1874),(-1871,136,-1898),
         (-1891,126,-1897),NORTH)
# A hanging cirque arcs north of an oblique terminal moraine, with a narrow
# open outlet to the eastern ridge. Southern talus divides into two toes.
ROWS=((-1966,-1945,-1858),(-1953,-1984,-1814),(-1932,-2015,-1781),
      (-1908,-2027,-1759),(-1883,-2031,-1750),(-1857,-2024,-1741),
      (-1830,-2018,-1755),(-1808,-2027,-1775),(-1785,-2030,-1794),
      (-1766,-2014,-1791),(-1747,-2001,-1797),(-1724,-2010,-1803),
      (-1702,-1979,-1809),(-1677,-1960,-1835),(-1659,-1923,-1862))
VIEWS={'ridge-over-calving-basin':(RIM,(-1935.5,121,-1870.5)),
       'talus-above-ice':(TERRACE[2],(-1905.5,117,-1822.5)),
       'icewash-toward-headwall':(OUTWASH[5],(-1882.5,111,-1859.5))}


def footprint():
    return {(x,z) for (z0,l0,r0),(z1,l1,r1) in zip(ROWS,ROWS[1:])
            for z in range(z0,z1+1)
            for x in range(round(l0+(l1-l0)*(z-z0)/(z1-z0)),
                           round(r0+(r1-r0)*(z-z0)/(z1-z0))+1)}


def sector(old,territory):
    prior=top(old)
    area=footprint()-prior.keys()
    legs=[line(p) for p in (OUTWASH,TERRACE)]
    walk={(x,z):y for leg in legs for x,y,z in leg}
    req(all(walk[x,z]==y for leg in legs for x,y,z in leg),'Conflicting track height')
    req(len(area)>60000 and walk.keys()<=area,'Lost required massif or traverse')
    req(all((x//512,z//512)==(-4,-4) and territory.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))
            for x,z in area),'Outside reserved Articuno')
    blend={}
    for (x,z),h in walk.items():
        for a in range(x-17,x+18):
            for b in range(z-17,z+18):
                p=a,b; d=hypot(a-x,b-z)
                if p in area and d<=17:blend[p]=min((d,h),blend.get(p,(99,0)))
    ground={}; fields={}
    for x,z in sorted(area):
        # Two tributary cuts braid below unequal cirque shoulders. Thick
        # pale bands sit in the side-loaded limestone, not as scattered dots.
        west=-1934+.0018*(z+1843)**2+11*sin((z+1860)/41)
        u=x-west
        lee=29*exp(-((z+1783+.37*(x+1950))/35)**2-((x+1950)/82)**2)
        back=55*exp(-((u+44+.003*(z+1860)**2)/32)**2-((z+1865)/111)**2)
        crown=43*exp(-((z+1921-.0027*(x+1912)**2)/29)**2-((x+1922)/94)**2)
        east=22*exp(-((x+1834+.30*(z+1855))/31)**2-((z+1874)/60)**2)
        melt1=x-(-1907+.0020*(z+1862)**2+.46*(z+1860)+7*sin(z/22))
        melt2=x-(-1874+.0040*(z+1839)**2+.31*(z+1844)+5*sin(z/31))
        drainage=min(abs(melt1),abs(melt2))
        erosion=10*exp(-(drainage/10)**2-((z+1834)/93)**2)
        texture=4.1*broken_rock(x,z,39,58307)+1.8*broken_rock(x,z,16,78663)+.7*broken_rock(x,z,7,1943)
        h=117+.033*(-z-1830)+lee+back+crown+east+texture-erosion
        d,route=blend.get((x,z),(99,0))
        weight=1-min(1,max(0,(d-2)/15))**.72
        y=walk.get((x,z),round(h*(1-weight)+route*weight))-1
        rim=[prior[x+a,z+b] for a,b in ADJ if (x+a,z+b) in prior]
        if rim and (x,z)!=TOE[::2]:
            y=max(max(rim)+4,y) if h>max(rim)+4 else min(min(rim)-4,y)
        ground[x,z]=y;fields[x,z]=(lee+back+crown+east,drainage,texture,d)
    add={}; tops={}
    for (x,z),h in ground.items():
        cliff,drainage,texture,d=fields[x,z]
        slope=max(abs(ground.get((x+a,z+b),h)-h) for a,b in ADJ)
        drift=broken_rock(x,z,44,9483)
        strata=(x+.39*z+5*broken_rock(x,z,31,103479))%32
        ice=(drainage<2.8+drift*1.5 and -1892<z<-1757 and h<124 and slope<2)
        scour=(drainage<9+drift*3 and h<132)
        if d<1.4:mat='tuff' if drift>.32 else 'andesite'
        elif ice:mat='blue_ice' if drift>.22 else 'packed_ice'
        elif scour:mat='cobblestone'
        elif h>127 and 1<strata<10 and cliff>16:mat='calcite'
        elif h>140+drift*8 and (slope<2 or drift>.38):mat='snow_block'
        elif h<123 and slope<2 and drift>.37 and cliff<12 and drainage>9:mat='moss_block'
        elif cliff>20 and (slope>1 or drift>.08):mat='andesite'
        elif cliff<13 or strata>27:mat='tuff'
        else:mat='stone'
        tops[x,z]=mat
        # Gravel lies above substrate supported across each entire packet;
        # packed ice is glacial surface, not a source or a fluid simulation.
        depth=15+min(11,round(cliff/7))
        for y in range(h-depth,h+1):
            rock=mat if y==h else 'stone'
            if y<h and h-y<4:
                if mat in ('calcite','snow_block','andesite','tuff','cobblestone'):rock=mat
                elif mat in ('packed_ice','blue_ice'):rock='packed_ice'
                elif mat in ('cobblestone','moss_block','tuff'):rock='tuff'
            add[x,y,z]=rock
    merged=old|add
    oldfloor,newfloor=floors(old),floors(merged)
    before,after=distances(old,oldfloor,APPROACH),distances(merged,newfloor,APPROACH)
    for leg in legs:
        req(all(p in after for p in leg) and all(b in neighbors(merged,newfloor,a) and
            a in neighbors(merged,newfloor,b) for a,b in zip(leg,leg[1:])),
            'Unwalkable edge on signed glacial traversal')
    reached=sum((x,h+1,z) in after for (x,z),h in ground.items())
    req(reached>=.78*len(area),'Basin is not a playable landform')
    crossings=set()
    for x,z in area:
        if not any((x+a,z+b) in prior for a,b in ADJ):continue
        for y in newfloor.get((x,z),()):
            crossings.update((p,(x,y,z)) for p in neighbors(merged,newfloor,(x,y,z)) if p[::2] in prior)
    req(crossings=={(RIM,TOE)},f'Unexpected old seam: {sorted(crossings)[:5]}')
    req(all(after.get(p)==n for p,n in before.items()),'A prior route distance changed')
    cams={}
    for name,(feet,target) in VIEWS.items():
        req(feet in after,'Camera is not reachable')
        x,y,z=feet
        eyes=(x+.5,y+1.62,z+.5)
        hit=first_hit(merged,eyes,target)
        req(hit in add,f'{name}: standing eye does not show the new landform ({hit})')
        cams[name]=dict(feet=feet,eyes=eyes,aim=target,firstHit=hit,material=merged[hit])
    low,cross=legs[0][legs[0].index(FORK):],legs[1]
    req(set(low)&set(cross)=={FORK,NORTH} and all(len(p)==len(set(p)) for p in (low,cross)),
        'Signed loop does not consist of independent legs')
    loop=len(low)+len(cross)-2
    return add,dict(newColumns=len(area),newBlocks=len(add),reachableDryGround=reached,
        groundHeight=[min(ground.values()),max(ground.values())],surfacePalette=dict(Counter(tops.values())),
        byRidgeAndReturnLoopEdges=loop,oldRimFromApproachSteps=before[RIM],priorStances=len(before),
        crossings=sorted(crossings),cameras=cams)


def build(host,mask,out,codec=None):
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:old=pinned(z.read(REGION),SOURCE)
    ownership=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['articuno']
    original,points=read(old,(-4,-4))
    new,proof=sector(points,ownership)
    native,changed=write_packets(old,original,new)
    read_packets,readback=read(native,(-4,-4))
    affected={(x//16)%32+32*((z//16)%32) for x,_,z in new}
    req(readback==points|new and changed==len(affected) and native[SECTOR:2*SECTOR]==old[SECTOR:2*SECTOR]
        and all(read_packets[k]==v for k,v in original.items() if k not in affected),'Native preservation failed')
    proof.update(schema='origins/calving-basin-offline/1',archiveSource=HOST,sourceRegion=SOURCE,
        candidateRegion=digest(native),preservedChunks=len(original.keys()-affected),changedChunks=changed,
        nativeClient=False,serverStarted=False,installed=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Calving-Basin-Proof.json',json.dumps(proof,sort_keys=True,indent=2).encode()+b'\n')
    if codec:
        info=dict(sha256=digest(native),chunks=len(read_packets),dry_blocks=len(readback))
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,
                    terrain_chunks=len(read_packets),dry_blocks=len(readback),regions={REGION:info})
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFFLINE ARTICUNO CIRQUE CODEC FIXTURE. No save or installation.\n')
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('host','mask','out'):p.add_argument(key,type=Path)
    p.add_argument('--codec-zip',dest='codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
