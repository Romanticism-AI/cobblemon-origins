"""Read old/new exact Twelve Field media and certify the original signed 33-step tread."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
import sys

SOURCE=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(SOURCE/where) for where in ('continental','platform','qa','')]
from emberwell_firecrest_terminus import EXACT, read, exact_walk, first_hit

WORLD='ORIGINS-Private-Rehearsal'
TERRAIN='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
CANDIDATE='fce555d650718888bc43bf1b12cbf0f9dfbfdbd2486c22dba363a0a67bb9c122'
SIGNED='c449bd9c0d14280810a3f05a05dfcda0c863ed5ce837093f1d076f31033b8db0'
CODECS='249f661cb6c0b7312e6aab241c09db6cfcf95e40f0d90667d45606d98a9ea5e7'
REGION='region/r.-2.1.mca'
OLD='1dc9ff2bbfe4da269e682a779cf8e3837d71388bda016cf64ec31adbc8b4569c'
NEW='f1c3190c9b24f3411672ec506fc255029216cf454427535011a048a2f8f5f6db'
PAD=(-896,104,673)
GATE=(-896,101,640)
EYE=(-895.5,105.62,673.5)
CAP=(-896,105,692)


def need(value, msg):
    if not value:
        raise ValueError(msg)


def H(data):
    return sha256(data).hexdigest()


def verify(root, candidate, signed, codecs, extract=None):
    for p,h in ((candidate,CANDIDATE),(signed,SIGNED),(codecs,CODECS)):
        need(not p.is_symlink() and p.is_file() and H(p.read_bytes())==h,'expected exact artifact: '+p.name)
    gates=json.loads(signed.read_bytes())
    need(tuple(gates['arrival'])==PAD and tuple(gates['gate'])==GATE and
         {'feet':list(GATE),'approach_steps':33} in gates['walk']['checked_decision_sites'],'no signed original gate tread')
    marker=json.loads((root/'Waterworks-Twelve-Fields.json').read_bytes())
    need(marker['geometry']==TERRAIN and len(marker['regions'])==42,'not the exact prior Twelve Vanilla cassette')
    with ZipFile(candidate) as z:
        names=set(z.namelist())
        need(len(names)==len(z.namelist()) and names==set(marker['regions'])|{'README.txt','geometry-receipt.json'},
             'geometry-only exact 42-region candidate required')
        hashes={n:H(z.read(n)) for n in marker['regions']}
        need({n:(marker['regions'][n],h) for n,h in hashes.items() if h!=marker['regions'][n]}=={REGION:(OLD,NEW)},
             'only one exact changed region permitted')
        old_bytes=(root/WORLD/REGION).read_bytes()
        new_bytes=z.read(REGION)
        need(H(old_bytes)==OLD and H(new_bytes)==NEW,'original and altered region must match exact bytes')
    _,old=read(old_bytes)
    _,new=read(new_bytes)
    need(old.keys().isdisjoint(EXACT) and new==old|EXACT and len(EXACT)==45,'only the 45 additive reviewed blocks allowed')
    before=exact_walk(old);after=exact_walk(new)
    need(before==after and before.get(GATE)==33,'same original reachable north-gate route required')
    rows=[]
    for k,z in enumerate(range(PAD[2],GATE[2]-1,-1)):
        points=[(PAD[0],y,z) for y in range(101,105) if before.get((PAD[0],y,z))==k]
        need(len(points)==1,f'route has no unique original shortest-axis support in column {z}')
        x,y,z=points[0]; material=old[(x,y-1,z)]
        need(new.get((x,y-1,z))==material and all((x,y+h,z) not in old and (x,y+h,z) not in new for h in range(2)),
             'old/candidate floor or headroom differ')
        rows.append([x,y,z,material])
    need(tuple(rows[0][:3])==PAD and tuple(rows[-1][:3])==GATE and
         all(-1<=b[1]-a[1]<=0 for a,b in zip(rows,rows[1:])),'original north-only with native small descents')
    ray=(EYE[0],EYE[1],712.5)
    need(first_hit(old,EYE,ray) is None and first_hit(new,EYE,ray)==CAP and new[CAP]=='polished_tuff',
         'stock eye looking straight ahead must hit the exact added cap first')
    if extract:
        with extract.open('xb') as f:
            f.write(new_bytes)
    return dict(twelveSha256=TERRAIN,geometryOnlySha256=CANDIDATE,originalRegion=OLD,changedRegion=NEW,
                priorRegionsUnchanged=41,addedFullBlocks=45,gateTread=rows,nativeEdges=33,
                signedCourtProof=SIGNED,pinnedOfficialCodecLog=CODECS,eye=EYE,cap=CAP,capMaterial='polished_tuff')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('root','candidate','signed','codecs'):p.add_argument(name,type=Path)
    p.add_argument('--extract',type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True))
