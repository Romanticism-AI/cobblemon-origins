"""Read-only composed-world F062 territorial bed, directions and safe paths; no native authority."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from math import dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(WORLD/p) for p in ('','wildlife','continental','qa','platform','moltres')]
from audit_counterpart_habitats import chunk_payload,parse_chunk
from ashford_lower_wash import walk,reconstruct
from sparse_world import DRY
from outwash_starter_habitats import sense
ARCHIVE='24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9'
REGION='082ae1fcbe0f454246b30db468a618bb95c9d3bc98c13364553a2e870e59b8cf'
PARENT='bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
BED=(1247,63,478);STAND=(1241,64,474);NORTH=(1214,64,460);SOUTH=(1189,64,482)
def need(ok,why):
    if not ok:raise ValueError(why)
def verify(archive,parent,mod):
    for path,digest in ((archive,ARCHIVE),(parent,PARENT),(mod,MOD)):
        need(sha256(path.read_bytes()).hexdigest()==digest,'wrong exact source '+str(path.name))
    with ZipFile(archive) as c,ZipFile(parent) as p:
        names=('region/r.1.1.mca','region/r.-3.-1.mca','region/r.-2.1.mca','region/r.-4.-4.mca')
        managed={n:sha256(c.read(n)).hexdigest() for n in names}
        need(all(c.read(n)==p.read(n) for n in names),'managed region changed')
        raw=c.read('region/r.2.0.mca')
    need(sha256(raw).hexdigest()==REGION,'wrong F062 local region')
    b={}
    for cx in range(1160//16,1310//16+1):
        for cz in range(420//16,512//16):
            i=4*((cx%32)+32*(cz%32))
            if raw[i:i+3]==b'\0\0\0':continue
            for (x,y,z),m in parse_chunk(chunk_payload(raw,cx,cz),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True).items():
                b[(cx*16+x,y,cz*16+z)]=m.removeprefix('minecraft:')
    q={p:m for p,m in b.items() if m not in ('fern','short_grass')}
    graph=defaultdict(set)
    for (x,y,z),m in q.items():
        if m in DRY|{'moss_block'} and all((x,y+i,z) not in q for i in (1,2)):
            graph[x,z].add(y+1)
    p,d=walk(q,graph,STAND);course=reconstruct(p,BED)
    avoid={p for p in d if dist(p,BED)<=4}
    p,dn=walk(q,graph,STAND,avoid);north=reconstruct(p,NORTH)
    p,ds=walk(q,graph,STAND,avoid|set(north[1:]));south=reconstruct(p,SOUTH)
    _,n=walk(q,graph,NORTH,avoid|set(south[1:]));_,s=walk(q,graph,SOUTH,avoid|set(north[1:]))
    need((len(north)-1,len(south)-1)==(41,60) and n.get(STAND)==41 and s.get(STAND)==60,'lost exact disjoint reciprocal escapes')
    def probe(p):
        x,y,z=p
        return (b.get((x,y-1,z)),[b.get((x,y+i,z),'air') for i in range(3)])
    pad=[(x,63,z) for x in range(1246,1249) for z in range(477,480)]
    need(len(course)==11 and course[7:10]==[(1247,63,475),(1247,63,476),(1247,63,477)],'changed territorial threshold')
    need(all(probe(p)==('tuff',['air']*3) for p in pad),'changed exact bed')
    need(all(probe(p)[1]==['air']*3 for p in course),'changed strict approach')
    rays={str(p):sense(p,BED)[1] for p in (STAND,*course[7:10])}
    need(all(not any(v in b for v in ray) for ray in rays.values()),'blocked approach eye')
    native_treads=list(dict.fromkeys(course+pad))
    route_treads=list(dict.fromkeys(north+south))
    need(all(probe(p)[0] in DRY|{'moss_block'} for p in route_treads),'changed retreat material')
    with ZipFile(mod) as z:
        species=z.read('data/cobblemon/species/generation1/weedle.json')
        row=json.loads(species);audio=z.read('assets/cobblemon/sounds/pokemon/weedle/weedle_cry.ogg')
        need(row['name']=='Weedle' and row['implemented'] and row['primaryType']=='bug' and row['secondaryType']=='poison' and not row.get('preEvolution'),'wrong exact standard Weedle')
        need(audio[:4]==b'OggS' and json.loads(z.read('assets/cobblemon/sounds.json'))['pokemon.weedle.cry']['sounds']==[{'name':'cobblemon:pokemon/weedle/weedle_cry','volume':0.8}],'wrong released warning sound')
    return dict(archive=ARCHIVE,region=REGION,managedLocalRegions=managed,bed=BED,stand=STAND,course=course,north=north,south=south,
                pad=pad,nativeTreads=[(*p,probe(p)[0]) for p in native_treads],retreatTreads=[(*p,probe(p)[0]) for p in route_treads],rayCells=list(dict.fromkeys(v for ray in rays.values() for v in ray)),nativeSpeciesSha256=sha256(species).hexdigest(),nativeCrySha256=sha256(audio).hexdigest(),
                nativeObserved=False,visualApproval=False,installed=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','parent','mod'):p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args();print(json.dumps(verify(a.archive,a.parent,a.mod),indent=2))
