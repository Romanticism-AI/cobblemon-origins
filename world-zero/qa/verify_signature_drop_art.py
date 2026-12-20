"""Exact official Java client parser for optional six-flat-icon resource pack."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
import os,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
ART='69d07d33103adad0b0518df69df5d11dadf4ff0ffb687a124597a39441754ec1'
def verify(pack,client,server):
    if sha256(pack.read_bytes()).hexdigest()!=ART or sha1(client.read_bytes()).hexdigest()!=CLIENT or sha256(server.read_bytes()).hexdigest()!=SERVER_SHA256:
        raise ValueError('Exact art and official binaries required')
    with TemporaryDirectory(prefix='origins-flat-native-models-') as d:
        root=Path(d)
        with ZipFile(server) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and n.startswith('META-INF/libraries/')]
        cp.insert(0,str(client.resolve()))
        code=Path(__file__).resolve().with_name('VanillaDropArtModelAudit.java')
        subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',os.pathsep.join(cp),'-d',str(root),str(code)],cwd=root,check=True,timeout=60)
        subprocess.run(['java','-Xmx256m','-cp',os.pathsep.join([str(root),*cp]),'origins.qa.VanillaDropArtModelAudit',str(pack.resolve())],cwd=root,check=True,timeout=60)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('pack','client','server'):p.add_argument(n,type=Path)
    a=p.parse_args();verify(a.pack,a.client,a.server)
