"""Official parser for only the changed V7 members; full graph static check.

Earlier V6 full pack-set proof covers all 18 byte-identical members and
the same core. This avoids reparsing 300k unchanged commands under
memory pressure, without representing this as a new full parser run.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,subprocess
from build_integrated_talent_practice_review import BASE,CORE,TALENT,DRILLS
from check_pack_set import inspect
from verify_with_minecraft import JAR_PATH,SERVER_SHA256
V8="5553c8bf1638d31d331c620171a40fc1ad7bd13f0cea5060e322da5f666c9693"
CLEANSE={"ORIGINS-Private-Priest-Cleanse-OFF.zip"}
V7='10fc64e558fa1c1e0f01ba9a5022f1e7f2354dd63ac573b5c76f13a368ea0df9'
CHANGED={TALENT,DRILLS,'ORIGINS-Private-Priest-Aid-Talent-OFF.zip','ORIGINS-Private-Rogue-Sidestep-Talent-OFF.zip'}
def sha(raw):return sha256(raw).hexdigest()
def packs(path,pin):
    assert sha(path.read_bytes())==pin
    with ZipFile(path) as z:return {Path(n).name:z.read(n) for n in z.namelist() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
def main(a):
    base_pin,successor_pin,old_n,new_n,changed=(V7,V8,22,23,CLEANSE) if a.cleanse else (BASE,V7,20,22,CHANGED)
    old,new=packs(a.base,base_pin),packs(a.v7,successor_pin)
    assert len(old)==old_n and len(new)==new_n
    assert {k for k in new if old.get(k)!=new[k]}==changed and old.keys()<=new.keys()
    assert sha(a.core.read_bytes())==CORE and sha(a.server.read_bytes())==SERVER_SHA256
    with TemporaryDirectory(prefix='origins-v7-delta-') as d:
        root=Path(d)
        names=[]
        for k,v in sorted(new.items()):
            p=root/k;p.write_bytes(v);names.append(p)
        counts=inspect([a.core,*names])
        print('Exact full-set static audit: %d functions, %d tags, %d references.'%counts,flush=True)
        fixture=root/'core-preset-only.zip'
        with ZipFile(a.core) as z,ZipFile(fixture,'x') as out:
            name='data/origins_zero/worldgen/world_preset/void.json'
            out.writestr(name,z.read(name))
        with ZipFile(a.server) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
        source=Path(__file__).resolve().with_name('VanillaPackAudit.java')
        subprocess.run([a.java,'-Xmx384m','-cp',os.pathsep.join(cp),str(source),str(fixture),*[str(root/k) for k in sorted(changed)]],
                       cwd=root,check=True,timeout=80)
        print(f'Changed {len(changed)} actual members only; prior unchanged members and core are byte exact, full static references rechecked.')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','v7','core','server'):p.add_argument(k,type=Path)
    p.add_argument('--java',default='java');p.add_argument('--cleanse',action='store_true');main(p.parse_args())
