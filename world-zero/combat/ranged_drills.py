"""One private Frostpine pack combining audited Hunter and Mage changes."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from hunter_midpoint import build as hunter
from mage_field_target import build as mage

ROOT='data/origins_canonical_drills/function/'
ALLOWED=(('role/3','hunter_midpoint/trace','hunter_midpoint/air'),
         ('role/4','mage_target/trace','mage_target/impact'))


def merge(original, changes):
    result=original.copy()
    for paths, revised in zip(ALLOWED,changes,strict=True):
        if set(original)-set(revised):
            raise ValueError('candidate removed a canonical drill path')
        delta={k for k,v in revised.items() if v!=original.get(k)}
        expected={ROOT+p+'.mcfunction' for p in paths}
        if delta!=expected or any(result.get(k)!=original.get(k) for k in delta):
            raise ValueError('overlap or unexpected change to shared drill state')
        result.update({k:revised[k] for k in delta})
    return result


def build(base):
    candidates=(hunter(base),mage(base)) # both pin the exact reviewed source input
    with ZipFile(base) as z:
        original={k:z.read(k).decode() for k in z.namelist()}
    return merge(original,candidates)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    payload=build(a.base)
    with ZipFile(a.out,'x') as z:
        for k,v in sorted(payload.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED)
