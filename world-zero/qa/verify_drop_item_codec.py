"""Run exact official 1.21.1 ItemStack codec only; no server/runtime inventory."""
from argparse import ArgumentParser
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from verify_with_minecraft import server, SERVER_SHA256, JAR_PATH

REPORT='c644d732cc456375019f3dc7ff3d8e2d4ae10c8ce2c958407f699e4a6a6faa1e'

def verify(report,pinned,java='java'):
    raw=report.read_bytes()
    if sha256(raw).hexdigest()!=REPORT:raise ValueError('Exact disabled registry report required')
    bundle=pinned.read_bytes() if pinned else server()
    if sha256(bundle).hexdigest()!=SERVER_SHA256:raise ValueError('Exact official Mojang bundle required')
    if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
    with TemporaryDirectory(prefix='origins-drop-codec-') as tmp:
        root=Path(tmp);jar=root/'server.jar';jar.write_bytes(bundle)
        with ZipFile(jar) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
        sources=[Path(__file__).resolve().with_name(n+'.java') for n in ('VanillaDropStackAudit','VanillaDropCapacityAudit')]
        classes=root/'classes';classes.mkdir()
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21',
            '-Xlint:all','-Werror','-proc:none','-cp',os.pathsep.join(cp),'-d',str(classes),*map(str,sources)],cwd=root,check=True,timeout=60)
        for suite in ('VanillaDropStackAudit','VanillaDropCapacityAudit'):
            subprocess.run([java,'-Xmx768m','-cp',os.pathsep.join([str(classes),*cp]),'origins.qa.'+suite],
                cwd=root,input=raw,check=True,timeout=60)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('--server-jar',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args();verify(a.report,a.server_jar,a.java)
