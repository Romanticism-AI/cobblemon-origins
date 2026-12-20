"""Pinned rebuild/compiler for equipment custody read-only Fabric ABI. Never run a server."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from collections import defaultdict
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[1]
SOURCES=tuple(HERE/name for name in ('NativeEquipmentEvidence.java','NativeEquipmentEvidenceTest.java','NativeGearGenesisEvidence.java','NativeSignatureDebitEvidence.java','NativePilotSignatureDebits.java','NativePilotDebitWire.java','NativePilotDebitWireTest.java'))
sys.path.insert(0,str(WORLD/'fishing'/'native'/'settlement'))
from compile_rebuilt_reference import REMAPPER,PINS


def check(ok,msg):
    if not ok:raise ValueError(msg)


def sha(path):return sha256(path.read_bytes()).hexdigest()


OFFICIAL_FIXTURE_LAUNCHER=r"""
import java.net.URLClassLoader;
import java.nio.file.Path;

class ReviewedFixtureLauncher {
    public static void main(String[] args) throws Exception {
        // The verified signed official classes keep their own defining loader.
        // The test sits in a separate class loader, not in the signed package.
        try(var fixtures=new URLClassLoader(new java.net.URL[]{Path.of(args[0]).toUri().toURL()},
                                           ReviewedFixtureLauncher.class.getClassLoader())){
            var method=Class.forName("NativeEquipmentEvidenceTest",true,fixtures).getDeclaredMethod("main",String[].class);
            if(!method.trySetAccessible())throw new IllegalStateException("cannot access offline test fixture");
            method.invoke(null,(Object)new String[0]);
            var wire=Class.forName("NativePilotDebitWireTest",true,fixtures).getDeclaredMethod("main",String[].class);
            if(!wire.trySetAccessible())throw new IllegalStateException("cannot access offline wire fixture");
            wire.invoke(null,(Object)new String[0]);
        }
    }
}
"""


def _wire_receipt(stdout):
    expected='0401430e284a3a9ccd2ef056dbecf796f971e90e2cdcc2a231cdcbeff5ffcc71'
    check('Exact native pilot debit wire SHA-256 '+expected in stdout,'missing native-to-escrow canonical fixture')
    return expected


def official_fixture(root,out,official,intermediary,libraries,java):
    """Translate only exact pinned names; class bytecode and signature checks remain unchanged."""
    with ZipFile(intermediary) as z:
        rows=z.read('mappings/mappings.tiny').decode().splitlines()
    check(rows[0]=='tiny\t2\t0\tofficial\tintermediary','unexpected mapping namespace')
    classes={}
    members=defaultdict(set)
    for l in rows[1:]:
        split=l.strip().split('\t')
        if len(split)==3 and split[0]=='c':
            classes[split[2].split('/')[-1].replace('$','.')]=split[1].replace('/','.').replace('$','.')
        elif len(split)==4 and split[0] in ('m','f'):
            members[split[-1]].add(split[-2])
    def exact(m):
        n=m.group()
        if n in classes:return classes[n]
        check(len(members[n])==1,'ambiguous official fixture mapping: '+n)
        return next(iter(members[n]))
    sources=[]
    for raw in SOURCES:
        text=re.sub(r'^(?:package origins\.equipment;|import net\.minecraft\.[^;]+;)\n','',
                    raw.read_text(),flags=re.M)
        mapped=re.sub(r'\bclass_\d+(?:\.class_\d+)?\b|\b(?:method|field|comp)_\d+\b',exact,text)
        p=root/raw.name;p.write_text(mapped);sources.append(str(p))
    cp=os.pathsep.join(map(str,(official,*libraries)))
    flags=[java,'-XX:+UseSerialGC','-XX:ActiveProcessorCount=1','-XX:-UsePerfData']
    subprocess.run([*flags,'-Xmx180m','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
                    '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,
                    '-d',str(out),*sources],cwd=root,check=True,timeout=40)
    runner=root/'ReviewedFixtureLauncher.java';runner.write_text(OFFICIAL_FIXTURE_LAUNCHER)
    result=subprocess.check_output([*flags,'-Xmx245m','-ea','-cp',cp,str(runner),str(out)],
                                   cwd=root,text=True,timeout=70)
    check('Pinned equipment ItemStack exact custody evidence controls passed' in result
          and 'Exact offline F028 native debit-only snapshot evidence passed' in result
          and 'Exact offline signature pilots: F028 both; F075 both with Q1 reserve; F033 blocked' in result,'missing actual native test')
    return dict(schema='origins/native-equipment-evidence/1',verifiedAbi='exact official-names fixture',
        officialInnerSha256=sha(official),nativeCodecFixture=True,realClientObserved=False,
        inventoryMutation=False,custodyMutation=False,legacyRiftRingAdmitted=False,
        startedMinecraftServer=False,closedUnlessReviewed=True,
        nativePilotWireFixtureSha256=_wire_receipt(result),
        source={p.name:sha(p) for p in SOURCES})


def verify(inputs,rift,java,official_names=False):
    mojang,loader,intermediary=[(inputs/(n+'.jar')).resolve() for n in ('mojang','loader','intermediary')]
    for n,p in zip(('mojang','loader','intermediary'),(mojang,loader,intermediary),strict=True):
        check(sha(p)==PINS[n],f'exact {n} required')
    check(sha(rift)=='7c2e0c999ac147bf39033d5a4bbaab4db4a0e8c45793fc3a29b8bdc871ad440b','exact legacy Rift Ring member')
    with ZipFile(rift) as ring:
        manifest=json.loads(ring.read('origins-rift-ring.json'))
        guard=b'minecraft:amethyst_shard[custom_model_data=427007,max_stack_size=1,custom_data={origins_gear:{family:"F007",id:"rift_ring",rev:1b}}]'
        check(manifest['gear_issuance_included'] is False and any(guard in ring.read(n) for n in ring.namelist()
              if n.endswith('.mcfunction')),'expected offhand-only legacy identity without serial')
    with TemporaryDirectory(prefix='equipment-native-evidence-') as td:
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
        if official_names:
            return dict(official_fixture(root,out,root/'official-inner.jar',intermediary,libraries,java),
                        legacyRiftRingSha256=sha(rift))
        def cp(*p):return os.pathsep.join(map(str,(*p,*libraries)))
        subprocess.run([java,'-Xmx384m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=1',
            '-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(loader,intermediary),str(script)],
            cwd=root,check=True,stdout=sys.stderr,timeout=100)
        runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile',
            '-source','21','-target','21','-cp',cp(runtime),'-d',str(out),
            *map(str,SOURCES)],cwd=root,check=True,timeout=45)
        view=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
            'origins.equipment.NativeEquipmentEvidence'],cwd=root,text=True,timeout=40)
        for call in ('method_57824:', 'method_57461:', 'method_25926:',
                     'method_31577:', 'Codec.encodeStart:', 'method_10713:'):
            check(call in view,'Missing native read ABI: '+call)
        for call in ('method_57379:', 'method_5447:', 'method_7939:', 'onInitialize'):
            check(call not in view,'Unexpected writer or auto-registration ABI: '+call)
        result=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime),'origins.equipment.NativeEquipmentEvidenceTest'],
            cwd=root,text=True,timeout=70)
        check('Pinned equipment ItemStack exact custody evidence controls passed' in result
              and 'Exact offline F028 native debit-only snapshot evidence passed' in result
          and 'Exact offline signature pilots: F028 both; F075 both with Q1 reserve; F033 blocked' in result,'missing native codec test receipt')
        wire=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
            '-ea','-cp',cp(out,runtime),'origins.equipment.NativePilotDebitWireTest'],cwd=root,text=True,timeout=70)
        return dict(schema='origins/native-equipment-evidence/1',referenceSha256=sha(runtime),legacyRiftRingSha256=sha(rift),
            nativePilotWireFixtureSha256=_wire_receipt(wire),
            source={p.name:sha(p) for p in SOURCES},
            nativeCodecFixture=True,realClientObserved=False,inventoryMutation=False,custodyMutation=False,legacyRiftRingAdmitted=False,
            startedMinecraftServer=False,closedUnlessReviewed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('rift',type=Path);p.add_argument('--java',default='java');p.add_argument('--official-names-fixture',action='store_true')
    a=p.parse_args();print(json.dumps(verify(a.inputs,a.rift,a.java,a.official_names_fixture),sort_keys=True))
