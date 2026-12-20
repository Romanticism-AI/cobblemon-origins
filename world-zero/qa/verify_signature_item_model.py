"""Exact stock client model codec only; no GPU/client startup."""
from argparse import ArgumentParser
from hashlib import sha256,sha1
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH

CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
MODELS={'a167941137daa6ed4639c5b3c39f53c0db90af51637a136a093193bcb78e4f50':20,
        'e0e81ecdfe316faddd58dfd98c2a95cdcd32f683a1a145dd2bf3ecf16ef32265':20,
        'ed779a0cec210fe06ffe328287963baae5197430c6486e68c92a6d328d1d9315':22,
        '18f69d60152b3cfb4b6ce140778f0bf8e0afb1ad07b90362e3838c4023404b23':22,
        'fa0228a625d8f2a57f9a6b151f2e7c5d1051581f8e7311b21b5bd314e93bfc0d':11,
        'a83a73e67e85ba6c86889a8d455f4fd626edcc447ba425558f44097a90e0e3aa':11,
        '508cfbdbf1df7ae54502157a097cc876f0cb66670d963313f1728f30a40c58db':22,
        '13bde41e1b71740c8c43c635e0ff710818cd0804371c8a3c6b1359aeb835ec88':25,
        '00a353ede084939605fa9405b13fadd2cad379dda84e9c3834d63761e3c7a939':24,
        'a278155d8fe6872e892ad0df4c342948031f7e0b706227fcf9f029f287eddf0d':22,
        '54ecf2b9ad6d28160d369c2d94f09652d321b14fecd8519a3b9032ad1841515c':22,
        '3ceb557c5dddd470eb922d0b7aabe4507521f81919b514d4426baf7dcda99130':21,
        '908f720c1d14cfd5cfe509be0ff3266d7a6dba80b96e5c2fcce8aed16510cd92':25,
        '4fa204130a83957f63885c4213f7f320f3bb2d7878c6d98e1392f6e78dacd0db':20,
        '94e28df6dab22b34bc90710e9c7ce350dec7faca85f86d981961868290609658':20,
        '479e4ec3a0298c47451ad6274e00d5cd254df5dfbbe05d0cc4e95f55742743d1':20,
        'ffcc3528378db9886f4c822c915ff6bcaac4019fc6f2800555b977d5f9ec642a':20,
        '9e4507d1c1cddb71ea4f7b72c81e01c9574e7ac1ff84acba3599d3205d6452d4':12,
        'af0275d43b8a47137479e8a0bf71eb194652945ca0f3b534f3f966bda08f5bfe':12,
        'f87b2e7d034fbf3b37bdf662560d0f235ccbef0331b1e71ab84e2760843a89ed':24,
        '1b883fe419ea36cf29ad2e46f95bfaa1a560f710436add5bdce9ec991f690f22':14,
        '71f0ed3d2c00241e571f409c77b7794b167955d6dd04111f16591fee3d5d442e':14,
        'bd33118583ecdc90e0991170c8a50b937c8c3ed5f720b32f2e1ba39079ee66bd':28,
        '6e999553c5f645801f770437e1273c3efc74e1567cad1f3f229e0945e614d698':25,
        'fc0aac4244a3048eb3b312504c8dae9fd43df96e5f26f15e37ff9469e0ffee8c':25,
        'b80a7fd3841039e0024d3a5b833b06b642b36643db2a30ecf64a018a84171f7e':25,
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
