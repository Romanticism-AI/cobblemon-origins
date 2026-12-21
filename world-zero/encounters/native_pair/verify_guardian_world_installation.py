"""Read-only pre-launch full-world extraction audit. No signature or server start."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile
from verify_guardian_multi_full_map import MAPS

ARENAS={
 'V1':'203e51274a980d9eb1eae04cf3972d30c0ff25159e654fe3e96513db7c492003',
 'V3':'e88efcc9d7b8e63fe713923da12ec0dc3054a2c49f94c703d2a4d8966ba5a416',
 'V3-PHYSICAL':'4950f45981f431d01eb68b07bbb3905b0d9929f20ee1fc8d7bd7f2836cbe3b0e',
 'V3-PHYSICAL-STARTERS':'c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be',
 'V3-PHYSICAL-COMMERCIAL':'b515211652299da31559c42dbac8a1289426c5bf21406cc421f54c683a13df1b',
}
REGION_SET={
 'V1':'13fa9494a17e18dd5a28a8b1302e3315ade67d71651890adb9e47d8a6ebc3f6f',
 'V3':'d83950c2d224d3643022bd1e0465e0add73a110573ee45fa85277256731a243b',
 'V3-PHYSICAL':'fec5506fe1bfe269ebc4457173fe262e05c3c69cc2bf8e14fca91ac976edd2cf',
 'V3-PHYSICAL-STARTERS':'b8c72c24ec14b3f2c4ee88271d45a59e98ce96d3849f0ddde14213d2ffb3d229',
 'V3-PHYSICAL-COMMERCIAL':'77177fdfaa328f435cf3805b90e2fa963db4b556864ccdd44cb6750a746b41e2',
}
PATTERN=re.compile(r'region/r\.-?\d+\.-?\d+\.mca')
def sha(b):return hashlib.sha256(b).hexdigest()
def hashfile(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def audit(version,archive,arena,root):
    need(version in MAPS and archive.is_file() and not archive.is_symlink() and hashfile(archive)==MAPS[version],
         'wrong exact full source archive')
    need(arena.is_file() and not arena.is_symlink() and hashfile(arena)==ARENAS[version],'wrong exact full arena manifest')
    need(root.is_dir() and root.is_absolute() and root.resolve(strict=True)==root and not root.is_symlink()
         and not (root/'session.lock').exists(),'canonical fresh pre-launch world directory required')
    region=root/'region'
    need(region.is_dir() and not region.is_symlink(),'ordinary installed region directory required')
    before=root.stat()
    with ZipFile(archive) as z:
        names=z.namelist()
        need(len(names)==len(set(names)),'duplicate archive path')
        expected=sorted(n for n in names if PATTERN.fullmatch(n))
        actual=sorted('region/'+p.name for p in region.iterdir())
        need(len(expected)==55 and actual==expected,'installed region inventory differs')
        rows=[]
        for n in expected:
            p=root/n
            need(p.is_file() and not p.is_symlink(),'unsafe installed region file')
            h=sha(z.read(n))
            need(hashfile(p)==h,'installed raw region differs: '+n)
            rows.append((n,h))
    digest=sha(''.join(f'{n}:{h}\n' for n,h in rows).encode())
    need(digest==REGION_SET[version],'incorrect full source region inventory digest')
    after=root.stat()
    need((before.st_dev,before.st_ino)==(after.st_dev,after.st_ino) and root.resolve(strict=True)==root
         and not (root/'session.lock').exists(),'world root changed or started during review')
    return dict(schema='origins/full-world-installation-evidence/1',version=version,mapGeometrySha256=MAPS[version],
        arenaManifestSha256=ARENAS[version],regionInventorySha256=digest,regions=len(rows),
        rootPathSha256=sha(str(root).encode('utf-8')),device=str(before.st_dev),inode=str(before.st_ino),
        allRegionBytesExact=True,prelaunch=True,signed=False,installedAuthority=False,nativeClientVerified=False,
        activation=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('version',choices=MAPS)
    for k in ('archive','arena','root','out'):p.add_argument(k,type=Path)
    a=p.parse_args();out=audit(a.version,a.archive,a.arena,a.root)
    with a.out.open('x') as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
    print(out['version'],out['regionInventorySha256'],out['regions'],'source bytes match; UNSIGNED prelaunch evidence only')
