"""Run exact synthetic NBT persistence tests and stock Java codec, no external save paths."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
import json,os,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from verify_with_minecraft import server,SERVER_SHA256,JAR_PATH
ROOT=Path(__file__).resolve().parents[1]

def audit(catalog,runtime,pinned,java='java'):
    os.environ['ORIGINS_STAGE_II_CATALOG']=str(catalog.resolve())
    os.environ['ORIGINS_CURRENT_RUNTIME_ZIP']=str(runtime.resolve())
    sys.path.insert(0,str(ROOT/'wildlife'))
    from test_rehearse_native_drop_persistence import Persistence
    import unittest
    outcome=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Persistence))
    if not outcome.wasSuccessful() or outcome.testsRun!=6:raise ValueError('synthetic persistence regression failed')
    t=Persistence()
    with t.fit() as f:
        before=f._file.read_bytes()
        f.apply(t.plan(f))
        after=f._file.read_bytes()
    raw=json.dumps({'before':b64encode(before).decode(),'after':b64encode(after).decode()}).encode()
    bundle=pinned.read_bytes() if pinned else server()
    if sha256(bundle).hexdigest()!=SERVER_SHA256:raise ValueError('Exact official Mojang bundle required')
    if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
    with TemporaryDirectory(prefix='origins-synthetic-native-drop-') as d:
        root=Path(d);jar=root/'server.jar';jar.write_bytes(bundle)
        with ZipFile(jar) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
        source=Path(__file__).resolve().with_name('VanillaDropPersistenceAudit.java')
        classes=root/'classes';classes.mkdir()
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21',
            '-Xlint:all','-Werror','-proc:none','-cp',os.pathsep.join(cp),'-d',str(classes),str(source)],
            cwd=root,check=True,timeout=60)
        subprocess.run([java,'-Xmx768m','-cp',os.pathsep.join([str(classes),*cp]),'origins.qa.VanillaDropPersistenceAudit'],
            cwd=root,input=raw,check=True,timeout=60)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',type=Path,required=True);p.add_argument('--runtime',type=Path,required=True)
    p.add_argument('--server-jar',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args();audit(a.catalog,a.runtime,a.server_jar,a.java)
