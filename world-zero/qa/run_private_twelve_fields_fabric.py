"""Exact twelve-field no-player Fabric rehearsal; never a player or battle proof."""
import argparse
import json
from pathlib import Path

from run_private_five_fields_fabric import Scope,compare_stage,launch,witness_commands
from stage_private_five_fields_fabric import need
from stage_private_twelve_fields_fabric import GEO,MARKER

PIN='8ee7c269f63608e5b66db54e9dd5a34fc1eb7e9183dc534bf683e517cccef86d'
TWELVE_SCOPE=Scope(MARKER,PIN,GEO,1,'origins/private-twelve-fields-fabric-sealed/1','Nine-Field-Fabric-Preflight.json')


def inspect_stage(stage,cache):
    need(not any((stage/n).exists() for n in
        ('Five-Field-Fabric-Preflight.json','Six-Field-Fabric-Preflight.json','Nine-Field-Fabric-Preflight.json')),
        'not an isolated exact twelve-field staging scope')
    r=compare_stage(stage,cache,TWELVE_SCOPE)
    need(len(r['signedWitnesses'])==58 and len(witness_commands(r['signedWitnesses']))==58
        and len(r['canonicalPacks'])==18 and len(r['changedRegions'])==10 and r['unchangedRegions']==32
        and r['emptyWhitelist'] is True and r['optionalPacks'] is False and r['gameplayVerified'] is False,
        'unexpected fixture scope, witness or pack count')
    return r


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('stage','cache'):p.add_argument('--'+n,type=Path,required=True)
    for n in ('java','report','log-dir'):p.add_argument('--'+n,type=Path)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--dry-run',action='store_true')
    mode.add_argument('--accept-eula-for-this-fixture',action='store_true')
    a=p.parse_args()
    if not a.dry_run and not all((a.java,a.report,a.log_dir)):
        p.error('A separately authorized actual boot needs Java, a new report, and a fresh log directory')
    r=inspect_stage(a.stage,a.cache)
    if a.dry_run:
        out={k:r[k] for k in ('geometrySha256','sourceZipSha256','unchangedRegions','changedRegions',
          'networkPolicy','canonicalPacks','serverStarted','eulaAccepted','gameplayVerified','emptyWhitelist')}
        out.update(stageSha256=PIN,plannedLoadedWitnesses=len(r['signedWitnesses']))
    else:
        out=launch(a.stage,a.cache,a.java,a.report,a.log_dir,TWELVE_SCOPE)
    print(json.dumps(out,indent=2,sort_keys=True))
