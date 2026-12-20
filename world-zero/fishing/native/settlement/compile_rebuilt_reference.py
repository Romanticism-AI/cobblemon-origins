"""Compile against an independently rebuilt official Fabric reference, never a runnable server."""
import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

PINS={
    'mojang':'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb',
    'loader':'d0c5a082e07410aaff9de7ab196aa6b4236002870f9ba3ad5c1260fcce5110ad',
    'intermediary':'e8bd6a4c39e235ee2dc73063558610775c72a2572fa0c6b32915b149074012a6',
    'fabric':'45eaea339da225d036151f1781566fd57359679f565e4677e040e448617db86d',
    'cobblemon':'77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978',
}
KOTLIN='1a3dd1a77a39b7484331fcfbb52e41d2fb25eb8468fdd8096f74c244df084496'
HERE=Path(__file__).resolve().parent
REMAPPER=r"""
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.*;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.game.GameProviderHelper;
import net.fabricmc.loader.impl.launch.*;
class RemapOnly {
 public static void main(String[] args) throws Exception {
   var mapped=new MappingConfiguration();
   if (!mapped.getNamespaces().equals(List.of("official","intermediary"))
       || !mapped.getRuntimeNamespace().equals("intermediary")) throw new AssertionError("wrong mapping");
   List<Path> libs;
   try(var entries=Files.list(Path.of("libs"))){
     libs=entries.filter(x->x.toString().endsWith(".jar")).map(Path::toAbsolutePath).sorted().toList();
   }
   FabricLauncher launcher=(FabricLauncher)Proxy.newProxyInstance(RemapOnly.class.getClassLoader(),
      new Class<?>[]{FabricLauncher.class},(obj,method,par)->switch(method.getName()) {
        case "getMappingConfiguration" -> mapped;
        case "getEnvironmentType" -> EnvType.SERVER;
        case "isDevelopment" -> false;
        case "getClassPath" -> libs;
        default -> throw new UnsupportedOperationException(method.getName());
      });
   GameProviderHelper.deobfuscate(Map.of("server",Path.of("official-inner.jar").toAbsolutePath()),
       "official","minecraft","1.21.1",Path.of("remapped").toAbsolutePath(),launcher);
 }
}
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify(mojang,loader,intermediary,fabric,cobblemon,loader_libs,java,include_root_bond=False):
    paths={k:Path(v).resolve() for k,v in locals().copy().items() if k in PINS}
    for k,path in paths.items():
        if sha(path.read_bytes())!=PINS[k]:
            raise ValueError('Not the pinned '+k+' input')
    with TemporaryDirectory(prefix='meltwater-derived-abi-') as temp:
        root=Path(temp)
        libs=root/'libs';libs.mkdir()
        with ZipFile(paths['loader']) as z:
            dependencies=json.loads(z.read('fabric-installer.json'))['libraries']['common']
        for dependency in dependencies:
            _,artifact,version=dependency['name'].split(':')
            name=artifact+'-'+version+'.jar'
            blob=(loader_libs/name).read_bytes()
            if sha(blob)!=dependency['sha256']:
                raise ValueError('Wrong loader dependency: '+name)
            (libs/name).write_bytes(blob)
        with ZipFile(paths['mojang']) as z:
            (root/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for name in z.namelist():
                if name.startswith('META-INF/libraries/') and name.endswith('.jar'):
                    p=libs/Path(name).name
                    if p.exists():raise ValueError('Ambiguous dependency name: '+p.name)
                    p.write_bytes(z.read(name))
        with ZipFile(paths['cobblemon']) as z:
            with ZipFile(BytesIO(z.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar'))) as k:
                stdlib=k.read('META-INF/jars/kotlin-stdlib-2.2.20.jar')
            if sha(stdlib)!=KOTLIN:raise ValueError('Wrong Kotlin dependency')
            (root/'kotlin.jar').write_bytes(stdlib)
        modules=('fabric-api-base','fabric-events-interaction-v0','fabric-lifecycle-events-v1','fabric-networking-api-v1')
        if include_root_bond:
            modules+=('fabric-entity-events-v1',)
        fabric_modules=[]
        with ZipFile(paths['fabric']) as z:
            for name in modules:
                jar=root/(name+'.jar')
                jar.write_bytes(z.read('META-INF/jars/'+name+'-0.116.19.jar'))
                fabric_modules.append(jar)
        (root/'RemapOnly.java').write_text(REMAPPER)
        classpath=os.pathsep.join(map(str,sorted(libs.glob('*.jar'))))
        subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',
            os.pathsep.join((str(paths['loader']),str(paths['intermediary']),classpath)),'RemapOnly.java'],
            cwd=root,check=True,timeout=90,stdout=sys.stderr)
        runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        out=root/'compiled';out.mkdir()
        sources=list(HERE.glob('*.java'))
        sources+=list((HERE/'store').glob('*.java'))+list(HERE.parent.glob('Frostpine*.java'))
        sources+=[HERE.parent/'FabricFrostpineReel.java',*(HERE.parent/'psyduck').glob('*.java')]
        if include_root_bond:
            bonds=HERE.parents[2]/'wildlife'/'bond'
            sources+=sorted((bonds/'root_policy').glob('*.java'))
            sources+=sorted((bonds/'native_damage').glob('*.java'))
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
            '-Xlint:all,-classfile','-source','21','-target','21','-cp',
            os.pathsep.join(map(str,(runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath))),
            '-d',str(out),*map(str,sorted(sources))],cwd=root,check=True,timeout=60)
        bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
            'origins.fishing.MeltwaterReadyPublisher'],text=True,timeout=20)
        for call in ('worldClockCandidateOnly','net/minecraft/class_3218.method_8510:()J',
                     'net/minecraft/server/MinecraftServer.method_3780:()I'):
            if call not in bytecode:raise ValueError('Missing typed publisher witness: '+call)
        closed=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
            'origins.fishing.MeltwaterClosedHost'],text=True,timeout=20)
        for required in ('prepareWorldClockCandidate','openWorldClockCandidate','closedClockCutoverStillExact',
                         'worldClockCandidateOnly','secureListener','method_43500','ServerPlayConnectionEvents.JOIN'):
            if required not in closed:raise ValueError('Missing closed host gate: '+required)
        if 'onInitialize' in closed:raise ValueError('Closed host must not auto-register')
        fact=subprocess.check_output([java,'-ea','-cp',
            os.pathsep.join(map(str,(out,runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath))),
            'origins.fishing.ClosedWorldClockFactoryTest'],cwd=root,text=True,timeout=15).strip()
        blink={}
        hunter={}
        if include_root_bond:
            names=['origins.partybond.root.NativeRiftRingBlink','origins.partybond.root.NativeRiftRingBlink$1']
            bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),*names],text=True,timeout=20)
            for required in ('method_6079','NativeRootBondEligibility.observe','nativeGround','compareAndMove','method_5859','method_19538'):
                if required not in bytecode:raise ValueError('missing typed Blink boundary '+required)
            if any(x in bytecode for x in ('onInitialize','register','setOwnership')):raise ValueError('Blink automatically registers or grants')
            fact_blink=subprocess.check_output([java,'-ea','-cp',
                os.pathsep.join(map(str,(out,runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath))),
                'origins.partybond.root.NativeRiftRingBlinkClosedTest'],cwd=root,text=True,timeout=15).strip()
            blink={'typedRootBond':True,'typedBlinkClassSha256':sha((out/'origins/partybond/root/NativeRiftRingBlink.class').read_bytes()),'closedBlinkFactoryTest':fact_blink,'nativeHostRegistered':False}
            hunter_module=root/'fabric-entity-events-v1.jar'
            fabric_bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(hunter_module),'net.fabricmc.fabric.mixin.entity.event.LivingEntityMixin'],
                text=True,timeout=20)
            for symbol in ('ALLOW_DAMAGE','AFTER_DAMAGE',
                           'AllowDamage.allowDamage:(Lnet/minecraft/class_1309;Lnet/minecraft/class_1282;F)Z',
                           'AfterDamage.afterDamage:(Lnet/minecraft/class_1309;Lnet/minecraft/class_1282;FFZ)V'):
                if symbol not in fabric_bytecode:raise ValueError('missing official Fabric damage boundary '+symbol)
            damage_bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(out),'origins.partybond.root.NativeHunterDamageIngress'],
                text=True,timeout=20)
            for symbol in ('ServerLivingEntityEvents$AllowDamage','ServerLivingEntityEvents$AfterDamage',
                           'class_8111.field_42320','class_1282.method_49708','method_6032:()F',
                           'class_1282.method_5526','class_1282.method_5529','method_43500',
                           'HunterHitCorrelation.finish','NativePidgeyKeenEye.observe',
                           'getOriginalTrainerType','getOwnerUUID','method_14602'):
                if symbol not in damage_bytecode:raise ValueError('missing typed Hunter boundary '+symbol)
            if any(x in damage_bytecode for x in ('Event.register','onInitialize','method_5643','method_6033','setOwner','giveItem')):
                raise ValueError('Hunter ingress cannot register events or perform damage, effects, or grants')
            test_cp=os.pathsep.join(map(str,(out,runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath)))
            tested={}
            for fixture in ('HunterHitCorrelationTest','NativeHunterDamageIngressClosedTest',
                            'HunterRegistrationGateTest','PrivateHunterDamageHostClosedTest',
                            'HunterSessionScopeTest','PrivateHunterSessionObserverClosedTest'):
                tested[fixture]=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.'+fixture],
                    cwd=root,text=True,timeout=15).strip()
            lifecycle_bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(out),'origins.partybond.root.PrivateHunterDamageHost'],text=True,timeout=20)
            for symbol in ('ALLOW_DAMAGE','AFTER_DAMAGE','AFTER_DEATH','ENTITY_UNLOAD','DISCONNECT',
                           'SERVER_STOPPING','END_SERVER_TICK','HunterRegistrationGate.arm',
                           'HunterRegistrationGate.disconnect','HunterRegistrationGate.leaveWorld','HunterRegistrationGate.stop',
                           'IndependentAdmission.current','method_14614','NativeHunterDamageIngress.revoke'):
                if symbol not in lifecycle_bytecode:raise ValueError('missing typed private Hunter lifecycle boundary '+symbol)
            if lifecycle_bytecode.count('Event.register:')!=7 or any(x in lifecycle_bytecode for x in
                ('onInitialize','ServerPlayConnectionEvents.JOIN','registerGlobalReceiver','executeCommand','giveItem')):
                raise ValueError('unexpected implicit or externally accessible Hunter registration')
            observer='origins.partybond.root.PrivateHunterSessionObserver'
            observer_bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(out),observer,observer+'$Operator'],text=True,timeout=20)
            for symbol in ('field_45013','class_2535.method_10758:()Z','class_2535.method_10771:()Z',
                           'class_2535.method_10756:()Z','InetAddress.isLoopbackAddress','class_3222.method_45163',
                           'class_7822.method_51466:()Z','ReviewedDeployment.current','method_14602','method_14587',
                           'method_43500','HunterSessionScope.optIn','HunterSessionScope.current'):
                if symbol not in observer_bytecode:raise ValueError('missing native Hunter session witness '+symbol)
            if any(x in observer_bytecode for x in ('onInitialize','ServerPlayConnectionEvents','Event.register',
                'registerGlobalReceiver','Field.set:','class_3222.method_46364','executeCommand')):
                raise ValueError('Hunter observer must not register or write login/commands')
            hunter={'typedHunterIngressClassSha256':sha((out/'origins/partybond/root/NativeHunterDamageIngress.class').read_bytes()),
                    'typedHunterFabricEventModuleSha256':sha(hunter_module.read_bytes()),
                    'typedHunterLifecycleClassSha256':sha((out/'origins/partybond/root/PrivateHunterDamageHost.class').read_bytes()),
                    'typedHunterDecisions':tested,'nativeDamageCallbackRegistered':False,'realAdmittedHunterHitObserved':False,
                    'typedHunterSessionObserverClassSha256':sha((out/'origins/partybond/root/PrivateHunterSessionObserver.class').read_bytes()),
                    'explicitPrivateLifecycleCompileOnly':True,'nativeAdmissionObserverCompileOnly':True,
                    'independentDeploymentAuthorityProvisioned':False,'nativePrivateSessionObserved':False}
        return {'sourceInputs':PINS,'derivedJarSha256':sha(runtime.read_bytes()),**blink,**hunter,
            'typedPublisherSha256':sha((out/'origins/fishing/MeltwaterReadyPublisher.class').read_bytes()),
            'typedClosedHostSha256':sha((out/'origins/fishing/MeltwaterClosedHost.class').read_bytes()),
            'closedFactoryTest':fact,'typedCompile':True,'historicalRuntimePinChanged':False,'minecraftLaunched':False,'modActivated':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in (*PINS,'loader-libs'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--java',default='java')
    p.add_argument('--include-root-bond',action='store_true',help='compile and refusal-test the unregistered native Bond gateways and Hunter damage ingress too')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
