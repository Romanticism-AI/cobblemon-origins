"""Rebuild the exact synthetic command archive; no geometry, accounts or JVM."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from test_canonical_workshops import CanonicalWorkshop

out=Path(sys.argv[1])
CanonicalWorkshop.setUpClass()
with ZipFile(out,'x') as z:
    for name, text in CanonicalWorkshop.files.items():
        entry=ZipInfo('data/origins_professions/function/'+name+'.mcfunction',(2026,12,18,23,47,24))
        entry.external_attr=0o600<<16
        z.writestr(entry,text)
expected='2ddc34a73b89c5f30d6d7b86dcfbf31bbe1484f27ef54074b8b71a00bb3fe9df'
if sha256(out.read_bytes()).hexdigest()!=expected:
    out.unlink()
    raise ValueError('not the exact reviewed synthetic Workshop command archive')
