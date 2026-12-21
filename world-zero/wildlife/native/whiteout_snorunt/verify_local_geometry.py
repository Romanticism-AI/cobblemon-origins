"""Local byte-exact region recheck from restored baseline; not the full historical Whiteout survey."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

WORLD = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(WORLD), str(WORLD/'wildlife'), str(WORLD/'continental'), str(WORLD/'qa'), str(WORLD/'platform')]
from whiteout_calcite_lee import COURSE, BED, STAND, REGION, R_SHA, TERRAIN, read_region, sense
BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'

def need(value, reason):
    if not value: raise ValueError(reason)

def verify(archive, mod):
    need(sha256(archive.read_bytes()).hexdigest() in (BASE,TERRAIN), 'exact restored baseline or historical archive required')
    need(sha256(mod.read_bytes()).hexdigest()==MOD, 'exact native Cobblemon required')
    with ZipFile(archive) as z:
        raw=z.read(REGION)
        need(sha256(raw).hexdigest()==R_SHA, 'exact historical local region required')
        cells=read_region(raw,-3,-5)
    supports=['andesite']*5+['calcite']*14
    bed=BED
    pad=[(x,147,z) for x in range(-1048,-1045) for z in range(-2461,-2458)]
    def tread(p,floor):
        x,y,z=p
        need(cells.get((x,y-1,z))==floor and not any((x,y+i,z) in cells for i in range(3)),'local floor/headroom mismatch')
    for i,p in enumerate(COURSE):
        tread(p,supports[i])
        if i:
            a,b,c=COURSE[i-1]
            need(abs(a-p[0])+abs(c-p[2])==1 and abs(b-p[1])<=1,'invalid local edge')
    for p in pad:tread(p,'calcite')
    need(COURSE[16:18]==((-1048,147,-2461),(-1047,147,-2461)) and COURSE[15]==(-1049,148,-2461),'wrong retreat')
    rays=[]
    for p in (STAND,*COURSE[16:18]):
        length,ray=sense(p,bed)
        need(not any(q in cells for q in ray),'local eye ray blocked')
        rays.append(round(length,3))
    with ZipFile(mod) as z:
        species=z.read('data/cobblemon/species/generation3/snorunt.json')
        row=json.loads(species)
        need(row['name']=='Snorunt' and row['implemented'] and row['primaryType']=='ice' and not row.get('preEvolution'),'released root differs')
        cry=z.read('assets/cobblemon/sounds/pokemon/snorunt/snorunt_cry.ogg')
        need(cry[:4]==b'OggS' and json.loads(z.read('assets/cobblemon/sounds.json'))['pokemon.snorunt.cry']['sounds']==[{'name':'cobblemon:pokemon/snorunt/snorunt_cry','volume':0.8}], 'released cry mismatch')
    return dict(archive=sha256(archive.read_bytes()).hexdigest(),historicalLocalRegion=R_SHA,
                historicalFullArchiveRequiredForAdmission=TERRAIN,fullHistoricRouteRechecked=False,
                course=COURSE,supports=supports,pad=pad,uniqueFooting=len(set(COURSE)|set(pad)),
                dryEdges=18,eyeRays=rays,nativeSpeciesSha256=sha256(species).hexdigest(),
                nativeCrySha256=sha256(cry).hexdigest(),runtimeObserved=False,visualApproval=False,installed=False)

if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('--archive',type=Path,required=True)
    a.add_argument('--mod',type=Path,required=True)
    args=a.parse_args()
    print(json.dumps(verify(args.archive,args.mod),indent=2))
