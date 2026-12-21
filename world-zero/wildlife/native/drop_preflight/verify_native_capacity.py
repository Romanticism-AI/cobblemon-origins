"""Pinned rebuild/compiler for managed drop capacity read-only Fabric ABI. Never run a server."""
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


def verify(inputs,policy,java,fifty=None):
    mojang,loader,intermediary=[(inputs/(n+'.jar')).resolve() for n in ('mojang','loader','intermediary')]
    for n,p in zip(('mojang','loader','intermediary'),(mojang,loader,intermediary),strict=True):
        check(sha(p)==PINS[n],f'exact {n} required')
    with TemporaryDirectory(prefix='drop-capacity-read-') as td:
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
        script=root/'RemapOnly.java';script.write_text(REMAPPER)
        libraries=sorted(libs.glob('*.jar'))
        def cp(*p):return os.pathsep.join(map(str,(*p,*libraries)))
        subprocess.run([java,'-Xmx600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(loader,intermediary),str(script)],
            cwd=root,check=True,stdout=sys.stderr,timeout=100)
        runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile',
            '-source','21','-target','21','-cp',cp(runtime),'-d',str(out),
            *map(str,sorted(HERE.glob('*.java')))],cwd=root,check=True,timeout=45)
        view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
            'origins.wilddrops.NativeDropCapacityRead'],cwd=root,text=True,timeout=40)
        for call in ('method_31548:()Lnet/minecraft/class_1661;',
                     'method_5438:(I)Lnet/minecraft/class_1799;', 'method_31577:',
                     'method_8510:()J','method_46632:', 'method_7972:', 'Host.pending:'):
            check(call in view,'Missing native read ABI: '+call)
        for call in ('method_57379:', 'method_5447:', 'method_7939:', 'method_1180:', 'method_55410:',
                     'method_44252:', 'onInitialize', 'ServerPlayConnectionEvents'):
            check(call not in view,'Unexpected writer or auto-registration ABI: '+call)
        result=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime),'origins.wilddrops.NativeDropCapacityReadTest',str(policy.resolve())],
            cwd=root,text=True,timeout=70)
        check('Canonical native drop preflight and all 136 codecs passed' in result,'missing native codec test receipt')
        debit_classes=('NativeDropDepositEvidence','NativeDropDepositPreflight')
        for name in debit_classes:
            debit_view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.wilddrops.'+name],cwd=root,text=True,timeout=40)
            for banned in ('method_57379:', 'method_5447:', 'method_7939:', 'method_55410:', 'method_44252:',
                           'Event.register:', 'onInitialize', 'FileChannel', 'executeCommand'):
                check(banned not in debit_view,'Unexpected physical deposit writer '+name+': '+banned)
        wire=root/'physical-deposit-synthetic-fixture.wire'
        debit_result=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime),'origins.wilddrops.NativeDropDepositEvidenceTest',str(policy.resolve()),str(wire)],
            cwd=root,text=True,timeout=70)
        check('24 exact native deposit codec/debit/fingerprint/refusal cases passed' in debit_result,'missing exact deposit codec fixture')
        check(sha(wire)=='ad148b1cfb1df9b2477f22795de52907b7a169fc46b794c87e8f99c382127238','native deposit wire drift')

        final=None
        if fifty is not None:
            final=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',cp(out,runtime),'origins.wilddrops.FiftyDropCapacityReadTest',str(fifty.resolve())],cwd=root,text=True,timeout=70)
            check('independent stage33 native 153 stack codecs' in final,'missing final native descriptor fixture')
        return dict(schema='origins/native-drop-capacity-read/1',referenceSha256=sha(runtime),policySha256=sha(policy),
            source={p.name:sha(p) for p in sorted(HERE.glob('*.java'))},
            nativeCodecFixture=True,fiftyNativeCodecFixture=final.strip() if final else None,depositNativeCodecFixture=True,depositFixtureWireSha256=sha(wire),
            realClientObserved=False,inventoryMutation=False,receiptMutation=False,
            startedMinecraftServer=False,closedUnlessReviewed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('policy',type=Path);p.add_argument('--java',default='java');p.add_argument('--fifty',type=Path)
    a=p.parse_args();print(json.dumps(verify(a.inputs,a.policy,a.java,a.fifty),sort_keys=True))
