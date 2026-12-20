"""Offline packet-level regression and negative controls for the review bundle."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build_nine_dungeon_challenges import OUTER_SHA,PINS,audit_commands,digest


def rejects(f,needle):
    try:f()
    except ValueError as e:
        assert needle in str(e),str(e)
    else:raise AssertionError('Wrong/incomplete review passed')


def verify(bundle):
    assert digest(bundle)==OUTER_SHA
    with TemporaryDirectory(prefix='origins-nine-review-check-') as work:
        root=Path(work);data=root/'packs';data.mkdir()
        with ZipFile(bundle) as z:
            assert len(z.namelist())==15 and len(set(z.namelist()))==15
            assert b'No game/server' in z.read('OFFLINE-PARSER.txt')
            assert b'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6' in z.read('Gangboard-Rebuild-Proof.json')
            for n in z.namelist():
                p=Path(n)
                if len(p.parts)==2 and p.parts[0]=='packs':(data/p.name).write_bytes(z.read(n))
        assert audit_commands(data)==(9,18,9)
        historical=data/PINS['historicalDependencyIncluded']['file']
        good=historical.read_bytes();historical.unlink()
        rejects(lambda:audit_commands(data),'exactly ten OFF providers')
        historical.write_bytes(good+b'changed')
        rejects(lambda:audit_commands(data),'Unreviewed nested pack')
        historical.write_bytes(good)
        other=data/'extra-starter.zip'
        other.write_bytes((data/PINS['controller']['file']).read_bytes())
        rejects(lambda:audit_commands(data),'exactly ten OFF providers')
        other.unlink()
        assert audit_commands(data)==(9,18,9)
    print('Expected outer digest, 11 packs, 18+9 physical guards, historical dependency and 3 packaging refusals passed')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('bundle',type=Path)
    verify(p.parse_args().bundle)
