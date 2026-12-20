"""Exact stock client model codec only; no GPU/client startup."""
from argparse import ArgumentParser
from hashlib import sha256,sha1
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH

CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
MODELS={'a0843b8cf29abe00a5df69fc16451c4c36b6ff904123a39eb7ff855930b989ef':30,
        'e80fc3a088c3b780542686a85d416c8eeeb9d56a6211f19a17e4a4d875974549':20,
        'e92abe35100ab9387594bb19a34e2c9c0aa4e70e822c05b635eebc0a12e5876b':41,
        'ce714a19fd657b8e32ae35a754b9b3acdec8c31acf83a3041c6715bfd09c87b1':52,
        '6aa59ca2ad8a71cb922ceb1dfd1f0fa841a315a20fdc83926e2ebcf9408b8dd3':52}

def verify(model,client,server,java='java'):
    count=MODELS.get(sha256(model.read_bytes()).hexdigest())
    if count is None:raise ValueError('Exact reviewed signature model required')
    if sha1(client.read_bytes()).hexdigest()!=CLIENT or sha256(server.read_bytes()).hexdigest()!=SERVER_SHA256:
        raise ValueError('exact official client and server library bundle required')
    if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
    with TemporaryDirectory(prefix='origins-client-model-codec-') as tmp:
        root=Path(tmp)
        with ZipFile(server) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and n.startswith('META-INF/libraries/')]
        cp.insert(0,str(client.resolve()))
        source=Path(__file__).resolve().with_name('VanillaItemModelAudit.java')
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none',
            '-cp',os.pathsep.join(cp),'-d',str(root),str(source)],cwd=root,check=True,timeout=60)
        subprocess.run([java,'-Xmx512m','-cp',os.pathsep.join([str(root),*cp]),'origins.qa.VanillaItemModelAudit',str(model.resolve()),str(count)],
                       cwd=root,check=True,timeout=60)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('model','client','server'):p.add_argument(n,type=Path)
    p.add_argument('--java',default='java');a=p.parse_args();verify(a.model,a.client,a.server,a.java)
