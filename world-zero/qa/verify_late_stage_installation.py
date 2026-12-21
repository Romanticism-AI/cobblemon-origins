"""Read-only exact pristine late stage installation witness, never approval.

A separate operator must authorize activation and a native host must check
the actual loaded registry. No auth, live file mutation or server start here.
"""
from argparse import ArgumentParser
from hashlib import sha256,file_digest
from pathlib import Path
from zipfile import ZipFile
import json,stat
from late_regional_release_gate import STAGE,GEO,LEVEL,PACKSET,WORLD,report,need

def sha(x):return sha256(x).hexdigest()
def hashfile(p):
    with p.open('rb') as inp:return file_digest(inp,'sha256').hexdigest()

def regular(p):
    q=p.lstat()
    need(stat.S_ISREG(q.st_mode) and not p.is_symlink() and q.st_nlink==1,'unsafe installed file')
    return (q.st_dev,q.st_ino,q.st_size,q.st_mtime_ns,q.st_ctime_ns)

def directory(p):
    q=p.lstat();need(stat.S_ISDIR(q.st_mode) and not p.is_symlink(),'unsafe installed directory')
    return (q.st_dev,q.st_ino)

def audit(stage,root):
    report(stage)  # verifies every exact staged archive member and scope.
    need(root.is_absolute() and root.resolve(strict=True)==root,'canonical absolute install root required')
    before=directory(root)
    need(set(x.name for x in root.iterdir())=={'level.dat','region','datapacks'},'unexpected live/foreign state in pristine root')
    dirs={n:directory(root/n) for n in ('region','datapacks')}
    with ZipFile(stage) as z:
        expected={k.removeprefix(WORLD):sha(z.read(k)) for k in z.namelist() if k.startswith(WORLD)}
    need(len(expected)==87,'expected 55 regions,31 packs,one metadata file')
    found={'level.dat'}|{f'{n}/{p.name}' for n in dirs for p in (root/n).iterdir()}
    need(found==set(expected),'installed file roster differs')
    fingerprints={}
    for name,h in sorted(expected.items()):
        p=root/name;identity=regular(p);need(hashfile(p)==h,'wrong installed bytes '+name)
        need(regular(p)==identity,'file changed during audit '+name); fingerprints[name]=identity
    need(directory(root)==before and root.resolve(strict=True)==root and all(directory(root/k)==v for k,v in dirs.items()),'installed root changed')
    need(all(regular(root/k)==v for k,v in fingerprints.items()),'installed file changed after read')
    need(set(x.name for x in root.iterdir())=={'level.dat','region','datapacks'} and
         {'level.dat'}|{f'{n}/{p.name}' for n in dirs for p in (root/n).iterdir()}==found,'pristine installation changed')
    inventory=sha(''.join(f'{k}:{v}\n' for k,v in sorted(expected.items())).encode())
    return {'schema':'origins/late-stage-pristine-installation-review/1','stage':STAGE,'geometry':GEO,'packset':PACKSET,'levelDatSha256':LEVEL,
            'exactFiles':87,'regions':55,'disabledPacks':31,'fileInventorySha256':inventory,
            'rootPathSha256':sha(str(root).encode()),'rootDevice':str(before[0]),'rootInode':str(before[1]),
            'pristinePrelaunch':True,'allExactBytes':True,'signed':False,'runtimeApproval':False,
            'nativePackRegistryObserved':False,'serverStarted':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('world',type=Path);a=p.parse_args()
    print(json.dumps(audit(a.stage,a.world),indent=2))
