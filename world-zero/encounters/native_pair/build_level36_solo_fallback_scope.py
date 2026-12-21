"""Independent stock-solo physical fallback for five canonically solo-eligible L3/L6 rooms."""
from argparse import ArgumentParser
from collections import deque
from functools import lru_cache
from pathlib import Path
import json
from math import dist,floor
from zipfile import ZipFile
from verify_guardian_multi_arena import ROOT,records,payload,chunk_key,decode,AIR,FLOOR,RESERVED,sha,need
MAP='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
PAIR_PIN='b515211652299da31559c42dbac8a1289426c5bf21406cc421f54c683a13df1b'
PLACEMENTS={'placements.json':'3dc5dec7db81588b530b69585263b779b3a7f8075cc039ec596a35d38f2fd5e7',
            'placements-level6.json':'f1426231d1e467c19e4e7a42c69c95751c8365355b17311f4d7bede93730dff5'}
MILESTONE='c3e34b1998a240c10678b541c9b17ee4c5f73a14936c2f19f066ef10e20dc3ce'
SITES=('moraine','cinderline','iceglass','fulgar','blackglass')
FLOORS=FLOOR|{'minecraft:cyan_terracotta'}
def body(p):return {(p[0]+i,p[1],p[2]+j) for i in (-1,0,1) for j in (-1,0,1)}
def dry(read,p):
    x,y,z=p
    return read((x,y-1,z)) in FLOORS and all(read((x,y+h,z))==AIR for h in (0,1,2))
def steps(read,route,blocked):
    for p in route:need(p not in blocked and dry(read,p),'unsafe solo route stance')
    for p,q in zip(route,route[1:]):
        dy=q[1]-p[1]
        need(abs(q[0]-p[0])+abs(q[2]-p[2])==1 and abs(dy)<=1,'unsafe solo route edge')
        if dy==1:need(read((p[0],p[1]+3,p[2]))==AIR,'ascending headroom')
        if dy==-1:need(read((q[0],q[1]+3,q[2]))==AIR,'descending headroom')
def shortest(read,a,b,blocked):
    q=deque([a]);parents={a:None}
    lo=[min(a[i],b[i])-(15 if i!=1 else 12) for i in range(3)]
    hi=[max(a[i],b[i])+(15 if i!=1 else 12) for i in range(3)]
    @lru_cache(None)
    def grounded(p):return dry(read,p)
    need(a not in blocked and b not in blocked and grounded(a) and grounded(b),'unsafe solo route endpoints')
    while q:
        t=q.popleft()
        if t==b:
            route=[]
            while t is not None:route.append(t);t=parents[t]
            route.reverse();steps(read,route,blocked);return route
        for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)):
            for dy in (0,1,-1):
                x,y,z=t;n=(x+dx,y+dy,z+dz)
                if n in blocked or n in parents or not all(lo[i]<=n[i]<=hi[i] for i in range(3)) or not grounded(n):continue
                if dy==1 and read((x,y+3,z))!=AIR:continue
                if dy==-1 and read((n[0],n[1]+3,n[2]))!=AIR:continue
                parents[n]=t;q.append(n)
    raise ValueError('unreachable actual solo return')
def witness(read,site,player,guardian,combine,return_anchor):
    occupied=body(guardian);blocked=occupied|RESERVED.get(site,set())
    need(player not in occupied and combine not in occupied and all(dry(read,p) for p in occupied),'unsafe original solo guardian body')
    need(3<=dist(player,guardian)<=16,'invalid original solo ray distance')
    eye=(player[0]+.5,player[1]+1.62,player[2]+.5);target=(guardian[0]+.5,guardian[1]+1.1,guardian[2]+.5)
    n=int(dist(eye,target)*64)+1
    ray=sorted({tuple(floor(a+(b-a)*i/n) for a,b in zip(eye,target)) for i in range(n+1)})
    need(all(read(p)==AIR for p in ray),'occluded solo original guardian')
    paths={'retreatToCombine':shortest(read,player,combine,blocked),'retreatToReturn':shortest(read,player,return_anchor,blocked)}
    cells={(x,y+h,z) for x,y,z in occupied|{q for p in paths.values() for q in p} for h in (-1,0,1,2)}
    for path in paths.values():
        for a,b in zip(path,path[1:]):
            lower=a if a[1]<b[1] else b
            if a[1]!=b[1]:cells.add((lower[0],lower[1]+3,lower[2]))
    cells.update(ray)
    return dict(site=site,guardian=guardian,player=player,combine=combine,returnAnchor=return_anchor,ray=ray,routes=paths,
                witnesses=[[*p,read(p)] for p in sorted(cells)])
