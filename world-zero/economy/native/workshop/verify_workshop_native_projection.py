"""Pinned rebuild/compiler for Workshop native detached CAS ABI. Never run a server."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[2]
sys.path.insert(0,str(WORLD/'fishing'/'native'/'settlement'))
from compile_rebuilt_reference import REMAPPER,PINS


def check(ok,msg):
    if not ok:raise ValueError(msg)


def sha(path):return sha256(path.read_bytes()).hexdigest()


def verify(inputs,java):
    mojang,loader,intermediary=[(inputs/(n+'.jar')).resolve() for n in ('mojang','loader','intermediary')]
    fabric=(inputs/'fabric.jar').resolve()
    check(sha(fabric)==PINS['fabric'],'exact Fabric API required')
    for n,p in zip(('mojang','loader','intermediary'),(mojang,loader,intermediary),strict=True):
        check(sha(p)==PINS[n],f'exact {n} required')
    with TemporaryDirectory(prefix='workshop-native-projection-') as td:
        root=Path(td); libs=root/'libs'; libs.mkdir(); out=root/'classes';out.mkdir()
        with ZipFile(loader) as z:
            deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
        for r in deps:
            _,key,version=r['name'].split(':')
            n=f'{key}-{version}.jar'; p=inputs/'loader-libs'/n
            check(sha(p)==r['sha256'],'wrong loader dependency')
            (libs/n).write_bytes(p.read_bytes())
        with ZipFile(mojang) as z:
            (root/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for n in z.namelist():
                if n.startswith('META-INF/libraries/') and n.endswith('.jar'):
                    p=libs/Path(n).name; check(not p.exists(),'duplicate library')
                    p.write_bytes(z.read(n))
        attachment=root/'attachments.jar'
        with ZipFile(fabric) as z:attachment.write_bytes(z.read('META-INF/jars/fabric-data-attachment-api-v1-0.116.19.jar'))
        check(sha(attachment)=='be82f39308c882c8ba66944d20d55aac94807552a88e7d6794bb226b2c40d0f2','wrong attachment module')
        script=root/'RemapOnly.java';script.write_text(REMAPPER)
        libraries=sorted(libs.glob('*.jar'))
        def cp(*p):return os.pathsep.join(map(str,(*p,*libraries)))
        subprocess.run([java,'-Xmx600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(loader,intermediary),str(script)],
            cwd=root,check=True,stdout=sys.stderr,timeout=100)
        runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp(runtime,attachment),'-d',str(out),*[str(p) for p in sorted(HERE.glob('*.java'))]],check=True,timeout=70,cwd=root)
        result=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',cp(out,runtime,attachment),'origins.workshop.WorkshopNativeProjectionTest'],cwd=root,text=True,timeout=70)
        check('PASS: 15 exact native outputs, 3 commercial grades, training exclusion, 41-slot projection and refusal matrix, closed host' in result,'native fixture failed')
        sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos')]
        from workshop_native_cas import native_output,ACTIVE
        import re
        raw=(WORLD/'profession_chains.json').read_bytes();data=json.loads(raw)
        found={(k,int(q)):digest for k,q,digest in re.findall(r'([a-z_]+),([123]),([0-9a-f]{64})',result)}
        expected={(k,q):native_output(k,q,data['items'][k]) for k in ACTIVE for q in (1,2,3)}
        check(found==expected,'native output fingerprints differ from exact recipe graph')
        samefile=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',cp(out,runtime,attachment),'origins.workshop.WorkshopFabricReceiptTest'],cwd=root,text=True,timeout=70)
        check('PASS: Fabric persistent same-file inventory/progress/nonce, missing/changed and hardlink refusal, no native live save' in samefile,'native same-file fixture failed')
        from workshop_native_cas import Progress
        from workshop_native_journal import progress_sha
        check('progress_zero='+progress_sha(Progress((0,)*3,(0,)*9,(0,)*3,())) in samefile,'native progress digest differs')
        return dict(schema='origins/workshop-native-projection/1',pinnedInputs=PINS,referenceSha256=sha(runtime),source={p.name:sha(p) for p in sorted(HERE.glob('*.java'))},nativeOutputs=15,nativeCommercialGrades=3,trainingExcluded=True,detachedProjection=True,refusesChangedInventory=True,refusesReorderedDebits=True,refusesFullInventory=True,hostRegistered=False,nativeSameFileSave=False,detachedFabricSameFileFixture=True,nativeProgressDigestMatches=True,realClientObserved=False,liveInventoryMutation=False,startedMinecraftServer=False)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('--java',default='java');a=p.parse_args()
    print(json.dumps(verify(a.inputs,a.java),sort_keys=True))
