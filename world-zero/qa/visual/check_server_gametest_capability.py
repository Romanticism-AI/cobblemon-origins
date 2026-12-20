"""Inspect exact official 1.21.1 GameTest mock actor ABI; no server or player login."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from subprocess import check_output
import json,re

MOJANG='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
FABRIC='45eaea339da225d036151f1781566fd57359679f565e4677e040e448617db86d'
# Yarn 1.21.1+build.3, TestContext.class_4516, official name sw.
# createMockPlayer(GameMode)->PlayerEntity, createMockCreativeServerPlayerInWorld()->ServerPlayerEntity.
ABI=(('a','(Ldct;)Lcmx;','method_36021','PlayerEntity'),('c','()Laqv;','method_51891','ServerPlayerEntity'))

def understand(mojang,fabric,java='java'):
    if sha256(mojang.read_bytes()).hexdigest()!=MOJANG or sha256(fabric.read_bytes()).hexdigest()!=FABRIC:
        raise ValueError('exact pinned official server and Fabric API required')
    with ZipFile(fabric) as z:
        descriptor=json.loads(z.read('fabric.mod.json'))
        members={x['file'] for x in descriptor['jars']}|{n for n in z.namelist() if n.startswith('META-INF/jars/')}
        testmods=sorted(n for n in members if 'gametest' in n.lower())
    with TemporaryDirectory(prefix='origins-gametest-abi-') as d:
        inner=Path(d)/'server.jar'
        with ZipFile(mojang) as z:inner.write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
        code=check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-s','-p','-classpath',str(inner),'sw'],text=True,timeout=20)
    observed=[]
    for name,signature,intermediary,result in ABI:
        # Match declaration and the immediately following JVM descriptor;
        # a string appearing in some other method is not the ABI witness.
        if not re.search(r'public [^\n]+ '+name+r'\([^\n]*\);\n\s*descriptor: '+re.escape(signature)+r'\s*\n',code):
            raise ValueError('missing exact TestContext method '+intermediary)
        observed.append({'intermediary':intermediary,'descriptor':signature,'returnType':result,'mockOnly':True})
    return {'schema':'origins/pinned-server-gametest-capability/1','minecraft':'1.21.1','mojang':MOJANG,'fabric':FABRIC,
            'nativeMockActorABI':observed,'gametestModulesInPinnedFabricDistribution':testmods,
            'devGameTestModuleBundled':any('fabric-gametest-api-v1' in n for n in testmods),
            'clientGameTestModuleBundled':any('fabric-client-gametest-api-v1' in n for n in testmods),
            'gameTestExecuted':False,'serverStarted':False,'nativePlayerAuthenticationVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('mojang',type=Path);p.add_argument('fabric',type=Path);p.add_argument('--java',default='java');a=p.parse_args()
    print(json.dumps(understand(a.mojang,a.fabric,a.java),indent=2))
