"""Create optional NEW creative terrain-review save from the exact combined offline candidate."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_exploration_save import build
from verify_anvil_with_minecraft import audit
from compare_landscape_routes import COMBINED

ROUTE_SHA='4288f7365d12d83980fb1be67eec7549a95bcefffb1e0d602085d66ed37d62b7'
JAR_SHA='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'

def main():
    p=ArgumentParser(description=__doc__)
    for name in ('regions','route-proof','landmarks','server-jar','out'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    if a.out.exists():p.error('Choose a new review ZIP; no existing save is modified')
    if sha256(a.regions.read_bytes()).hexdigest()!=COMBINED:p.error('wrong exact combined terrain')
    if sha256(a.server_jar.read_bytes()).hexdigest()!=JAR_SHA:p.error('wrong original Minecraft server reference')
    raw=a.route_proof.read_bytes()
    if sha256(raw).hexdigest()!=ROUTE_SHA:p.error('wrong exact independent route review')
    routes=json.loads(raw)
    if routes['candidate']!=COMBINED or not routes['allSignedWaypointsReachable'] or routes['livePlayerTest']:
        p.error('not the reviewed offline dry route result')
    # Do the native read ourselves before constructing an exploration receipt.
    audit(a.regions,'java',a.server_jar)
    result={'native_minecraft_decode':True,'sha256':COMBINED,
            'neutral_to_sanctuary_dry_steps':routes['candidateHomeShortestFromArchive'],
            'waypoints':routes['candidateWaypoints']}
    with TemporaryDirectory() as directory:
        receipt=Path(directory)/'route-receipt.json';receipt.write_text(json.dumps(result))
        saved=build(a.regions,receipt,a.landmarks,a.out,'java',a.server_jar)
    print(json.dumps(saved,indent=2))

if __name__=='__main__':main()
