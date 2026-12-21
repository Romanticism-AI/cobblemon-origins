"""Pinned rebuild/compiler for same-record Fabric receipt and save contract. Never run a server."""
from argparse import ArgumentParser
from hashlib import sha256
import hmac
import re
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


def verify(inputs,policy,java):
    mojang,loader,intermediary=[(inputs/(n+'.jar')).resolve() for n in ('mojang','loader','intermediary')]
    fabric=(inputs/'fabric.jar').resolve()
    check(sha(fabric)==PINS['fabric'],'exact Fabric API required')
    for n,p in zip(('mojang','loader','intermediary'),(mojang,loader,intermediary),strict=True):
        check(sha(p)==PINS[n],f'exact {n} required')
    with TemporaryDirectory(prefix='drop-save-feasibility-') as td:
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
        attachment=root/'attachments.jar'; lifecycle=root/'lifecycle.jar'
        with ZipFile(fabric) as z:
            attachment.write_bytes(z.read('META-INF/jars/fabric-data-attachment-api-v1-0.116.19.jar'))
            lifecycle.write_bytes(z.read('META-INF/jars/fabric-lifecycle-events-v1-0.116.19.jar'))
        check(sha(attachment)=='be82f39308c882c8ba66944d20d55aac94807552a88e7d6794bb226b2c40d0f2','wrong attachment module')
        check(sha(lifecycle)=='e08712317c3040d5f7d6fe094a15a23df670947d9386b511f9ed9fdffc9b6704','wrong lifecycle module')
        def javap(location,klass):
            return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p',
                                         '-classpath',str(location),klass],text=True,timeout=30)
        official=root/'official-inner.jar'
        store=javap(official,'eri').split('public void a(cmx);',1)[1].split('private void a(cmx,',1)[0]
        check(all(k in store for k in ('cmx.f:(Lub;)Lub;', 'Files.createTempFile',
                  'uo.a:(Lub;Ljava/nio/file/Path;)V', 'ad.a:(Ljava/nio/file/Path;Ljava/nio/file/Path;Ljava/nio/file/Path;)V',
                  'Exception table:', 'Failed to save player data for {}')), 'native save contract changed')
        wrapper=javap(official,'ad').split('public static void a(java.nio.file.Path, java.nio.file.Path, java.nio.file.Path);',1)[1].split('public static boolean',1)[0]
        check('Ljava/nio/file/Path;Z)Z' in wrapper and 'pop' in wrapper,'native safe-replace result no longer discarded')
        nio=javap(official,'uo')
        check('Field java/nio/file/StandardOpenOption.SYNC' in nio,'compressed temporary write mode changed')
        aft=javap(lifecycle,'net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents$AfterSave')
        check('onAfterSave(net.minecraft.server.MinecraftServer, boolean, boolean)' in aft,
              'global lifecycle hook changed; review player durability')
        mixin=javap(attachment,'net.fabricmc.fabric.mixin.attachment.EntityMixin')
        serializer=javap(attachment,'net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl')
        check('fabric_writeAttachmentsToNbt' in mixin and 'fabric_readAttachmentsFromNbt' in mixin
              and 'fabric:attachments' in serializer and 'serialize attachment {}, skipping. Error:' in serializer,
              'attachment path changed')
        script=root/'RemapOnly.java';script.write_text(REMAPPER)
        libraries=sorted(libs.glob('*.jar'))
        def cp(*p):return os.pathsep.join(map(str,(*p,*libraries)))
        subprocess.run([java,'-Xmx480m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(loader,intermediary),str(script)],
            cwd=root,check=True,stdout=sys.stderr,timeout=100)
        runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile',
            '-source','21','-target','21','-cp',cp(runtime,attachment),'-d',str(out),
            *map(str,sorted(HERE.glob('*.java')))],cwd=root,check=True,timeout=45)
        view=javap(out,'origins.wilddrops.save.SameRecordReceiptReview')
        for name in ('AttachmentSerializingImpl.serializeAttachmentData',
                     'AttachmentSerializingImpl.deserializeAttachmentData','method_10634:', 'method_10629:'):
            check(name in view,'missing actual typed codec call '+name)
        for name in ('Files.', 'AttachmentRegistry.create', 'onInitialize','ServerLifecycleEvents'):
            check(name not in view,'unexpected writer or activation: '+name)
        result=subprocess.run([java,'-Xmx260m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime,attachment),'origins.wilddrops.save.SameRecordReceiptReviewTest',str(policy.resolve())],
            cwd=root,text=True,timeout=70,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if result.returncode:
            print(result.stdout,file=sys.stderr)
            result.check_returncode()
        check('Pinned Fabric same-record receipt codec and abrupt filesystem controls passed' in result.stdout,'missing native codec test receipt')
        vectors=re.findall(r'DUNGEON_MAIL_SAVE_VECTOR ([a-f0-9]+) ([a-f0-9]{64})',result.stdout)
        check(len(vectors)==1,'missing canonical dungeon mailbox save vector')
        raw=bytes.fromhex(vectors[0][0]);mac=vectors[0][1]
        fields=raw.decode('ascii').split('\n')
        check(len(fields)==8 and fields[:7]==['ORIGINS-DUNGEON-MAIL-SAVE-1',
              '12345678-90ab-cdef-0001-000000000001','12345678-90ab-cdef-0001-000000000002',
              'e'*64,'d'*64,'f'*64,'8'] and re.fullmatch('[a-f0-9]{64}',fields[7])
              and hmac.compare_digest(hmac.digest(b'M'*32,raw,'sha256').hex(),mac),
              'native fixture save wire diverged from independent Python parser')
        return dict(schema='origins/same-record-drop-save-review/1',referenceSha256=sha(runtime),policySha256=sha(policy),
            source={p.name:sha(p) for p in sorted(HERE.glob('*.java'))},
            nativeCodecFixture=True,realClientObserved=False,liveInventoryMutation=False,liveReceiptMutation=False,
            sameNbtAttachmentAndInventory=True,abruptProcessControls=True,mailboxSaveWireFixture=True,nativeDurableAcknowledgement=False,
            fabricAfterSavePlayerSpecific=False,officialSaveReturnsVoid=True,
            startedMinecraftServer=False,closedUnlessReviewed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('policy',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args();print(json.dumps(verify(a.inputs,a.policy,a.java),sort_keys=True))
