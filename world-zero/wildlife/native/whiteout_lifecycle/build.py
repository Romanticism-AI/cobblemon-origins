"""Compile unregistered, fail-closed Whiteout native lifecycle against the exact ABI."""
from argparse import ArgumentParser
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE=Path(__file__).resolve().parent
SEAT='2051b551996baf0ee87fa8fa7c26d954d881358adf935fe12f7a48a4e00db82d'

def pins(path):
    source=path.read_bytes()
    if path.is_symlink() or sha256(source).hexdigest()!=SEAT:
        raise ValueError('wrong exact Whiteout seat proof')
    d=json.loads(source)
    if d['tier']!=10 or d['activation'] or len(d['localWitnesses'])!=64:
        raise ValueError('unexpected proposal scope')
    blocks=',\n'.join(f'    new WhiteoutNativeView.Block({x},{y},{z},"{m}")' for x,y,z,m in d['localWitnesses'])
    return 'package origins.whiteout;\nimport java.util.List;\nfinal class WhiteoutRoomPins {\n'+\
           'static final List<WhiteoutNativeView.Block> BLOCKS=List.of(\n'+blocks+'\n);\n}\n'

def main(cache,jdk,seat,out):
    spec=importlib.util.spec_from_file_location('exact_cache',HERE.parent/'npc_battle_qa/harness.py')
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    ref.guard_cache(cache)
    cp=':'.join(str(p) for p in ref.files(cache) if p.suffix=='.jar' and p.relative_to(cache).parts[0] in ('.fabric','libraries','mods'))
    with tempfile.TemporaryDirectory(prefix='whiteout-abi-') as td:
        root=Path(td); derived=root/'WhiteoutRoomPins.java'
        derived.write_text(pins(seat))
        for file in ('WhiteoutLifecycle.java','WhiteoutNativeView.java','WhiteoutLifecycleTest.java'):
            if not (HERE/file).is_file():raise ValueError('missing reviewed source')
        subprocess.run([jdk/'bin/javac','--release','21','-proc:none','-Xlint:all,-classfile','-Werror','-cp',cp,'-d',root,
                        HERE/'WhiteoutLifecycle.java',HERE/'WhiteoutNativeView.java',HERE/'WhiteoutLifecycleTest.java',derived],check=True)
        subprocess.run([jdk/'bin/java','-ea','-cp',str(root),'origins.whiteout.WhiteoutLifecycleTest'],check=True)
        with ZipFile(out,'x') as z:
            for f in sorted(root.rglob('*.class')):
                if 'Test.class' in f.name or 'Test$' in f.name:continue
                z.writestr(ZipInfo(f.relative_to(root).as_posix(),(2026,1,1,0,0,0)),f.read_bytes(),compress_type=ZIP_DEFLATED)
    print(sha256(out.read_bytes()).hexdigest())

if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for key in ('cache','jdk','seat','out'):a.add_argument('--'+key,type=Path,required=True)
    args=a.parse_args()
    main(args.cache.resolve(),args.jdk.resolve(),args.seat,args.out)
