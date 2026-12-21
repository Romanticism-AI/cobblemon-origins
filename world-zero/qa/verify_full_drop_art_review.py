"""Rebuild exact art-only review and exercise the official client model parser."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
import os,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'art'/'signed_drop_native16_candidates'))
from build_full_drop_review import build,CLIENT_SHA1

def verify(catalog,historical,fresh,review,client,server,java='java'):
    if sha1(client.read_bytes()).hexdigest()!=CLIENT_SHA1 or sha256(server.read_bytes()).hexdigest()!=SERVER_SHA256:
        raise ValueError('exact official client and server binaries required')
    if review.read_bytes()!=build(catalog,historical,fresh,client):
        raise ValueError('review bytes differ from exact signed sources and registry')
    code=Path(__file__).resolve().with_name('VanillaFullDropArtModelAudit.java')
    with TemporaryDirectory(prefix='origins-full-flat-native-models-') as d:
        root=Path(d)
        with ZipFile(server) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and n.startswith('META-INF/libraries/')]
        cp.insert(0,str(client.resolve()))
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none','-cp',os.pathsep.join(cp),'-d',str(root),str(code)],cwd=root,check=True,timeout=60)
        subprocess.run([java,'-Xmx256m','-cp',os.pathsep.join([str(root),*cp]),'origins.qa.VanillaFullDropArtModelAudit',str(review.resolve())],cwd=root,check=True,timeout=60)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('catalog','historical','fresh','review','client','server'):p.add_argument(n,type=Path)
    p.add_argument('--java',default='java');a=p.parse_args();verify(**vars(a))
