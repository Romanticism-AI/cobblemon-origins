"""Exact existing two adjacent dry entrance pads, no region edits."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'encounters/starter')]
from rimecross_valley import read,floors,neighbors
from build_starter import load_manifest,SITES

MANIFEST='8248567b5f18330f741b940238ed431077861e26b2ce8b4c31de552d077dcb56'
PINS={
 'moraine':'beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d',
 'cinderline':'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db',
 'iceglass':'8fc166eeae5a08a8ba49d54b3ac2c482f64e5df73c52d5334723d94fd25a0f5d',
 'fulgar':'e39735a60bb6db12ddd070860fc2ac577d7408ec3594b60ce25f3166b14cc2e6',
 'blackglass':'f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0',
 'whiteout':'32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5',
 'thunderhead':'50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0',
 'ashencrown':'8ff2b133cddda3ec0241ea38c271b75afc7320c0c41ea5baa17d98dddf851126',
}
def need(v,s):
    if not v:raise ValueError(s)
def compile_pads(manifest,region_root):
    need(sha256(manifest.read_bytes()).hexdigest()==MANIFEST,'wrong canonical manifest')
    rooms=load_manifest(manifest);out=[]
    for site,digest in PINS.items():
        room=rooms[site];a=tuple(room['anchors']['start']);x,y,z=a
        rc=(x//512,z//512);name=f'r.{rc[0]}.{rc[1]}.mca';raw=(region_root/name).read_bytes()
        need(sha256(raw).hexdigest()==digest,'wrong exact native entrance region')
        blocks=read(raw,rc)[1];f=floors(blocks)
        choices=sorted(b for b in neighbors(blocks,f,a) if a in neighbors(blocks,f,b)
                       and b[1]==y and abs(b[0]-x)+abs(b[2]-z)==1)
        need(choices,'no adjacent reciprocal existing role pad');b=choices[0]
        seats=[]
        for i,(px,py,pz) in enumerate((a,b),1):
            support=blocks.get((px,py-1,pz))
            need(support and (px,py,pz) not in blocks and (px,py+1,pz) not in blocks,'obstructed role pad')
            seats.append({'role':i,'feet':(px,py,pz),'support':support})
        need(seats[0]['support']==room['supports']['start'],'start support differs signed source')
        code,realm,minimum=SITES[site]
        out.append(dict(site=site,code=code,realm=realm,minimumLevel=minimum,region=name,regionSha256=digest,roles=seats))
    return dict(schema='origins/canonical-pair-entrance-pads/1',nativeInstalled=False,activation=False,manifestSha256=MANIFEST,rows=out)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','regions','out'):p.add_argument(k,type=Path)
    a=p.parse_args();payload=compile_pads(a.manifest,a.regions)
    raw=json.dumps(payload,sort_keys=True,indent=2).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha256(raw).hexdigest(),len(payload['rows']),'exact adjacent existing pairs')
