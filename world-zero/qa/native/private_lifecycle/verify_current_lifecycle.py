"""Fresh official intermediary compile of the separate current admission factory, no launch."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,subprocess,sys
HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[2]
sys.path.insert(0,str(WORLD/'fishing/native/settlement'))
from compile_rebuilt_reference import REMAPPER,PINS

CURRENT='cbe3e092444c7a75544a20d1519de581206b88ec5c4f48fae67b274b7398ef44'
def sha(path):return sha256(path.read_bytes()).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)

def verify(base,archive,java='java',expanded=None,successor=None,regional=None,late=None):
    need(sha(archive)==CURRENT,'exact current reviewed rehearsal required')
    pins={n:base/(n+'.jar') for n in ('mojang','loader','intermediary','fabric')}
    for n,p in pins.items():need(sha(p)==PINS[n],'incorrect '+n)
    with TemporaryDirectory(prefix='origins-current-lifecycle-') as tmp:
        root=Path(tmp);lib=root/'libs';lib.mkdir();out=root/'classes';out.mkdir()
        with ZipFile(pins['loader']) as z:
            for r in json.loads(z.read('fabric-installer.json'))['libraries']['common']:
                _,key,version=r['name'].split(':');name=f'{key}-{version}.jar';p=base/'loader-libs'/name
                need(sha(p)==r['sha256'],'wrong pinned dependency')
                (lib/name).write_bytes(p.read_bytes())
        with ZipFile(pins['mojang']) as z:
            (root/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for name in z.namelist():
                if name.startswith('META-INF/libraries/') and name.endswith('.jar'):
                    p=lib/Path(name).name;need(not p.exists(),'duplicate library');p.write_bytes(z.read(name))
        with ZipFile(pins['fabric']) as z:
            for prefix in ('fabric-networking-api-v1-','fabric-api-base-'):
                names=[name for name in z.namelist() if name.startswith('META-INF/jars/'+prefix) and name.endswith('.jar')]
                need(len(names)==1,'exact nested Fabric API module')
                (lib/Path(names[0]).name).write_bytes(z.read(names[0]))
        (root/'RemapOnly.java').write_text(REMAPPER)
        def cp(*p):return os.pathsep.join(map(str,(*p,*sorted(lib.glob('*.jar')))))
        subprocess.run([java,'-Xmx600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2',
           '-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(pins['loader'],pins['intermediary']),
           str(root/'RemapOnly.java')],cwd=root,check=True,stdout=sys.stderr,timeout=100)
        runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile',
            '-source','21','-target','21','-cp',cp(runtime,pins['loader']),'-d',str(out),
            *map(str,sorted(HERE.glob('*.java')))],cwd=root,check=True,timeout=45)
        def javap(path,klass):
            return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(path),klass],text=True,timeout=20)
        native=javap(runtime,'net.minecraft.class_3248$1')
        for token in ('MinecraftSessionService.hasJoinedServer','MinecraftServer.method_3724:()Z','multiplayer.disconnect.unverified_username','multiplayer.disconnect.authservers_down'):
            need(token in native,'native authentication path drift '+token)
        typed=javap(out,'origins.qa.lifecycle.FabricPrivateLifecycle')
        for token in ('currentCandidateOnly','CurrentRehearsalAdmission.verified','BooleanSupplier.getAsBoolean','method_10771','method_14587','method_14569','method_43500'):
            need(token in typed,'current native custody ABI drift '+token)
        for token in ('Event.register','onInitialize','setAccessible:','executeCommand'):
            need(token not in typed,'unexpected activation '+token)
        reports=[]
        for klass,args in [('CurrentRehearsalAdmissionTest',[]),('FabricCurrentLifecycleClosedTest',[str(archive.resolve())]),('FabricCurrentCombatLifecycleClosedTest',[]),('CurrentCombatCallbackFenceTest',[])]:
            reports.append(subprocess.check_output([java,'-cp',cp(out,runtime,pins['loader']),
                'origins.qa.lifecycle.'+klass,*args],cwd=root,text=True,timeout=25).strip())
        for klass,args in [('ExpandedRehearsalAdmissionTest',[]),('FabricExpandedCombatLifecycleClosedTest',[str(expanded.resolve())] if expanded else [])]:
            reports.append(subprocess.check_output([java,'-cp',cp(out,runtime,pins['loader']),
                'origins.qa.lifecycle.'+klass,*args],cwd=root,text=True,timeout=25).strip())
        for klass,args in [('SuccessorRehearsalAdmissionTest',[]),('FabricSuccessorCombatLifecycleClosedTest',[str(successor.resolve())] if successor else [])]:
            reports.append(subprocess.check_output([java,'-cp',cp(out,runtime,pins['loader']),
                'origins.qa.lifecycle.'+klass,*args],cwd=root,text=True,timeout=25).strip())
        for klass,args in [('RegionalStagedRehearsalAdmissionTest',[]),('FabricRegionalCombatLifecycleClosedTest',[str(regional.resolve())] if regional else [])]:
            reports.append(subprocess.check_output([java,'-cp',cp(out,runtime,pins['loader']),
                'origins.qa.lifecycle.'+klass,*args],cwd=root,text=True,timeout=25).strip())
        for klass,args in [('FabricHuntProgressionSnapshotTest',[]),('LateCommercialRehearsalAdmissionTest',[str(late.resolve())] if late else []),('LateNativePackInventoryTest',[str(late.resolve())] if late else []),('LateCommercialOperatorAuthorityTest',[]),('LateNativeLifecycleRegistrationTest',[])]:
            reports.append(subprocess.check_output([java,'-cp',cp(out,runtime,pins['loader']),
                'origins.qa.lifecycle.'+klass,*args],cwd=root,text=True,timeout=25).strip())
        return {'schema':'origins/current-lifecycle-compile/1','archive':CURRENT,'derivedReference':sha(runtime),
                'source':{p.name:sha(p) for p in sorted(HERE.glob('*.java'))},
                'typedCompiled':True,'tests':reports,'currentAuthorityProvided':False,
                'serverStarted':False,'authenticatedClientObserved':False,'callbackRegistered':False,'expandedArchiveChecked':expanded is not None,'successorArchiveChecked':successor is not None,'regionalArchiveChecked':regional is not None,'lateCommercialArchiveChecked':late is not None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('archive',type=Path);p.add_argument('--java',default='java');p.add_argument('--expanded-archive',type=Path);p.add_argument('--successor-archive',type=Path);p.add_argument('--regional-archive',type=Path);p.add_argument('--late-archive',type=Path);a=p.parse_args()
    print(json.dumps(verify(a.inputs.resolve(),a.archive.resolve(),a.java,a.expanded_archive,a.successor_archive,a.regional_archive,a.late_archive),indent=2))
