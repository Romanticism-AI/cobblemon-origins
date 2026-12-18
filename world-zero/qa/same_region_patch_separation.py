"""Read-only conflict audit for two pinned additive edits of the same source region."""

from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from driftbreak_cornice import read

BASE='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
APRON='e2c62315fa1f7e89dd7c4e520891ae327ae511d08b19eb98f7a4875d1dc3a0bb'
SHEARWASH_V1='faab72617d623ec4528a521d5b6c2400f878fe13042bdb4538ed8c8eb73a6189'
REGION='region/r.-3.1.mca'


def disjoint_changes(source,first,second):
    packets,voxels=source
    def changes(candidate):
        other,blocks=candidate
        if not voxels.items()<=blocks.items() or not set(packets)<=set(other):
            raise ValueError('candidate changed old region states or removed chunks')
        changed={k for k,v in other.items() if packets.get(k)!=v}
        extra=blocks.keys()-voxels.keys()
        return changed,extra,{t[::2] for t in extra}
    a,av,ac=changes(first)
    b,bv,bc=changes(second)
    return {'firstChangedChunkCount':len(a),'secondChangedChunkCount':len(b),
            'sharedChangedChunks':len(a&b),'overlappingChangedVoxels':len(av&bv),
            'overlappingChangedColumns':len(ac&bc),
            'commonOldVoxelsPreserved':len(voxels),
            'safeToReplaceWholeRegionOneAfterOther':False,
            'mergedOrInstalled':False}


def audit(baseline,apron,shearwash):
    native=[]
    for path,expected in zip((baseline,apron,shearwash),(BASE,APRON,SHEARWASH_V1),strict=True):
        data=path.read_bytes()
        if sha256(data).hexdigest()!=expected:
            raise ValueError('an exact source archive did not match the offline provenance')
        with ZipFile(BytesIO(data)) as z:
            native.append(read(z.read(REGION),(-3,1)))
    result=disjoint_changes(*native)
    if any(result[n]!=0 for n in ('sharedChangedChunks','overlappingChangedVoxels','overlappingChangedColumns')):
        raise ValueError('not the same separated materialized parcels')
    return {'schema':'origins/read-only-same-region-separation/1',
            'region':REGION,'sourceHashes':[BASE,APRON,SHEARWASH_V1],
            'candidateVisualAcceptanceInferred':False,'result':result}


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for f in ('baseline','apron','shearwash'):
        a.add_argument(f,type=Path)
    cf=a.parse_args()
    print(json.dumps(audit(cf.baseline,cf.apron,cf.shearwash),indent=2))
