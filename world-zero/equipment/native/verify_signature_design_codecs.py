"""Run the exact official Minecraft ItemStack codec on every OFF signature design descriptor."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
from zipfile import ZipFile

JAR='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
MANIFEST='2cb2f2a9a68bfff1778dcfa88f92edcf531468af7d0a03c0f9ec68f584f32fc9'
JAVA_SOURCE=Path(__file__).with_name('SignatureDesignCodecAudit.java').resolve()


def verify(jar,registry,java):
    if sha256(jar.read_bytes()).hexdigest()!=JAR or sha256(registry.read_bytes()).hexdigest()!=MANIFEST:
        raise ValueError('exact Mojang 1.21.1 and compiled design manifest required')
    with TemporaryDirectory(prefix='signature-design-codec-') as temp:
        root=Path(temp);libs=root/'libs';libs.mkdir()
        with ZipFile(jar) as z:
            inner=root/'official-inner.jar'
            inner.write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for name in z.namelist():
                if name.startswith('META-INF/libraries/') and name.endswith('.jar'):
                    dest=libs/Path(name).name
                    if dest.exists():raise ValueError('ambiguous official dependency')
                    dest.write_bytes(z.read(name))
        cp=os.pathsep.join(map(str,(inner,*sorted(libs.glob('*.jar')))))
        return subprocess.check_output([java,'-Xmx185m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=1',
            '-XX:-UsePerfData','-cp',cp,str(JAVA_SOURCE),str(registry.resolve()),MANIFEST],
            cwd=root,text=True,timeout=85)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('registry',type=Path);p.add_argument('jar',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args()
    print(verify(a.jar,a.registry,a.java).strip())
