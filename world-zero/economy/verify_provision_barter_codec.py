"""Offline cross-check of the two provision digest pins using the signed official 1.21.1 codec."""
from argparse import ArgumentParser
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from provision_barter import DIGESTS,TERMS

JAR='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
SOURCE=Path(__file__).resolve().parent/'native/ProvisionBarterCodecAudit.java'


def verify(jar,java):
    if sha256(jar.read_bytes()).hexdigest()!=JAR:raise ValueError('exact official Java bundle required')
    with TemporaryDirectory(prefix='provision-barter-official-') as temp:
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
        result=subprocess.check_output([java,'-Xmx185m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=1',
                              '-cp',cp,str(SOURCE)],cwd=root,text=True,timeout=80)
    for r in (2,3):
        if f'{TERMS[r].name}\t{DIGESTS[r]}\t' not in result:
            raise ValueError('native food unit digest did not match exact trade source')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('official_jar',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args();print(verify(a.official_jar,a.java).strip())
