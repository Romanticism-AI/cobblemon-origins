"""Identify a byte-exact reviewed rehearsal; unknown worlds are never eligible."""
from argparse import ArgumentParser
from hashlib import file_digest
import json
from pathlib import Path

PIN_FILE=Path(__file__).with_name('reviewed_rehearsals.json')


def classify(archive):
    with archive.open('rb') as content:
        digest=file_digest(content,'sha256').hexdigest()
    records=json.loads(PIN_FILE.read_text())
    return {'archive_sha256':digest,
            'reviewed':next((name for name,record in records.items()
                             if record['archive_sha256']==digest),None),
            'accepted_exact_sha256':[record['archive_sha256'] for record in records.values()]}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    a=p.parse_args()
    match=classify(a.archive)
    print(json.dumps(match))
    raise SystemExit(0 if match['reviewed'] is not None else 64)
