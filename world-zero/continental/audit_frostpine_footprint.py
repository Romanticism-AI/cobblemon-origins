"""Compare the exact private Frostpine addition with all three authored territories."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from frostpine_deadice_fan import HOSTED, REGION, WORLD, digest, read_region

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'qa'))
from realm_footprint import REALMS, audit, bounded_read, owners

CANDIDATE = '3b069dac20b037bf0c33413fce08f3aee24c6e72acb5991af63a77ca3e3840c8'
CANDIDATE_REGION = '54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71'


def new_columns(old, changed, reserve):
    if not old <= changed:
        raise ValueError('Candidate removed existing authored columns')
    added = Counter()
    for x, z in changed-old:
        claims = reserve.get((x//16, z//16), {})
        realms = [realm for realm, bits in claims.items() if bits[z%16] & (1 << (x%16))]
        if realms != ['articuno']:
            raise ValueError(f'Addition at {(x,z)} is outside the exact Articuno reserve')
        added['articuno'] += 1
    return added


def report(base, candidate, mask):
    if digest(base.read_bytes()) != HOSTED or digest(candidate.read_bytes()) != CANDIDATE:
        raise ValueError('Requires exact independently reviewed hosted and private Frostpine inputs')
    reserve, _ = owners(bounded_read(mask))
    world = audit(base, mask)
    with ZipFile(base) as archive:
        original = archive.read(WORLD+'/'+REGION)
    with ZipFile(candidate) as archive:
        changed = archive.read(REGION)
    if digest(changed) != CANDIDATE_REGION:
        raise ValueError('Private candidate region digest mismatch')
    def columns(raw):
        return {(x,z) for x,_,z in read_region(raw,spruce=True)[1]}
    added = new_columns(columns(original), columns(changed), reserve)
    if added['articuno'] != 11610:
        raise ValueError('Unexpected change to authored Frostpine footprint')
    before = {realm:world['realm_fields'][realm]['authored_columns'] for realm in REALMS}
    after = {realm:value+added[realm] for realm,value in before.items()}
    return {'schema':'origins/frostpine-footprint-delta/1','sourceSha256':HOSTED,'privateCandidateSha256':CANDIDATE,
            'authoredColumnsBefore':before,'authoredColumnsWithPrivateCandidate':after,'newColumnsByRealm':added,
            'largestToSmallestBefore':round(max(before.values())/min(before.values()),5),
            'largestToSmallestWithPrivateCandidate':round(max(after.values())/min(after.values()),5),
            'scope':'terrain footprint only; not reachability, quality, or promoted gameplay'}


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    for key in ('base','candidate','mask','output'):
        p.add_argument('--'+key, required=True, type=Path)
    args = p.parse_args()
    data = report(args.base, args.candidate, args.mask)
    with args.output.open('x') as f:
        json.dump(data,f,indent=2,sort_keys=True)
        f.write('\n')
