"""Build the isolated scripted Buckler QA overlay, not a release installer."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'moltres'))
from private_cistern_buckler import build, write_functions


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('exact_archived_rehearsal',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    raw=args.exact_archived_rehearsal.read_bytes()
    if sha256(raw).hexdigest()!='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6':
        cli.error('This synthetic player test requires its exact previously reviewed world.')
    with ZipFile(args.exact_archived_rehearsal) as world:
        workshops=world.read('ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Workshops-OFF.zip')
    with ZipFile(BytesIO(workshops)) as pack:
        native=pack.read('data/origins_professions/function/court/moltres.mcfunction').decode()
    anchor=(-896,104,673)
    x,y,z=anchor
    pad=[(a,y-1,b) for a in range(x-1,x+2) for b in range(z-1,z+2)]
    for a,b,c in pad:
        if f'unless block {a} {b} {c} minecraft:polished_tuff' not in native:
            cli.error('Archived geometry check differs; review before generating.')
    write_functions(args.output,build({'code':3,'anchor':anchor,'pad':pad},player_offer=True))


if __name__=='__main__':
    main()
