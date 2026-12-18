"""Exact no-client nine-field scope; running it requires isolated fixture consent."""
import argparse
import json
from pathlib import Path

from run_private_five_fields_fabric import Scope, compare_stage, launch, witness_commands
from stage_private_five_fields_fabric import need
from stage_private_nine_fields_fabric import GEO, MARKER

PIN='43a1846044ce094034a1fb840b72016153f57a5a1c9ba08cb86c7647f73ae0f4'
NINE_SCOPE=Scope(MARKER,PIN,GEO,1,'origins/private-nine-fields-fabric-sealed/1','Six-Field-Fabric-Preflight.json')


def inspect_stage(stage,cache):
    need(not (stage/'Five-Field-Fabric-Preflight.json').exists(),'wrong sealed Fabric staging scope')
    receipt=compare_stage(stage,cache,NINE_SCOPE)
    need(len(receipt['signedWitnesses'])==40 and len(witness_commands(receipt['signedWitnesses']))==40
         and len(receipt['canonicalPacks'])==18 and len(receipt['changedRegions'])==8
         and receipt['unchangedRegions']==34 and receipt['optionalPacks'] is False,
         'unexpected exact nine-field fixture census')
    return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('stage','cache'):p.add_argument('--'+n,type=Path,required=True)
    for n in ('java','report','log-dir'):p.add_argument('--'+n,type=Path)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--dry-run',action='store_true')
    mode.add_argument('--accept-eula-for-this-fixture',action='store_true')
    a=p.parse_args()
    if not a.dry_run and not all((a.java,a.report,a.log_dir)):p.error('native runs require Java, a new report and a log directory')
    r=inspect_stage(a.stage,a.cache)
    if a.dry_run:
        out={k:r[k] for k in ('geometrySha256','sourceZipSha256','unchangedRegions','changedRegions',
                             'networkPolicy','canonicalPacks','serverStarted','eulaAccepted','gameplayVerified')}
        out.update(stageSha256=PIN,plannedLoadedWitnesses=len(r['signedWitnesses']))
    else:
        out=launch(a.stage,a.cache,a.java,a.report,a.log_dir,NINE_SCOPE)
    print(json.dumps(out,indent=2,sort_keys=True))
