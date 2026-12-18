"""Stage exactly Twelve Fields + Backwater dry terrain + training. Never launch Java."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
from zipfile import ZipFile

from prepare import WORLD,prepare
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'wildlife'))
from fulgar_backwater_read import DRAFT,NATIVE,REGION,LOW,HIGH,EXIT,survey
from gustbreak_private_habitats import read_region

BASE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
TERRAIN='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
PARENT='188f4098da64e4dc6a454bcba74eafb11843b7b2124c96d6ea1fa84f88c2287a'
TRAIN='df0bb1f336593357cbe1d42b491461704d53c8234923d7cf58af1f62ba948c44'
MARKER='Backwater-Training-Native.json'
NAME='ORIGINS-Fulgar-Backwater-Training-OFF.zip'

def exact(p,h):
    if not p.is_file() or p.is_symlink() or sha256(p.read_bytes()).hexdigest()!=h:
        raise ValueError(f'Wrong pinned Backwater training input: {p.name}')

def stage(base,terrain,draft,training,server_jar,root):
    for p,h in ((base,BASE),(terrain,TERRAIN),(draft,DRAFT),(training,TRAIN)):exact(p,h)
    readings=survey(draft)
    with ZipFile(terrain) as z,ZipFile(draft) as candidate,ZipFile(training) as module:
        d=json.loads(z.read('geometry-receipt.json'))
        p=json.loads(candidate.read('Fulgar-Backwater-Proof.json'))
        doc=json.loads(module.read('origins-fulgar-backwater-evidence.json'))
        if json.dumps(readings,sort_keys=True)!=json.dumps(doc,sort_keys=True):
            raise ValueError('Training evidence does not bind exact dry draft')
        if (len(d['regions']),p['oldRegion'],p['candidateRegion'],p['oldOccupiedColumnsEdited'])!=(42,PARENT,NATIVE,0):
            raise ValueError('Unexpected exact geometry stack')
        raw=candidate.read(REGION)
        if sha256(raw).hexdigest()!=NATIVE or sha256(z.read(REGION)).hexdigest()!=PARENT:
            raise ValueError('Incorrect original or dry region hash')
        pts=[list(map(tuple,line)) for line in p['separateDryPaths']]
        routes=(pts[0][pts[0].index(LOW[0]):]+pts[1][pts[1].index(HIGH[0]):][::-1][1:],
                pts[1][:pts[1].index(HIGH[0])+1][::-1])
        if tuple(routes[1][-1])!=EXIT or tuple(len(r)-1 for r in routes)!=(140,46):
            raise ValueError('Focused rehearsal needs all exact native walk edges')
        blocks=read_region(raw,3,1)
        lanes=[]
        for r in routes:
            rr=[]
            for x,y,v in r:
                floor=blocks.get((x,y-1,v))
                if floor is None or floor=='water' or any((x,y+k,v) in blocks for k in range(3)):
                    raise ValueError('Expected legal dry walk in candidate')
                rr.append((x,y,v,floor))
            lanes.append(rr)
        prepare(base,root,server_jar)
        regions={}
        for n,v in sorted(d['regions'].items()):
            original=z.read(n)
            if sha256(original).hexdigest()!=v['sha256']:raise ValueError('Incorrect unchanged recipe region')
            chosen=raw if n==REGION else original
            regions[n]=sha256(chosen).hexdigest()
            (root/WORLD/n).write_bytes(chosen)
    if len(list((root/WORLD/'region').iterdir()))!=42:raise ValueError('Unexpected fixture region scope')
    pkg=root/WORLD/'datapacks'
    with (pkg/NAME).open('xb') as f:f.write(training.read_bytes())
    # The only optional addition. No native lease pack, Tier II issuance or wet snapshot.
    packs={u.name:sha256(u.read_bytes()).hexdigest() for u in sorted(pkg.iterdir())}
    proof=dict(base=BASE,terrain=TERRAIN,draft=DRAFT,region=NATIVE,training=TRAIN,regions=regions,
               packs=packs,readings=doc['readings'],lanes=lanes,exit=EXIT,
               nativeServerStarted=False,leaseIncluded=False,cobblemonIncluded=False,wetIncluded=False)
    with (root/MARKER).open('x') as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for n in ('base','terrain','draft','training','server-jar','root'):a.add_argument('--'+n,type=Path,required=True)
    stage(**vars(a.parse_args()))
