"""Read-only exact authored V4 Starly terrain, separate from old baseline survey."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from math import dist
import json,sys
from zipfile import ZipFile
WORLD=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(WORLD),str(WORLD/'wildlife'),str(WORLD/'continental'),str(WORLD/'qa'),str(WORLD/'platform')]
from gustbreak_private_habitats import read_region
from ashford_lower_wash import stance_graph,walk,reconstruct
from outwash_starter_habitats import sense

ARCHIVE='2403d0bb4c15849ab2471623727f72f699e5fcdad5780448aae5dd8fcc73ebbf'
REGION='a37a6ec0986988a6b987d00c01d9d5d904249c629750d5c0e3abc0e078f30f3f'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
BED=(-1642,93,-573);STAND=(-1641,92,-583)
EAST=(-1625,89,-618);WEST=(-1660,90,-618)
RETREAT=(BED,(-1642,93,-572),(-1642,93,-571))
def need(ok,why):
    if not ok:raise ValueError(why)
def verify(archive,mod):
    need(sha256(archive.read_bytes()).hexdigest()==ARCHIVE,'exact woodland V4 sibling required')
    need(sha256(mod.read_bytes()).hexdigest()==MOD,'exact Cobblemon release required')
    with ZipFile(archive) as z:raw=z.read('region/r.-4.-2.mca')
    need(sha256(raw).hexdigest()==REGION,'exact V4 local region required')
    b=read_region(raw,-4,-2)
    q={p:v for p,v in b.items() if -1695<=p[0]<=-1590 and -655<=p[2]<=-530}
    graph=stance_graph(q)
    parents,d=walk(q,graph,STAND);course=reconstruct(parents,BED)[::-1]
    blocked={p for p in d if dist(p,BED)<=4}
    pa,da=walk(q,graph,STAND,blocked);east=reconstruct(pa,EAST)
    pb,db=walk(q,graph,STAND,blocked|set(east[1:]));west=reconstruct(pb,WEST)
    need((len(course)-1,len(east)-1,len(west)-1)==(11,51,54),'changed exact dry lengths')
    need(not set(east[1:])&set(west[1:]),'shared retreat after stand')
    _,ea=walk(q,graph,EAST,blocked|set(west[1:]));_,we=walk(q,graph,WEST,blocked|set(east[1:]))
    need(ea.get(STAND)==51 and we.get(STAND)==54,'not reciprocal with alternate blocked')
    need(tuple(course[3:5])==((-1642,93,-576),(-1642,92,-577)),'changed quiet contact')
    def tread(p):
        x,y,z=p;floor=b.get((x,y-1,z))
        need(floor in {'andesite','snow_block','tuff','polished_andesite'} and not any((x,y+i,z) in b for i in range(3)),'changed exact support/headroom')
        return floor
    def route(r):
        for i,p in enumerate(r):
            if i:
                x,y,z=r[i-1];need(abs(x-p[0])+abs(z-p[2])==1 and abs(y-p[1])<=1,'nonreciprocal cardinal edge')
        return [tread(p) for p in r]
    pad=[(x,93,z) for x in range(-1643,-1640) for z in range(-574,-571)]
    need(all(tread(p)=='andesite' for p in pad+list(RETREAT)),'not exact bird dry retreat')
    eye=[]
    for p in (STAND,*course[3:5]):
        length,ray=sense(p,BED);need(not any(q in b for q in ray),'bird eye ray blocked')
        eye.append(round(length,3))
    with ZipFile(mod) as z:
        species=z.read('data/cobblemon/species/generation4/starly.json');row=json.loads(species)
        audio=z.read('assets/cobblemon/sounds/pokemon/starly/starly_cry.ogg')
        need(row['name']=='Starly' and row['implemented'] and row['primaryType']=='normal' and row['secondaryType']=='flying' and not row.get('preEvolution'),'wrong released root')
        need(audio[:4]==b'OggS' and json.loads(z.read('assets/cobblemon/sounds.json'))['pokemon.starly.cry']['sounds']==[{'name':'cobblemon:pokemon/starly/starly_cry','volume':0.8}],'wrong stock cue')
    return dict(archive=ARCHIVE,region=REGION,bed=BED,pad=pad,stand=STAND,course=course,east=east,west=west,retreat=RETREAT,
        courseFloors=route(course),eastFloors=route(east),westFloors=route(west),retreatFloors=route(RETREAT),
        uniqueFooting=len(set(course)|set(east)|set(west)|set(pad)|set(RETREAT)),standFromBedEdges=11,eastDryEdges=51,westDryEdges=54,
        safeNativeRetreatEdges=2,independentReciprocal=True,eyeRays=eye,nativeSpeciesSha256=sha256(species).hexdigest(),
        nativeCrySha256=sha256(audio).hexdigest(),runtimeObserved=False,visualApproval=False,installed=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--mod',type=Path,required=True)
    a=p.parse_args();print(json.dumps(verify(a.archive,a.mod),indent=2))
