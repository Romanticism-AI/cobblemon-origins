"""Explicit exact dry three-field no-client native smoke; never qualifies private Alpha."""
from argparse import ArgumentParser
import json
from pathlib import Path

from run_private_five_fields_fabric import Scope,compare_stage,launch,witness_commands
from stage_private_five_fields_fabric import WORLD,exact,need
from stage_private_three_broad_fabric import BASE,GEO,MARKER,reader,tread,TWELVE_STAGE

PIN='b80f45a5a2bbe9c057b7e6626541bf5681a147196c92c34430aea1397808cb81'
TREAD='94b6ac163113ee5a450faf2675a9e0aba97a64f3d73c005935acd7194b89a8ac'
SCOPE=Scope(MARKER,PIN,GEO,1,'origins/private-broad-three-fields-fabric-sealed/1',
            'Twelve-Fields-Fabric-Preflight.json')


def inspect(stage,cache,tread_file):
    need(not any((stage/f'{size}-Field-Fabric-Preflight.json').exists() for size in ('Five','Six','Nine')),
         'wrong private Fabric stage scope')
    receipt=compare_stage(stage,cache,SCOPE)
    need(receipt['parentGeometrySha256']==BASE and receipt['sealedParentStageSha256']==TWELVE_STAGE
         and receipt['treadSha256']==TREAD and len(receipt['signedWitnesses'])==70
         and len(witness_commands(receipt['signedWitnesses']))==70 and len(receipt['canonicalPacks'])==18
         and len(receipt['changedRegions'])==13 and receipt['unchangedRegions']==29
         and receipt['emptyWhitelist'] is True and receipt['optionalPacks'] is False
         and receipt['cobblemonSpawning'] is False and receipt['vanillaSpawning'] is False
         and receipt['gameplayVerified'] is False,'unexpected exact dry three-field schema')
    track=json.loads(exact(tread_file,TREAD))
    read=reader(lambda name:(stage/WORLD/name).read_bytes())
    # Existing-road cross-comparison was made against the actual pristine parent when staging.
    # This final check re-decodes every trail row/transition in the exact current immutable stage.
    need(tread(read,read)==track,'exact lower Redmantle track changed')
    return receipt,track


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('stage','cache','tread'):p.add_argument('--'+k,type=Path,required=True)
    for k in ('java','report','log-dir'):p.add_argument('--'+k,type=Path)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--dry-run',action='store_true')
    mode.add_argument('--accept-eula-for-this-fixture',action='store_true')
    a=p.parse_args()
    if not a.dry_run and not all((a.java,a.report,a.log_dir)):p.error('separate explicit isolated live authority required')
    receipt,walk=inspect(a.stage,a.cache,a.tread)
    if a.dry_run:
        result={'stageSha256':PIN,'geometrySha256':GEO,'immutableParentSha256':BASE,
                'plannedWitnesses':len(receipt['signedWitnesses']),'preservedCanonicalPacks':len(receipt['canonicalPacks']),
                'declaredFutureLowerRedmantleEdges':walk['edges'],'treadSha256':TREAD,
                'eulaAccepted':False,'serverStarted':False,'nativeMovementVerified':False}
    else:
        # Shared launcher loads no users, optional authorizations, wild or callbacks. It does not run the planned walk.
        result=launch(a.stage,a.cache,a.java,a.report,a.log_dir,SCOPE)
    print(json.dumps(result,indent=2,sort_keys=True))
