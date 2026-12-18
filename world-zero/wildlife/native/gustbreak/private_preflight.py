"""Build a reproducible evidence-only handoff. Never launch or arm a server."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from check_abi import HERE, check
from refuge_corridor import audit

FILES = ('BasaltRefugeExecutor.java', 'BasaltRefugePolicy.java',
         'GustbreakBehavior.java', 'GustbreakNativeBehavior.java', 'PRIVATE_TRIAL.md')


def preflight(moor, native_command_receipt, server, cobblemon, libraries, jdk, out):
    floor = audit(moor, native_command_receipt)
    abi = check(server, cobblemon, libraries, jdk)
    if floor['chunk'] != (146, -53) or floor['matchingBasaltSupports'] != 21 or floor['clearAirCells'] != 63:
        raise ValueError('Unexpected refuge runway')
    files = {f'review-source/{n}.txt': (HERE/n).read_bytes() for n in FILES}
    manifest = dict(schema='origins/private-refuge-preflight/1', state='OFF_AUTHENTICATED_HOST_REQUIRED',
                    spawn=False, game_started=False, registered=False, native_movement_verified=False,
                    private_actor_verified=False, runtime_artifact=False, floor=floor, abi=abi,
                    sha256={n: sha256(data).hexdigest() for n, data in files.items()})
    files['preflight.json'] = (json.dumps(manifest, sort_keys=True, indent=2)+'\n').encode()
    with ZipFile(out, 'x') as z:
        for n, data in sorted(files.items()):
            z.writestr(ZipInfo(n), data, compress_type=ZIP_DEFLATED)
    return manifest


if __name__ == '__main__':
    a = ArgumentParser(description=__doc__)
    for n in ('moor','native-command-receipt','server','cobblemon','libraries','jdk','out'):
        a.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(preflight(**vars(a.parse_args())),sort_keys=True,indent=2))
