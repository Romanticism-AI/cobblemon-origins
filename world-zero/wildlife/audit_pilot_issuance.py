"""Compare native pilot admission with independently pinned canonical issuer ZIPs."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import re
from zipfile import ZipFile

import canonical_hunt_pilot as frost
import ember_private_pilot as ember
import rushwater_private_pilot as rush

REHEARSALS={
    'historical':'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6',
    'latest':'7995eb602a155b7ecf3bdf5ece4511f9e153eae31f8728e1dd72bafd1c2b471f',
}
PILOTS=(('articuno',frost,frost.TRIAL),('zapdos',rush,rush.BED),('moltres',ember,ember.BED))
TOOLS='ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Tools-OFF.zip'


def proof(stand, bed):
    x,y,z=bed
    return {'pins':[[*stand,'stone'],*[[a,y,b,'stone'] for a in range(x-1,x+2) for b in range(z-1,z+2)]]}


def check(test, message):
    if not test:
        raise ValueError(message)


def qualify(path: Path, expected: str):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==expected, 'wrong rehearsal revision')
    with ZipFile(BytesIO(raw)) as archive:
        check(archive.namelist().count(TOOLS)==1,'ambiguous canonical issuer')
        check(not any(re.search(r'(hunt|frostpine|rushwater|ember)[-_ ]pilot',name,re.I)
                      for name in archive.namelist()),'optional pilot appears in baseline')
        tools=archive.read(TOOLS)
    result={}
    clauses={}
    base='data/origins_canonical_tool_issue/function/'
    with ZipFile(BytesIO(tools)) as issuer:
        for code,(realm,mod,bed) in enumerate(PILOTS,1):
            native=mod.build(proof(mod.STAND,bed))
            prefix='owhe' if code==1 else 'owhr' if code==2 else 'owhb'
            issued=issuer.read(base+'issue/'+realm+'.mcfunction').decode()
            init=issuer.read(base+'init/'+realm+'.mcfunction').decode()
            court=issuer.read(base+'court/'+realm+'.mcfunction').decode()
            tags=re.findall(r'^tag @s add ([\w.]+)$',issued,re.M)
            check(len(tags)==2 and len(set(tags))==2 and 'owxt.issued' in tags,
                  'issuer must set common and unique local issuance after placement')
            check(issued.index('unless score @s owxt_placed matches 1')<
                  issued.index('tag @s add owxt.issued'),'tool issuance can mark an unpaid item')
            rank='owze_lvl' if code==1 else 'owrh_rank'
            check(f'owz_realm matches {code}' in court and 'set @s '+rank+' 1' in init,
                  'issuer court realm/rank drift')
            for hook in ('eligible','tick'):
                payload=native[f'data/{mod.NS}/function/{hook}.mcfunction']
                selectors=re.findall(r'tag=([\w.]+)',payload)
                clauses[realm]=set(selectors)
                check(set(selectors)==set(tags)|{prefix+'.opt_in'} and
                      f'owz_realm={code}' in payload,'pilot/issuer selector drift')
            load=native[f'data/{mod.NS}/function/load.mcfunction']
            check(f'set #pilot {prefix}_gate 0' in load,'pilot loads armed')
            result[realm]={'issuerRealmScore':code,'issuerRankObjective':rank,'requiredTags':sorted(tags),
                           'optInTag':prefix+'.opt_in'}
    check(len({tuple(row['requiredTags']) for row in result.values()})==3,'realm issuance overlaps')
    outcomes={}
    for target,target_row in result.items():
        outcomes[target]={}
        for tool,tool_row in result.items():
            # Keep the correct realm score and opt-in constant to isolate tool provenance.
            outcomes[target][tool]=clauses[target]<=(set(tool_row['requiredTags'])|{target_row['optInTag']})
        check(sum(outcomes[target].values())==1 and outcomes[target][target],
              'compiled rules do not reject a foreign starter tool')
        check(not clauses[target]<=(set(result[target]['requiredTags'])),
              'ordinary unopted player can pass the interpreted selector')
    return {'archiveSha256':expected,'issuerSha256':sha256(tools).hexdigest(),'optionalPilotIncluded':False,
            'matches':result,'interpretedToolQualification':outcomes,'nativePlayerVerified':False,'commandExecutionVerified':False}


def main():
    parser=ArgumentParser(description=__doc__)
    for label in REHEARSALS:
        parser.add_argument('--'+label,type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps({key:qualify(getattr(args,key),pin) for key,pin in REHEARSALS.items()},indent=2))


if __name__=='__main__':
    main()
