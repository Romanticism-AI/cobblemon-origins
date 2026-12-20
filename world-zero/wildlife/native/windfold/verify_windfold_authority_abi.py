"""Remap and type-check the unregistered Windfold seam, without server boot."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

WORLD=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(WORLD/'fishing/native/settlement'))
from compile_rebuilt_reference import PINS, REMAPPER, sha


def verify(source,pack,inputs,java):
    files={k:inputs/(k+'.jar') for k in ('mojang','loader','intermediary')}
    for key,path in files.items():
        if sha(path.read_bytes())!=PINS[key]:
            raise ValueError('Wrong exact compile input '+key)
    if not any('String '+lane+'="'+sha(pack.read_bytes())+'"' in source.read_text()
               for lane in ('PACK','SCOPED_PACK')):
        raise ValueError('Unregistered authority is tied to a different replacement pack')
    with TemporaryDirectory(prefix='windfold-remap-only-') as root:
        w=Path(root);libs=w/'libs';libs.mkdir()
        with ZipFile(files['loader']) as j:
            cfg=json.loads(j.read('fabric-installer.json'))['libraries']['common']
        for row in cfg:
            _,name,version=row['name'].split(':')
            filename=f'{name}-{version}.jar'
            blob=(inputs/'loader-libs'/filename).read_bytes()
            if sha(blob)!=row['sha256']:
                raise ValueError('Wrong exact remapper dependency')
            (libs/filename).write_bytes(blob)
        with ZipFile(files['mojang']) as j:
            (w/'official-inner.jar').write_bytes(j.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for entry in j.namelist():
                if entry.startswith('META-INF/libraries/') and entry.endswith('.jar'):
                    file=libs/Path(entry).name
                    if file.exists():raise ValueError('Ambiguous official remap dependency')
                    file.write_bytes(j.read(entry))
        (w/'RemapOnly.java').write_text(REMAPPER)
        cp=os.pathsep.join(map(str,(files['loader'],files['intermediary'],*sorted(libs.glob('*.jar')))))
        subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp,'RemapOnly.java'],
                       cwd=w,check=True,timeout=90)
        remapped=w/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        cp=os.pathsep.join(map(str,(remapped,*sorted(libs.glob('*.jar')))))
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
            '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(w),str(source)],check=True,timeout=45)
        return dict(typedCompile=True,registered=False,nativeSampleExecuted=False,gameBooted=False,
                    pack=sha(pack.read_bytes()),officialServer=sha(files['mojang'].read_bytes()),
                    remappedReference=sha(remapped.read_bytes()))

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--pack',type=Path,required=True)
    p.add_argument('--typed-inputs',type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(verify(Path(__file__).with_name('WindfoldStormfernAuthority.java').resolve(),
                            a.pack,a.typed_inputs,a.java),indent=2))
