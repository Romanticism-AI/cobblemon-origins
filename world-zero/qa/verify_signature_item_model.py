"""Exact stock client model codec only; no GPU/client startup."""
from argparse import ArgumentParser
from hashlib import sha256,sha1
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH

CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
MODELS={'b80a7fd3841039e0024d3a5b833b06b642b36643db2a30ecf64a018a84171f7e':25,
        'c4d34d053fb06510aa93e49d00a4107cb41e8f9d67fccf47d75ca9cfd946a79b':21,
        'd293d7a55360e06d2ed0eec05d8de4944becdeff80a6f489c9bb8f90a9362b63':25,
        '16f1ccc50db2e993f2f9f59db4e7e48a56a034849b821a702fd4f88798e4f464':22,
        '34cb6c8922fa5a30ed5abd77c54d2c9182cc17f2b5524afd5e636fe31bd7894d':37,
        'a0843b8cf29abe00a5df69fc16451c4c36b6ff904123a39eb7ff855930b989ef':30,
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
