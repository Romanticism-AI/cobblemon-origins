"""Read-only exact pristine stage33 installation witness; no approval or mount."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,os,stat
from final_physical_release_gate import STAGE,GEO,LEVEL,PACKSET,WORLD,report,need

def identity(q):return (q.st_dev,q.st_ino,q.st_size,q.st_mtime_ns,q.st_ctime_ns,q.st_mode,q.st_nlink)
def regular(p):
    q=p.lstat();need(stat.S_ISREG(q.st_mode) and q.st_nlink==1 and not p.is_symlink(),'unsafe installed file');return identity(q)
def directory(p):
    q=p.lstat();need(stat.S_ISDIR(q.st_mode) and not p.is_symlink(),'unsafe installed directory');return q.st_dev,q.st_ino

def read_exact(path,expect):
    first=regular(path);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        need(identity(os.fstat(fd))==first,'file changed before descriptor read');d=sha256()
        while True:
            data=os.read(fd,1024*1024)
            if not data:break
            d.update(data)
        need(d.hexdigest()==expect and identity(os.fstat(fd))==first and regular(path)==first,'installed native file changed or wrong digest')
    finally:os.close(fd)
    return first

def audit(stage,root):
    report(stage);need(root.is_absolute() and root.resolve(strict=True)==root,'canonical absolute install root required')
    before=directory(root);need(set(x.name for x in root.iterdir())=={'level.dat','region','datapacks'},'unexpected live or foreign state')
    dirs={n:directory(root/n) for n in ('region','datapacks')}
    with ZipFile(stage) as z:expected={k.removeprefix(WORLD):sha256(z.read(k)).hexdigest() for k in z.namelist() if k.startswith(WORLD)}
    need(len(expected)==89,'expected 55 regions,33 disabled packs,one metadata file')
    def roster():return {'level.dat'}|{f'{n}/{p.name}' for n in dirs for p in (root/n).iterdir()}
    need(roster()==set(expected),'unexpected installed file inventory')
    fingerprints={name:read_exact(root/name,h) for name,h in sorted(expected.items())}
    need(directory(root)==before and root.resolve(strict=True)==root and all(directory(root/k)==v for k,v in dirs.items()),'directory identity changed')
    need(all(regular(root/k)==v for k,v in fingerprints.items()),'installed file changed after read')
    need(roster()==set(expected) and set(x.name for x in root.iterdir())=={'level.dat','region','datapacks'},'pristine installation changed')
    inventory=sha256(''.join(f'{k}:{v}\n' for k,v in sorted(expected.items())).encode()).hexdigest()
    return {'schema':'origins/stage33-pristine-installation-review/1','stage':STAGE,'geometry':GEO,'packset':PACKSET,'levelDatSha256':LEVEL,'exactFiles':89,'regions':55,'disabledPacks':33,'fileInventorySha256':inventory,'rootPathSha256':sha256(str(root).encode()).hexdigest(),'rootDevice':str(before[0]),'rootInode':str(before[1]),'pristinePrelaunch':True,'allExactBytes':True,'signed':False,'runtimeApproval':False,'nativePackRegistryObserved':False,'serverStarted':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('world',type=Path);a=p.parse_args();print(json.dumps(audit(a.stage,a.world),indent=2))
