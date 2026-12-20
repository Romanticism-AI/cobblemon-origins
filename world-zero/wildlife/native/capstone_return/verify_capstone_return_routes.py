"""Compile exact sealed-front route witnesses without opening a game."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'continental'))
from rimecross_valley import floors,neighbors,read

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
ROUTES={
 'WHITEOUT':('region/r.-2.-5.mca',(-2,-5),'32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5',
     'b787ca91ab11a6fddb438ea71f7307d6879ca7fa832988df5cd0a0fdd6e1a6c0',
     'f6efcbb6b1f53da375c1259e1b094f356529a84c51b8805ccf5aabf2b5092817',(
       ((-605,162,-2253),'polished_andesite'),((-605,162,-2243),'polished_andesite'),
       ((-639,156,-2246),'andesite'),((-675,156,-2325),'andesite'),
       ((-675,156,-2326),'andesite'),((-675,156,-2327),'polished_tuff'))),
 'THUNDERHEAD':('region/r.3.-2.mca',(3,-2),'50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0',
     '992b9dd4293240e02878f2da1148b1650fb3086d6eeab02832577ace41ad1002',
     'b42a33b3335546020811185bc742ab8aeba3d43f31908ef469e53d31c076e230',(
       ((1918,138,-905),'polished_tuff'),((1935,138,-899),'polished_tuff'),
       ((1956,137,-918),'polished_tuff'),((1962,137,-918),'polished_andesite'),((1963,137,-918),'tuff'))),
}


def need(ok,reason):
    if not ok:raise ValueError(reason)


def native(archive,sha,region,coords,want):
    need(sha256(archive.read_bytes()).hexdigest()==sha,'Not exact reviewed native archive')
    with ZipFile(archive) as z:
        raw=z.read(region)
    need(sha256(raw).hexdigest()==want,'Not exact reviewed capstone region')
    return read(raw,coords)[1]


def find_path(g,f,start,end):
    q=deque((start,));parent={start:None}
    while q and end not in parent:
        a=q.popleft()
        for b in sorted(neighbors(g,f,a)):
            if b not in parent and a in neighbors(g,f,b):
                parent[b]=a;q.append(b)
    need(end in parent,'No reciprocal dry return crossing')
    out=[end]
    while out[-1]!=start:out.append(parent[out[-1]])
    return out[::-1]


def route(name,blocks,anchors):
    if name=='WHITEOUT':
        sealed={p:m for p,m in blocks.items() if not (-669<=p[0]<=-654 and -2324<=p[2]<=-2315)}
    else:
        sealed=blocks|{(x,y,z):'stone' for x in range(1922,1925) for z in range(-922,-914) for y in range(138,143)}
    f=floors(sealed)
    for (x,y,z),material in anchors:
        need(sealed.get((x,y-1,z))==material and all((x,y+h,z) not in sealed for h in (0,1)),
            'An official dry exit witness changed')
    p=[v for v,_ in anchors]
    found=[find_path(sealed,f,a,b) for a,b in zip(p,p[1:])]
    need(all(all(q not in p or q==part[0] or q==part[-1] for q in part) for part in found),
        'Checkpoint order is ambiguous')
    return found[0]+sum((a[1:] for a in found[1:]),[])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('host',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--whiteout',type=Path);p.add_argument('--thunderhead',type=Path);a=p.parse_args()
    with a.out.open('x') as out:
        for name,(file,coords,prior,candidate,variant,anchors) in ROUTES.items():
            old=native(a.host,HOST,file,coords,prior)
            result=route(name,old,anchors)
            newer=getattr(a,name.lower())
            if newer:
                changed=native(newer,candidate,file,coords,variant)
                need(route(name,changed,anchors)==result,'Reviewed dungeon art changed an egress path')
            broken=dict(old);broken[anchors[-1][0]]='basalt'
            try:route(name,broken,anchors)
            except ValueError as e:need('official dry exit witness changed' in str(e),'Wrong obstruction refusal')
            else:raise ValueError('A blocked true return cell passed')
            out.write(name+'='+','.join(':'.join(map(str,k)) for k in result)+'\n')
            print(name,len(result)-1,'reciprocal edges via all signed witnesses with primary gate cut')
