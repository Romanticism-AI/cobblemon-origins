"""Compile the unregistered Ashen observer against pinned native types, no game."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'fishing'/'native'/'settlement'))
from compile_rebuilt_reference import PINS,REMAPPER,sha


DERIVED='0f3c3c3e480479030d330fb166f49516e7fd9957ab19e7ca090230abc666140f'


def verify(inputs,java,cached=None):
    named={k:(inputs/(k+'.jar')).resolve() for k in ('mojang','fabric','loader','intermediary')}
    for k,p in named.items():
        if sha(p.read_bytes())!=PINS[k]:raise ValueError('Unpinned '+k)
    with TemporaryDirectory(prefix='origins-ashen-egg-offline-abi-') as d:
        root=Path(d)
        libs=root/'libs';libs.mkdir()
        with ZipFile(named['loader']) as z:
            for dependency in json.loads(z.read('fabric-installer.json'))['libraries']['common']:
                _,artifact,version=dependency['name'].split(':')
                name=artifact+'-'+version+'.jar'
                raw=(inputs/'loader-libs'/name).read_bytes()
                if sha(raw)!=dependency['sha256']:raise ValueError('Unpinned loader dependency')
                (libs/name).write_bytes(raw)
        with ZipFile(named['mojang']) as z:
            inner='META-INF/versions/1.21.1/server-1.21.1.jar'
            (root/'official-inner.jar').write_bytes(z.read(inner))
            for n in z.namelist():
                if n.startswith('META-INF/libraries/') and n.endswith('.jar'):
                    p=libs/Path(n).name
                    if p.exists():raise ValueError('Ambiguous server dependency')
                    p.write_bytes(z.read(n))
        with ZipFile(named['fabric']) as z:
            for n in ('fabric-api-base','fabric-events-interaction-v0'):
                (libs/(n+'.jar')).write_bytes(z.read('META-INF/jars/'+n+'-0.116.19.jar'))
        deps=os.pathsep.join(map(str,(named['loader'],named['intermediary'],*sorted(libs.glob('*.jar')))))
        deps=os.pathsep.join(map(str,(named['loader'],named['intermediary'],*sorted(libs.glob('*.jar')))))
        if cached is not None:
            runtime=cached.resolve()
            if sha(runtime.read_bytes())!=DERIVED:raise ValueError('Cached remap differs from exact verified derivation')
        else:
            (root/'RemapOnly.java').write_text(REMAPPER)
            subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',deps,'RemapOnly.java'],
                           cwd=root,check=True,timeout=90)
            runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        cp=str(runtime)+os.pathsep+deps
        out=root/'classes';out.mkdir()
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
                        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(out),
                        *(str(HERE/n) for n in ('AshenEggAction.java','AshenEggWitness.java','AshenEggWitnessTest.java'))],
                       check=True,timeout=45)
        subprocess.run([java,'-cp',str(out)+os.pathsep+cp,'origins.nativeproof.ashenegg.AshenEggWitnessTest'],
                       check=True,timeout=15)
        code=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                                      'origins.nativeproof.ashenegg.AshenEggAction'],text=True,timeout=20)
        interaction=code.split('class_1269 interact(',1)[1].split('observations();',1)[0]
        instructions=[line for line in interaction.splitlines() if line.lstrip().partition(':')[0].isdigit()]
        exits=[instructions[i-1].rsplit('//',1)[-1] for i,line in enumerate(instructions) if line.endswith('areturn')]
        if (not exits or any('class_1269.field_5811' not in x for x in exits)
                or not all(s in code for s in ('UseBlockCallback','method_5745:(DFZ)','method_8510:()J',
                                               'method_21730:','method_24828:()Z'))
                or any(s in code for s in ('Event.register','onInitialize','executeCommand','setBlockState',
                                          'method_7353','method_5780','method_5643'))):
            raise ValueError('Expected PASS-only read-only native observation')
        return dict(callbackReturns=len(exits),newRegistrars=0,typedNativeCompile=True,liveLaunch=False,
                    nativePlayerTested=False,geometryMutation=False,authorityImported=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('--java',default='java')
    p.add_argument('--cached-remap',type=Path)
    a=p.parse_args();print(json.dumps(verify(a.inputs,a.java,a.cached_remap),sort_keys=True))