def build(archive):
    need(sha(archive.read_bytes())==MAP,'wrong independent physical map')
    original=ROOT/'encounters/native_pair/guardian_multi_arenas-full-v3-physical-commercial.json'
    need(sha(original.read_bytes())==PAIR_PIN,'wrong reference pair layout')
    reference=json.loads(original.read_bytes());rows={r['site']:r for r in reference['rows']}
    rooms={}
    for file,digest in PLACEMENTS.items():
        p=ROOT/'encounters/starter'/file;need(sha(p.read_bytes())==digest,'changed exact original room anchors');rooms.update(json.loads(p.read_bytes())['rooms'])
    m=ROOT/'encounters/milestones.json';need(sha(m.read_bytes())==MILESTONE,'changed canonical milestones')
    milestones={r['id']:r for r in json.loads(m.read_bytes())['dungeons']}
    result=[]
    with ZipFile(archive) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate exact source paths')
        @lru_cache(maxsize=8)
        def region(rx,rz):
            file=f'r.{rx}.{rz}.mca'
            try:raw=z.read('region/'+file)
            except KeyError:return None
            return records(raw),sha(raw)
        @lru_cache(maxsize=128)
        def chunk(cx,cz):
            pair=region(cx//32,cz//32)
            if pair is None:return None
            p=pair[0].get(chunk_key(cx,cz));return decode(payload(p),cx,cz) if p else None
        def read(p):
            x,y,z=p;c=chunk(x//16,z//16);return c.get((x%16,y,z%16),AIR) if c is not None else None
        for site in SITES:
            row=rows[site];a=rooms[site]['anchors'];m=milestones[site]
            guard,player,combine=map(tuple,(row['guardian'],row['first'],row['combine']))
            need(tuple(a['combine'])==combine and ('guardian' not in a or tuple(a['guardian'])==guard),'changed canonical room anchor')
            need(m['level'] in (3,6) and m['admission']['partyMinimum']==1 and m['egg'] is False and m['activation'] is False,'no canonical solo entitlement')
            out=witness(read,site,player,guard,combine,tuple(a['return']))
            pins={}
            for x,y,zz,_ in out['witnesses']:
                rx,rz=x//512,zz//512;p=region(rx,rz);need(p is not None,'missing route region')
                pins[f'r.{rx}.{rz}.mca']=p[1]
            out.update(regionSha256=pins,canonicalLevel=m['level'],realm=m['realm'],canonicalGuardianAnchor='guardian' in a,
                       canonicalPartyMinimum=1,canonicalEgg=False,guardianSpeciesApproved=False,nativeBattle=False)
            result.append(out)
    return dict(schema='origins/level36-stock-solo-fallback-geometry-draft/1',mapGeometrySha256=MAP,
                pairLayoutReferenceSha256=PAIR_PIN,placementsSha256=PLACEMENTS,milestonesSha256=MILESTONE,
                sites=result,independentOperatorApprovalRequired=True,stagePacksetAuthority=False,activation=False,nativeInstalled=False,visualApproval=False)
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    data=build(a.archive);raw=json.dumps(data,sort_keys=True,separators=(',',':')).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw),[(r['site'],len(r['routes']['retreatToReturn'])-1,len(r['witnesses']),len(r['regionSha256'])) for r in data['sites']])
