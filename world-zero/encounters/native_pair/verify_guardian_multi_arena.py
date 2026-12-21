"""Eight exact existing four-specimen dry arenas; no edit, spawn or visual approval."""
from argparse import ArgumentParser
from collections import deque
from functools import lru_cache
from hashlib import sha256
import json
from math import dist,floor
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk as decode

MANIFEST='8248567b5f18330f741b940238ed431077861e26b2ce8b4c31de552d077dcb56'
# Explicit candidate placements reviewed on exact room plan. Preserve canonical
# Guardian anchors and existing Articuno proposed guardian geometry.
LAYOUT={
 'moraine':((-1772,81,-1056),(-1767,81,-1056),(-1776,81,-1055),(-1776,81,-1057),(-1770,81,-1057),
            'beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d'),
 'cinderline':((-1695,95,1248),(-1695,95,1243),(-1700,95,1245),(-1700,95,1251),(-1698,95,1249),
              'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db'),
 'iceglass':((-1437,125,-1874),(-1433,125,-1872),(-1431,125,-1876),(-1429,125,-1873),(-1431,125,-1872),
             '8fc166eeae5a08a8ba49d54b3ac2c482f64e5df73c52d5334723d94fd25a0f5d'),
 'fulgar':((2426,113,227),(2426,113,232),(2422,113,224),(2422,113,230),(2417,113,227),
           'e39735a60bb6db12ddd070860fc2ac577d7408ec3594b60ce25f3166b14cc2e6'),
 'blackglass':((-1195,92,1990),(-1191,92,1986),(-1201,92,1986),(-1201,92,1993),(-1198,92,1991),
              '5cd33d9ba7a44102b01713813029fc20145f9af78ac19ddb11b59c0e5ea184ca'),
 'whiteout':((-611,162,-2253),(-606,162,-2250),(-606,162,-2256),(-604,162,-2256),(-605,162,-2253),
             '32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5'),
 'thunderhead':((1913,138,-918),(1912,138,-923),(1918,138,-920),(1918,138,-915),(1924,138,-918),
                '50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0'),
 'ashencrown':((198,161,2140),(194,161,2135),(191,161,2142),(196,161,2144),(195,161,2141),
               '8ff2b133cddda3ec0241ea38c271b75afc7320c0c41ea5baa17d98dddf851126'),
}
AIR='minecraft:air'
FLOOR={f'minecraft:{s}' for s in ('andesite','polished_andesite','blackstone','smooth_basalt','obsidian',
                                 'stone_bricks','tuff_bricks','tuff','polished_tuff')}
# Known existing Articuno loot/egg and Ashen empty egg dais remain separate.
RESERVED={'iceglass':{(-1424,125,-1873)},'whiteout':{(-599,162,-2249),(-596,162,-2253)},
          'ashencrown':{(204,161,2147)}}
def need(ok,label):
    if not ok:raise ValueError(label)
def sha(raw):return sha256(raw).hexdigest()
def proof(manifest,region_root,*,layout=LAYOUT,read_region=None):
    need(sha(manifest.read_bytes())==MANIFEST,'wrong exact canonical starter manifest')
    doc=json.loads(manifest.read_bytes())
    # Manifest file is the compiled full union of reviewed room placements.
    rooms=doc['rooms']
    rows=[]
    for name,(guard,support,first,second,combine,digest) in layout.items():
        x,y,z=guard;rc=(x//512,z//512);filename=f'r.{rc[0]}.{rc[1]}.mca'
        raw=(region_root/filename).read_bytes() if read_region is None else read_region(filename)
        need(sha(raw)==digest,'wrong exact native arena region: '+name)
        need(tuple(rooms[name]['anchors']['combine'])==combine,'changed canonical combine '+name)
        chunks=records(raw)
        @lru_cache(maxsize=24)
        def chunk(cx,cz):
            if (cx//32,cz//32)!=rc:return None
            p=chunks.get(chunk_key(cx,cz))
            return decode(payload(p),cx,cz) if p else None
        def read(p):
            px,py,pz=p;c=chunk(px//16,pz//16)
            return None if c is None else c.get((px%16,py,pz%16),AIR)
        def dry(p):
            px,py,pz=p;return read((px,py-1,pz)) in FLOOR and all(read((px,py+i,pz))==AIR for i in range(3))
        def body(p):return {(p[0]+i,p[1],p[2]+j) for i in (-1,0,1) for j in (-1,0,1)}
        blocked=body(guard)|body(support);feet=blocked|{first,second,combine}
        need(len(blocked)==18 and len(feet)==21 and not (feet&RESERVED.get(name,set())),name+' footprint aliases')
        need(all(dry(p) for p in feet),name+' obstructed or unknown body')
        # One independent ground-level dry local retreat for each player, avoiding
        # both full proposals; not the entire previous dungeon traversal.
        def retreat(origin):
            q=deque([(origin,)]);seen={origin}
            while q:
                path=q.popleft();p=path[-1]
                if p==combine:return path
                for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)):
                    n=(p[0]+dx,p[1],p[2]+dz)
                    if n not in seen and n not in blocked and dist(n,combine)<=20 and dry(n):
                        seen.add(n);q.append((*path,n))
            raise ValueError(name+' no dry separate local retreat')
        paths=[retreat(first),retreat(second)]
        rays=[]
        for player in first,second:
            for wild in guard,support:
                need(3<=dist(player,wild)<=16,name+' landmark separation')
                eye=(player[0]+.5,y+1.62,player[2]+.5);target=(wild[0]+.5,y+1.1,wild[2]+.5)
                steps=int(dist(eye,target)*64)+1
                ray=sorted({tuple(floor(a+(b-a)*i/steps) for a,b in zip(eye,target)) for i in range(steps+1)})
                need(all(read(p)==AIR for p in ray),name+' blocked native ray')
                rays.append(ray)
        feet.update(p for path in paths for p in path)
        samples={}
        for px,py,pz in feet:
            for i in (-1,0,1,2):samples[(px,py+i,pz)]=read((px,py+i,pz))
        for ray in rays:
            for p in ray:samples[p]=read(p)
        rows.append(dict(site=name,region=filename,regionSha256=digest,guardian=guard,support=support,
            first=first,second=second,combine=combine,retreats=paths,rays=rays,
            witnesses=[[*p,val] for p,val in sorted(samples.items())]))
    return dict(schema='origins/symmetric-guardian-arena-proposal/1',manifestSha256=MANIFEST,
                activation=False,nativeInstalled=False,visualApproval=False,rows=rows)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('manifest','regions','out'):p.add_argument(key,type=Path)
    a=p.parse_args();d=proof(a.manifest,a.regions);raw=json.dumps(d,sort_keys=True,separators=(',',':')).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw),len(d['rows']),[(r['site'],len(r['retreats'][0])-1,len(r['retreats'][1])-1,len(r['witnesses'])) for r in d['rows']])
