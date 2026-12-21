"""JDK 21 exact native codec audit, no server startup/EULA."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from iceglass_slot_plan import material_text,pick_text

JAR='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
SOURCE=Path(__file__).resolve().parent/'native/IceglassCommercialCodecAudit.java'

def verify(jar,java):
    if sha256(jar.read_bytes()).hexdigest()!=JAR:raise ValueError('exact official Java bundle required')
    with TemporaryDirectory(prefix='iceglass-codec-') as temp:
        root=Path(temp)
        with ZipFile(jar) as z:
            inner=root/'game.jar'
            inner.write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            libs=[]
            for key in z.namelist():
                if key.startswith('META-INF/libraries/') and key.endswith('.jar'):
                    p=root/Path(key).name
                    if p.exists():raise ValueError('duplicate official dependency')
                    p.write_bytes(z.read(key));libs.append(p)
        cp=os.pathsep.join(map(str,(inner,*sorted(libs))))
        out=subprocess.check_output([java,'-Xmx185m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=1','-cp',cp,str(SOURCE)],cwd=root,text=True,timeout=80)
    if 'PASS exact tool owner/serial/wear and 6 material components' not in out:raise ValueError('missing native codec receipt')
    if any(material_text(i) not in out for i in range(6)) or pick_text('00000001-0000-0002-0000-000300000004','00000005-0000-0006-0000-000700000008',18) not in out:
        raise ValueError('native codec did not reproduce exact slot-plan component pins')
    return out

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('official_jar',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args();print(verify(a.official_jar,a.java).strip())
