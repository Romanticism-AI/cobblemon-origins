"""Verify an optional current profession trial does not alter unrelated provider bytes."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile


EXPECTED={
    'ORIGINS-Canonical-Workshops-OFF.zip',
    'ORIGINS-Canonical-Frostpine-OFF.zip',
    'ORIGINS-Canonical-Stormfern-OFF.zip',
}
WEAR=EXPECTED-{'ORIGINS-Canonical-Workshops-OFF.zip'}
STAMP='origins-deferred-gathering-wear-candidate.json'


def check(stock,preview):
    standard,optional=[json.loads((root/'Trial-Verification.json').read_bytes()) for root in (stock,preview)]
    if standard['packs']!=optional['packs'] or len(standard['packs'])!=len(set(standard['packs'])):
        raise ValueError('Optional professions must not add or duplicate a provider')
    bundles=[]
    for root,report in ((stock,standard),(preview,optional)):
        with ZipFile(root/'ORIGINS-Private-Canonical-Runtime.zip') as z:
            entries=[key for key in z.namelist() if key.startswith('datapacks/')]
            if sorted(entries)!=sorted('datapacks/'+p for p in report['packs']):
                raise ValueError('Bundle datapacks do not match the reported unique pack set')
            blobs={p:z.read('datapacks/'+p) for p in report['packs']}
            for p,blob in blobs.items():
                if sha256(blob).hexdigest()!=report['pack_sha256'][p]:
                    raise ValueError(f'Unverified output bytes: {p}')
            bundles.append(blobs)
    differed={p for p in standard['packs'] if bundles[0][p]!=bundles[1][p]}
    if differed!=EXPECTED:
        raise ValueError(f'Unexpected differences: {sorted(differed^EXPECTED)}')
    if (standard.get('deferred_gathering_wear') is not None
            or optional.get('deferred_gathering_wear') != {
                'providers':['Frostpine','Stormfern'],'historical_replay':False}):
        raise ValueError('Trial is not the separate current conservation mode')
    if (standard.get('scoped_workshop_requests') is not None
            or optional.get('scoped_workshop_requests') != {
                'provider':'Canonical-Workshops','checks':['realm','leave_game','age'],'live_tested':False}):
        raise ValueError('Trial must include the exact connection-scoped workshop provider')
    if (standard.get('moltres_fitting_regrade') is not None
            or optional.get('moltres_fitting_regrade') != {
                'provider':'Canonical-Workshops','input_grades':[2,3],'output_grade':1,'singleton_offhand':True,'live_tested':False}):
        raise ValueError('Trial must include the exact Moltres degraded fitting recovery')
    for report in (standard,optional):
        if (report['all_default_gates_unarmed'] is not True or report['live_server'] is not False
                or report['live_client'] is not False):
            raise ValueError('Not an unarmed compiler output')
    for name in WEAR:
        with ZipFile(BytesIO(bundles[1][name])) as z:
            marker=json.loads(z.read(STAMP))
            if marker.get('baseline_pack')!=standard['pack_sha256'][name] or 'baseline_source' in marker:
                raise ValueError('Conservation provider did not derive from this exact fresh stock pack')
    return {'providers':len(standard['packs']),'changed':sorted(differed),'liveVerified':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('stock',type=Path)
    p.add_argument('preview',type=Path)
    args=p.parse_args()
    print(json.dumps(check(args.stock,args.preview),indent=2))
