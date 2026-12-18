"""Check the precise native chunk floor reserved by the isolated refuge executor."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from gustbreak_private_habitats import GUST, NATIVE, REGION, SITES, read_region
from slagveil_private_habitat import pin

NATIVE_RECEIPT = '9c556c56dc6768e46813c887b59fe590d04ebb8fd263210e0b7cb5dfcbd441d0'


def audit(moor,native):
    pin(moor,GUST)
    pin(native,NATIVE_RECEIPT)
    report=json.loads(native.read_text())
    rock=report['beds']['basalt-shoulder']
    if rock['species']!='cobblemon:geodude' or rock['level']!=8 or rock['exact_entities']!=1:
        raise ValueError('Expected the exact prior private one-specimen native proof')
    with ZipFile(moor) as z:
        raw=z.read(REGION)
        trails=json.loads(z.read('Gustbreak-Moor-Proof.json'))
    if sha256(raw).hexdigest()!=NATIVE:
        raise ValueError('Wrong Gustbreak Anvil')
    blocks=read_region(raw)
    apron=[(x,167,z) for x in range(2348,2351) for z in range(-841,-834)]
    if any(blocks.get((x,y-1,z))!='basalt' or any((x,y+k,z) in blocks for k in range(3))
           for x,y,z in apron):
        raise ValueError('Refuge cannot consume this exact floor/headroom')
    prior={(x,z) for p in trails['routePoints'] for x,y,z in p}
    known={v['bed'][::2] for k,v in SITES.items() if k!='basalt-shoulder'}
    minerals={(x,z) for (x,y,z),m in blocks.items() if m.endswith('_ore') or m=='copper_block'}
    margin=min(max(abs(x-a),abs(z-c)) for x,_,z in apron for a,c in prior|known|minerals)
    chunk={(x//16,z//16) for x,y,z in apron}
    if margin<3 or len(chunk)!=1:
        raise ValueError('Refuge overlaps a route, unrelated habitat or work surface')
    return dict(region=NATIVE,priorNativeCommandProof=NATIVE_RECEIPT,chunk=list(chunk)[0],
                matchingBasaltSupports=len(apron),clearAirCells=len(apron)*3,
                minimumReservationMargin=margin,eligibleCentreline=[[2349,167,z] for z in range(-841,-834)],
                nativeMovementVerified=False,nativeAggressionEnabled=False)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--moor',type=Path,required=True)
    a.add_argument('--native-command-receipt',type=Path,required=True)
    v=a.parse_args()
    print(json.dumps(audit(v.moor,v.native_command_receipt),indent=2))
