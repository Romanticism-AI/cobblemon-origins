"""Prove the exact Windfold variant has the same dry route graph as its parent."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from windfold_tread_review import PARENT,BOX,SOILS,need,load

SHA='5e75f7f7d5228219ee7e3cad32619c37f7a9142c8aad9b350c81b995de608d06'
ROUTES='ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467'
ROUTE_RECEIPT='56a87fea0d0005a5b68d4fbdb076f891dfe61bc03710cc0781239851abaca4af'

def verify(parent,variant,signed):
    receipt=signed.read_bytes();need(sha256(receipt).hexdigest()==ROUTE_RECEIPT,"Unreviewed route proof")
    r=json.loads(receipt)
    need(r['candidate']==ROUTES and r['unchangedDistances']==42 and r['signedDestinations']==21,'Wrong exact parent route result')
    need((sha256(parent.read_bytes()).hexdigest(),sha256(variant.read_bytes()).hexdigest())==(PARENT,SHA),'Exact native endpoints required')
    with ZipFile(parent) as old,ZipFile(variant) as new:
        a=json.loads(old.read('geometry-receipt.json'));b=json.loads(new.read('geometry-receipt.json'))
        proof=b['composition']['windfoldTread']
        need(a['regions'].keys()==b['regions'].keys() and a['dry_blocks']==b['dry_blocks'],'Native inventory changed')
        changes=Counter();counts=Counter()
        _,native=load((old,new),BOX)
        for name,d in a['regions'].items():
            p=old.read(name);q=new.read(name)
            if p==q:continue
            need(name in proof['changedRegions'],'Unlisted region changed')
            f=records(p);g=records(q)
            need(f.keys()==g.keys(),'Chunk occupancy changed')
            rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
            for i in f:
                if f[i]==g[i]:continue
                cx,cz=rx*32+i%32,rz*32+i//32
                opts={'extra_dry':{'moss_block'},'persistent_spruce':True,'wetland_plants':True}
                v=parse_chunk(payload(f[i]),cx,cz,**opts);w=parse_chunk(payload(g[i]),cx,cz,**opts)
                need(v.keys()==w.keys(),'Solid/fluid/vacancy coordinates changed')
                for (x,y,z),m in v.items():
                    n=w[x,y,z]
                    if m==n:continue
                    need(m in SOILS and n in SOILS,'Vegetation/non-soil changed')
                    x+=16*cx;z+=16*cz
                    need((x,y+1,z) not in native[old] and (x,y+2,z) not in native[old],'Not exposed surface cap')
                    changes[m+'→'+n]+=1
                counts[name]+=1
        need(dict(changes)==proof['materialChanges'] and dict(counts)==proof['changedRegions'],'Native delta mismatch')
        path=proof['ribbonCenterFeet']
        for x,y,z in path:
            need(native[new].get((x,y-1,z)) in SOILS and all((x,y+i,z) not in native[new] for i in (0,1,2)), 'Unclear native ribbon stance')
        need(len(path)-1==128 and all(abs(x-X)+abs(z-Z)==1 and abs(y-Y)<=1 for (x,y,z),(X,Y,Z) in zip(path,path[1:])),'Ribbon jump/tread graph drift')
        return {'candidate':SHA,'parent':PARENT,'allNativeOccupancyBitsEqual':True,'sameDryGraphAndDistanceProof':True,
                'existingWaypoints':r['signedDestinations'],'exactDistancesPreservedByGraphIdentity':r['unchangedDistances'],
                'independentlyVerifiedRibbonSteps':len(path)-1,'mutations':sum(changes.values()),'changedRegions':dict(counts),
                'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','variant','signed'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
