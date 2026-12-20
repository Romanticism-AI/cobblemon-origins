"""Exact Rushwater→Reedglass pacing and local portal impact, offline."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json

from compare_landscape_routes import ADJ,OFF,distances,feet_masks
from compose_landscape_review import REGION
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from rushwater_sedge_backswale import PARENT,REG,SPEAR,SLUICE,TIE,PLANTS,h,need

EXACT='85a317f46d36be5f0c59758fdcd92b354bc0899adeb4f24b170bb878d3a173e2'
HOME=(672,79,290)
WINDOW=(590,1635,210,850)


def graph(z):
    x0,x1,z0,z1=WINDOW
    b={}
    for n in z.namelist():
        p=REGION.fullmatch(n)
        if not p:continue
        rx,rz=map(int,p.groups())
        if rx*512>x1 or (rx+1)*512<x0 or rz*512>z1 or (rz+1)*512<z0:continue
        for i,pt in records(z.read(n)).items():
            cx,cz=rx*32+i%32,rz*32+i//32
            if cx*16>x1 or (cx+1)*16<x0 or cz*16>z1 or (cz+1)*16<z0:continue
            for (x,y,l),m in parse_chunk(payload(pt),cx,cz,persistent_spruce=True,wetland_plants=True,
                                        extra_dry={'moss_block'}).items():
                x,l=x+16*cx,l+16*cz
                if x0<=x<=x1 and z0<=l<=z1 and m.removeprefix('minecraft:') not in PLANTS:
                    b[x,l]=b.get((x,l),0)|(1<<(y+OFF))
    return b


def portals(old,new):
    dry=feet_masks(new)
    changed=new.keys()-old.keys()
    p=set()
    for (x,z) in changed:
        bf=dry[x,z]
        for dx,dz in ADJ:
            key=x+dx,z+dz
            if key not in old:continue
            cand=dry[key]
            while cand:
                bit=cand&-cand;cand^=bit
                valid=bf&(bit|(bit<<1)|(bit>>1))
                if old[key]&(bit<<2):valid&=~(bit<<1)
                if new[x,z]&(bit<<1):valid&=~(bit>>1)
                if valid:p.add((key[0],bit.bit_length()-1-OFF,key[1]))
    return sorted(p)


def run(terrain,parent,proof):
    need(h(terrain.read_bytes())==EXACT and h(parent.read_bytes())==PARENT,'wrong exact candidate or paired parent')
    receipt=json.loads(proof.read_bytes())
    need(receipt['archive']==EXACT,'wrong native habitat receipt')
    look=tuple(receipt['lookFeet']);retreat=tuple(receipt['withdrawalFeet'])
    with ZipFile(terrain) as a,ZipFile(parent) as b:
        r=json.loads(a.read('geometry-receipt.json'))['regions']
        need(len(r)==55 and [n for n in sorted(r) if a.read(n)!=b.read(n)]==[REG],'revision outside the attached Zapdos bank')
        n,p=graph(a),graph(b)
    need(all(n.get(x)==v for x,v in p.items()),'bank overwrites old dry support graph')
    f=feet_masks(n);of=feet_masks(p)
    before,_=distances(p,of,SPEAR,{SLUICE,TIE})
    after,_=distances(n,f,SPEAR,{SLUICE,TIE,look})
    from_home,_=distances(n,f,HOME,{SPEAR,SLUICE,TIE,look})
    old_home,_=distances(p,of,HOME,{SPEAR,SLUICE,TIE})
    from_sluice,_=distances(n,f,SLUICE,{SPEAR,look})
    local,_=distances(n,f,look,{retreat,TIE})
    need((before[SLUICE],after[SLUICE],from_sluice[SPEAR])==(1542,1542,1542),'changes the signed early campaign way')
    need(all(from_home[q]==old_home[q] for q in old_home),'changes old starter progression pacing')
    need(.38<=after[look]/1542<=.63,'habitat not in the middle of the true route')
    need(local[retreat]==receipt['dryWithdrawalBothWays'],'withdrawal dry-graph distance differs')
    points=portals(p,n)
    need(len(points)<=90,'too many original portal footholds')
    changed={}
    for i,a in enumerate(points):
        targets=set(points[i+1:])
        if not targets:continue
        old,_=distances(p,of,a,targets);new,_=distances(n,f,a,targets)
        for b in targets:
            if old[b]!=new[b]:changed[a,b]=(old[b],new[b])
    return {'source':PARENT,'archive':EXACT,'oldSpearowToSluiceEdges':before[SLUICE],'newSpearowToSluiceEdges':after[SLUICE],
            'newSluiceToSpearowEdges':from_sluice[SPEAR],'spearowToObservationEdges':after[look],
            'observationToSluiceEdges':from_sluice[look],'observationRetreatEdges':local[retreat],
            'observationToOldTieEdges':local[TIE],'sanctuaryToSpearow':from_home[SPEAR],'sanctuaryToSluice':from_home[SLUICE],
            'detourAddedDryEdges':after[look]+from_sluice[look]-1542,'oldPortalFootings':len(points),
            'comparedOldPortalPairs':len(points)*(len(points)-1)//2,
            'pairsChanged':len(changed),'largestLocalShortcut':max((a-b for a,b in changed.values()),default=0),
            'allOldRouteGraphPreservedByPortalProof':not changed,'runtimeVerified':False,'nativePlayerTest':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('terrain','parent','proof'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(run(**vars(p.parse_args())),indent=2))
