"""Pinned rebuild/compiler for Iceglass read-only Fabric ABI. Never run a server."""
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
    with TemporaryDirectory(prefix='iceglass-native-read-') as td:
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
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile',
            '-source','21','-target','21','-cp',cp(runtime,attachment),'-d',str(out),
            *map(str,sorted(HERE.glob('*.java')))],cwd=root,check=True,timeout=45)
        view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
            'origins.iceglass.IceglassNativeRead'],cwd=root,text=True,timeout=40)
        for call in ('method_31548:()Lnet/minecraft/class_1661;', 'method_5438:', 'method_57824:', 'method_57461:', 'method_8510:()J', 'method_25926:'):
            check(call in view,'Missing native read ABI: '+call)
        for call in ('method_57379:', 'method_5447:', 'method_1180:', 'method_55410:', 'onInitialize', 'ServerPlayConnectionEvents'):
            check(call not in view,'Unexpected writer or auto-registration ABI: '+call)
        result=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime,attachment),'origins.iceglass.IceglassNativeReadTest'],
            cwd=root,text=True,timeout=70)
        check('Iceglass exact 41-slot native codec and same-file receipt decoding passed' in result,'missing native test receipt')
        writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
            'origins.iceglass.IceglassNativeMutation'],cwd=root,text=True,timeout=40)
        for call in ('method_5447:', 'method_5431:', 'sealedStartedFrozen:', 'beginNativeSave:', 'quarantine:'):
            check(call in writer,'Missing sealed native mutation ABI: '+call)
        for call in ('onInitialize','ServerPlayConnectionEvents'):
            check(call not in writer,'Unexpected automatic registration: '+call)
        receipt=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime,attachment),'origins.iceglass.IceglassNativeMutationTest'],cwd=root,text=True,timeout=70)
        check('Iceglass native slot mutation preflight and exact readback gate passed' in receipt,'missing native mutation preflight receipt')
        attachment_view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
            'origins.iceglass.IceglassFabricReceipt'],cwd=root,text=True,timeout=40)
        for call in ('AttachmentTarget.setAttached','AttachmentSerializingImpl.deserializeAttachmentData','Method.invoke','FileChannel.force','method_10629:'):
            check(call in attachment_view,'Missing native receipt ABI: '+call)
        for call in ('AttachmentRegistry.create','onInitialize','ServerPlayConnectionEvents'):
            check(call not in attachment_view,'Unexpected automatic registration: '+call)
        receipt=subprocess.run([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime,attachment),'origins.iceglass.IceglassFabricReceiptTest'],cwd=root,text=True,timeout=70,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if receipt.returncode:
            print(receipt.stdout,file=sys.stderr);receipt.check_returncode()
        check('Iceglass Fabric receipt and exact native player-file forced readback passed' in receipt.stdout,'missing native receipt codec fixture')
        admission=subprocess.check_output([java,'-Xmx180m','-cp',cp(out,runtime,attachment),
            'origins.iceglass.IceglassAdmissionTest'],cwd=root,text=True,timeout=40)
        check('Iceglass authenticated native admission and full freeze contract passed' in admission,'missing admission refusal receipt')
        sys.path.insert(0,str(HERE.parents[1]))
        from iceglass_native_wire import wire_fixture,encode_plan,decode_proof
        plan=wire_fixture();wire=root/'native-plan.tsv';proof=root/'native-proof.tsv';wire.write_bytes(encode_plan(plan))
        cross=subprocess.check_output([java,'-Xmx180m','-cp',cp(out,runtime,attachment),
            'origins.iceglass.IceglassNativeWireTest',str(wire),str(proof)],cwd=root,text=True,timeout=40)
        check('Iceglass Python-native canonical private IPC roundtrip passed' in cross,'missing native wire result')
        check(decode_proof(proof.read_bytes(),plan).after==plan.after,'native roundtrip slot image mismatch')
        from iceglass_commercial_miner import SHELF_GEOMETRY
        current_wire=root/'current-plan.tsv';current_proof=root/'current-proof.tsv';current_wire.write_bytes(encode_plan(plan,SHELF_GEOMETRY))
        current=subprocess.check_output([java,'-Xmx180m','-cp',cp(out,runtime,attachment),'origins.iceglass.IceglassNativeWireTest',str(current_wire),str(current_proof)],cwd=root,text=True,timeout=40)
        check('Iceglass Python-native canonical private IPC roundtrip passed' in current and decode_proof(current_proof.read_bytes(),plan,SHELF_GEOMETRY).geometry==SHELF_GEOMETRY,'current scoped native wire refused')
        composite=subprocess.check_output([java,'-Xmx180m','-cp',cp(out,runtime,attachment),'origins.iceglass.IceglassCurrentCoordinatorTest',str(current_wire)],cwd=root,text=True,timeout=40)
        check('PASS: current commercial exact STARTED stage coordinator policy, closed host' in composite,'current commercial native composite refused')


        from iceglass_local_ipc import PrivatePlanPipe
        proc=subprocess.Popen([java,'-Xmx180m','-cp',cp(out,runtime,attachment),'origins.iceglass.IceglassLocalIpcTest'],
             cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        pipe=PrivatePlanPipe(proc,proc.pid)
        try:
            native_proof=pipe._exchange_fixture_or_started(plan,5.0)
            pipe.close();proc.wait(timeout=7);output=proc.stderr.read().decode()
            check(proc.returncode==0 and 'Iceglass bounded Python-Java private inherited IPC passed' in output,'private IPC JVM refused: '+output)
            check(native_proof.after==plan.after,'private inherited pipe proof differs')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
            proc.stderr.close();pipe.close()
        proc=subprocess.Popen([java,'-Xmx180m','-cp',cp(out,runtime,attachment),'origins.iceglass.IceglassLocalIpcTest'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        pipe=PrivatePlanPipe(proc,proc.pid)
        try:
            native_proof=pipe._exchange_fixture_or_started(plan,5.0,SHELF_GEOMETRY)
            proc.wait(timeout=7);output=proc.stderr.read().decode()
            check(proc.returncode==0 and 'Iceglass bounded Python-Java private inherited IPC passed' in output and native_proof.geometry==SHELF_GEOMETRY,'current scoped private pipe refused')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
            proc.stderr.close();pipe.close()
        return dict(schema='origins/iceglass-native-read/1',referenceSha256=sha(runtime),
            source={p.name:sha(p) for p in sorted(HERE.glob('*.java'))},
            nativeCodecFixture=True,nativeMutationSourceCompiled=True,nativeMutationPreflightFixture=True,nativeSameFileFixture=True,authenticatedAdmissionContract=True,privateWireRoundtrip=True,privateInheritedPipeFixture=True,currentScopedWireAndPipe=True,currentSameFileGeometryScope=True,currentNativeComposite=True,realClientObserved=False,inventoryMutation=False,stageMutation=False,
            startedMinecraftServer=False,closedUnlessReviewed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args();print(json.dumps(verify(a.inputs,a.java),sort_keys=True))
