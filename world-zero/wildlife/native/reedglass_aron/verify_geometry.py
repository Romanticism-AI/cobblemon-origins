"""Read exact previously reviewed native terrain; never launch or change a world."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

WORLD=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(WORLD),str(WORLD/'wildlife'),str(WORLD/'continental'),str(WORLD/'qa'),str(WORLD/'platform')]
from zapdos_mid_habitats import SITES, DRY, read_region, sense

ARCHIVE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
REGION='188f4098da64e4dc6a454bcba74eafb11843b7b2124c96d6ea1fa84f88c2287a'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def need(ok, why):
    if not ok:raise ValueError(why)

def verify(archive,mod):
    need(digest(archive)==ARCHIVE,'Exact native geometry archive required')
    need(digest(mod)==MOD,'Exact Cobblemon release required')
    s=SITES['fracture-lee']
    need(s['site']=='Reedglass Fracture Lee' and s['family']=='F033' and s['level']==4 and s['pin']==REGION,'Changed signed habitat')
    route=s['route'];bed=route[0];inner=route[1:4];exit=route[4]
    need(bed==(1749,70,806) and inner==((1748,70,806),(1747,70,806),(1746,70,806))
         and exit==(1745,70,806) and len(route)==17,'Changed exact exposure or exit')
    with ZipFile(archive) as z:
        b=z.read(s['region'])
        need(sha256(b).hexdigest()==REGION,'Exact region required')
        cells=read_region(b,s['rx'],s['rz'])
    floors=[]
    for i,(x,y,z) in enumerate(route):
        floor=cells.get((x,y-1,z))
        need(floor in DRY and not any((x,y+j,z) in cells for j in range(3)),f'Blocked signed tread {(x,y,z)}')
        if i:
            a,b,c=route[i-1];need(abs(a-x)+abs(c-z)==1 and abs(b-y)<=1,'Nonreciprocal route edge')
        floors.append(floor)
    need(floors[0]=='andesite','Changed bed native support')
    rays=[]
    for p in inner:
        length,ray=sense(p,bed)
        need(not any(v in cells for v in ray),'Standing eye-to-bed ray obstructed')
        rays.append(round(length,3))
    with ZipFile(mod) as z:
        species=z.read('data/cobblemon/species/generation3/aron.json')
        row=json.loads(species)
        need(row['name']=='Aron' and row['implemented'] and not row.get('preEvolution')
             and row['primaryType']=='steel' and row['secondaryType']=='rock','Released root differs')
        audio=z.read('assets/cobblemon/sounds/pokemon/aron/aron_cry.ogg')
        entries=json.loads(z.read('assets/cobblemon/sounds.json'))['pokemon.aron.cry']['sounds']
        need(audio[:4]==b'OggS' and entries==[{'name':'cobblemon:pokemon/aron/aron_cry','volume':0.8}],'Released stock cry differs')
    return dict(archive=ARCHIVE,region=REGION,bed=bed,inner=inner,exit=exit,route=route,
        floors=floors,innerCenterEyeRays=rays,clearCells=3*len(route),dryEdges=len(route)-1,
        nativeSpeciesSha256=sha256(species).hexdigest(),nativeCrySha256=sha256(audio).hexdigest(),
        runtimeObserved=False,visualApproval=False,installed=False)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--mod',type=Path,required=True)
    a=p.parse_args();print(json.dumps(verify(a.archive,a.mod),indent=2))
