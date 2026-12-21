"""Exact existing Ashford wash local route readback, no world writes."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
WORLD=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(WORLD),str(WORLD/'wildlife'),str(WORLD/'continental'),str(WORLD/'qa'),str(WORLD/'platform')]
from gustbreak_private_habitats import read_region
from outwash_starter_habitats import sense
BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
REGION='37dcc78dbad22e8ee34700a9a878968706077bc3e2885a3f5f97fcfa481aab9b'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
COURSE=((-1552,89,745),(-1551,89,745),(-1550,90,745),(-1550,91,746),
        (-1549,92,746),(-1549,92,745),(-1549,92,744),(-1549,92,743))
def need(x,why):
    if not x:raise ValueError(why)
def verify(archive,mod):
    need(sha256(archive.read_bytes()).hexdigest()==BASE,'exact canonical native archive required')
    need(sha256(mod.read_bytes()).hexdigest()==MOD,'exact native release required')
    with ZipFile(archive) as z:
        raw=z.read('region/r.-4.1.mca')
    need(sha256(raw).hexdigest()==REGION,'exact native wash region required')
    b=read_region(raw,-4,1)
    prior=json.loads((WORLD/'qa/evidence/Ashford-Lower-Wash-Offline.json').read_text())
    need(prior['exactTestSource']==BASE and prior['family']=='F070' and prior['defaultOff'],'changed historical survey')
    north=tuple(map(tuple,prior['northRetreat']));south=tuple(map(tuple,prior['southRetreat']))
    need(len(north)==30 and len(south)==27 and north[0]==south[0]==COURSE[-1]
         and not set(north[1:])&set(south[1:]),'changed independent escape routes')
    def tread(p,floor):
        x,y,z=p
        need(b.get((x,y-1,z))==floor and not any((x,y+i,z) in b for i in range(3)),'local footing or headroom changed')
    def route(r,floors):
        for i,p in enumerate(r):
            tread(p,floors[i])
            if i:
                x,y,z=r[i-1];need(abs(x-p[0])+abs(z-p[2])==1 and abs(y-p[1])<=1,'non-cardinal escape')
    route(COURSE,['terracotta']*8)
    route(north,['terracotta']*28+['andesite']*2)
    route(south,['terracotta']*25+['polished_tuff']*2)
    pad=[(x,89,z) for x in range(-1553,-1550) for z in range(744,747)]
    for p in pad:tread(p,'terracotta')
    rays=[]
    for p in (COURSE[-1],*COURSE[1:3]):
        length,ray=sense(p,COURSE[0])
        need(not any(q in b for q in ray),'local eye ray blocked')
        rays.append(round(length,3))
    with ZipFile(mod) as z:
        species=z.read('data/cobblemon/species/generation1/ekans.json');row=json.loads(species)
        audio=z.read('assets/cobblemon/sounds/pokemon/ekans/ekans_cry.ogg')
        need(row['name']=='Ekans' and row['implemented'] and row['primaryType']=='poison' and not row.get('preEvolution'),'wrong root')
        need(audio[:4]==b'OggS' and json.loads(z.read('assets/cobblemon/sounds.json'))['pokemon.ekans.cry']['sounds']==[{'name':'cobblemon:pokemon/ekans/ekans_cry','volume':0.8}],'wrong released cry')
    return dict(archive=BASE,region=REGION,course=COURSE,bedPad=pad,northRetreat=north,southRetreat=south,
        uniqueFooting=len(set(COURSE)|set(north)|set(south)|set(pad)),northDryEdges=29,southDryEdges=26,
        standFromBedDryEdges=7,eyeRays=rays,nativeSpeciesSha256=sha256(species).hexdigest(),
        nativeCrySha256=sha256(audio).hexdigest(),runtimeObserved=False,visualApproval=False,installed=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--mod',type=Path,required=True)
    a=p.parse_args();print(json.dumps(verify(a.archive,a.mod),indent=2))
