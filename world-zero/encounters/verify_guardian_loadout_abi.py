"""Compile the unregistered Guardian read-only checker; runs no Minecraft code."""
from argparse import ArgumentParser
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from guardian_loadouts import compile_loadouts, java_table

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'fishing/native/settlement'))
from compile_rebuilt_reference import KOTLIN, PINS, REMAPPER, sha


def verify(catalog, artifacts, java):
    files={k:artifacts/(k+'.jar') for k in ('mojang','loader','intermediary','cobblemon')}
    for k,p in files.items():
        if sha(p.read_bytes())!=PINS[k]:
            raise ValueError('Wrong exact offline input: '+k)
    report=compile_loadouts(catalog,files['cobblemon'],ROOT/'encounters/milestones.json')
    with TemporaryDirectory(prefix='origins-guardian-loadout-abi-') as tmp:
        w=Path(tmp);libs=w/'libs';libs.mkdir()
        with ZipFile(files['loader']) as z:
            common=json.loads(z.read('fabric-installer.json'))['libraries']['common']
        for cfg in common:
            _,name,version=cfg['name'].split(':')
            filename=f'{name}-{version}.jar'
            blob=(artifacts/'loader-libs'/filename).read_bytes()
            if sha(blob)!=cfg['sha256']:
                raise ValueError('Wrong remap dependency: '+filename)
            (libs/filename).write_bytes(blob)
        with ZipFile(files['mojang']) as z:
            (w/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for entry in z.namelist():
                if entry.startswith('META-INF/libraries/') and entry.endswith('.jar'):
                    dst=libs/Path(entry).name
                    if dst.exists():
                        raise ValueError('Ambiguous bundled remap dependency')
                    dst.write_bytes(z.read(entry))
        with ZipFile(files['cobblemon']) as z:
            with ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as k:
                std=k.read('META-INF/jars/kotlin-stdlib-2.2.20.jar')
        if sha(std)!=KOTLIN:
            raise ValueError('Wrong nested exact Kotlin dependency')
        (w/'kotlin.jar').write_bytes(std)
        (w/'RemapOnly.java').write_text(REMAPPER)
        cp=os.pathsep.join(map(str,(files['loader'],files['intermediary'],*sorted(libs.glob('*.jar')))))
        subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp,'RemapOnly.java'],
                       cwd=w,check=True,timeout=90)
        remapped=w/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        cp=os.pathsep.join(map(str,(remapped,w/'kotlin.jar',files['cobblemon'],*sorted(libs.glob('*.jar')))))
        table=w/'GuardianLoadoutSpec.java';table.write_text(java_table(report))
        native=ROOT/'wildlife/native'
        out=w/'classes';out.mkdir()
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
                        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(out),
                        str(table),str(native/'GuardianLoadoutObservation.java'),
                        str(native/'GuardianLoadoutObservationTest.java'),
                        str(native/'GuardianEvidence.java'),str(native/'ReceiptAuthority.java'),
                        str(native/'GuardianProposalStartGate.java'),
                        str(native/'GuardianProposalStartGateTest.java'),str(native/'GuardianTactics.java'),
                        str(native/'GuardianTacticsTest.java')],check=True,timeout=45)
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianLoadoutObservationTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianProposalStartGateTest'],text=True,timeout=10)
        print(result.strip())
        result=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(out),cp)),
            'origins.nativeproof.GuardianTacticsTest'],text=True,timeout=10)
        print(result.strip())
        print(json.dumps({'readOnlyTypedCompile':True,'nativeObservationExecuted':False,'battleStarted':False,'proposalStartGateOffline':True,'guardianTacticsOffline':True,
                          'authorization':False,'cobblemon':PINS['cobblemon'],'officialServer':PINS['mojang'],
                          'remappedReferenceSha256':sha(remapped.read_bytes())},indent=2))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',required=True,type=Path)
    p.add_argument('--typed-inputs',required=True,type=Path)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    verify(a.catalog,a.typed_inputs,a.java)
