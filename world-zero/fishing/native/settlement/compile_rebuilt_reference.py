"""Compile against an independently rebuilt official Fabric reference, never a runnable server."""
import argparse
import hashlib
from io import BytesIO
import json
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile, ZipInfo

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


STAGED_HUNTER_FILENAME='ORIGINS-Hunter-Primary-Private-Review-DO-NOT-INSTALL.jar'


def hunter_staging(root,bonds,out,test_cp,java):
    source=bonds/'native_damage'/'staging'
    config='origins.hunter-primary.private.mixins.json'
    resources={name:(source/name).read_bytes() for name in ('fabric.mod.json',config)}
    descriptor=json.loads(resources['fabric.mod.json'])
    if descriptor!={'schemaVersion':1,'id':'origins_hunter_primary_private_review','version':'0.1.0',
        'name':'ORIGINS Private Hunter Primary Witness Review','environment':'server','mixins':[config],
        'depends':{'minecraft':'=1.21.1','java':'>=21','fabricloader':'=0.20.1',
        'fabric-api':'=0.116.19+1.21.1','cobblemon':'=1.8.4+1.21.1'}}:
        raise ValueError('Hunter descriptor is not the exact entrypoint-free review manifest')
    if json.loads(resources[config])!={'required':True,'minVersion':'0.8.7',
        'package':'origins.partybond.root.mixin','compatibilityLevel':'JAVA_21',
        'server':['HunterPrimaryDamageMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Hunter descriptor must apply only the exact required private server redirect')
    classes=('HunterPrimaryDamage.class','HunterPrimaryDamage$Window.class','HunterVanillaPrimaryBridge.class',
             'mixin/HunterPrimaryDamageMixin.class')
    prefix='origins/partybond/root/'
    archive={**resources,**{prefix+c:(out/(prefix+c)).read_bytes() for c in classes}}
    def packaged():
        result=BytesIO()
        with ZipFile(result,'w',compression=ZIP_STORED) as z:
            for name,data in sorted(archive.items()):
                entry=ZipInfo(name,date_time=(1980,1,1,0,0,0))
                entry.external_attr=0o100644<<16
                z.writestr(entry,data)
        return result.getvalue()
    artifact=root/STAGED_HUNTER_FILENAME
    payload=packaged()
    if payload!=packaged():raise ValueError('Hunter staging JAR not reproducible')
    artifact.write_bytes(payload)
    with ZipFile(artifact) as z:
        if z.namelist()!=sorted(archive) or any(z.read(n)!=b for n,b in archive.items()):
            raise ValueError('Hunter staging files differ from exact reviewed allowlist')
    # Put the staging JAR *before* the general compile output, and remove that output entirely
    # for the transform lane. This exercises the staged artifact, not loose class substitutes.
    cp=os.pathsep.join([str(artifact),*(v for v in test_cp.split(os.pathsep) if v!=str(out))])
    harness=source/'HunterPrimaryTransformCheck.java'
    harness_out=root/'transform-check';harness_out.mkdir()
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(harness_out),str(harness)],
        cwd=root,check=True,timeout=45)
    runs={}
    for mode in ('exact','missing','duplicate'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(harness_out),cp)),
            'HunterPrimaryTransformCheck',mode,str(root/(mode+'.class'))],cwd=root,text=True,timeout=40)
        expected_prefix='exact offline redirect ' if mode=='exact' else 'required primary redirect rejected '
        lines=[line for line in response.splitlines() if line.startswith(expected_prefix)]
        if len(lines)!=1:raise ValueError('missing exact transform receipt '+mode)
        runs[mode]=lines[0]
    if any((root/(mode+'.class')).exists() for mode in ('missing','duplicate')) or not (root/'exact.class').is_file():
        raise ValueError('Hunter offline transform did not fail closed')
    return payload,{'hunterPrivateStagingSha256':sha(payload),'hunterPrivateStagingEntries':sorted(archive),
        'hunterPrimaryOfflineTransformSha256':sha((root/'exact.class').read_bytes()),
        'hunterPrimaryOfflineTransform':runs,'primaryMixinPackagedForPrivateReview':True,
        'primaryMixinMounted':False,'primaryMixinTransformedLive':False}



def warrior_transform_review(root,bonds,out,test_cp,java):
    """Real required Mixin transform on official native bytes, isolated descriptor stub."""
    src=bonds/'native_damage'/'staging'/'warrior'
    config='origins.warrior-guard-trigger.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server':
        raise ValueError('Unexpected Warrior staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin',
            'compatibilityLevel':'JAVA_21','server':['WarriorGuardTriggerMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected required Warrior trigger Mixin config')
    stage=root/'warrior-transform';stage.mkdir()
    (stage/config).write_bytes((src/config).read_bytes())
    # Stub is descriptor-only; actual full provider was separately compiled and
    # passed the closed native tests. No game class or bridge is executed here.
    stub=stage/'PrivateWarriorGuardTrigger.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.class_2168;
import net.minecraft.class_3222;
import net.minecraft.class_266;
public final class PrivateWarriorGuardTrigger {
 public static void observedVanillaSet(class_2168 s,class_3222 p,class_266 o,int a,int b){}
 public static void observedVanillaCommandRegistration(){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),
        str(bonds/'native_damage'/'mixin'/'WarriorGuardTriggerMixin.java'),
        str(src/'WarriorGuardTriggerTransformCheck.java')],cwd=root,check=True,timeout=45)
    results={}
    for mode in ('exact','missing','duplicate','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',
            os.pathsep.join((str(stage),cp)),'origins.partybond.root.WarriorGuardTriggerTransformCheck',mode],
            cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing Warrior transform evidence '+mode)
        results[mode]=lines[0]
    return {'warriorTriggerPrivateOfflineTransforms':results,'warriorTransformDescriptorStubOnly':True,
            'warriorTriggerMixinMounted':False,'warriorTriggerMixinLiveTransformed':False}
def priest_transform_review(root,bonds,out,test_cp,java):
    """Real required Mixin transform on official native bytes, isolated descriptor stub."""
    src=bonds/'native_damage'/'staging'/'priest'
    config='origins.priest-aid-trigger.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server':
        raise ValueError('Unexpected Priest staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin',
            'compatibilityLevel':'JAVA_21','server':['PriestAidTriggerMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected required Priest trigger Mixin config')
    stage=root/'priest-transform';stage.mkdir()
    (stage/config).write_bytes((src/config).read_bytes())
    # Stub is descriptor-only; actual full provider was separately compiled and
    # passed the closed native tests. No game class or bridge is executed here.
    stub=stage/'PrivatePriestAidTrigger.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.class_2168;
import net.minecraft.class_3222;
import net.minecraft.class_266;
public final class PrivatePriestAidTrigger {
 public static void observedVanillaSet(class_2168 s,class_3222 p,class_266 o,int a,int b){}
 public static void observedVanillaRegistration(){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),
        str(bonds/'native_damage'/'mixin'/'PriestAidTriggerMixin.java'),
        str(src/'PriestAidTriggerTransformCheck.java')],cwd=root,check=True,timeout=45)
    results={}
    for mode in ('exact','missing','duplicate','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',
            os.pathsep.join((str(stage),cp)),'origins.partybond.root.PriestAidTriggerTransformCheck',mode],
            cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing Priest transform evidence '+mode)
        results[mode]=lines[0]
    return {'priestTriggerPrivateOfflineTransforms':results,'priestTransformDescriptorStubOnly':True,
            'priestTriggerMixinMounted':False,'priestTriggerMixinLiveTransformed':False}

def mage_transform_review(root,bonds,out,test_cp,java):
    """Real required Mixin transform on official native bytes, isolated descriptor stub."""
    src=bonds/'native_damage'/'staging'/'mage'
    config='origins.mage-focus-trigger.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server':
        raise ValueError('Unexpected Mage staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin',
            'compatibilityLevel':'JAVA_21','server':['MageFocusTriggerMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected required Mage trigger Mixin config')
    stage=root/'mage-transform';stage.mkdir()
    (stage/config).write_bytes((src/config).read_bytes())
    # Stub is descriptor-only; actual full provider was separately compiled and
    # passed the closed native tests. No game class or bridge is executed here.
    stub=stage/'PrivateMageFocusTrigger.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.class_2168;
import net.minecraft.class_3222;
import net.minecraft.class_266;
public final class PrivateMageFocusTrigger {
 public static void observedVanillaSet(class_2168 s,class_3222 p,class_266 o,int a,int b){}
 public static void observedVanillaRegistration(){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),
        str(bonds/'native_damage'/'mixin'/'MageFocusTriggerMixin.java'),
        str(src/'MageFocusTriggerTransformCheck.java')],cwd=root,check=True,timeout=45)
    results={}
    for mode in ('exact','missing','duplicate','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',
            os.pathsep.join((str(stage),cp)),'origins.partybond.root.MageFocusTriggerTransformCheck',mode],
            cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing Mage transform evidence '+mode)
        results[mode]=lines[0]
    return {'mageTriggerPrivateOfflineTransforms':results,'mageTransformDescriptorStubOnly':True,
            'mageTriggerMixinMounted':False,'mageTriggerMixinLiveTransformed':False}

def hunterAim_transform_review(root,bonds,out,test_cp,java):
    """Real required Mixin transform on official native bytes, isolated descriptor stub."""
    src=bonds/'native_damage'/'staging'/'hunter_aim'
    config='origins.hunter-aim-trigger.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server':
        raise ValueError('Unexpected Hunter Aim staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin',
            'compatibilityLevel':'JAVA_21','server':['HunterAimTriggerMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected required Hunter Aim trigger Mixin config')
    stage=root/'hunter-aim-transform';stage.mkdir()
    (stage/config).write_bytes((src/config).read_bytes())
    # Stub is descriptor-only; actual full provider was separately compiled and
    # passed the closed native tests. No game class or bridge is executed here.
    stub=stage/'PrivateHunterAimTrigger.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.class_2168;
import net.minecraft.class_3222;
import net.minecraft.class_266;
public final class PrivateHunterAimTrigger {
 public static void observedVanillaSet(class_2168 s,class_3222 p,class_266 o,int a,int b){}
 public static void observedVanillaRegistration(){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),
        str(bonds/'native_damage'/'mixin'/'HunterAimTriggerMixin.java'),
        str(src/'HunterAimTriggerTransformCheck.java')],cwd=root,check=True,timeout=45)
    results={}
    for mode in ('exact','missing','duplicate','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',
            os.pathsep.join((str(stage),cp)),'origins.partybond.root.HunterAimTriggerTransformCheck',mode],
            cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing Hunter Aim transform evidence '+mode)
        results[mode]=lines[0]
    return {'hunterAimTriggerPrivateOfflineTransforms':results,'hunterAimTransformDescriptorStubOnly':True,
            'hunterAimTriggerMixinMounted':False,'hunterAimTriggerMixinLiveTransformed':False}

def rogue_transform_review(root,bonds,out,test_cp,java):
    """Real required Mixin transform on official native bytes, isolated descriptor stub."""
    src=bonds/'native_damage'/'staging'/'rogue'
    config='origins.rogue-sidestep-trigger.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server':
        raise ValueError('Unexpected Rogue staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin',
            'compatibilityLevel':'JAVA_21','server':['RogueSidestepTriggerMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected required Rogue trigger Mixin config')
    stage=root/'rogue-transform';stage.mkdir()
    (stage/config).write_bytes((src/config).read_bytes())
    # Stub is descriptor-only; actual full provider was separately compiled and
    # passed the closed native tests. No game class or bridge is executed here.
    stub=stage/'PrivateRogueSidestepTrigger.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.class_2168;
import net.minecraft.class_3222;
import net.minecraft.class_266;
public final class PrivateRogueSidestepTrigger {
 public static void observedVanillaSet(class_2168 s,class_3222 p,class_266 o,int a,int b){}
 public static void observedVanillaRegistration(){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),
        str(bonds/'native_damage'/'mixin'/'RogueSidestepTriggerMixin.java'),
        str(src/'RogueSidestepTriggerTransformCheck.java')],cwd=root,check=True,timeout=45)
    results={}
    for mode in ('exact','missing','duplicate','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',
            os.pathsep.join((str(stage),cp)),'origins.partybond.root.RogueSidestepTriggerTransformCheck',mode],
            cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing Rogue transform evidence '+mode)
        results[mode]=lines[0]
    return {'rogueTriggerPrivateOfflineTransforms':results,'rogueTransformDescriptorStubOnly':True,
            'rogueTriggerMixinMounted':False,'rogueTriggerMixinLiveTransformed':False}

def workshop_executor_transform_review(root,bonds,out,test_cp,java):
    src=HERE.parents[2]/'qa'/'native'/'private_lifecycle'/'staging'/'workshop-executor'
    config='origins.workshop-executor.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('id')!='origins_workshop_plain_executor_private_review' or desc.get('environment')!='server' or desc.get('mixins')!=[config] or 'entrypoints' in desc:
        raise ValueError('Unexpected 32 workshop executor staging metadata; no entrypoint or activation')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.qa.lifecycle.mixin','compatibilityLevel':'JAVA_21','server':['WorkshopPlainExecutorMixin','WorkshopTriggerReceiptMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected exact 32 workshop executor Mixin config')
    stage=root/'workshop-executor-transform';stage.mkdir();(stage/config).write_bytes((src/config).read_bytes())
    plain=stage/'NativePlainExecutorWitness.java';plain.write_text("""package origins.qa.lifecycle;
import net.minecraft.class_3244;import net.minecraft.class_7472;
public final class NativePlainExecutorWitness {public static void observe(class_3244 h,class_7472 p){}}
""")
    workshop=stage/'NativeWorkshopPlainWitness.java';workshop.write_text("""package origins.qa.lifecycle;
import net.minecraft.class_3244;import net.minecraft.class_7472;import net.minecraft.class_2168;import net.minecraft.class_3222;import net.minecraft.class_266;
public final class NativeWorkshopPlainWitness {public static void before(class_3244 h,class_7472 p){} public static void after(class_3244 h,class_7472 p){} public static void accepted(class_2168 s,class_3222 p,class_266 o,int q,int r){}}
""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(plain),str(workshop),
        str(bonds/'root_policy'/'mixin'/'WorkshopPlainExecutorMixin.java'),str(bonds/'root_policy'/'mixin'/'WorkshopTriggerReceiptMixin.java'),str(src/'WorkshopExecutorTransformCheck.java')],cwd=root,check=True,timeout=45)
    receipts={}
    for mode in ('play-exact','play-missing','play-duplicate','play-unmounted','trigger-exact','trigger-missing','trigger-duplicate','trigger-unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(stage),cp)),
            'origins.qa.lifecycle.WorkshopExecutorTransformCheck',mode],cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing exact 32 workshop executor transform '+mode)
        receipts[mode]=lines[0]
    return {'workshopExecutor32PrivateOfflineTransforms':receipts,'workshopExecutor32DescriptorStubOnly':True,
            'workshopExecutor32NativeCallbackObserved':False,'workshopExecutor32Mounted':False,'workshopExecutor32MutationAuthority':False}

def plain_executor_transform_review(root,bonds,out,test_cp,java):
    src=HERE.parents[2]/'qa'/'native'/'private_lifecycle'/'staging'/'plain-executor'
    config='origins.plain-executor.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('id')!='origins_plain_executor_private_review' or desc.get('environment')!='server' or desc.get('mixins')!=[config] or 'entrypoints' in desc:
        raise ValueError('Unexpected plain executor staging metadata; no entrypoint or activation')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.qa.lifecycle.mixin','compatibilityLevel':'JAVA_21','server':['PlainExecutorWitnessMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected exact plain executor Mixin config')
    stage=root/'plain-executor-transform';stage.mkdir();(stage/config).write_bytes((src/config).read_bytes())
    stub=stage/'NativePlainExecutorWitness.java'
    stub.write_text("""package origins.qa.lifecycle;
import net.minecraft.class_3244;
import net.minecraft.class_7472;
public final class NativePlainExecutorWitness { public static void observe(class_3244 h,class_7472 p){} }
""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),
        str(bonds/'root_policy'/'mixin'/'PlainExecutorWitnessMixin.java'),str(src/'PlainExecutorTransformCheck.java')],cwd=root,check=True,timeout=45)
    receipts={}
    for mode in ('exact','missing','duplicate','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(stage),cp)),
            'origins.qa.lifecycle.PlainExecutorTransformCheck',mode],cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing exact plain executor transform '+mode)
        receipts[mode]=lines[0]
    return {'plainExecutorPrivateOfflineTransforms':receipts,'plainExecutorDescriptorStubOnly':True,
            'plainExecutorNativeCallbackObserved':False,'plainExecutorMixinMounted':False}

def aron_transform_review(root,bonds,out,test_cp,java):
    src=bonds/'root_policy'/'staging'/'aron';config='origins.aron-iron-brace.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server' or len(desc.get('breaks',{}))!=6:
        raise ValueError('Unexpected Aron staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin','compatibilityLevel':'JAVA_21','server':['AronPostArmorMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected exact Aron Mixin config')
    stage=root/'aron-transform';stage.mkdir();(stage/config).write_bytes((src/config).read_bytes())
    stub=stage/'PrivateAronDamageHook.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.class_1282;
import net.minecraft.class_1657;
public final class PrivateAronDamageHook {
 public static void head(class_1657 p,class_1282 source){}
 public static float postArmor(class_1657 p,class_1282 source,float stock){return stock;}
 public static void finish(class_1657 p,class_1282 source){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),str(bonds/'root_policy'/'mixin'/'AronPostArmorMixin.java'),str(src/'AronPostArmorTransformCheck.java')],cwd=root,check=True,timeout=45)
    receipts={}
    for mode in ('exact','missing','extra-return','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(stage),cp)),
            'origins.partybond.root.AronPostArmorTransformCheck',mode],cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing Aron transform '+mode)
        receipts[mode]=lines[0]
    return {'aronPrivateDamageOfflineTransforms':receipts,'aronDescriptorStubOnly':True,'aronNativeDamageObserved':False,'aronMounted':False}

def taillow_incoming_transform_review(root,bonds,out,test_cp,java):
    src=bonds/'root_policy'/'staging'/'taillow';config='origins.taillow-incoming.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server' or len(desc.get('breaks',{}))!=7:
        raise ValueError('Unexpected Taillow staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin','compatibilityLevel':'JAVA_21','server':['TaillowIncomingMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected exact Taillow Mixin config')
    stage=root/'taillow-incoming-transform';stage.mkdir();(stage/config).write_bytes((src/config).read_bytes())
    stub=stage/'PrivateTaillowIncomingHook.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.class_1282;
import net.minecraft.class_1657;
public final class PrivateTaillowIncomingHook {
 public static void head(class_1657 p,class_1282 source,float received){}
 public static void finish(class_1657 p,class_1282 source){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),str(bonds/'root_policy'/'mixin'/'TaillowIncomingMixin.java'),str(src/'TaillowIncomingTransformCheck.java')],cwd=root,check=True,timeout=45)
    receipts={}
    for mode in ('exact','missing','extra-return','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(stage),cp)),
            'origins.partybond.root.TaillowIncomingTransformCheck',mode],cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing Taillow transform '+mode)
        receipts[mode]=lines[0]
    return {'taillowIncomingOfflineTransforms':receipts,'taillowIncomingDescriptorStubOnly':True,'taillowIncomingNativeDamageObserved':False,'taillowIncomingMounted':False}

def white_seal_transform_review(root,bonds,out,test_cp,java):
    src=bonds/'root_policy'/'staging'/'white_seal';config='origins.white-seal.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('id')!='origins_white_seal_review' or desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server':
        raise ValueError('Unexpected White Seal optional staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.partybond.root.mixin','compatibilityLevel':'JAVA_21','server':['WhiteSealApplicationMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected exact White Seal Mixin config')
    stage=root/'white-seal-transform';stage.mkdir();(stage/config).write_bytes((src/config).read_bytes())
    stub=stage/'PrivateWhiteSealHook.java'
    stub.write_text("""package origins.partybond.root;
import net.minecraft.*;
public final class PrivateWhiteSealHook {
 public static boolean block(class_1309 target,class_1293 incoming,class_1297 source){return false;}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),str(bonds/'root_policy'/'mixin'/'WhiteSealApplicationMixin.java'),str(src/'WhiteSealApplicationTransformCheck.java')],cwd=root,check=True,timeout=45)
    receipts={}
    for mode in ('exact','missing','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(stage),cp)),
            'origins.partybond.root.WhiteSealApplicationTransformCheck',mode],cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing White Seal transform '+mode)
        receipts[mode]=lines[0]
    return {'whiteSealOfflineTransforms':receipts,'whiteSealDescriptorStubOnly':True,'whiteSealNativeApplicationObserved':False,'whiteSealApplicationMounted':False}

def corrected_guardian_class_transform_review(root,wildlife,out,test_cp,java):
    origin=wildlife/'native'/'renewable_population';src=origin/'staging'/'corrected_guardian_class';config='origins.corrected-guardian-class.private.mixins.json'
    desc=json.loads((src/'fabric.mod.json').read_text())
    if desc.get('id')!='origins_corrected_guardian_class_review' or desc.get('mixins')!=[config] or 'entrypoints' in desc or desc.get('environment')!='server':
        raise ValueError('Unexpected corrected Guardian optional native class staging manifest')
    if json.loads((src/config).read_text())!={'required':True,'minVersion':'0.8.7','package':'origins.nativeproof.mixin','compatibilityLevel':'JAVA_21','server':['CorrectedGuardianPlainExecutorMixin'],'injectors':{'defaultRequire':1}}:
        raise ValueError('Unexpected corrected Guardian exact Mixin config')
    stage=root/'corrected-guardian-class-transform';stage.mkdir();(stage/config).write_bytes((src/config).read_bytes())
    stub=stage/'CorrectedGuardianClassObserver.java'
    stub.write_text("""package origins.nativeproof;
import net.minecraft.*;
public final class CorrectedGuardianClassObserver {
 public static void head(class_3244 h,class_7472 p){}
 public static void tail(class_3244 h,class_7472 p){}
}""")
    request_stub=stage/'CorrectedCaptureRequestObserver.java'
    request_stub.write_text("""package origins.nativeproof;
import net.minecraft.*;
public final class CorrectedCaptureRequestObserver {
 public interface Mounted {}
 public static void head(class_3244 h,class_7472 p){}
 public static void tail(class_3244 h,class_7472 p){}
}""")
    combat_stub=stage/'CorrectedCombatBondCompositionUnit.java'
    combat_stub.write_text("""package origins.partybond.root;
import net.minecraft.*;
public final class CorrectedCombatBondCompositionUnit {
 public interface Mounted {}
 public static void head(class_3244 h,class_7472 p){}
 public static void tail(class_3244 h,class_7472 p){}
}""")
    talent_stub=stage/'CorrectedTalentCommandInput.java'
    talent_stub.write_text("""package origins.huntxp;
import net.minecraft.*;
public final class CorrectedTalentCommandInput {
 public interface Mounted {}
 public static void head(class_3244 h,class_7472 p){}
 public static void tail(class_3244 h,class_7472 p){}
}""")
    faction_stub=stage/'CorrectedFactionMembershipNative.java'
    faction_stub.write_text("""package origins.nativeproof;
import net.minecraft.*;
public final class CorrectedFactionMembershipNative {
 public interface CommandMounted {}
 public static void head(class_3244 h,class_7472 p){}
 public static void tail(class_3244 h,class_7472 p){}
}""")
    stock_stub=stage/'CorrectedCaptureProcurementCommand.java'
    stock_stub.write_text("""package origins.workshop;
import net.minecraft.*;
public final class CorrectedCaptureProcurementCommand {
 public interface Mounted {}
 public static void head(class_3244 h,class_7472 p){}
 public static void tail(class_3244 h,class_7472 p){}
}""")
    profession_stub=stage/'CorrectedProfessionCommandIngress.java'
    profession_stub.write_text("""package origins.workshop;
import net.minecraft.*;
public final class CorrectedProfessionCommandIngress {
 public interface Mounted {}
 public static void head(class_3244 h,class_7472 p){}
 public static void tail(class_3244 h,class_7472 p){}
}""")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
        '-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(stub),str(request_stub),str(combat_stub),str(talent_stub),str(faction_stub),str(stock_stub),str(profession_stub),str(origin/'mixin'/'CorrectedGuardianPlainExecutorMixin.java'),str(src/'CorrectedGuardianPlainTransformCheck.java')],cwd=root,check=True,timeout=45)
    receipts={}
    for mode in ('exact','missing','extra-return','unmounted'):
        response=subprocess.check_output([java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(stage),cp)),
            'origins.nativeproof.CorrectedGuardianPlainTransformCheck',mode],cwd=root,text=True,timeout=45)
        lines=[line for line in response.splitlines() if line.startswith('PASS ')]
        if len(lines)!=1:raise ValueError('Missing corrected Guardian native class transform '+mode)
        receipts[mode]=lines[0]
    return {'correctedGuardianClassOfflineTransforms':receipts,'correctedGuardianClassDescriptorStubOnly':True,'correctedGuardianClassAuthenticatedAdmissionObserved':False,'correctedGuardianClassMounted':False}

def corrected_hud_transform_review(root,wildlife,out,test_cp,java):
    src=HERE.parents[2]/'equipment/native';stage=root/'corrected-hud-outbound-transform';stage.mkdir()
    for config in ('origins.corrected-hud-outbound.offline-test.mixins.json','origins.corrected-presentation-status.offline-test.mixins.json'):
        (stage/config).write_bytes((src/'offline'/config).read_bytes())
    hud=stage/'CorrectedHudPacketArbiter.java';hud.write_text("package origins.equipment; import net.minecraft.*; public final class CorrectedHudPacketArbiter { public interface Mounted{} public static void outbound(class_8609 h,class_2596<?> p){} }")
    status=stage/'CorrectedPresentationCompositionUnit.java';status.write_text("package origins.equipment; import net.minecraft.*; public final class CorrectedPresentationCompositionUnit { public interface StatusMounted{} public static void observe(class_3222 p,class_2856 q){} }")
    cp=os.pathsep.join(v for v in test_cp.split(os.pathsep) if v!=str(out))
    subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(stage),str(hud),str(status),str(src/'mixin/CorrectedHudOutboundMixin.java'),str(src/'mixin/CorrectedPresentationStatusMixin.java'),str(src/'offline/CorrectedHudOutboundTransformCheck.java'),str(src/'offline/CorrectedPresentationStatusTransformCheck.java')],cwd=root,check=True,timeout=45)
    command=[java,'-Xverify:all','-ea','-cp',os.pathsep.join((str(stage),cp))]
    evidence={}
    for name,klass,args in (('hudExact','CorrectedHudOutboundTransformCheck',['exact']),('hudUnmounted','CorrectedHudOutboundTransformCheck',['unmounted']),('packStatus','CorrectedPresentationStatusTransformCheck',[])):
        msg=subprocess.check_output([*command,klass,*args],cwd=root,text=True,timeout=40)
        lines=[x for x in msg.splitlines() if x.startswith('PASS ')];need_native=len(lines)==1
        if not need_native:raise ValueError('missing exact native HUD/status transform '+name)
        evidence[name]=lines[0]
    return evidence

def verify(mojang,loader,intermediary,fabric,cobblemon,loader_libs,java,include_root_bond=False,
           hunter_private_review_jar=None,retained_remap_review=None,lifecycle_archives=None,review_class_directory=None,canonical_catalog=None):
    if retained_remap_review is not None and hunter_private_review_jar is not None:
        raise ValueError("Retained compile-only reference cannot produce a staged transform jar")
    if hunter_private_review_jar is not None:
        if not include_root_bond or hunter_private_review_jar.name!=STAGED_HUNTER_FILENAME:
            raise ValueError('explicit --include-root-bond and labeled DO-NOT-INSTALL output required')
        if any(part.lower()=='mods' for p in (hunter_private_review_jar.absolute(),hunter_private_review_jar.resolve()) for part in p.parts):
            raise ValueError('cannot write Hunter candidate to a mods directory')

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
            modules+=('fabric-entity-events-v1','fabric-data-attachment-api-v1')
        fabric_modules=[]
        with ZipFile(paths['fabric']) as z:
            for name in modules:
                jar=root/(name+'.jar')
                jar.write_bytes(z.read('META-INF/jars/'+name+'-0.116.19.jar'))
                fabric_modules.append(jar)
        (root/'RemapOnly.java').write_text(REMAPPER)
        classpath=os.pathsep.join(map(str,sorted(libs.glob('*.jar'))))
        if retained_remap_review is None:
            subprocess.run([java,'-Dfabric.runtimeMappingNamespace=intermediary','-cp',
                os.pathsep.join((str(paths['loader']),str(paths['intermediary']),classpath)),'RemapOnly.java'],
                cwd=root,check=True,timeout=90,stdout=sys.stderr)
            runtime=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        else:
            runtime=Path(retained_remap_review).resolve(strict=True)
            if sha(runtime.read_bytes())!='0f3c3c3e480479030d330fb166f49516e7fd9957ab19e7ca090230abc666140f':
                raise ValueError("Unreviewed retained official remap; use fresh official derive")
            # Read-only compile against exact previously derived reviewed jar.
            # All official source/dependency checks above and bytecode checks stay mandatory.

        out=root/'compiled';out.mkdir()
        sources=list(HERE.glob('*.java'))
        sources+=list((HERE/'store').glob('*.java'))+list(HERE.parent.glob('Frostpine*.java'))
        sources+=[HERE.parent/'FabricFrostpineReel.java',*(HERE.parent/'psyduck').glob('*.java')]
        if include_root_bond:
            wildlife=HERE.parents[2]/'wildlife'
            sources+=sorted((wildlife/'native'/'frostpine_defense').glob('*.java'))
            sources+=sorted((wildlife/'native'/'frostpine_chingling').glob('*.java'))
            sources+=sorted((wildlife/'native'/'frostpine_cleffa').glob('*.java'))
            sources+=sorted((wildlife/'native'/'hushstone_abra').glob('*.java'))
            sources+=sorted((wildlife/'native'/'hangingwater_hoothoot').glob('*.java'))
            sources+=sorted((wildlife/'native'/'rushwater_pursuit').glob('*.java'))
            sources+=sorted((wildlife/'native'/'ember_refuge').glob('*.java'))
            sources+=sorted((wildlife/'native'/'snowcap_snom').glob('*.java'))
            sources+=sorted((wildlife/'native'/'psyduck_backswale').glob('*.java'))
            sources+=sorted((wildlife/'native'/'hunt_control').glob('*.java'))
            sources+=sorted((wildlife/'native'/'gustbreak').glob('*.java'))
            sources+=sorted((wildlife/'native'/'capture_throw').glob('*.java'))
            sources+=sorted((wildlife/'native'/'slatejaw_gible').glob('*.java'))
            sources+=sorted((wildlife/'native'/'cindervein_larvitar').glob('*.java'))
            sources+=sorted((wildlife/'native'/'reedglass_aron').glob('*.java'))
            sources+=sorted((wildlife/'native'/'whiteout_snorunt').glob('*.java'))
            sources+=sorted((wildlife/'native'/'ashford_ekans').glob('*.java'))
            sources+=sorted((wildlife/'native'/'moraine_starly').glob('*.java'))
            sources+=sorted((wildlife/'native'/'reedlock_weedle').glob('*.java'))
            sources+=sorted((wildlife/'native'/'leegrass_pidgey').glob('*.java'))
            sources+=sorted((wildlife/'native'/'splitweir_rattata').glob('*.java'))
            sources+=sorted((wildlife/'native'/'quarry_charmander').glob('*.java'))
            sources+=sorted((wildlife/'native'/'commercial_habitats').glob('*.java'))
            sources+=sorted((wildlife/'native'/'renewable_population').glob('*.java'))
            # Actual selected Guardian unit references released native typed prior sources;
            # the loadout table is generated from the exact canonical catalog/native registry.
            for dependency in [wildlife/'native'/'guardian_generated'/'GuardianLoadoutSpec.java',wildlife/'native'/'ReceiptAuthority.java',*sorted((wildlife/'native').glob('Guardian*.java')),*sorted((wildlife/'native').glob('Stage33*.java'))]:
                if dependency not in sources:sources.append(dependency)
            sources+=sorted((wildlife/'native'/'renewable_population'/'mixin').glob('*.java'))
            physical_workshops=HERE.parents[2]/'economy'/'native'/'workshop'
            sources += sorted(physical_workshops.glob('*.java'))
            sources += sorted((physical_workshops/'bridge').glob('*.java'))
            sources += sorted((physical_workshops/'mixin').glob('Capture*.java'))
            sources += sorted((physical_workshops.parent/'iceglass').glob('*.java'))
            sources += sorted((wildlife/'native'/'hunt_progression').glob('*.java'))
            sources += sorted((wildlife/'native'/'drop_grant').glob('Corrected*.java'))
            sources += sorted((wildlife/'native'/'dungeon_reward').glob('*.java'))
            sources+=sorted((wildlife/'native'/'capture_throw'/'mixin').glob('*.java'))
            sources+=sorted((wildlife/'native'/'signed_population').glob('*.java'))
            sources+=sorted((wildlife/'native'/'signed_population'/'mixin').glob('*.java'))
            sources += [wildlife/'native'/n for n in ('NativeCaptureInspection.java','NativeCaptureInspectionTest.java','NativeOwnedStorageWitness.java','NativeOwnedStorageWitnessTest.java','NativeCaptureArtifactFixture.java','PrivatePaidCaptureJournal.java','PrivatePaidCaptureJournalTest.java',
                        'PrivateCaptureAuditJournal.java','WildDropEndObserver.java','NativeBattleEndIngress.java','NativeBattleEndIngressTest.java','RetainedWildLossObservation.java','GuardianNativeObservableTest.java',
                        'RetainedWildLossObservationTest.java','SignedBergmiteEntitlementReceipt.java',
                        'SignedBergmiteEntitlementReceiptTest.java','SignedBergmiteReceiptSpool.java','SignedBergmiteReceiptSpoolTest.java')]
            sources+=sorted((wildlife/'native'/'l6_return').glob('*.java'))
            sources+=sorted((wildlife/'native'/'capstone_contacts').glob('*.java'))
            sources+=sorted((HERE.parents[2]/'encounters'/'native_pair').glob('*.java'))
            bonds=wildlife/'bond'
            eq=HERE.parents[2]/'equipment'/'native'
            sources += [eq/n for n in ('NativeEquipmentEvidence.java','NativeGearGenesisEvidence.java','NativeSignatureDebitEvidence.java','NativePilotSignatureDebits.java','NativePilotDebitWire.java','Stage33BasicVisualStackFactoryTest.java','Stage33CompleteVisualAuthorityTest.java','EquippedProfileFence.java','NativeEquippedBondProfile.java','EquippedProfileFenceTest.java','NativeReservedGuardianChest.java','NativeReservedGuardianChestTest.java','Stage33GearSlotProjection.java','Stage33GearSavedProjection.java','Stage33GearSlotProjectionTest.java','Stage33GearOperationReceipt.java','Stage33GearNativeWriter.java','Stage33GearOperationReceiptTest.java','Stage33GearCommand.java','Stage33GearCommandTest.java','Stage33GearOperationWire.java','Stage33GearOperationWireTest.java','Stage33GearCoordinator.java','Stage33GearCoordinatorTest.java','Stage33SignatureNativeFactory.java','Stage33SignatureNativeFactoryTest.java','Stage33BasicNativeGear.java','Stage33BasicVisualStackFactory.java','Stage33CompleteVisualAuthority.java','Stage33BasicNativeGearTest.java','Stage33GearCombatView.java','Stage33GearCombatViewTest.java','CorrectedGearRolePolicy.java','CorrectedGearRolePolicyTest.java','CorrectedGearScope.java','CorrectedGearTitle.java','CorrectedGearSlotProjection.java','CorrectedGearSavedProjection.java','CorrectedGearCombatView.java','CorrectedGearCombatViewTest.java','CorrectedGearAdmissionProof.java','CorrectedGearEquipAdmission.java','CorrectedGearEquipAdmissionTest.java','CorrectedGearAdmissionWireTest.java','CorrectedEquipmentInteractionGate.java','CorrectedEquipmentInteractionGateTest.java','CorrectedPhysicalGearCustodyGate.java','CorrectedPhysicalGearCustodyGateTest.java','CorrectedGearNativeWriter.java','CorrectedGearPlanProjection.java','CorrectedGearReceipt.java','CorrectedGearReceiptTest.java','Stage33CompleteSignatureVisualFactory.java','Stage33CompleteSignatureVisualFactoryTest.java','Stage33CompletePilotVisualDelivery.java','Stage33CompletePilotVisualDeliveryTest.java','Stage33BasicVisualIndex.java','Stage33BasicVisualIndexTest.java','Stage33BasicCraftProjection.java','Stage33BasicCraftProjectionTest.java','Stage33BasicCraftReceipt.java','Stage33BasicCraftRankProof.java','Stage33BasicCraftRankProofTest.java','Stage33BasicCraftWriter.java','Stage33BasicCraftReceiptTest.java')]
            sources+=sorted(p for p in eq.glob('Corrected*.java') if p not in sources)
            sources+=sorted((eq/'mixin').glob('*.java'))
            sources+=sorted((HERE.parents[2]/'qa'/'native'/'private_lifecycle').glob('*.java'))
            sources+=sorted((HERE.parents[2]/'qa'/'native'/'private_lifecycle'/'mixin').glob('*.java'))
            sources+=sorted((bonds/'root_policy').glob('*.java'))
            sources+=sorted((bonds/'root_policy'/'mixin').glob('*.java'))
            sources+=sorted((bonds/'native_damage').glob('*.java'))
            sources+=sorted((bonds/'native_damage'/'mixin').glob('*.java'))
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
            '-Xlint:all,-classfile','-source','21','-target','21','-cp',
            os.pathsep.join(map(str,(runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath))),
            '-d',str(out),*map(str,sorted(set(sources)))],cwd=root,check=True,timeout=60)
        if lifecycle_archives is not None:
            if not include_root_bond:raise ValueError("registered ingress requires actual full typed source closure")
            scope=HERE.parents[2]/'qa'/'native'/'private_lifecycle'
            native_auth=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(runtime),'net.minecraft.class_3248$1'],text=True,timeout=20)
            for token in ('MinecraftSessionService.hasJoinedServer','MinecraftServer.method_3724:()Z','multiplayer.disconnect.unverified_username','multiplayer.disconnect.authservers_down'):
                if token not in native_auth:raise ValueError('native authentication path drift '+token)
            typed=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.qa.lifecycle.FabricPrivateLifecycle'],text=True,timeout=20)
            for token in ('currentCandidateOnly','CurrentRehearsalAdmission.verified','BooleanSupplier.getAsBoolean','method_10771','method_14587','method_14569','method_43500'):
                if token not in typed:raise ValueError('current native custody ABI drift '+token)
            for token in ('Event.register','onInitialize','setAccessible:','executeCommand'):
                if token in typed:raise ValueError('unexpected activation '+token)
            cp=os.pathsep.join(map(str,(out,runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath)))
            tests=[('CurrentRehearsalAdmissionTest',None),('FabricCurrentLifecycleClosedTest','current'),('FabricCurrentCombatLifecycleClosedTest',None),
                ('CurrentCombatCallbackFenceTest',None),('ExpandedRehearsalAdmissionTest',None),('FabricExpandedCombatLifecycleClosedTest','expanded'),
                ('SuccessorRehearsalAdmissionTest',None),('FabricSuccessorCombatLifecycleClosedTest','successor'),
                ('RegionalStagedRehearsalAdmissionTest',None),('FabricRegionalCombatLifecycleClosedTest','regional'),
                ('FabricHuntProgressionSnapshotTest',None),('LateCommercialRehearsalAdmissionTest','late'),('LateNativePackInventoryTest','late'),
                ('LateCommercialOperatorAuthorityTest',None),('LateNativeLifecycleRegistrationTest',None),('LateWorkshopScopeTest','workshop'),('NativePlainExecutorWitnessTest',None)]
            reports=[]
            for name,kind in tests:
                path=lifecycle_archives.get(kind) if kind else None
                args=[str(Path(path).resolve())] if path is not None else []
                reports.append(subprocess.check_output([java,'-ea','-cp',cp,'origins.qa.lifecycle.'+name,*args],cwd=root,text=True,timeout=30).strip())
            # These proofs used to be compiled by a loader-only javac command. The
            # current bound observer now requires the actual Icewash native start
            # class, and the reactive fixture directly instantiates Cobblemon.
            # Execute both on this exact typed closure, with no server.
            retained=subprocess.check_output([java,'-ea','-cp',str(out),
                'origins.nativeproof.RetainedWildLossObservationTest'],cwd=root,text=True,timeout=20).strip()
            reactive=subprocess.check_output([java,'-ea','-cp',cp,
                'origins.nativeproof.GuardianNativeObservableTest'],cwd=root,text=True,timeout=20).strip()
            if (retained!='Retained wild loss controls passed; no runtime or native client.'
                or reactive!='Pinned native observable self-unsubscribe preserves peer delivery; no game event fired.'):
                raise ValueError('Exact native guardian/retained-wild fixture missing')
            return {'schema':'origins/current-lifecycle-compile/1','archive':sha(Path(lifecycle_archives['current']).read_bytes()),
                'derivedReference':sha(runtime.read_bytes()),'source':{p.name:sha(p.read_bytes()) for p in sorted(scope.glob('*.java'))},
                'typedCompiled':True,'fullTypedClosure':True,'tests':reports,'nativeRetainedWildLossTest':retained,
                'nativeGuardianReactiveTest':reactive,'currentAuthorityProvided':False,'serverStarted':False,
                'authenticatedClientObserved':False,'callbackRegistered':False,'expandedArchiveChecked':lifecycle_archives.get('expanded') is not None,
                'successorArchiveChecked':lifecycle_archives.get('successor') is not None,'regionalArchiveChecked':lifecycle_archives.get('regional') is not None,
                'lateCommercialArchiveChecked':lifecycle_archives.get('late') is not None,'lateWorkshopArchiveChecked':lifecycle_archives.get('workshop') is not None}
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
        paid_fishing_entity_fixture=subprocess.check_output([java,'-Xmx320m','-XX:+UseSerialGC','-ea','-cp',
            os.pathsep.join(map(str,(out,runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath))),
            'origins.fishing.Stage33FishingEntityReadbackTest'],cwd=root,text=True,timeout=60).strip()
        if 'PASS native RegionFile exact detached entity and Pokémon NBT' not in paid_fishing_entity_fixture:raise ValueError('missing exact detached native Fishing entity-save proof')
        frostpine={'stage33FishingEntityReadback':paid_fishing_entity_fixture}
        if include_root_bond:
            name='origins.frostpine.defense.FrostpineNativeWarning'
            bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),name],text=True,timeout=20)
            for token in ('ALLOW_DAMAGE','AFTER_DAMAGE','AFTER_DEATH','ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING',
                          'END_SERVER_TICK','class_8111.field_42320','method_5526','method_5529','method_6032',
                          'method_45163','method_51466','method_14587','isLoopbackAddress','getOwnerUUID',
                          'isUncatchable','getBattleId','method_6057','method_7353','FrostpineDefenseState.endTick',
                          'method_12123','method_8320','legacyWarningActive'):
                if token not in bytecode:raise ValueError('Missing Frostpine native warning witness: '+token)
            if bytecode.count('Event.register:')!=7 or any(x in bytecode for x in ('onInitialize',
                'ServerPlayConnectionEvents.JOIN','executeCommand','method_5643','setTarget','setVelocity','teleport',
                'createEntity','startBattle','giveItem')):
                raise ValueError('Frostpine private warning must not alter damage, target, travel, spawn or loot')
            frostpine_cp=os.pathsep.join(map(str,(out,runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath)))
            access=wildlife/'native'/'frostpine_defense'/'offline'/'FrostpineOfflineAccess.java'
            widened=root/'frostpine-cobblemon-access-only.jar'
            exact_access=subprocess.check_output([java,'-cp',frostpine_cp,str(access),str(runtime),
                str(paths['cobblemon']),str(widened)],cwd=root,text=True,timeout=30).strip()
            frostpine_cp=os.pathsep.join((str(widened),frostpine_cp))
            frostpine={'frostpineDefenseOnlyCompile':True,'frostpineCallbacksRegistered':False,
                'frostpineExactReleaseAccess':exact_access,
                'frostpineNativeWarningShown':False,
                'frostpineWarningClassSha256':sha((out/'origins/frostpine/defense/FrostpineNativeWarning.class').read_bytes()),
                'frostpineDefenseTests':[subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.frostpine.defense.'+fixture],cwd=root,text=True,timeout=15).strip()
                    for fixture in ('FrostpineDefenseStateTest','FrostpineNativeWarningClosedTest')]}
        rushwater={}
        if include_root_bond:
            name='origins.rushwater.pursuit.RushwaterNativePursuit'
            native=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),name],text=True,timeout=20)
            for token in ('START_WORLD_TICK','END_SERVER_TICK','DISCONNECT','ENTITY_UNLOAD','AFTER_DEATH','SERVER_STOPPING','SERVER_STOPPED',
                          'OmniPathNavigation.method_6334','OmniPathNavigation.method_6340',
                          'OmniPathNavigation.method_6345','method_6357','method_6355','class_7.field_12',
                          'method_12123','method_8320','method_8333','method_45163','method_51466','method_14587',
                          'getOwnerUUID','isUncatchable','getBattleId','method_6057','PrivateEncounter.current','method_5968','beforeMovement','keepBeforeMovement'):
                if token not in native:raise ValueError('Missing Rushwater native pursuit boundary: '+token)
            if native.count('Event.register:')!=7 or any(x in native for x in ('onInitialize',
                'ServerPlayConnectionEvents.JOIN','executeCommand','method_5643','method_5980','method_6335',
                'method_6348','setTarget','setVelocity','teleport','createEntity','startBattle','giveItem')):
                raise ValueError('Rushwater pursuit must not target, damage, teleport, force battle or grant loot')
            def rushwater_disassemble(jar,klass,option):
                return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',option,
                    '-classpath',str(jar),klass],text=True,timeout=20)
            fabric_world=rushwater_disassemble(root/'fabric-lifecycle-events-v1.jar',
                'net.fabricmc.fabric.mixin.event.lifecycle.ServerWorldMixin','-v')
            start_world=fabric_world.split('  private void startWorldTick(',1)[1].split('  private void endWorldTick(',1)[0]
            for token in ('ServerTickEvents.START_WORLD_TICK','method=["tick"]','inBlockTick:Z',
                          'opcode=181','ordinal=0','At$Shift;.AFTER'):
                if token not in start_world:raise ValueError('Rushwater Fabric world tick ordering missing: '+token)
            native_world=rushwater_disassemble(runtime,'net.minecraft.class_3218','-s')
            world_tick=native_world.split('  public void method_18765(java.util.function.BooleanSupplier);',1)[1].split('\n  private ',1)[0]
            first_block_store=next(line for line in world_tick.splitlines() if 'putfield' in line and 'field_13953:Z' in line)
            entity_iteration=next(line for line in world_tick.splitlines() if 'class_5574.method_31791:' in line)
            if world_tick.index(first_block_store)>=world_tick.index(entity_iteration):
                raise ValueError('Rushwater world guard no longer runs before native entity iteration')
            rushwater={'rushwaterPursuitClassSha256':sha((out/'origins/rushwater/pursuit/RushwaterNativePursuit.class').read_bytes()),
                'rushwaterFabricStartBeforeEntityIteration':True,'rushwaterPursuitCallbacksRegistered':False,'rushwaterNativePursuitMoved':False,
                'rushwaterPursuitTests':[subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.rushwater.pursuit.'+fixture],cwd=root,text=True,timeout=15).strip()
                    for fixture in ('RushwaterTerritoryTest','RushwaterNativePursuitClosedTest')]}
            melee_name='origins.rushwater.pursuit.RushwaterNativeMelee'
            melee=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),melee_name],text=True,timeout=20)
            for token in ('method_48812','method_5643','class_8111.field_42360','method_5526','method_5529',
                          'securePlayer','exactBankLoaded','beginEffect','PrivateHost.current','method_8510',
                          'method_6057','method_5968','method_8333','RushwaterBoundOriginal.matches','RushwaterContactWindow.consume'):
                if token not in melee:raise ValueError('Missing exact Rushwater melee seam: '+token)
            if melee.count('method_5643:')!=1 or any(x in melee for x in (
                    'Event.register:','onInitialize','method_5980','startBattle','executeCommand','setVelocity',
                    'teleport','giveItem','createEntity','setHealth','method_6334')):
                raise ValueError('Rushwater melee has an unexpected registration, damage or side-effect writer')
            sources_api=rushwater_disassemble(runtime,'net.minecraft.class_8109','-s')
            if 'class_8111.field_42360' not in sources_api.split(' method_48812(',1)[1].split('\n  public ',1)[0]:
                raise ValueError('Pinned Rushwater melee no longer has the stock mob attack source')
            types_api=rushwater_disassemble(runtime,'net.minecraft.class_8111','-s')
            registry_static=types_api.rsplit('  static {};',1)[1].splitlines()
            mob_attack_store=next(i for i,line in enumerate(registry_static)
                if 'putstatic' in line and 'Field field_42360:' in line)
            if not any(line.strip().endswith('// String mob_attack') for line in registry_static[mob_attack_store-3:mob_attack_store]):
                raise ValueError('Pinned Rushwater attack-source registry ID drift')
            rushwater.update({'rushwaterMeleeClassSha256':sha((out/'origins/rushwater/pursuit/RushwaterNativeMelee.class').read_bytes()),
                'rushwaterMeleeHasApprovedHost':False,'rushwaterNativeMeleeExecuted':False,
                'rushwaterMeleeTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.rushwater.pursuit.RushwaterContactWindowTest'],cwd=root,text=True,timeout=15).strip()})
            capture_pkg='origins.nativeproof.capturethrow.'
            capture_mixin=rushwater_disassemble(out,capture_pkg+'mixin.CaptureThrowWitnessMixin','-v')
            for token in ('throwPokeBall','method_8649','method_57008','CaptureThrowWitness.launched',
                          'CaptureThrowWitness.debited','require=1','expect=1','allow=1'):
                if token not in capture_mixin:raise ValueError('Missing capture throw mixin seam '+token)
            capture_hook=rushwater_disassemble(out,capture_pkg+'CaptureThrowWitness','-v')
            for token in ('method_14256','method_12065','shakeBall$lambda$0','method_7913','method_14190',
                          'method_24921','method_7947','method_51466','getByteCodeIndex','oneDebit'):
                if token not in capture_hook:raise ValueError('Missing exact capture throw boundary '+token)
            if any(token in capture_hook for token in ('Event.register:','method_8649:','method_57008:','giveItem:','executeCommand')):
                raise ValueError('Capture proof cannot register callbacks or perform a game write')
            sites=(
                (runtime,'net.minecraft.class_3244','method_12065(net.minecraft.class_2886);',141,'class_3225.method_14256'),
                (runtime,'net.minecraft.class_3225','method_14256(net.minecraft.class_3222,',49,'class_1799.method_7913'),
                (runtime,'net.minecraft.class_1799','method_7913(net.minecraft.class_1937,',7,'class_1792.method_7836'),
                (paths['cobblemon'],'com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity','shakeBall$lambda$0(',263,'EventObservable.emit'),
            )
            for jar,klass,heading,offset,operand in sites:
                disassembled=rushwater_disassemble(jar,klass,'-s').split(heading,1)[1].split('\n\n',1)[0]
                if not any(line.strip().startswith(f'{offset}:') and operand in line for line in disassembled.splitlines()):
                    raise ValueError('Capture exact native upstream path changed: '+heading)
            (root/'origins.capture-throw.offline-test.mixins.json').write_text(json.dumps({'required':True,
                'minVersion':'0.8.7','package':'origins.nativeproof.capturethrow.mixin','compatibilityLevel':'JAVA_21',
                'mixins':['CaptureThrowWitnessMixin'],'injectors':{'defaultRequire':1}}))
            capture_cp=os.pathsep.join((str(root),frostpine_cp))
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile',
                '-source','21','-target','21','-cp',capture_cp,'-d',str(root),
                str(wildlife/'native'/'capture_throw'/'offline'/'CaptureThrowTransformCheck.java')],cwd=root,check=True,timeout=30)
            transformed={}
            for scenario in ('exact','missing-launch','missing-debit','duplicate-launch','duplicate-debit'):
                found=subprocess.check_output([java,'-ea','-cp',capture_cp,'CaptureThrowTransformCheck',scenario,
                    str(root/'capture-throw-transformed.class')],cwd=root,text=True,timeout=45).strip().splitlines()
                marker=('exact capture throw Mixin preserved ' if scenario=='exact' else 'required capture throw Mixin refused '+scenario)
                lines=[line for line in found if line.startswith(marker)]
                if len(lines)!=1:raise ValueError('Capture verified transform marker missing: '+scenario)
                transformed[scenario]=lines[0]
            rushwater.update({'typedPrivateCaptureThrowSha256':sha((out/'origins/nativeproof/capturethrow/CaptureThrowWitness.class').read_bytes()),
                'typedPrivateCaptureThrowMixinSha256':sha((out/'origins/nativeproof/capturethrow/mixin/CaptureThrowWitnessMixin.class').read_bytes()),
                'nativeCaptureThrowOff':True,'nativeCaptureThrowObserved':False,
                'captureThrowOfflineTransforms':transformed,
                'captureThrowTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,capture_pkg+'CaptureThrowWitnessTest'],
                    cwd=root,text=True,timeout=15).strip()})
            gible='origins.slatejaw.gible.SlatejawNativeGibleLunge'
            gible_help=rushwater_disassemble(out,gible,'-s')
            for token in ('PlayerLookup.tracking','PlayPosableAnimationPacket.sendToPlayer','OmniPathNavigation.method_6334',
                          'OmniPathNavigation.method_6340','class_7.field_12','method_6057','method_8333','method_14190',
                          'HuntControlSlots.beginEffect','beforeWorldMovement','endWorldTick','getStoreCoordinates','isUncatchable'):
                if token not in gible_help:raise ValueError('Missing Slatejaw exact native world boundary '+token)
            if any(token in gible_help for token in ('Event.register:','method_5980','method_5643','startBattle','setVelocity',
                'executeCommand','giveItem','createEntity','teleport','method_6335')):
                raise ValueError('Slatejaw Gible accidentally registers or mutates combat, terrain or player')
            rushwater.update({'slatejawGibleClassSha256':sha((out/'origins/slatejaw/gible/SlatejawNativeGibleLunge.class').read_bytes()),
                'slatejawGibleMounted':False,'slatejawGibleMotionObserved':False,
                'slatejawGibleTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.slatejaw.gible.SlatejawLungeWindowTest'],cwd=root,text=True,timeout=20).strip()})
            dust='origins.cindervein.larvitar.CinderveinNativeLarvitarDust'
            dust_abi=rushwater_disassemble(out,dust,'-s')
            for token in ('ALLOW_DAMAGE','AFTER_DAMAGE','END_WORLD_TICK','method_5526','method_5529','method_6032',
                          'LarvitarDustWindow.before','LarvitarDustWindow.after','PlayerLookup.tracking',
                          'method_14364','class_2767','pokemon.larvitar.cry','method_37222','method_6059','class_1294.field_5909','method_6112','NativeWildStatusReceipt.exact',
                          'ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING','method_51466'):
                if token not in dust_abi:raise ValueError('Missing Cindervein exact native defense boundary '+token)
            if dust_abi.count('Event.register:')!=7 or dust_abi.count('method_37222:')!=1 or any(token in dust_abi for token in (
                'onInitialize','ServerPlayConnectionEvents.JOIN','method_5643','method_5980','method_6334','setVelocity',
                'teleport','executeCommand','giveItem','createEntity','startBattle','method_6016','method_6060')):
                raise ValueError('Cindervein dust introduced an extra gameplay or startup writer')
            effects=rushwater_disassemble(runtime,'net.minecraft.class_1294','-s').rsplit('  static {};',1)[1].splitlines()
            slow=next(i for i,line in enumerate(effects) if 'putstatic' in line and 'Field field_5909:' in line)
            previous=max(i for i,line in enumerate(effects[:slow]) if 'putstatic' in line)
            if not any(line.strip().endswith('// String slowness') for line in effects[previous+1:slow]):
                raise ValueError('Cindervein exact native Slowness registry identity changed')
            rushwater.update({'cinderveinLarvitarClassSha256':sha((out/'origins/cindervein/larvitar/CinderveinNativeLarvitarDust.class').read_bytes()),
                'cinderveinLarvitarMounted':False,'cinderveinLarvitarNativeStatusObserved':False,
                'cinderveinLarvitarTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.cindervein.larvitar.LarvitarDustWindowTest'],cwd=root,text=True,timeout=20).strip()})
            shell='origins.reedglass.aron.ReedglassNativeAronShell'
            shell_abi=rushwater_disassemble(out,shell,'-s')
            for token in ('ALLOW_DAMAGE','AFTER_DAMAGE','END_WORLD_TICK','method_5526','method_5529','method_6032',
                          'AronShellWindow.before','AronShellWindow.after','PlayerLookup.tracking',
                          'method_14364','class_2767','pokemon.aron.cry','method_37222','method_6059','class_1294.field_5907',
                          'method_6112','NativeWildStatusReceipt.exact','ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING','method_51466'):
                if token not in shell_abi:raise ValueError('Missing Reedglass exact native shell boundary '+token)
            if shell_abi.count('Event.register:')!=7 or shell_abi.count('method_37222:')!=1 or any(token in shell_abi for token in (
                'onInitialize','ServerPlayConnectionEvents.JOIN','method_5643','method_5980','method_6334','setVelocity',
                'teleport','executeCommand','giveItem','createEntity','startBattle','method_6016','method_6060')):
                raise ValueError('Reedglass shell introduced an extra gameplay or startup writer')
            resistance=next(i for i,line in enumerate(effects) if 'putstatic' in line and 'Field field_5907:' in line)
            previous=max(i for i,line in enumerate(effects[:resistance]) if 'putstatic' in line)
            if not any(line.strip().endswith('// String resistance') for line in effects[previous+1:resistance]):
                raise ValueError('Reedglass exact native Resistance registry identity changed')
            rushwater.update({'reedglassAronClassSha256':sha((out/'origins/reedglass/aron/ReedglassNativeAronShell.class').read_bytes()),
                'reedglassAronMounted':False,'reedglassAronNativeStatusObserved':False,
                'reedglassAronTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.reedglass.aron.AronShellWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'reedglassAronClosedTest':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.reedglass.aron.ReedglassNativeAronShellClosedTest'],cwd=root,text=True,timeout=20).strip()})

            frost='origins.whiteout.snorunt.WhiteoutNativeSnoruntFrost'
            frost_abi=rushwater_disassemble(out,frost,'-s')
            for token in ('ALLOW_DAMAGE','AFTER_DEATH','END_WORLD_TICK','SnoruntFrostWindow.worldTick',
                          'PlayerLookup.tracking','method_18456','method_14364','class_2767','pokemon.snorunt.cry',
                          'method_37222','method_6059','class_1294.field_5911','method_6112','NativeWildStatusReceipt.exact',
                          'ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING','method_51466'):
                if token not in frost_abi:raise ValueError('Missing Whiteout exact native frost boundary '+token)
            if frost_abi.count('Event.register:')!=6 or frost_abi.count('method_37222:')!=1 or any(token in frost_abi for token in (
                'onInitialize','ServerPlayConnectionEvents.JOIN','method_5643','method_5980','method_6334','setVelocity',
                'teleport','executeCommand','giveItem','createEntity','startBattle','method_6016','method_6060')):
                raise ValueError('Whiteout frost introduced an extra gameplay or startup writer')
            weakness=next(i for i,line in enumerate(effects) if 'putstatic' in line and 'Field field_5911:' in line)
            previous=max(i for i,line in enumerate(effects[:weakness]) if 'putstatic' in line)
            if not any(line.strip().endswith('// String weakness') for line in effects[previous+1:weakness]):
                raise ValueError('Whiteout exact native Weakness registry identity changed')
            rushwater.update({'whiteoutSnoruntClassSha256':sha((out/'origins/whiteout/snorunt/WhiteoutNativeSnoruntFrost.class').read_bytes()),
                'whiteoutSnoruntMounted':False,'whiteoutSnoruntNativeStatusObserved':False,
                'whiteoutSnoruntTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.whiteout.snorunt.SnoruntFrostWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'whiteoutSnoruntClosedTest':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.whiteout.snorunt.WhiteoutNativeSnoruntFrostClosedTest'],cwd=root,text=True,timeout=20).strip()})

            coil='origins.ashford.ekans.AshfordNativeEkansCoil'
            coil_abi=rushwater_disassemble(out,coil,'-s')
            for token in ('ALLOW_DAMAGE','AFTER_DAMAGE','END_WORLD_TICK','method_5526','method_5529','method_6032',
                          'EkansCoilWindow.before','EkansCoilWindow.after','PlayerLookup.tracking','method_18456',
                          'method_14364','class_2767','pokemon.ekans.cry','method_37222','method_6059','class_1294.field_5899',
                          'method_6112','NativeWildStatusReceipt.exact','ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING','method_51466'):
                if token not in coil_abi:raise ValueError('Missing Ashford exact native coil boundary '+token)
            if coil_abi.count('Event.register:')!=7 or coil_abi.count('method_37222:')!=1 or any(token in coil_abi for token in (
                'onInitialize','ServerPlayConnectionEvents.JOIN','method_5643','method_5980','method_6334','setVelocity',
                'teleport','executeCommand','giveItem','createEntity','startBattle','method_6016','method_6060')):
                raise ValueError('Ashford coil introduced an extra gameplay or startup writer')
            venom=next(i for i,line in enumerate(effects) if 'putstatic' in line and 'Field field_5899:' in line)
            previous=max(i for i,line in enumerate(effects[:venom]) if 'putstatic' in line)
            if not any(line.strip().endswith('// String poison') for line in effects[previous+1:venom]):
                raise ValueError('Ashford exact native Poison registry identity changed')
            rushwater.update({'ashfordEkansClassSha256':sha((out/'origins/ashford/ekans/AshfordNativeEkansCoil.class').read_bytes()),
                'ashfordEkansMounted':False,'ashfordEkansNativeStatusObserved':False,
                'ashfordEkansTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.ashford.ekans.EkansCoilWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'ashfordEkansHabitatTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.ashford.ekans.EkansCoilHabitatTest'],cwd=root,text=True,timeout=20).strip(),
                'ashfordEkansClosedTest':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.ashford.ekans.AshfordNativeEkansCoilClosedTest'],cwd=root,text=True,timeout=20).strip()})

            status_abi=rushwater_disassemble(out,'origins.hunt.control.NativeWildStatusReceipt','-s')
            if 'method_5584:' not in status_abi or 'method_5578:' not in status_abi or status_abi.index('method_5584:')>status_abi.index('method_5578:'):
                raise ValueError('Wildlife native status duration/amplifier ABI order changed')
            rushwater['wildlifeStatusReadbackTests']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                'origins.hunt.control.NativeWildStatusReceiptTest'],cwd=root,text=True,timeout=20).strip()
            weedle='origins.reedlock.weedle.ReedlockNativeWeedleThread'
            weedle_abi=rushwater_disassemble(out,weedle,'-s')
            for token in ('method_37222','method_6059','method_6112','NativeWildStatusReceipt.exact','pokemon.weedle.cry',
                          'HuntControlSlots.beginEffect','HuntControlSlots.endEffect','method_24828'):
                if token not in weedle_abi:raise ValueError('Missing exact Weedle boundary '+token)
            if weedle_abi.count('method_37222:')!=1 or any(t in weedle_abi for t in ('onInitialize','method_5643','giveItem','startBattle','method_6016')):
                raise ValueError('Weedle added an unexpected effect writer')
            rushwater.update({'reedlockWeedleClassSha256':sha((out/'origins/reedlock/weedle/ReedlockNativeWeedleThread.class').read_bytes()),
                'reedlockWeedleTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.reedlock.weedle.WeedleThreadWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'reedlockWeedleFinalMapClosed':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.reedlock.weedle.WeedleFinalMapClosedTest'],cwd=root,text=True,timeout=20).strip(),
                'reedlockWeedleMounted':False,'reedlockWeedleNativeStatusObserved':False})
            startle='origins.moraine.starly.MoraineNativeStarlyStartle'
            startle_abi=rushwater_disassemble(out,startle,'-s')
            for token in ('START_WORLD_TICK','END_WORLD_TICK','DISCONNECT','ENTITY_UNLOAD','AFTER_DEATH','SERVER_STOPPING',
                          'StarlyStartleWindow.tick','method_5715','PlayerLookup.tracking','method_14364','pokemon.starly.cry',
                          'method_6334','method_6340','method_6345','class_7.field_12','method_24828','method_8333',
                          'HuntControlSlots.beginEffect','HuntControlSlots.endEffect','method_51466'):
                if token not in startle_abi:raise ValueError('Missing Moraine exact native Starly startle boundary '+token)
            if startle_abi.count('Event.register:')!=6 or startle_abi.count('method_6334:')!=1 or startle_abi.count('method_6340:')!=1 or startle_abi.count('method_14364:')!=1 or any(token in startle_abi for token in (
                'onInitialize','ServerPlayConnectionEvents.JOIN','method_5643','method_5980','setVelocity','method_37222',
                'teleport','executeCommand','giveItem','createEntity','startBattle','method_6016','method_6060')):
                raise ValueError('Moraine startle added unexpected combat, movement or startup writer')
            rushwater.update({'moraineStarlyClassSha256':sha((out/'origins/moraine/starly/MoraineNativeStarlyStartle.class').read_bytes()),
                'moraineStarlyMounted':False,'moraineStarlyNativeMovementObserved':False,
                'moraineStarlyTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.moraine.starly.StarlyStartleWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'moraineStarlyClosedTest':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.moraine.starly.MoraineNativeStarlyStartleClosedTest'],cwd=root,text=True,timeout=20).strip()})

        ember={}
        if include_root_bond:
            name='origins.ember.refuge.EmberNumelNativeRefuge'
            bite=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),name],text=True,timeout=20)
            for token in ('ALLOW_DAMAGE','AFTER_DAMAGE','END_SERVER_TICK','DISCONNECT','ENTITY_UNLOAD',
                          'AFTER_DEATH','SERVER_STOPPING','SERVER_STOPPED','class_8111.field_42320','method_5526','method_5529',
                          'method_6032','method_5951','method_5968','OmniPathNavigation.method_6334',
                          'OmniPathNavigation.method_6340','OmniPathNavigation.method_6345','method_8320',
                          'method_12123','method_8333','method_45163','method_51466','PrivateEncounter.current',
                          'getOwnerUUID','isUncatchable','getBattleId','NumelRefugeDecision.goesAway'):
                if token not in bite:raise ValueError('Missing Ember native defensive boundary: '+token)
            if bite.count('Event.register:')!=8 or any(x in bite for x in ('onInitialize',
                'ServerPlayConnectionEvents.JOIN','executeCommand','method_5643','method_5980','method_6335',
                'method_6348','setTarget','setVelocity','teleport','createEntity','startBattle','giveItem','PokemonEntity.cry')):
                raise ValueError('Ember defensive refuge cannot alter damage, target, teleport, battle, spawn, or broadcast')
            ember={'emberRefugeClassSha256':sha((out/'origins/ember/refuge/EmberNumelNativeRefuge.class').read_bytes()),
                'emberRefugeCallbacksRegistered':False,'emberRefugeNativeMovementObserved':False,
                'emberRefugeTests':[subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.ember.refuge.'+fixture],cwd=root,text=True,timeout=15).strip()
                    for fixture in ('NumelRefugeDecisionTest','EmberNumelNativeRefugeClosedTest')]}
        snowcap={}
        if include_root_bond:
            name='origins.snowcap.snom.SnowcapNativeSnomRest'
            idle=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),name],text=True,timeout=20)
            for token in ('END_SERVER_TICK','DISCONNECT','ENTITY_UNLOAD','AFTER_DEATH','SERVER_STOPPING',
                          'PoseType.SLEEP','Statuses.SLEEP','POKEMON_SLEEPING_ACTIVITY','POKEMON_SLEEPING',
                          'WakeUpTask.create','method_18922','method_8510','getStoreCoordinates','getBattleId',
                          'method_5624','method_5715','method_24828','method_6057','method_8320','method_12123',
                          'method_45163','method_51466','PrivateEncounter.current'):
                if token not in idle:raise ValueError('Missing Snowcap native passive rest boundary: '+token)
            if idle.count('Event.register:')!=5 or any(x in idle for x in ('onInitialize','ServerPlayConnectionEvents.JOIN',
                'executeCommand','method_5643','method_5980','setTarget','setVelocity','teleport',
                'createEntity','startBattle','giveItem','setStatus','method_18878','method_24531','GoToSleepTask','PokemonEntity.cry')):
                raise ValueError('Snowcap only calls existing native wake-up, not arbitrary status/AI writes')
            wake=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(paths['cobblemon']),
                'com.cobblemon.mod.common.entity.pokemon.ai.tasks.WakeUpTask'],text=True,timeout=20)
            for token in ('Statuses.SLEEP','PartyStore','Pokemon.setStatus','POKEMON_SLEEPING',
                          'method_18875','method_24536'):
                if token not in wake:raise ValueError('Exact Cobblemon native wake task changed: '+token)
            snowcap={'snowcapNativeRestClassSha256':sha((out/'origins/snowcap/snom/SnowcapNativeSnomRest.class').read_bytes()),
                'snowcapCallbacksRegistered':False,'snowcapNativeWakeObserved':False,
                'snowcapRestTests':[subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.snowcap.snom.'+fixture],cwd=root,text=True,timeout=15).strip()
                    for fixture in ('SnowcapRestResponseTest','SnowcapNativeSnomRestClosedTest')]}
        hunt_control={}
        if include_root_bond:
            for controller in ('origins.frostpine.defense.FrostpineNativeWarning',
                               'origins.rushwater.pursuit.RushwaterNativePursuit',
                               'origins.ember.refuge.EmberNumelNativeRefuge',
                               'origins.snowcap.snom.SnowcapNativeSnomRest'):
                binding=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                    '-classpath',str(out),controller],text=True,timeout=20)
                for token in ('HuntControlSlots.reserve','HuntControlSlots.markClosing','HuntControlSlots.finishRelease',
                              'HuntControlSlots.beginEffect','HuntControlSlots.endEffect','HuntControlSlots.current'):
                    if token not in binding:raise ValueError('Missing shared native hunt occupancy '+controller+': '+token)
            hunt_control={'typedSharedHuntControlSha256':sha((out/'origins/hunt/control/HuntControlSlots.class').read_bytes()),
                'sharedHuntControlLiveCallbacksDispatched':False,
                'leegrassPidgeyAlertOffline':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.leegrass.pidgey.PidgeyAlertWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'leegrassPidgeyQuietReturnOffline':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.leegrass.pidgey.PidgeyQuietReturnTest'],cwd=root,text=True,timeout=20).strip(),
                'leegrassPidgeyMounted':False,
                'splitWeirRattataEscapeOffline':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.splitweir.rattata.RattataWoundEscapeTest'],cwd=root,text=True,timeout=20).strip(),
                'splitWeirRattataNativeObserved':False,
                'quarryCharmanderHeatOffline':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.quarry.charmander.CharmanderHeatWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'quarryCharmanderNativeObserved':False,
                'sharedHuntControlTests':subprocess.check_output([java,'-ea','-cp',str(out),
                    'origins.hunt.control.HuntControlSlotsTest'],cwd=root,text=True,timeout=15).strip(),
                'sharedHuntReturnTests':subprocess.check_output([java,'-ea','-cp',str(out),
                    'origins.hunt.control.HuntControlReturnWindowTest'],cwd=root,text=True,timeout=15).strip()}
        gustbreak={}
        if include_root_bond:
            names=('GustbreakNativeManagedLookup','GustbreakPopulationJournal')
            join,journal=[subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.gustbreak.'+name],text=True,timeout=20) for name in names]
            for token in ('RetainedWorld.current','GustbreakPopulationJournal.boundIdentity','GustbreakManagedJoin.matches',
                          'method_8510','method_14190','method_12123','method_8320','PokemonSpecies.getByIdentifier',
                          'getUuid','getOriginalTrainerType','getStoreCoordinates','getBattleId','method_43500'):
                if token not in join:raise ValueError('Missing exact Gustbreak managed identity boundary: '+token)
            for token in ('Event.register','onInitialize','NativeHunterDamageIngress','method_5643','createEntity',
                          'startBattle','method_5980','giveItem','FileChannel','GustbreakPopulationJournal.pending:',
                          'GustbreakPopulationJournal.bound:','GustbreakPopulationJournal.ended'):
                if token in join:raise ValueError('Gustbreak managed identity join must be read only: '+token)
            for token in ('queryPending','GustbreakPopulationJournal.pendingIdentity','GustbreakPendingJoin.matches',
                          'GustbreakNativeInsertion$PositiveAdd.read'):
                if token not in join:raise ValueError('Missing exact P quarantine diagnostic: '+token)
            for name in ('boundIdentity','pendingIdentity'):
                view=journal.split(' '+name+'(',1)[1].split('\n\n',1)[0]
                if any(x in view for x in ('append','FileChannel','transition','record:')):
                    raise ValueError('Gustbreak journal row views must not perform disk operations')
            gustbreak={'gustbreakNativeManagedLinkSha256':sha((out/'origins/gustbreak/GustbreakNativeManagedLookup.class').read_bytes()),
                'gustbreakLiveEntityJoinObserved':False,'gustbreakEncounterOwnerProvisioned':False,'gustbreakPendingRepairPerformed':False,
                'gustbreakNativePendingMatchObserved':False,
                'gustbreakManagedLinkTests':[subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.gustbreak.'+fixture],cwd=root,text=True,timeout=25).strip() for fixture in
                    ('GustbreakPopulationTest','GustbreakPopulationJournalTest','GustbreakManagedJoinTest',
                     'GustbreakNativeManagedLookupClosedTest','GustbreakPendingJoinTest')]}
        gustbreak_insert={}
        if include_root_bond:
            insert=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.gustbreak.GustbreakNativeInsertion'],text=True,timeout=20)
            for token in ('ENTITY_LOAD','ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING','class_3218.method_18768',
                          'class_3218.method_14190','class_3218.method_8510','getBattleId','isBattleClone',
                          'getStoreCoordinates','isUncatchable','getOriginalTrainerType','method_10771','method_45163',
                          'GustbreakQueuedBinding.claim','GustbreakQueuedBinding.queueBound',
                          'GustbreakInsertionCorrelation.begin','GustbreakInsertionCorrelation.finish',
                          'GustbreakNativeInsertion$PositiveAdd','observedAdd'):
                if token not in insert:raise ValueError('Missing exact Gustbreak insertion boundary: '+token)
            if insert.count('Event.register:')!=4 or insert.count('class_3218.method_18768:')!=1 or any(x in insert for x in
                ('onInitialize','ServerPlayConnectionEvents.JOIN','END_SERVER_TICK','FileChannel','Thread.join',
                 'GustbreakPopulationJournal','createEntity','executeCommand','startBattle','giveItem','method_5643')):
                raise ValueError('Gustbreak one-shot insertion cannot auto-run, do disk I/O or create its own specimen')
            order=insert.split(' Result attempt(',1)
            # Fully qualified javap result descriptor; method bytecode tokens are validated in order.
            if len(order)!=2:order=insert.split(' attempt(',1)
            method=order[1].split('\n\n',1)[0]
            steps=('GustbreakQueuedBinding.claim','GustbreakInsertionCorrelation.begin','class_3218.method_18768:',
                   'GustbreakInsertionCorrelation.finish','GustbreakQueuedBinding.queueBound')
            # Javac duplicates the fail-closed finally block at early returns. Follow
            # the successful block in order, not the first emitted cleanup call.
            cursor=0
            for token in steps:
                found=method.find(token,cursor)
                if found<0:raise ValueError('Gustbreak add/identity/commit order changed: '+token)
                cursor=found+len(token)
            event_module=root/'fabric-lifecycle-events-v1.jar'
            lifecycle=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-v',
                '-classpath',str(event_module),'net.fabricmc.fabric.mixin.event.lifecycle.ServerWorldServerEntityHandlerMixin'],
                text=True,timeout=20)
            for token in ('startTracking(Lnet/minecraft/entity/Entity;)V','stopTracking(Lnet/minecraft/entity/Entity;)V',
                          'value="TAIL"','value="HEAD"','ServerEntityEvents$Load.onLoad',
                          'ServerEntityEvents$Unload.onUnload'):
                if token not in lifecycle:raise ValueError('Exact official Fabric native LOAD/UNLOAD ABI changed: '+token)
            gustbreak_insert={'typedGustbreakNativeInsertionSha256':sha((out/'origins/gustbreak/GustbreakNativeInsertion.class').read_bytes()),
                'gustbreakFabricLifecycleModuleSha256':sha(event_module.read_bytes()),
                'gustbreakNativeAddObserved':False,'gustbreakInsertionCallbacksRegistered':False,
                'gustbreakDurableNativeBindingObserved':False,
                'gustbreakQueuedInsertionTests':[subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.gustbreak.'+fixture],cwd=root,text=True,timeout=25).strip() for fixture in
                    ('GustbreakQueuedInsertionTest','GustbreakNativeInsertionClosedTest')]}
        signed_population={}
        if include_root_bond:
            name='origins.population.signed.SignedPopulationNativeInsertion'
            signed=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),name],text=True,timeout=20)
            for token in ('ENTITY_LOAD','ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING','class_3218.method_18768',
                          'class_3218.method_14190','class_3218.method_8510','getStoreCoordinates','isBattleClone',
                          'isUncatchable','method_45163','method_51466','method_12123','method_8320','method_8333',
                          'SignedPopulationSite.legacyPresent','SignedPopulationSite.footing','SignedPopulationSite.minParticipantLevel',
                          'SignedPopulationSite.retreat','SignedPopulationSite.ray','SignedPopulationSite.cover','groundedEnvelope','SignedPopulationQueue.claim','SignedPopulationQueue.commit',
                          'SignedPopulationQueue.identityScope','PrivateIssuer.retained','PrivateIssuer.approvedProposal',
                          'GustbreakInsertionCorrelation.begin','GustbreakInsertionCorrelation.finish'):
                if token not in signed:raise ValueError('Missing separate signed population native boundary: '+token)
            if signed.count('Event.register:')!=4 or signed.count('class_3218.method_18768:')!=1 or any(x in signed for x in
                ('onInitialize','ServerPlayConnectionEvents.JOIN','END_SERVER_TICK','FileChannel','Thread.join',
                 'GustbreakPopulationJournal','createEntity','executeCommand','startBattle','giveItem','method_5643')):
                raise ValueError('Signed population cohort must not auto-run, block on fsync or use Gustbreak journal')
            managed_name='origins.population.signed.SignedPopulationManagedRun'
            managed_run=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),managed_name],text=True,timeout=20)
            for token in ('SignedPopulationNativeInsertion.claimManagedPreparation','PokemonProperties.createEntity:',
                          'PokemonEntity.method_5814:','SignedPopulationNativeInsertion.offer','END_WORLD_TICK','SERVER_STOPPING',
                          'SignedPopulationNativeInsertion.managedStillCurrent','class_3218.method_8510',
                          'SignedPopulationNativeInsertion.attempt','SignedPopulationNativeInsertion.close',
                          'SignedPopulationNativeInsertion.retainedWorkerStopped','SignedPopulationNativeInsertion.retainedStatus'):
                if token not in managed_run:raise ValueError('Missing explicit signed population pump boundary: '+token)
            if managed_run.count('Event.register:')!=2 or managed_run.count('PokemonProperties.createEntity:')!=1 or any(x in managed_run for x in (
                'onInitialize','ServerPlayConnectionEvents.JOIN','method_18768:','method_8649:','FileChannel','Thread.join',
                'executeCommand','startBattle','giveItem','method_31472')):
                raise ValueError('Signed managed pump must not auto-run, directly insert, remove or block on disk')
            inspection_name='origins.population.signed.SignedPopulationLiveInspection'
            inspection=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),inspection_name],text=True,timeout=20)
            for token in ('method_14190:','method_8510:','method_12123:','method_8320:','PlayerLookup.tracking',
                          'PrivateHost.current','SignedPopulationRetainedOriginal.matchesScope','SignedPopulationRetainedOriginal.matchesOriginal',
                          'method_51466:','isBattleClone:','getStoreCoordinates:'):
                if token not in inspection:raise ValueError('Missing exact retained live read boundary: '+token)
            if inspection.count('PrivateHost.current:')!=2 or any(x in inspection for x in (
                'Event.register','onInitialize','createEntity','method_18768:','method_8649:','FileChannel','Thread.join',
                'method_31472:','method_5814:','method_37222:','executeCommand','startBattle','giveItem','method_5643')):
                raise ValueError('Signed retained inspection must not mount, load, move, damage, insert or pay')
            signed_sites=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.population.signed.SignedPopulationSite'],text=True,timeout=20)
            for token in ('owhr_gate','owhr_spent','owhe_gate','owhe_spent','owhe_result','owhe_request',
                          'owzw_on','owzw_spawn','owzw_epoch','cobblemon:swinub','cobblemon:spearow',
                          'owhb_gate','owhb_spent','owhb_result','owhb_request','cobblemon:numel',
                          'minecraft:basalt','minecraft:blackstone','owcb_gate','owcb_spent','owcb_result','owcb_request',
                          'cobblemon:bergmite','minecraft:packed_ice'):
                if token not in signed_sites:raise ValueError('Missing site-specific legacy exclusion or species: '+token)
            signed_queue=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.population.signed.SignedPopulationQueue'],text=True,timeout=20)
            if any(t not in signed_queue for t in ('reviewedProposalOnly','SignedPopulationSite.proposalOnly:')):
                raise ValueError('New F027 proposal must retain separate closed population gate')
            if not (0<=signed_queue.find('SignedPopulationIdentityFence.burn:')<signed_queue.find('SignedPopulationJournal.reserve:')):
                raise ValueError('Deny unburned shared identity before a site P')
            for token in ('SignedPopulationIdentityFence.open:', 'SignedPopulationJournal.validateRetained:',
                          'SignedPopulationIdentityFence.stable:', 'persisted:'):
                if token not in signed_queue:raise ValueError('Incomplete signed identity boundary: '+token)
            projectile=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(paths['cobblemon']),'com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity'],text=True,timeout=20)
            if not (0<=projectile.find('UncatchableProperty.isCatchable:')<
                       projectile.find('CobblemonEvents.THROWN_POKEBALL_HIT:')<
                       projectile.find('CobblemonEvents.POKEMON_CAPTURED:')):
                raise ValueError('Pinned native uncatchable/throw/capture boundary order changed')
            if 'method_24921:' not in projectile:
                raise ValueError('Pinned native projectile owner read changed')
            capture_observer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.nativeproof.NativeCaptureInspection'],text=True,timeout=20)
            for token in ('currentPopulationNonmatch:','SignedPopulationCaptureExclusion.omits:',
                          'POKEMON_CAPTURED','method_24921','isUncatchable','Host.acceptsLive:',
                          'Host.acceptsRestart:','Host.approvedPopulationScope:'):
                if token not in capture_observer:raise ValueError('Incomplete capture proof exclusion: '+token)
            battle_dump=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(paths['cobblemon']),'com.cobblemon.mod.common.api.battles.model.PokemonBattle'],text=True,timeout=25)
            end_body=battle_dump.split('public final void end();',1)[1]
            if not (0<=end_body.find('Field endResult:')<end_body.find('CobblemonEvents.BATTLE_ENDED:')
                    <end_body.find('EventObservable.emit:')<end_body.find('BattleRegistry.closeBattle:')):
                raise ValueError('Pinned BATTLE_ENDED no longer observes a registered battle')
            emission=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-s',
                '-classpath',str(paths['cobblemon']),'com.cobblemon.mod.common.api.reactive.SimpleObservable'],text=True,timeout=20)
            subscriber=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-s',
                '-classpath',str(paths['cobblemon']),'com.cobblemon.mod.common.api.reactive.ObservableSubscription'],text=True,timeout=20)
            if ('ObservableSubscription.handle:' not in emission or 'descriptor: ([Ljava/lang/Object;)V' not in emission
                    or 'public final void handle(T);' not in subscriber or 'descriptor: (Ljava/lang/Object;)V' not in subscriber):
                raise ValueError('Pinned native end ingress callback ABI changed')
            for fixture,authority in (('WildDropEndObserver','Host.current:'),('RetainedWildLossObservation','Host.resolve:')):
                verifier=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                    '-classpath',str(out),'origins.nativeproof.'+fixture],text=True,timeout=20)
                if not all(t in verifier for t in ('populationNonmatch:',authority,'SignedPopulationDefeatEligibility.bothNativeAliasesAbsent:',
                                             'getOriginalPokemon','getPokemon','getBattle','getEnded','approvedDefeatScope:',
                                             'NativeBattleEndIngress.nativeStack:','NativeBattleEndIngress.exactResult:','getEndResult')):
                    raise ValueError('Incomplete native defeat eligibility: '+fixture)
            signed_win=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.nativeproof.WildDropEndObserver'],text=True,timeout=20)
            for token in ('SignedPopulationBoundDefeat.armOnce:','SignedPopulationBoundDefeat.matches:',
                          'SignedPopulationBoundDefeat.issueOnce:','Host.approvedSignedDefeat:','Host.observedSigned:',
                          'exactSignedSpecimen:','getLevel','isUncatchable'):
                if token not in signed_win:raise ValueError('Incomplete private signed battle proof: '+token)
            held_signer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.nativeproof.SignedBergmiteEntitlementReceipt'],text=True,timeout=20)
            for token in ('SignedObservation.consumedClaim:','SignedObservation.consumedSerial:',
                          'Review.current:','HmacSHA256','Mac.doFinal:','ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V1'):
                if token not in held_signer:raise ValueError('Incomplete opaque entitlement signer: '+token)
            icewash_brace=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.population.signed.IcewashNativeBrace'],text=True,timeout=20)
            for token in ('ALLOW_DAMAGE','AFTER_DAMAGE','AFTER_DEATH','ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING',
                          'END_SERVER_TICK','IcewashBoundSpecimen.matches:','IcewashBraceGeometry.body:',
                          'IcewashBraceGeometry.contact:','method_6057:','method_5951:','method_7353:',
                          'getStoreCoordinates','HuntControlSlots.beginEffect:','HuntControlSlots.endEffect:'):
                if token not in icewash_brace:raise ValueError('Incomplete exact Icewash brace native boundary: '+token)
            if icewash_brace.count('method_5951:')!=1 or any(t in icewash_brace for t in ('onInitialize','JOIN.register',
                          'method_18768:','createEntity','giveItem','method_5643:','method_5968:('+'L',
                          'method_6339:','method_6342:','method_6354:','FileChannel')):
                raise ValueError('Icewash brace must not chase, spawn, deal damage or access files')
            backswale=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.backswale.psyduck.BackswaleNativePsyduckCry'],text=True,timeout=20)
            for token in ('PlayerLookup.tracking:','PlayPosableAnimationPacket.sendToPlayer:',
                          'PsyduckQuietWatch.sample:','PsyduckQuietWatch.aims:','method_6057:','method_5715:',
                          'method_5624:','HuntControlSlots.beginEffect:','HuntControlSlots.endEffect:',
                          'ENTITY_UNLOAD','DISCONNECT','SERVER_STOPPING','END_SERVER_TICK'):
                if token not in backswale:raise ValueError('Incomplete private Backswale cue: '+token)
            if backswale.count('PlayPosableAnimationPacket.sendToPlayer:')!=1 or any(t in backswale for t in
                ('sendToAllPlayers','sendToPlayers','PokemonEntity.cry:','method_5951:','method_18768:',
                 'method_5643:','onInitialize','ALLOW_DAMAGE','AFTER_DAMAGE','startBattle','giveItem')):
                raise ValueError('Backswale may only play the native cue for one admitted tracking client')
            chingling=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.frostpine.chingling.FrostpineNativeChinglingBell'],text=True,timeout=20)
            for token in ('ChinglingSpaceWindow.sample:','ChinglingSpaceWindow.physicalTread:',
                          'PlayerLookup.tracking:','PlayPosableAnimationPacket.sendToPlayer:',
                          'method_6057:','method_24828:','method_5624:','HuntControlSlots.beginEffect:',
                          'HuntControlSlots.endEffect:','getStoreCoordinates','isUncatchable'):
                if token not in chingling:raise ValueError('Incomplete non-hostile Frostpine Chingling cue: '+token)
            if chingling.count('PlayPosableAnimationPacket.sendToPlayer:')!=1 or any(t in chingling for t in
                ('Event.register','onInitialize','sendToAllPlayers','sendToPlayers','method_5951:',
                 'method_18768:', 'method_5643:', 'method_6342:', 'startBattle','giveItem')):
                raise ValueError('Unregistered one-recipient Chingling must never push, fight, spawn or broadcast')
            cleffa=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.frostpine.cleffa.FrostpineNativeCleffaGlints'],text=True,timeout=20)
            for token in ('CleffaMoonWatch.sample:','CleffaMoonWatch.stand:', 'PlayerLookup.tracking:',
                          'class_3218.method_14166:', 'class_2398.field_11207','class_3218.method_8532:',
                          'class_3218.method_8311:','class_3218.method_8419:','method_6057:',
                          'HuntControlSlots.beginEffect:','getStoreCoordinates','isUncatchable'):
                if token not in cleffa:raise ValueError('Incomplete clear natural night Cleffa proof: '+token)
            if cleffa.count('class_3218.method_14166:')!=1 or any(t in cleffa for t in
                ('Event.register','onInitialize','sendToPlayers','sendToAllPlayers','method_14199:',
                 'method_5951:','method_18768:','method_5643:','method_6342:','startBattle','giveItem')):
                raise ValueError('Unregistered Cleffa cue must be one-viewer and purely visual')
            minecraft_particles=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(runtime),'net.minecraft.class_2398'],text=True,timeout=20)
            if not re.search(r'String end_rod[^\n]*\n[^\n]*\n[^\n]*\n[^\n]*Field field_11207:',minecraft_particles):
                raise ValueError('Stock end_rod particle no longer matches reviewed typed field')
            abra_move=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.hushstone.abra.HushstoneNativeAbraWithdrawal'],text=True,timeout=20)
            for token in ('AbraSpaceDecision.sample:','AbraSpaceDecision.away:','method_6334:','method_6340:',
                          'method_6345:','class_7.field_12','method_6057:','method_24828:','method_5624:',
                          'method_5715:','method_8333:','isUncatchable','getStoreCoordinates',
                          'HuntControlSlots.beginEffect:','HuntControlSlots.endEffect:'):
                if token not in abra_move:raise ValueError('Incomplete exact native Hushstone ground refusal: '+token)
            if abra_move.count('method_6334:')!=1 or any(t in abra_move for t in
                ('Event.register','onInitialize','PlayPosableAnimationPacket','method_18768:', 'method_5643:',
                 'method_5951:', 'method_5859:', 'method_19538:', 'method_5969:', 'startBattle','giveItem','FileChannel')):
                raise ValueError('Unregistered Abra may only request/cancel its own bounded native ground path')
            hoothoot=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),'origins.hangingwater.hoothoot.HangingwaterNativeHoothootCall'],text=True,timeout=20)
            for token in ('HoothootReceiverWindow.sample:','HoothootReceiverWindow.tread:','PlayerLookup.tracking:',
                          'class_2767."<init>":','class_3244.method_14364:','pokemon.hoothoot.ambient','class_3419.field_15254',
                          'class_3218.method_8532:','PoseType.STAND','Statuses.SLEEP','method_6057:','method_5715:','method_23320:',
                          'HuntControlSlots.beginEffect:','getStoreCoordinates','isUncatchable'):
                if token not in hoothoot:raise ValueError('Incomplete private Hoothoot positional sound: '+token)
            if hoothoot.count('class_3244.method_14364:')!=1 or any(t in hoothoot for t in
                ('Event.register','onInitialize','sendToAllPlayers','sendToPlayers','PokemonEntity.cry:',
                 'method_18768:','method_5643:','method_6342:','Pokemon.setStatus:','startBattle','giveItem')):
                raise ValueError('Unregistered native Hoothoot may send audio only to its exact actor')
            def exact_battle_disassemble(jar,klass):
                return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-v','-p','-c',
                    '-classpath',str(jar),klass],text=True,timeout=20)
            prefix='com.cobblemon.mod.common.'
            challenge_handler=exact_battle_disassemble(paths['cobblemon'],prefix+'net.serverhandling.ChallengeHandler')
            wild_handler=challenge_handler.split('  public void handle(com.cobblemon.mod.common.net.messages.server.BattleChallengePacket,',1)[1].split('  private ',1)[0]
            start_calls=[line for line in wild_handler.splitlines() if 'invoke' in line and
                         ('BattleBuilder.pve$default:' in line or 'BattleStartResult.ifSuccessful:' in line)]
            if len(start_calls)!=2 or 'BattleBuilder.pve$default:' not in start_calls[0]:
                raise ValueError('Icewash ordinary accepted native PvW path drift')
            fabric_packet=exact_battle_disassemble(paths['cobblemon'],'com.cobblemon.mod.fabric.net.FabricPacketInfo')
            ingress=fabric_packet.split('  private static final void registerServerHandler$lambda$0(',1)[1]
            if 'ServerPlayNetworking$Context.player:' not in ingress or 'ServerNetworkPacketHandler.handle:' not in ingress:
                raise ValueError('Icewash native C2S dispatch is no longer carrying authenticated actor')
            start_mixin=exact_battle_disassemble(out,'origins.population.signed.mixin.IcewashChallengeSuccessMixin')
            for token in ('BattleStartResult;ifSuccessful','require=1','expect=1','allow=1',
                          'IcewashNaturalChallenge.afterNativeSuccess','BattleStartResult.ifSuccessful'):
                if token not in start_mixin:raise ValueError('Icewash exact unmounted success witness missing '+token)
            start_observer=exact_battle_disassemble(out,'origins.population.signed.IcewashNaturalChallenge')
            for token in ('IcewashChallengeIngress.nativeStack','BattleRegistry.getBattle','getBattleByParticipatingPlayer',
                          'getOriginalPokemon','IcewashBoundSpecimen.matches','getSelectedPokemonId','getTargetedEntityId'):
                if token not in start_observer:raise ValueError('Icewash exact native race or scope witness missing '+token)
            for token in ('END_WORLD_TICK','DISCONNECT','ENTITY_UNLOAD','AFTER_DEATH','SERVER_STOPPING',
                          'IcewashChallengeLifetime.mayWait','HuntControlSlots.finishRelease','IcewashNaturalChallenge.close'):
                if token not in start_observer:raise ValueError('Missing bounded explicit Icewash challenge lifecycle '+token)
            lifecycle_registrations=[line for line in start_observer.splitlines() if 'invoke' in line and 'Event.register:' in line]
            if len(lifecycle_registrations)!=5 or any(token in start_observer for token in ('BattleBuilder.pve','startBattle',
                'executeCommand','onInitialize','ServerPlayConnectionEvents.JOIN','method_5643','giveItem','getWinners','setBattleId')):
                raise ValueError('Icewash challenge observer must only install explicit expiry callbacks, not start battle, grant or damage')
            icewash_config={'required':True,'minVersion':'0.8.7','package':'origins.population.signed.mixin',
                'compatibilityLevel':'JAVA_21','mixins':['IcewashChallengeSuccessMixin'],'injectors':{'defaultRequire':1}}
            (root/'origins.icewash-challenge.offline-test.mixins.json').write_text(json.dumps(icewash_config))
            icewash_transform_source=wildlife/'native'/'signed_population'/'offline'/'IcewashChallengeTransformCheck.java'
            icewash_transform_cp=os.pathsep.join((str(root),frostpine_cp))
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror',
                '-Xlint:all,-classfile','-source','21','-target','21','-cp',icewash_transform_cp,'-d',str(root),
                str(icewash_transform_source)],cwd=root,check=True,timeout=30)
            icewash_transform={}
            for scenario in ('exact','missing','duplicate'):
                lines=subprocess.check_output([java,'-ea','-cp',icewash_transform_cp,
                    'IcewashChallengeTransformCheck',scenario,str(root/'icewash-transformed.class')],
                    cwd=root,text=True,timeout=45).strip().splitlines()
                marker=('exact offline Cobblemon success redirect ' if scenario=='exact' else
                    f'required Icewash redirect rejected {scenario} Cobblemon target')
                observed=[line for line in lines if line.startswith(marker)]
                if len(observed)!=1:raise ValueError('Icewash offline transform result missing: '+scenario)
                icewash_transform[scenario]=observed[0]
            signed_population={'icewashChallengeOfflineTransform':icewash_transform,'typedIcewashNaturalChallengeSha256':sha((out/'origins/population/signed/IcewashNaturalChallenge.class').read_bytes()),
                'typedIcewashChallengeSuccessMixinSha256':sha((out/'origins/population/signed/mixin/IcewashChallengeSuccessMixin.class').read_bytes()),
                'icewashNativeChallengeObserved':False,'icewashNativeChallengeMounted':False,
                'icewashNaturalChallengeTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.population.signed.IcewashNaturalChallengeTest'],cwd=root,text=True,timeout=15).strip(),
                'icewashChallengeLifetimeTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.population.signed.IcewashChallengeLifetimeTest'],cwd=root,text=True,timeout=15).strip(),
                'typedHangingwaterHoothootCallSha256':sha((out/'origins/hangingwater/hoothoot/HangingwaterNativeHoothootCall.class').read_bytes()),
                'hangingwaterHoothootNativeSoundObserved':False,
                'hangingwaterHoothootReceiverTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.hangingwater.hoothoot.HoothootReceiverWindowTest'],cwd=root,text=True,timeout=20).strip(),
                'hangingwaterHoothootManagedClosedTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.hangingwater.hoothoot.HoothootManagedClosedTest'],cwd=root,text=True,timeout=20).strip(),
                'typedHushstoneAbraWithdrawalSha256':sha((out/'origins/hushstone/abra/HushstoneNativeAbraWithdrawal.class').read_bytes()),
                'hushstoneAbraNativeMovementObserved':False,
                'hushstoneAbraWithdrawalTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.hushstone.abra.AbraSpaceDecisionTest'],cwd=root,text=True,timeout=20).strip(),
                'typedFrostpineCleffaGlintsSha256':sha((out/'origins/frostpine/cleffa/FrostpineNativeCleffaGlints.class').read_bytes()),
                'frostpineCleffaGlintsNativeEffectObserved':False,
                'frostpineCleffaNightTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.frostpine.cleffa.CleffaMoonWatchTest'],cwd=root,text=True,timeout=20).strip(),
                'frostpineCleffaManagedClosedTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.frostpine.cleffa.CleffaManagedClosedTest'],cwd=root,text=True,timeout=20).strip(),
                'frostpineCleffaFinalMapClosedTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.frostpine.cleffa.CleffaFinalMapClosedTest'],cwd=root,text=True,timeout=20).strip(),
                'typedFrostpineChinglingBellSha256':sha((out/'origins/frostpine/chingling/FrostpineNativeChinglingBell.class').read_bytes()),
                'frostpineChinglingBellNativeEffectObserved':False,
                'frostpineChinglingSpacingTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.frostpine.chingling.ChinglingSpacingTest'],cwd=root,text=True,timeout=20).strip(),
                'frostpineChinglingManagedClosedTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.frostpine.chingling.ChinglingManagedClosedTest'],cwd=root,text=True,timeout=20).strip(),
                'frostpineChinglingFinalMapClosedTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.frostpine.chingling.ChinglingFinalMapClosedTest'],cwd=root,text=True,timeout=20).strip(),
                'typedBackswalePsyduckQuietCrySha256':sha((out/'origins/backswale/psyduck/BackswaleNativePsyduckCry.class').read_bytes()),
                'backswaleNativeEffectObserved':False,
                'backswaleQuietWatchTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.backswale.psyduck.PsyduckQuietWatchTest'],cwd=root,text=True,timeout=20).strip(),
                'typedIcewashBraceSha256':sha((out/'origins/population/signed/IcewashNativeBrace.class').read_bytes()),
                'icewashBraceNativeEventOrTurnObserved':False,
                'icewashBraceClosedTest':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.population.signed.IcewashNativeBraceClosedTest'],cwd=root,text=True,timeout=20).strip(),
                'closedBergmiteReceiptSignerTest':subprocess.check_output([java,'-ea','-cp',str(out),
                'origins.nativeproof.SignedBergmiteEntitlementReceiptTest'],cwd=root,text=True,timeout=20).strip(),
                'bergmiteReceiptSpoolTest':subprocess.check_output([java,'-ea','-cp',str(out),
                'origins.nativeproof.SignedBergmiteReceiptSpoolTest'],cwd=root,text=True,timeout=20).strip(),
                'bergmiteReceiptSpoolSha256':sha((out/'origins/nativeproof/SignedBergmiteReceiptSpool.class').read_bytes()),
                'bergmiteReceiptSpoolMounted':False,
                'bergmiteReceiptSignerSha256':sha((out/'origins/nativeproof/SignedBergmiteEntitlementReceipt.class').read_bytes()),
                'privateBergmiteBoundProofOnly':True,'signedBergmiteVictoryObserved':False,
                'typedSignedPopulationBoundDefeatSha256':sha((out/'origins/population/signed/SignedPopulationBoundDefeat.class').read_bytes()),
                'signedDefeatProofExclusionTest':subprocess.check_output([java,'-ea','-cp',str(out),
                'origins.nativeproof.RetainedWildLossObservationTest'],cwd=root,text=True,timeout=20).strip(),
                'nativeGuardianReactiveTest':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.nativeproof.GuardianNativeObservableTest'],cwd=root,text=True,timeout=20).strip(),
                'signedDefeatNativeEventsObserved':False,
                'typedSignedDefeatEligibilitySha256':sha((out/'origins/population/signed/SignedPopulationDefeatEligibility.class').read_bytes()),
                'nativeBattleEndIngressTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                'origins.nativeproof.NativeBattleEndIngressTest'],cwd=root,text=True,timeout=20).strip(),
                'nativeBattleEndIngressSha256':sha((out/'origins/nativeproof/NativeBattleEndIngress.class').read_bytes()),
                'nativeWildDropEndObserverSha256':sha((out/'origins/nativeproof/WildDropEndObserver.class').read_bytes()),
                'nativeRetainedWildLossObserverSha256':sha((out/'origins/nativeproof/RetainedWildLossObservation.class').read_bytes()),
                'signedCaptureProofExclusionTest':subprocess.check_output([java,'-ea','-cp',str(out),
                'origins.nativeproof.NativeCaptureInspectionTest'],cwd=root,text=True,timeout=20).strip(),
                'nativeOwnedCaptureWitnessTests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.nativeproof.NativeOwnedStorageWitnessTest'],cwd=root,text=True,timeout=25).strip(),
                'nativeOwnedCaptureStorageABI':json.loads(subprocess.check_output([sys.executable,str(wildlife/'native'/'verify_capture_storage_abi.py'),
                    '--jar',str(cobblemon.resolve()),'--compiled',str(out)],cwd=root,text=True,timeout=150)),
                'nativeCaptureSaveArtifactABI':json.loads(subprocess.check_output([sys.executable,str(wildlife/'native'/'verify_capture_save_abi.py'),
                    '--cobblemon',str(paths['cobblemon']),'--minecraft',str(runtime),'--official',str(paths['mojang']),
                    '--loader',str(paths['loader']),'--intermediary',str(paths['intermediary']),
                    '--remapper-source',str(root/'RemapOnly.java')],cwd=root,text=True,timeout=180)),
                'nativeCaptureSaveArtifactTests':subprocess.check_output([sys.executable,str(wildlife/'native'/'test_capture_save_artifact.py')],
                    cwd=root,text=True,stderr=subprocess.STDOUT,timeout=90,env={**os.environ,'ORIGINS_CAPTURE_ARTIFACT_FIXTURE_CP':frostpine_cp}).strip(),
                'paidCaptureV2Tests':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.nativeproof.PrivatePaidCaptureJournalTest'],cwd=root,text=True,timeout=25).strip(),
                'paidCaptureV2JournalSha256':sha((out/'origins/nativeproof/PrivatePaidCaptureJournal.class').read_bytes()),
                'paidCaptureV2OwnershipWasObserved':False,'paidCaptureV2LiveAuthPresent':False,
                'signedCaptureExclusionNativeEventsObserved':False,
                'typedSignedCaptureExclusionSha256':sha((out/'origins/population/signed/SignedPopulationCaptureExclusion.class').read_bytes()),
                'typedSignedNativeCaptureInspectionSha256':sha((out/'origins/nativeproof/NativeCaptureInspection.class').read_bytes()),
                'signedNativeCrossSiteIdentityFence':True,
                'typedSignedIdentityFenceSha256':sha((out/'origins/population/signed/SignedPopulationIdentityFence.class').read_bytes()),
                'typedSignedPopulationQueueSha256':sha((out/'origins/population/signed/SignedPopulationQueue.class').read_bytes()),
                'signedIcewashSeparateSitePin':True,'signedIcewashActualNativeAddObserved':False,
                'signedEmberSeparateSitePin':True,'signedEmberActualNativeAddObserved':False,
                'signedFrostpineSeparateSitePin':True,'signedFrostpineActualNativeAddObserved':False,
                'typedSignedPopulationSitesSha256':sha((out/'origins/population/signed/SignedPopulationSite.class').read_bytes()),
                'typedSignedRushwaterInsertionSha256':sha((out/'origins/population/signed/SignedPopulationNativeInsertion.class').read_bytes()),
                'signedManagedRunSha256':sha((out/'origins/population/signed/SignedPopulationManagedRun.class').read_bytes()),
                'signedManagedRunMounted':False,'signedManagedRunActualNativeAddObserved':False,
                'signedRetainedOriginalSha256':sha((out/'origins/population/signed/SignedPopulationRetainedOriginal.class').read_bytes()),
                'signedLiveInspectionSha256':sha((out/'origins/population/signed/SignedPopulationLiveInspection.class').read_bytes()),
                'signedLiveInspectionMounted':False,'signedLiveInspectionActualNativeOriginalObserved':False,
                'signedRushwaterActualNativeAddObserved':False,'signedRushwaterCallbacksRegistered':False,
                'signedRushwaterSeparateJournal':True,
                'signedRushwaterTests':[subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.population.signed.'+fixture],cwd=root,text=True,timeout=25).strip() for fixture in
                    ('SignedPopulationJournalTest','SignedPopulationNativeInsertionClosedTest','SignedPopulationObserverPreflightTest','SignedPopulationManagedRunTest','SignedPopulationRetainedOriginalTest','SignedPopulationStarlyProposalTest','SignedPopulationWeedleProposalTest','SignedPopulationCleffaProposalTest','SignedPopulationChinglingProposalTest','SignedPopulationHoothootProposalTest','SignedPopulationPidgeyProposalTest','SignedPopulationRattataProposalTest','SignedPopulationFinalMapTest','SignedPopulationLateMapTest','SignedLaterMapDefeatTest','SignedPopulationCurrentMapTest','SignedCurrentMapDefeatTest','SignedPopulationCommercialMapTest','SignedCommercialMapDefeatTest','SignedNewCommercialProposalTest','SignedCommercialHoverProviderTest')]}
        l6_return={}
        if include_root_bond:
            native='origins.nativeproof.l6return.L6NativeReturn'
            obs=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),native],text=True,timeout=20)
            for token in ('method_8510','method_24828','currentNativeVictory','L6ReturnEvidence.observe','reviewedCandidateOnly'):
                if token not in obs:raise ValueError('Missing typed L6 observer boundary: '+token)
            if any(x in obs for x in ('onInitialize','Event.register','giveItem','executeCommand')):
                raise ValueError('L6 return observer must not auto-register or write rewards')
            l6_return={'typedL6ReturnSha256':sha((out/'origins/nativeproof/l6return/L6NativeReturn.class').read_bytes()),
                'l6ReturnFixture':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                  'origins.nativeproof.l6return.L6ReturnEvidenceTest'],cwd=root,text=True,timeout=25).strip(),
                'l6NativeVictoryObserved':False,'l6AuthenticatedReturnObserved':False}
        capstone_contacts={}
        if include_root_bond:
            native='origins.nativeproof.capstonecontacts.CapstoneContactAction'
            obs=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),native],text=True,timeout=20)
            for token in ('method_8510','method_24828','method_5745','exactGeometry','reviewedCandidateOnly'):
                if token not in obs:raise ValueError('Missing typed proposed capstone contact boundary: '+token)
            if any(x in obs for x in ('onInitialize','Event.register','giveItem','executeCommand')):
                raise ValueError('Proposed capstone contact must not auto-register or write rewards')
            capstone_contacts={'typedCapstoneContactSha256':sha((out/'origins/nativeproof/capstonecontacts/CapstoneContactAction.class').read_bytes()),
                'capstoneContactFixture':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.nativeproof.capstonecontacts.CapstoneContactWitnessTest'],cwd=root,text=True,timeout=25).strip(),
                'capstoneContactApproval':False,'capstoneContactNativeObservation':False}
        canonical_pair={}
        if include_root_bond:
            native='origins.encounters.nativepair.CanonicalPairNative'
            obs=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                '-classpath',str(out),native],text=True,timeout=20)
            for token in ('method_55425','method_55410','method_1155','method_9249','origins_starter:authority/admit'):
                if token not in obs:raise ValueError('Missing fixed canonical pair issue boundary: '+token)
            if any(x in obs for x in ('onInitialize','Event.register','giveItem','writeShowdown')):
                raise ValueError('Canonical pair must not auto-register or issue rewards')
            canonical_pair={'typedCanonicalPairSha256':sha((out/'origins/encounters/nativepair/CanonicalPairNative.class').read_bytes()),
                'canonicalPairFixture':subprocess.check_output([java,'-ea','-cp',frostpine_cp,
                    'origins.encounters.nativepair.CanonicalPairNativeTest'],cwd=root,text=True,timeout=25).strip(),
                'canonicalPairLiveScoreWrite':False,'canonicalPairNativeHostInstalled':False}
        blink={}
        hunter={}
        warrior_transform={}
        if include_root_bond:
            names=['origins.partybond.root.NativeRiftRingBlink','origins.partybond.root.NativeRiftRingBlink$1']
            bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),*names],text=True,timeout=20)
            for required in ('method_6079','NativeRootBondEligibility.observe','nativeGround','compareAndMove','method_5859','method_19538','NativeTeleportReceipt.sameIdle','NativeTeleportReceipt.issued'):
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
            pokemon_damage=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(paths['cobblemon']),'com.cobblemon.mod.common.entity.pokemon.PokemonEntity'],
                text=True,timeout=20).split('public boolean method_5643(net.minecraft.class_1282, float);',1)[1].split('\n\n',1)[0]
            inherited='net/minecraft/class_1471.method_5643:(Lnet/minecraft/class_1282;F)Z'
            if pokemon_damage.count(inherited)!=1 or 'Pokemon.setCurrentHealth' not in pokemon_damage \
                or pokemon_damage.index(inherited)>pokemon_damage.index('Pokemon.setCurrentHealth'):
                raise ValueError('Cobblemon outer damage no longer wraps native inherited hit in the expected order')
            # The pinned Cobblemon method deliberately does not update nonlethal HP for an unowned wild.
            # Preserve this limitation as machine-readable evidence rather than claiming battle/capture HP parity.
            for symbol in ('77: aload_0', '78: invokevirtual', '91: ifeq          105',
                           '99: invokevirtual', '105: aload_0', '106: invokevirtual', 'method_6139:()Ljava/util/UUID;',
                           '109: ifnull        138','120: invokevirtual','Pokemon.getMaxHealth:()I',
                           '129: invokevirtual','method_6063:()F','135: invokevirtual','138: iconst_1'):
                if symbol not in pokemon_damage:raise ValueError('Cobblemon wild vs owned HP boundary drift '+symbol)
            if pokemon_damage.count('Pokemon.setCurrentHealth:(I)V')!=2:
                raise ValueError('Cobblemon wild vs owned HP branch count drift')
            damage_bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(out),'origins.partybond.root.NativeHunterDamageIngress'],
                text=True,timeout=20)
            for symbol in ('ServerLivingEntityEvents$AllowDamage','ServerLivingEntityEvents$AfterDamage',
                           'class_8111.field_42320','class_1282.method_49708','method_6032:()F',
                           'class_1282.method_5526','class_1282.method_5529','method_43500',
                           'HunterHitCorrelation.finish','HunterPrimaryDamage.current','HunterPrimaryDamage.defer',
                           'deliverAccepted','NativePidgeyKeenEye.observe',
                           'getOriginalTrainerType','getOwnerUUID','method_14602'):
                if symbol not in damage_bytecode:raise ValueError('missing typed Hunter boundary '+symbol)
            if any(x in damage_bytecode for x in ('Event.register','onInitialize','method_5643','method_6033','setOwner','giveItem')):
                raise ValueError('Hunter ingress cannot register events or perform damage, effects, or grants')
            test_cp=os.pathsep.join(map(str,(out,runtime,paths['cobblemon'],paths['loader'],root/'kotlin.jar',*fabric_modules,classpath)))
            tested={}
            for fixture in ('HunterHitCorrelationTest','NativeHunterDamageIngressClosedTest',
                            'HunterRegistrationGateTest','PrivateHunterDamageHostClosedTest',
                            'HunterSessionScopeTest','PrivateHunterSessionObserverClosedTest','HunterPrimaryDamageTest',
                            'HunterGrantAuditStoreTest','NativeHunterGrantCaptureClosedTest','PrivateWarriorGuardIngressTest','PrivateWarriorBracedGuardWriterTest','PrivateWarriorGuardTriggerTest','PrivatePriestShelterAftercareWriterTest','PrivatePriestAidTriggerTest','PrivateMageFocusPracticeWriterTest','PrivateMageFocusTriggerTest','PrivateHunterAimPracticeWriterTest','PrivateHunterAimTriggerTest','RogueSidestepPracticeTest'):
                tested[fixture]=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.'+fixture],
                    cwd=root,text=True,timeout=15).strip()
            lifecycle_bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(out),'origins.partybond.root.PrivateHunterDamageHost'],text=True,timeout=20)
            for symbol in ('ALLOW_DAMAGE','AFTER_DAMAGE','AFTER_DEATH','ENTITY_UNLOAD','DISCONNECT',
                           'SERVER_STOPPING','END_SERVER_TICK','HunterRegistrationGate.arm',
                           'HunterRegistrationGate.disconnect','HunterRegistrationGate.leaveWorld','HunterRegistrationGate.stop',
                           'IndependentAdmission.current','IndependentAdmission.retired','method_14614','NativeHunterDamageIngress.revoke'):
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
                           'method_43500','HunterSessionScope.optIn','HunterSessionScope.current','HunterSessionScope.retireNative'):
                if symbol not in observer_bytecode:raise ValueError('missing native Hunter session witness '+symbol)
            if any(x in observer_bytecode for x in ('onInitialize','ServerPlayConnectionEvents','Event.register',
                'registerGlobalReceiver','Field.set:','class_3222.method_46364','executeCommand')):
                raise ValueError('Hunter observer must not register or write login/commands')
            native_player=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(runtime),'net.minecraft.class_1657'],text=True,timeout=20)
            attack_name='public void method_7324(net.minecraft.class_1297);'
            if native_player.count(attack_name)!=1:raise ValueError('missing exact Vanilla attack method')
            attack=native_player.split(attack_name,1)[1].split('\n\n',1)[0]
            descriptor='.method_5643:(Lnet/minecraft/class_1282;F)Z'
            primary='net/minecraft/class_1297'+descriptor
            sweep='net/minecraft/class_1309'+descriptor
            if attack.count(primary)!=1 or attack.count(sweep)!=1 or attack.index(primary)>attack.index(sweep):
                raise ValueError('Vanilla primary damage site no longer unique before sweep')
            mixin=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-v','-p','-classpath',str(out),'origins.partybond.root.mixin.HunterPrimaryDamageMixin'],
                text=True,timeout=20)
            for symbol in ('method_7324(Lnet/minecraft/class_1297;)V',
                           'Lnet/minecraft/class_1297;method_5643(Lnet/minecraft/class_1282;F)Z',
                           'require=1','expect=1','allow=1','HunterVanillaPrimaryBridge.originalDamage'):
                if symbol not in mixin:raise ValueError('missing exact one-site redirect '+symbol)
            bridge=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(out),'origins.partybond.root.HunterVanillaPrimaryBridge'],
                text=True,timeout=20)
            for symbol in ('StackWalker.walk','RETAIN_CLASS_REFERENCE','getDeclaringClass','getDescriptor',
                           'HunterPrimaryDamage.call','method_18854',primary):
                if symbol not in bridge:raise ValueError('missing exact native redirect guard '+symbol)
            payload,staging=hunter_staging(root,bonds,out,test_cp,java)
            if hunter_private_review_jar is not None:
                with hunter_private_review_jar.open('xb') as file:file.write(payload)
            grant='origins.partybond.root.NativeHunterGrantCapture'
            grant_bytecode=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                '-p','-c','-classpath',str(out),grant,grant+'$Prepared'],text=True,timeout=20)
            for symbol in ('PrivateHunterSessionObserver.current','NativeRootBondEligibility.observe',
                           'IndependentEncounter.current','class_7822.comp_1085','HunterGrantAuditStore.record',
                           'HunterGrantAuditStore.retire','Thread.currentThread','F004'):
                if symbol not in grant_bytecode:raise ValueError('missing exact Hunter proposal witness '+symbol)
            if any(x in grant_bytecode for x in ('NativeHunterDamageIngress','Event.register','onInitialize',
                'method_5643','executeCommand','giveItem')):
                raise ValueError('Hunter durable proposal cannot create a permit, enter events, or mutate gameplay')
            hunter={'typedHunterIngressClassSha256':sha((out/'origins/partybond/root/NativeHunterDamageIngress.class').read_bytes()),
                    'typedHunterFabricEventModuleSha256':sha(hunter_module.read_bytes()),
                    'typedHunterLifecycleClassSha256':sha((out/'origins/partybond/root/PrivateHunterDamageHost.class').read_bytes()),
                    'typedHunterDecisions':tested,'nativeDamageCallbackRegistered':False,'realAdmittedHunterHitObserved':False,
                    'typedHunterSessionObserverClassSha256':sha((out/'origins/partybond/root/PrivateHunterSessionObserver.class').read_bytes()),
                    'explicitPrivateLifecycleCompileOnly':True,'nativeAdmissionObserverCompileOnly':True,
                    'typedHunterPrimaryMixinSha256':sha((out/'origins/partybond/root/mixin/HunterPrimaryDamageMixin.class').read_bytes()),
                    'typedHunterPrimaryBridgeSha256':sha((out/'origins/partybond/root/HunterVanillaPrimaryBridge.class').read_bytes()),
                    'vanillaPrimaryDamageInvokeCount':1,'vanillaSeparateSweepInvokeCount':1,
                    'cobblemonInheritedDamageBeforeOuterPostHit':True,'keenEyeRequiresOuterDamageTrue':True,
                    'cobblemonNonlethalPokemonHealthWriterOwnerGated':True,'unownedWildPersistentPokemonHpSyncProven':False,
                    **staging,
                    'typedHunterGrantCaptureSha256':sha((out/'origins/partybond/root/NativeHunterGrantCapture.class').read_bytes()),
                    'hunterDurableGrantProposalsAreAuditOnly':True,'nativeEncounterProviderProvisioned':False,
                    'verifiedActiveAffinityProviderProvisioned':False,'nativeHunterDamagePermitIssued':False,
                    'exactObserverGrantRetirementWired':True,'terminalEventsDispatchedLive':False,
                    'independentDeploymentAuthorityProvisioned':False,'nativePrivateSessionObserved':False}
        if include_root_bond:
            warrior_transform=warrior_transform_review(root,bonds,out,test_cp,java)
            warrior_transform.update(priest_transform_review(root,bonds,out,test_cp,java))
            warrior_transform.update(mage_transform_review(root,bonds,out,test_cp,java))
            warrior_transform.update(hunterAim_transform_review(root,bonds,out,test_cp,java))
            warrior_transform.update(rogue_transform_review(root,bonds,out,test_cp,java))
            exclusion_src=bonds/'native_damage'/'staging'/'PrivatePracticeMountExclusionTest.java'
            exclusion_out=root/'practice-exclusion';exclusion_out.mkdir()
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',test_cp,'-d',str(exclusion_out),str(exclusion_src)],cwd=root,check=True,timeout=45)
            exclusion=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(exclusion_out),test_cp)),
                'origins.partybond.root.PrivatePracticeMountExclusionTest',str(exclusion_src.parent)],cwd=root,text=True,timeout=45)
            lines=[line for line in exclusion.splitlines() if line.startswith('PASS Fabric Loader')]
            if len(lines)!=1:raise ValueError('Missing exact five-lane loader SAT proof')
            warrior_transform['privatePracticeMountExclusionOffline']=lines[0]
            warrior_transform['privatePracticeMountExclusionLive']=False
            warrior_transform['equippedProfileFenceOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.EquippedProfileFenceTest'],cwd=root,text=True,timeout=15).strip()
            gear_test=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.equipment.Stage33GearSlotProjectionTest'],cwd=root,text=True,timeout=60)
            if 'PASS 99 native physical/virtual equipment custody' not in gear_test:raise ValueError('missing exact ten-slot gear fixture')
            warrior_transform['stage33TenSlotGearSavedNativeOffline']=gear_test.strip()
            gear_op=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.equipment.Stage33GearOperationReceiptTest'],cwd=root,text=True,timeout=60)
            if 'PASS 15 exact Stage33 operation marker' not in gear_op:raise ValueError('missing exact native gear receipt fixture')
            warrior_transform['stage33GearReceiptAndWriterOffline']=gear_op.strip()
            gear_command=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.Stage33GearCommandTest'],cwd=root,text=True,timeout=30)
            if 'PASS 31 vanilla Brigadier gear command routes' not in gear_command:raise ValueError('missing exact gear command grammar')
            warrior_transform['stage33GearCommandOffline']=gear_command.strip()
            gear_wire=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.Stage33GearOperationWireTest'],cwd=root,text=True,timeout=30)
            if 'fb2a85af79510299098b59a2ce566481916f0f9672a4a23df9ffba0cefeb0772' not in gear_wire:raise ValueError('native gear wire differs from Python')
            warrior_transform['stage33GearWireOffline']=gear_wire.strip()
            gear_coordinator=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.Stage33GearCoordinatorTest'],cwd=root,text=True,timeout=30)
            if 'PASS native gear coordinator canonical intent binding' not in gear_coordinator:raise ValueError('missing gear common fence bridge fixture')
            warrior_transform['stage33GearCoordinatorOffline']=gear_coordinator.strip()
            signature_native=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.equipment.Stage33SignatureNativeFactoryTest',str(HERE.parents[2]/'equipment'/'stage33_signature_native_carriers.json')],cwd=root,text=True,timeout=60)
            if 'PASS 79 exact detached native signature carriers' not in signature_native:raise ValueError('signature physical carrier fixture missing')
            warrior_transform['stage33SignatureCarriersOffline']=signature_native.strip()
            basic_native=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.equipment.Stage33BasicNativeGearTest',str(HERE.parents[2]/'equipment'/'stage33_basic_native_index.json')],cwd=root,text=True,timeout=60)
            if 'PASS 384 native ordinary gear' not in basic_native:raise ValueError('ordinary physical gear fixture missing')
            warrior_transform['stage33BasicGearOffline']=basic_native.strip()
            corrected_gear_role=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.CorrectedGearRolePolicyTest',str(HERE.parents[2]/'equipment'/'corrected_woodland_gear_role_policy.json')],cwd=root,text=True,timeout=30)
            if 'PASS exact corrected Guardian fresh-title role policy' not in corrected_gear_role:raise ValueError('corrected Guardian ordinary role policy missing')
            warrior_transform['correctedGuardianGearRolePolicyOffline']=corrected_gear_role.strip()
            corrected_gear_combat=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.CorrectedGearCombatViewTest'],cwd=root,text=True,timeout=30)
            if 'PASS corrected gear role/title/equipped binding signature' not in corrected_gear_combat:raise ValueError('corrected gear native role-binding source proof missing')
            warrior_transform['correctedGearCombatOffline']=corrected_gear_combat.strip()
            corrected_talent=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.huntxp.CorrectedNineTalentBudgetTest',str(HERE.parents[2]/'combat'/'corrected_woodland_nine_talent_tree.json')],cwd=root,text=True,timeout=40)
            if 'corrected native nine-talent exact choices' not in corrected_talent:raise ValueError('corrected native talent budget detached evidence missing')
            warrior_transform['correctedNineTalentBudgetOffline']=corrected_talent.strip()
            corrected_talent_command=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.huntxp.CorrectedNineTalentCommandTest',str(HERE.parents[2]/'combat'/'corrected_woodland_nine_talent_tree.json')],cwd=root,text=True,timeout=40)
            if 'PASS 11 corrected talent command grammar' not in corrected_talent_command:raise ValueError('actual corrected native talent command contract drift')
            warrior_transform['correctedTalentCommandOffline']=corrected_talent_command.strip()


            gear_combat=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.Stage33GearCombatViewTest'],cwd=root,text=True,timeout=30)
            if 'PASS 17 ordinary gear bounded native stat projection' not in gear_combat:raise ValueError('exact basic gear combat stat projection failed')
            warrior_transform['stage33GearCombatViewOffline']=gear_combat.strip()

            visual_index=HERE.parents[2]/'equipment'/'stage33_basic_visual_index.json'
            basic_visual=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.equipment.Stage33BasicVisualIndexTest',str(HERE.parents[2]/'equipment'/'stage33_basic_native_index.json'),str(visual_index)],cwd=root,text=True,timeout=60)
            if 'PASS 254 exact optional preview item codec' not in basic_visual:raise ValueError('exact optional visual selector fixture missing')
            warrior_transform['stage33BasicVisualSelectorOffline']=basic_visual.strip()

            basic_index=HERE.parents[2]/'equipment'/'stage33_basic_native_index.json';basic_craft_index=HERE.parents[2]/'equipment'/'stage33_basic_craft_native_index.json'
            for cls,label,args in [('CorrectedGearReconnectProjectionTest','correctedGearReconnectOffline',[str(basic_index)]),('CorrectedPresentationCompositionUnitTest','correctedPresentationOffline',[]),('CorrectedPlayerGuideTest','correctedPlayerGuideOffline',[]),('CorrectedGearCraftCommandTest','correctedGearCraftCommandOffline',[str(basic_craft_index)]),('CorrectedGearDeathProjectionTest','correctedGearDeathProjectionOffline',[str(basic_index)])]:
                result=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.'+cls,*args],cwd=root,text=True,timeout=50)
                if 'PASS' not in result:raise ValueError('corrected native equipment or presentation evidence missing '+cls)
                warrior_transform[label]=result.strip()

            waypoint_labels=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.CorrectedNativeWaypointLabelsTest',str(HERE.parents[2]/'qa/evidence/Dec23-Woodland-Native-Waypoint-Labels-OFF.json')],cwd=root,text=True,timeout=30).strip()
            if 'PASS 152 exact physical native waypoint label' not in waypoint_labels:raise ValueError('corrected physical location presentation fixture missing')
            warrior_transform['correctedPhysicalWaypointLabelsOffline']=waypoint_labels

            for cls,label,marker in [('CorrectedEquipmentInteractionGateTest','correctedMarkedCarrierInteractionOffline','PASS 451'),('CorrectedPhysicalGearCustodyGateTest','correctedPhysicalGearCustodyOffline','PASS 18861')]:
                result=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.'+cls,str(basic_index)],cwd=root,text=True,timeout=50)
                if marker not in result:raise ValueError('corrected native marked equipment guard evidence missing '+cls)
                warrior_transform[label]=result.strip()

            basic_projection=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.equipment.Stage33BasicCraftProjectionTest',str(basic_craft_index),str(basic_index)],cwd=root,text=True,timeout=60)
            if 'PASS 633 native ordinary gear exact 126 craft projections' not in basic_projection:raise ValueError('basic paid craft projection missing')
            warrior_transform['stage33BasicGearCraftProjectionOffline']=basic_projection.strip()
            basic_receipt=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.equipment.Stage33BasicCraftReceiptTest',str(basic_craft_index),str(basic_index)],cwd=root,text=True,timeout=60)
            if 'PASS 15 exact basic craft Fabric same-file native receipt' not in basic_receipt:raise ValueError('basic native craft receipt missing')
            basic_golden=root/'basic-craft-golden.txt';basic_golden.write_text(basic_receipt)
            subprocess.run([sys.executable,'-B',str(HERE.parents[2]/'runtime'/'test_stage33_basic_craft_bridge.py')],cwd=root,env={**os.environ,'ORIGINS_BASIC_CRAFT_JAVA_GOLDEN':str(basic_golden)},check=True,timeout=60)
            warrior_transform['stage33BasicGearCraftReceiptOffline']=basic_receipt.strip()
            rank_golden=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.Stage33BasicCraftRankProofTest'],cwd=root,text=True,timeout=30)
            if 'PASS 8 exact signed earned rank/level/receipt scope and clock' not in rank_golden:raise ValueError('native basic profession rank proof failed')
            basic_rank_file=root/'basic-rank-golden.txt';basic_rank_file.write_text(rank_golden)
            subprocess.run([sys.executable,'-B',str(HERE.parents[2]/'runtime'/'test_stage33_basic_rank_authority.py')],cwd=root,env={**os.environ,'ORIGINS_BASIC_RANK_JAVA_GOLDEN':str(basic_rank_file)},check=True,timeout=60)
            warrior_transform['stage33BasicGearEarnedRankOffline']=rank_golden.strip()



            warrior_transform['stage33TenSlotGearMounted']=False
            warrior_transform['equippedProfileNativeReaderCompiled']=True
            warrior_transform['equippedProfileNativeObserved']=False
            warrior_transform['swinubNativeSightClosedTest']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSwinubMarkSightTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['swinubNativeSightObserved']=False
            warrior_transform['aronReservedGuardianChestOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.equipment.NativeReservedGuardianChestTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['aronIronBraceOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeAronIronBraceTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform.update(aron_transform_review(root,bonds,out,test_cp,java))
            warrior_transform.update(taillow_incoming_transform_review(root,bonds,out,test_cp,java))
            warrior_transform.update(white_seal_transform_review(root,bonds,out,test_cp,java))
            warrior_transform.update(corrected_guardian_class_transform_review(root,wildlife,out,test_cp,java))
            noeffect=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedOriginNoEffectFixtureTest'],cwd=root,text=True,timeout=40)
            if 'PASS 7' not in noeffect:raise ValueError('corrected native unchanged playerdata source receipt missing')
            warrior_transform['correctedOriginNoEffectOffline']=noeffect.strip()
            warrior_transform['correctedGuardianClassObserverClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedGuardianClassObserverTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['taillowIncomingThresholdOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateTaillowIncomingHookTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform.update(plain_executor_transform_review(root,bonds,out,test_cp,java))
            warrior_transform.update(workshop_executor_transform_review(root,bonds,out,test_cp,java))
            warrior_transform['litwickWicklightClosedTest']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeLitwickWicklightTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['litwickNativeDisplayObserved']=False
            warrior_transform['raltsWardBankOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.RaltsWardBankTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['raltsWardNativeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeRaltsWardTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['raltsNativeWardObserved']=False
            warrior_transform['piplupNativeWriterClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativePiplupTideSlideWriterTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['piplupNativeMoveObserved']=False
            warrior_transform['piplupPolicyOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.TideSlidePolicyTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['piplupExpiryOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.TideSlideExpiryTest'],cwd=root,text=True,timeout=15).strip()
            writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativePiplupTideSlideWriter$1'],text=True,timeout=15)
            if writer.count('method_5859:')!=1 or 'method_19538:' not in writer or 'NativePiplupTideSlideWriter.arrived:' not in writer or 'NativeTeleportReceipt.issued:' not in writer or 'NativeTeleportReceipt.sameIdle:' not in writer:
                raise ValueError('F017 native writer missing exact stock position write/readback')
            warrior_transform['piplupNativeWriterSinglePositionCall']=True
            warrior_transform['oshawottNativeShellGuardClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeOshawottShellDuelTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['oshawottNativeDamageObserved']=False
            warrior_transform['rattataNativeSuckerPunchClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeRattataSuckerPunchTest'],cwd=root,text=True,timeout=15).strip()
            writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeRattataSuckerPunch$1'],text=True,timeout=15)
            if writer.count('method_5643:')!=1 or 'method_6032:' not in writer or 'method_6067:' not in writer:
                raise ValueError('F006 native single damage/readback mismatch')
            warrior_transform['rattataNativeSingleHitCall']=True
            warrior_transform['rattataNativeDamageObserved']=False
            warrior_transform['hoothootNativeHealClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeHoothootDreamEaterTest'],cwd=root,text=True,timeout=15).strip()
            writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeHoothootDreamEater$1'],text=True,timeout=15)
            if writer.count('method_6025:')!=1 or 'method_6032:' not in writer or 'method_6063:' not in writer or 'method_5643:' in writer:
                raise ValueError('F013 native single heal/readback or no-damage boundary mismatch')
            warrior_transform['hoothootNativeSingleHealCall']=True
            warrior_transform['hoothootNativeHealObserved']=False
            warrior_transform['misdreavusNativeAstonishClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeMisdreavusAstonishTest'],cwd=root,text=True,timeout=15).strip()
            writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeMisdreavusAstonish$HostImpl'],text=True,timeout=15)
            if writer.count('method_5643:')!=1 or 'method_6032:' not in writer or 'method_6067:' not in writer:
                raise ValueError('F015 native single damage/readback mismatch')
            warrior_transform['misdreavusNativeSingleHitCall']=True
            warrior_transform['misdreavusNativeDamageObserved']=False
            warrior_transform['ruffletBraveStanceOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.RuffletBraveStanceTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['ruffletNativeBraveStanceClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeRuffletBraveStanceTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['ruffletNativeDamageObserved']=False
            warrior_transform['privateMitigationArbiterOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateMitigationArbiterTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['privateNativeMitigationCoordinatorClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateNativeMitigationCoordinatorTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['privateMitigationCoordinatorMounted']=False
            warrior_transform['privateCombatInputSchedulerOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateCombatInputSchedulerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['privateNativeCombatInputGateClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateNativeCombatInputGateTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['privateNativeCombatInputGateMounted']=False
            warrior_transform['privateAuthenticatedSessionLedgerOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateAuthenticatedSessionLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['privateNativeAuthenticatedAdmissionClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateNativeAuthenticatedAdmissionTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['privateNativeLifecycleMounted']=False
            warrior_transform['nativeWorkshopPlainWitnessClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.NativeWorkshopPlainWitnessTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['nativePlainExecutorWitnessClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.NativePlainExecutorWitnessTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['currentLifecycleCombatBridgeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CurrentLifecycleCombatAdmissionBridgeTest'],cwd=root,text=True,timeout=15).strip()
            southern_dispatch=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.PrivateNativeCombatInputGate','origins.partybond.root.CurrentLifecycleCombatAdmissionBridge','origins.partybond.root.PrivateNativeMitigationCoordinator'],text=True,timeout=15)
            if 'PrivateCombatInputScheduler.stage:' not in southern_dispatch or 'PrivateCombatInputScheduler.dispatch:' not in southern_dispatch or 'advanceBackground:' not in southern_dispatch or 'ServerTickEvents$EndTick' not in southern_dispatch or 'PrivateNativeCombatInputGate.advance:' not in southern_dispatch or 'NativeVulpixFireDebit' not in southern_dispatch:
                raise ValueError('southern exact input/background/current lifecycle/mitigation composition drift')
            warrior_transform['southernTypedDispatchMounted']=False
            exact_talent_tree=HERE.parents[2]/'combat'/'stage33_nine_talent_native_tree.json'
            warrior_transform['nineTalentCombatViewClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.huntxp.Stage33NineTalentCombatViewTest',str(exact_talent_tree)],cwd=root,text=True,timeout=15).strip()
            warrior_transform['nineClassTalentPlannerClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.Stage33ClassTalentPlannerTest',str(exact_talent_tree)],cwd=root,text=True,timeout=15).strip()
            warrior_transform['nineClassNativeEffectsClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.Stage33NativeClassEffectsTest'],cwd=root,text=True,timeout=15).strip()
            class_aid=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeStage33PriestAid','origins.partybond.root.NativeStage33ClassRinse','origins.partybond.root.NativeStage33ClassPace'],text=True,timeout=15)
            if class_aid.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in class_aid or 'method_26082:' not in class_aid or 'method_26835:' not in class_aid or 'Stage33ClassGuardBank.install:' not in class_aid or 'Stage33ClassTalentPlanner.selected:' not in class_aid:
                raise ValueError('native class skill/talent effect write or exact readback drift')
            warrior_transform['nineClassTalentEffectsMounted']=False
            shared_class_gate=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.PrivateNativeCombatInputGate','origins.partybond.root.NativeStage33PriestAid'],text=True,timeout=15)
            if 'PrivateCombatInputScheduler.reserveClassAction:' not in shared_class_gate or 'NativeStage33PriestAid.cast:' not in shared_class_gate or 'Stage33ClassGearProof.sameActor:' not in shared_class_gate or 'Stage33ClassProfileView.current:' not in shared_class_gate:
                raise ValueError('same-owner Bond/class scheduler or exact gear/profile effect composition drift')
            warrior_transform['sharedStage33ClassInputMounted']=False
            # Exact javap declaration slices: multiple independently verified native paths
            # must retain their own single-write invariant (not a relaxed class-wide count).
            def combat_method(bytecode, method):
                lines=bytecode.splitlines()
                signatures=[i for i,line in enumerate(lines) if line.startswith('  ') and not line.startswith('   ') and line.endswith(';')]
                found=[i for i in signatures if f' {method}(' in lines[i]]
                if len(found)!=1:
                    raise ValueError(f'expected one exact javap method declaration for {method}, got {len(found)}')
                start=found[0]
                stop=next((i for i in signatures if i>start),len(lines))
                return '\n'.join(lines[start:stop])
            def combat_native(class_name):
                return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                    'origins.partybond.root.'+class_name],text=True,timeout=15)
            def combat_calls(code, exact, required=(), forbidden=()):
                return all(code.count(k)==n for k,n in exact.items()) and all(k in code for k in required) and all(k not in code for k in forbidden)
            guardian_class=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.nativeproof.CorrectedGuardianClassObserver'],text=True,timeout=15)
            guardian_class_observation=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.nativeproof.CorrectedGuardianClassObserver$Observation'],text=True,timeout=15)
            if not combat_calls(combat_method(guardian_class,'arm'),{'Method mount:':1},('FabricLoader.isModLoaded:',),('CommandDispatcher.register:',)) or not combat_calls(combat_method(guardian_class,'armWoodland'),{'Method mount:':1},('plannedMode:','matchesActualClassOrigin:','method_3788:','isAssignableFrom:'),('CommandDispatcher.register:',)) or not combat_calls(combat_method(guardian_class,'mount'),{'CommandDispatcher.register:':1},('method_9235:','method_9247:')) or not combat_calls(combat_method(guardian_class,'pump'),{'method_1180:':1,'method_55410:':1,'plannedOperation:':1,'observed:':1},('plannedMode:','Method planCurrent:','retains:','FiftyRegionalAdmission.actor:','Method sameInventory:'),('method_44252:','method_9249:','method_5643:')) or not combat_calls(combat_method(guardian_class,'execute'),{'method_1180:':1,'method_55410:':1,'reserve:':1,'observed:':1},('FiftyRegionalAdmission.actor:','Method sameInventory:','exactSelectedRuntime:','Method adopted:'),('method_44252:','method_9249:','method_5643:')) or not combat_calls(combat_method(guardian_class_observation,'current'),{'FiftyRegionalAdmission.actor:':1},('exactSelectedRuntime:','retains:','CorrectedGuardianClassObserver.sameInventory:')) or not combat_calls(combat_method(guardian_class,'head'),{'Method exactStack:':1,'Method capture:':1}) or not combat_calls(combat_method(guardian_class,'tail'),{'Method exactStack:':1}):
                raise ValueError('corrected Guardian native private command accepted witness, fresh score commit or exact current proof drift')
            class_strike=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeStage33ClassStrike'],text=True,timeout=15)
            if class_strike.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in class_strike or 'Stage33ClassGearProof.project:' not in class_strike or 'Stage33ClassCooldownLedger.reserveRecovery:' not in class_strike or 'NativeStage33ClassStrike$Skill' not in shared_class_gate:
                raise ValueError('exact shared native class strike, power or non-cooldown recovery composition drift')
            warrior_transform['stage33ClassStrikeMounted']=False
            class_gear=combat_native('Stage33ClassGearProof')
            class_aid=combat_native('NativeStage33PriestAid')
            if not combat_calls(combat_method(class_gear,'project'),{'Stage33GearCombatView$Verified.project:':1,'CorrectedGearCombatView$Verified.project:':1}) or not combat_calls(combat_method(class_gear,'sameActor'),{'Stage33GearCombatView$Verified.sameActor:':1,'CorrectedGearCombatView$Verified.sameActor:':1}) or not combat_calls(combat_method(class_gear,'exact'),{'Stage33ClassProfileView.correctedSelected:':1,'Stage33ClassProfileView.sameLoadout:':1,'Stage33ClassProfileView.fields:':1}) or not combat_calls(combat_method(class_strike,'gear'),{'Authority.gear:':1,'Authority.correctedGear:':1,'Stage33ClassGearProof.exact:':1}) or not combat_calls(combat_method(class_aid,'gear'),{'Authority.gear:':1,'Authority.correctedGear:':1,'Stage33ClassGearProof.exact:':1}):
                raise ValueError('legacy and corrected native class gear exact profile/typed projection separation drift')
            warrior_transform['correctedClassProfileReaderClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.huntxp.Stage33CorrectedClassProfileTest'],cwd=root,text=True,timeout=15).strip()
            corrected_early=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.huntxp.Stage33CorrectedOriginCombatView'],text=True,timeout=15)
            corrected_earned=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.huntxp.Stage33SelectedEarnedCombatView'],text=True,timeout=15)
            if not combat_calls(combat_method(corrected_early,'current'),{'CorrectedOriginNativeSave.currentRead:':1,'correctedGuardianClassLineage:':1,'exactSelectedEmptyTalentCustody:':1},('Method lineage:','exactClassIdentity:')) or not combat_calls(combat_method(corrected_earned,'current'),{'FiftyCurrentHuntProfileProof.observe:':1,'exactGuardianOriginLineage:':1,'exactCorrectedTalentCustody:':1,'Method exactTalent:':2},('Method base:','exactClassIdentity:')) or not combat_calls(combat_method(corrected_earned,'exactTalent'),{'Verified.sameProfile:':1,'Verified.current:':1,'Verified.role:':1,'Verified.level:':1}) or not combat_calls(combat_method(corrected_earned,'choice'),{'Verified.choice:':1}) or not combat_calls(combat_method(shared_class_gate,'classScope'),{'Stage33ClassProfileView.correctedSelected:':1,'NativeRootBondEligibility$PrivateAdmission.current:':1,'NativeEarnedTalentLedger.current:':1},('Stage33ClassProfileView.current:','ClassAuthority.current:')):
                raise ValueError('corrected native class current exact proof/independent admission separation drift')
            warrior_transform['correctedClassProfileBoundToLivePlayer']=False
            class_cast=combat_method(class_strike,'cast')
            class_guard=combat_native('NativeStage33ClassGuardDebit')
            if not combat_calls(class_cast,{'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'Stage33ClassGuardBank.install:':1,'NativeStage33ClassRinse.apply:':1,'NativeF023SlowLeaseBank.apply:':1},('Stage33ClassGearProof.project:','Stage33ClassCooldownLedger.reserveRecovery:')) or not combat_calls(combat_method(class_strike,'observeGuard'),{'NativeStage33ClassGuardDebit$Hit.current:':1}) or not combat_calls(combat_method(class_guard,'afterNativeDamage'),{'NativeRaltsWardDebit.boundedReadback:':1,'Stage33ClassGuardBank.finish:':1}) or 'classGuardObserved' not in shared_class_gate:
                raise ValueError('Stage33 Warrior Front Guard exact mitigation/readback and class route drift')
            warrior_transform['stage33WarriorFrontMounted']=False
            guardian_action=combat_native('NativeStage33GuardianAction')
            guardian_debit=combat_native('NativeStage33GuardianDebit')
            guardian_focus=combat_native('NativeStage33GuardianFocus')
            if not combat_calls(combat_method(guardian_action,'cast'),{'CorrectedGearCombatView$Verified.project:':1,'Stage33ClassCooldownLedger.reserveGuardianRecovery:':1,'Stage33ClassCooldownLedger.settleGuardianRecovery:':1,'Stage33GuardianTalentPlan.plan:':1,'Stage33GuardianGuardBank.install:':1,'NativeStage33GuardianFocus.acquire:':1,'CorrectedGearCombatView$Verified.sameActor:':1,'ShieldCustody.current:':3},(),('method_5643:','method_6025:')) or not combat_calls(combat_method(guardian_debit,'exact'),{'ShieldCustody.nativeCurrent:':1}) or not combat_calls(combat_method(guardian_debit,'beforeNativeAbsorption'),{'Stage33GuardianGuardBank.debit:':1}) or not combat_calls(combat_method(guardian_debit,'afterNativeDamage'),{'NativeRaltsWardDebit.boundedReadback:':1,'Stage33GuardianGuardBank.finish:':1}) or not combat_calls(combat_method(guardian_focus,'acquire'),{'PokemonEntity.method_5980:':1,'PokemonEntity.method_5968:':1,'Authority.settled:':1},('Method canAcquire:',)) or not combat_calls(combat_method(guardian_focus,'release'),{'PokemonEntity.method_5980:':1,'PokemonEntity.method_5968:':2,'Authority.owns:':1}) or 'NativeStage33GuardianAction.cast:' not in shared_class_gate:
                raise ValueError('corrected Guardian exact native shield authority, stock focus/mitigation, persisted cooldown or typed dispatch drift')
            guardian_bank=combat_native('Stage33GuardianGuardBank')
            guardian_ledger=combat_native('Stage33ClassCooldownLedger')
            if not combat_calls(combat_method(guardian_action,'candidateOnly'),{'Stage33GuardianTalentPlan.requireTree:':1}) or not combat_calls(combat_method(guardian_bank,'debit'),{'Stage33GuardianTalentPlan$Plan.first:':1,'Field origins/partybond/root/Stage33GuardianGuardBank$Entry.firstUsed:':1}) or not combat_calls(combat_method(guardian_bank,'finish'),{'Field origins/partybond/root/Stage33GuardianGuardBank$Entry.firstUsed:':1}) or not combat_calls(combat_method(guardian_ledger,'settleGuardianRecovery'),{'Method withLock:':1}):
                raise ValueError('corrected Guardian exact pinned talent first-hit/real durable recovery settlement drift')
            warrior_transform['stage33GuardianNativeActionsClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.Stage33GuardianNativeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['stage33GuardianNativeActionsMounted']=False
            starly=combat_native('NativeStarlyFlockline')
            if not combat_calls(combat_method(starly,'cast'),{'PokemonEntity.method_5643:':1,'NativeWildDamageEvidence.settle:':1,'StarlyCooldownLedger.reserve:':1,'Authority.rhythmSettled:':1},('Method direct:','Authority.retained:'),('method_6025:','method_5980:')) or not combat_calls(combat_method(starly,'observeBasic'),{'NativeWildDamageEvidence$Evidence.confirmedTarget:':1,'StarlyCooldownLedger.reserve:':1,'Authority.ordinaryBasic:':1},('NativeWildDamageEvidence$Evidence.fieldKey:',)) or not combat_calls(combat_method(starly,'survey'),{'DreepyLaneContact.starlyDiveContact:':1},('Method crossfire:','method_26206:')) or 'NativeStarlyFlockline.cast:' not in shared_class_gate or not combat_calls(combat_method(shared_class_gate,'retainSouthernBackground'),{},('NativeStarlyFlockline',)):
                raise ValueError('F027 exact native direct hit, ordinary Keen Eye, grounded line/cone or common typed background route drift')
            warrior_transform['starlyFlocklineClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeStarlyFlocklineTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['starlyFlocklineMounted']=False
            swinub=combat_native('NativeSwinubScentline')
            if not combat_calls(combat_method(swinub,'cast'),{'PokemonEntity.method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeF023SlowLeaseBank.apply:':1,'Authority.markSettled:':1,'Authority.trailPlaced:':1},('SwinubCooldownLedger.reserve:',)) or not combat_calls(combat_method(swinub,'pulse'),{'PokemonEntity.method_5643:':1,'NativeWildDamageEvidence.settle:':1,'Authority.trailCrossed:':1,'Authority.reserveTrail:':1,'DreepyLaneContact.swinubTrailContact:':2},('Method ray:',),('NativeF023SlowLeaseBank.apply:',)) or not combat_calls(combat_method(swinub,'advance'),{'NativeTeleportReceipt.sameIdle:':1,'SwinubCooldownLedger.reserve:':1,'Authority.exactMotion:':1,'Method pulse:':1}) or not combat_calls(combat_method(swinub,'survey'),{'DreepyLaneContact.swinubProbeContact:':1},('Method cone:','method_26206:')) or 'NativeSwinubScentline.cast:' not in shared_class_gate or not combat_calls(combat_method(shared_class_gate,'retainSouthernBackground'),{},('NativeSwinubScentline',)):
                raise ValueError('F028 native unique mark, grounded sweep, exact slow and genuine trail crossing or typed background drift')
            warrior_transform['swinubScentlineClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSwinubScentlineTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['swinubScentlineMounted']=False
            zorua=combat_native('NativeZoruaMirage')
            if not combat_calls(combat_method(zorua,'cast'),{'PokemonEntity.method_5643:':1,'NativeWildDamageEvidence.settle:':1,'method_5784:':1,'NativeTeleportReceipt.sameIdle:':3,'NativeF023SlowLeaseBank.apply:':1,'Authority.imagePlaced:':1,'Authority.moved:':1},('Method armIllusion:',),('method_5859:',)) or not combat_calls(combat_method(zorua,'movement'),{'NativeDiglettBurrow.zoruaSweep:':1,'Authority.unrooted:':1},('Authority.movementAllowed:',)) or not combat_calls(combat_method(zorua,'advance'),{'method_14166:':1},(),('method_5643:','method_5980:')) or not combat_calls(combat_method(zorua,'beginBasic'),{'Authority.ordinaryRetained:':1,'NativeWildDamageEvidence.observe:':1},(),('method_5643:',)) or not combat_calls(combat_method(zorua,'finishBasic'),{'NativeWildDamageEvidence.settle:':1,'Authority.ordinarySettled:':1},(),('method_5643:',)) or 'NativeZoruaMirage.cast:' not in shared_class_gate:
                raise ValueError('F031 exact native ground movement/owner cue/rear damage or original-event-only Illusion readback drift')
            warrior_transform['zoruaMirageClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeZoruaMirageTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['zoruaMirageMounted']=False
            litwick=combat_native('NativeLitwickField')
            wick=combat_native('NativeLitwickWicklight')
            wick_logic=combat_native('LitwickWicklight')
            if not combat_calls(combat_method(litwick,'cast'),{'PokemonEntity.method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeF023SlowLeaseBank.apply:':1,'NativeLitwickWicklight.consume:':1,'LitwickSpellCooldownLedger.reserve:':2,'Method directFlash:':1}) or not combat_calls(combat_method(litwick,'pulse'),{'PokemonEntity.method_5643:':1,'NativeWildDamageEvidence.settle:':1,'LitwickSpellCooldownLedger.recognizes:':1,'Authority.reservePulse:':1},('Authority.burnAccepted:',),('NativeF023SlowLeaseBank.apply:',)) or not combat_calls(combat_method(wick,'consume'),{'LitwickWicklight.consumeExact:':1}) or not combat_calls(combat_method(wick_logic,'consumeExact'),{'Method update:':1}) or not combat_calls(combat_method(wick,'cast'),{'LitwickSpellCooldownLedger.reserve:':1,'LitwickWicklight.update:':1}) or 'NativeLitwickField.cast:' not in shared_class_gate:
                raise ValueError('F014 exact single focus consumption, direct/pulse readback, instant slow or durable final-pulse custody drift')
            warrior_transform['litwickFieldClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeLitwickFieldTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['litwickFieldMounted']=False
            flash=combat_native('NativeLitwickFlashDebit')
            if not combat_calls(combat_method(flash,'beforeNativeAbsorption'),{'NativeLitwickField.beginIncoming:':1}) or not combat_calls(combat_method(flash,'afterNativeDamage'),{'NativeRaltsWardDebit.boundedReadback:':1,'NativeLitwickField.finishIncoming:':1}) or not combat_calls(combat_method(litwick,'beginIncoming'),{'LitwickSpellCooldownLedger.reserve:':1,'LitwickSpellCooldownLedger.retains:':1}) or not combat_calls(combat_method(litwick,'finishIncoming'),{'LitwickSpellCooldownLedger.retains:':1}) or not combat_calls(combat_method(litwick,'pulse'),{},('Authority.burnAccepted:',),('Method directFlash:','LitwickSpellCooldownLedger.reserve:')) or 'NativeLitwickFlashDebit' not in southern_dispatch:
                raise ValueError('F014 shared exclusive Fire mitigation, actual incoming readback or single direct-only shared ICD composition drift')
            warrior_transform['litwickFlashMounted']=False
            piplup=combat_native('NativePiplupRanged')
            piplup_slide=combat_native('NativePiplupTideSlideWriter')
            piplup_commit=combat_native('NativePiplupTideSlideWriter$1')
            if not combat_calls(combat_method(piplup,'cast'),{'PokemonEntity.method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeF023SlowLeaseBank.apply:':1,'NativePiplupTideSlideWriter.acknowledgedLanding:':1,'NativePiplupTideSlideWriter.consumeLanding:':1,'PiplupCooldownLedger.reserve:':1}) or not combat_calls(combat_method(piplup_slide,'acknowledgedLanding'),{'NativeTeleportReceipt.acknowledged:':1}) or not combat_calls(combat_method(piplup_slide,'consumeLanding'),{'Method acknowledgedLanding:':1}) or not combat_calls(combat_method(piplup_commit,'commit'),{'method_5859:':1,'NativeTeleportReceipt.issued:':1,'PiplupCooldownLedger.reserve:':1}) or not combat_calls(combat_method(piplup,'advance'),{'NativeTeleportReceipt.sameIdle:':1,'Authority.exactMotion:':1}) or not combat_calls(combat_method(piplup,'rangedSource'),{'class_1676.method_24921:':1}) or not combat_calls(combat_method(piplup,'beginBasic'),{'PiplupCooldownLedger.reserve:':1,'NativeWildDamageEvidence.observe:':1},(),('method_5643:',)) or not combat_calls(combat_method(piplup,'finishBasic'),{'NativeWildDamageEvidence.settle:':1,'Authority.rangedSettled:':1},(),('method_5643:',)) or 'NativePiplupRanged.cast:' not in shared_class_gate:
                raise ValueError('F017 native direct/slow, exact acknowledged Tide Slide landing, durable movement or original-event-only projectile hit drift')
            warrior_transform['piplupRangedClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativePiplupRangedTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['piplupRangedMounted']=False

            warrior_transform['currentFabricCombatLifecycleClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.FabricCurrentCombatLifecycleClosedTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['currentCombatCallbackFenceOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.CurrentCombatCallbackFenceTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['expandedRehearsalAdmissionOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.ExpandedRehearsalAdmissionTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['expandedCombatLifecycleClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.FabricExpandedCombatLifecycleClosedTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['successorRehearsalAdmissionOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.SuccessorRehearsalAdmissionTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['successorCombatLifecycleClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.FabricSuccessorCombatLifecycleClosedTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['guardianSelectionLeaseClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.GuardianSelectionLeaseTest'],cwd=root,text=True,timeout=15).strip()
            guardian_clock=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(runtime),
                'net.minecraft.class_3149'],text=True,timeout=15).split('method_13783(com.mojang.brigadier.context.CommandContext)',1)[1].split('\n\n',1)[0]
            if 'class_3218.method_8510:()J' not in guardian_clock or 'long 2147483647l' not in guardian_clock or 'lrem' not in guardian_clock:
                raise ValueError('Guardian exact native gametime scoreboard query drift')
            warrior_transform['guardianSelectionAuthorityMounted']=False
            warrior_transform['regionalStagedAdmissionClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.RegionalStagedRehearsalAdmissionTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['regionalCombatAndGuardianClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.FabricRegionalCombatLifecycleClosedTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['regionalHuntProgressionSnapshotClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.FabricHuntProgressionSnapshotTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['lateCommercialAdmissionClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.LateCommercialRehearsalAdmissionTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['lateNativePackInventoryClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.LateNativePackInventoryTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['lateOperatorAuthorityClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.LateCommercialOperatorAuthorityTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['lateNativeLifecycleRegistrationClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.LateNativeLifecycleRegistrationTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['lateWorkshopScopeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.LateWorkshopScopeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['commercialHabitatCuesClosed']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.commercial.habitats.CommercialHabitatCueTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['renewableNativeBattleBridgeClosed']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.RenewableNativeBattleBridgeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['renewableNativeSaveBoundaryClosed']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.RenewableNativeSaveBoundaryTest'],cwd=root,text=True,timeout=15).strip()
            for name,klass in (('fiftyRegionalAdmissionClosed','origins.nativeproof.FiftyRegionalAdmissionTest'),('fiftyNativeSaveBoundaryClosed','origins.nativeproof.FiftyNativeSaveBoundaryTest'),('renewableNativeReceiptSpoolClosed','origins.nativeproof.RenewableNativeReceiptSpoolTest'),('finalPhysicalStageScopeClosed','origins.workshop.FinalPhysicalStageScopeTest'),('fiftyNativeBattleClosed','origins.nativeproof.FiftyNativeBattleBridgeTest'),('fiftyManagedSpawnClosed','origins.nativeproof.FiftyManagedSpawnHostTest'),('fiftyFirstEngagementClosed','origins.nativeproof.FiftyFirstEngagementHostTest'),('fiftySpawnReceiptWorkerClosed','origins.nativeproof.FiftySpawnReceiptWorkerTest'),('fiftyStageDiskWitnessClosed','origins.nativeproof.FiftyStage33FileWitnessTest'),('fiftyOriginProfileClosed','origins.nativeproof.FiftyOriginProfileTest'),('fiftyTemperamentClosed','origins.nativeproof.FiftyTemperamentHostTest'),('stage33CompositionClosed','origins.qa.lifecycle.Stage33RuntimeCompositionTest'),('fiftyNativeXpClosed','origins.huntxp.FiftyHuntXpNativeTest'),('starterServiceClosed','origins.workshop.FinalStarterServiceReceiptTest')):
                warrior_transform[name]=subprocess.check_output([java,'-ea','-cp',frostpine_cp,klass],cwd=root,text=True,timeout=20).strip()
            reward_fixture=root/'dungeon-reward-golden'
            reward_native=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',frostpine_cp,'origins.huntxp.FiftyHuntXpNativeTest',str(reward_fixture)],cwd=root,text=True,timeout=60)
            subprocess.run([sys.executable,'-B',str(HERE.parents[2]/'encounters'/'test_native_stage33_rewards.py')],cwd=root,env={**os.environ,'ORIGINS_DUNGEON_REWARD_WIRE_FIXTURE':str(reward_fixture)},check=True,timeout=90)
            warrior_transform['stage33DungeonRewardSameProfileOffline']=reward_native.strip()
            migration=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',frostpine_cp,'origins.huntxp.DungeonRewardFirstServiceProofTest'],cwd=root,text=True,timeout=60)
            warrior_transform['stage33FirstServiceDungeonRewardOffline']=migration.strip()
            ordinary_policy=HERE.parents[2]/'qa/evidence/Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json'
            ordinary_floor=HERE.parents[2]/'qa/evidence/Dec22-Corrected-Woodland-Ordinary-Body-Floor-OFF.json'
            corrected_composition=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedWoodlandRuntimeCompositionTest'],cwd=root,text=True,timeout=20)
            if 'PASS 11 corrected Woodland whole-runtime composition' not in corrected_composition:raise ValueError('corrected full-runtime actual adapter admission drift')
            warrior_transform['correctedWoodlandCompositionOffline']=corrected_composition.strip()
            for name,klass in (('correctedWoodlandOperatorOffline','CorrectedWoodlandRuntimeOperatorTest'),
                               ('correctedWoodlandBootSpoolOffline','CorrectedWoodlandBootSpoolTest'),
                               ('correctedFieldWireOffline','CorrectedFieldWireTest')):
                warrior_transform[name]=subprocess.check_output([java,'-ea','-cp',(frostpine_cp if klass=='CorrectedFieldWireTest' else test_cp),'origins.nativeproof.'+klass],cwd=root,text=True,timeout=30).strip()
            warrior_transform['correctedOrdinaryCatalogOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedOrdinarySiteCatalogTest',str(ordinary_policy),str(ordinary_floor)],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedClassFieldV3CatalogOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedClassFieldV3CatalogTest',str(ordinary_policy),str(ordinary_floor),str(HERE.parents[2]/'wildlife'/'class-field-v3')],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedSupportFieldCatalogOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedSupportFieldCatalogTest',str(ordinary_policy),str(ordinary_floor),str(HERE.parents[2]/'wildlife'/'support-field-v1')],cwd=root,text=True,timeout=20).strip()


            ecology_book=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedBalancedEcologyReviewBookTest',str(HERE.parents[2]/'qa/evidence/Dec23-Ecology-Balanced-72-and-Conditional-Habitats-OFF.json')],cwd=root,text=True,timeout=30).strip()
            if 'PASS typed exact 51-seat dry + 51-seat conditional review' not in ecology_book:raise ValueError('corrected separate ecology review book regression')
            warrior_transform['correctedBalancedEcologyReviewOffline']=ecology_book

            warrior_transform['correctedOrdinaryCompositionUnitOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedOrdinaryCompositionUnitTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedManaStaminaMailboxOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedCombatResourceMailboxTest'],cwd=root,text=True,timeout=25).strip()
            corrected_combat_events=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedCombatEventWindowTest'],cwd=root,text=True,timeout=25).strip()
            if 'Corrected Combat exact event/phase scheduler detached checks=' not in corrected_combat_events:raise ValueError('corrected real scheduler/event window regression')
            warrior_transform['correctedCombatEventWindowOffline']=corrected_combat_events
            exact_roots=root/'corrected-exact-roots.tsv'
            subprocess.run([sys.executable,'-B',str(bonds/'root_policy'/'generate_corrected_exact_roots.py'),'--out',str(exact_roots)],cwd=root,check=True,timeout=20,capture_output=True,text=True)
            corrected_combat_roster=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedCombatRosterTest',str(exact_roots)],cwd=root,text=True,timeout=25).strip()
            if '224 candidate typed routes, 76/90 families' not in corrected_combat_roster:raise ValueError('corrected combat native typed candidate roster drift')
            warrior_transform['correctedCombatRosterOffline']=corrected_combat_roster
            for name,klass in (('correctedFieldProfileOffline','CorrectedFieldProfileSourceTest'),('correctedAronOffline','CorrectedAronNativeTest')):
                warrior_transform[name]=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.partybond.root.'+klass],cwd=root,text=True,timeout=30).strip()
            warrior_transform['correctedHunterV2Offline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.partybond.root.CorrectedHunterV2NativeTest',str(bonds/'root_policy'/'corrected_hunter_v2-balance-review.json'),str(bonds/'root_policy'/'corrected_combat_base_curve_v2.tsv')],cwd=root,text=True,timeout=30).strip()
            if canonical_catalog is not None:
                warrior_transform['correctedDuskullFieldPrepOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.partybond.root.CorrectedDuskullFieldPreparationTest',str(exact_roots),str(Path(canonical_catalog).resolve(strict=True))],cwd=root,text=True,timeout=30).strip()
            warrior_transform['correctedDropHardCapacityOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.wilddrops.CorrectedDropHostCapacityTest'],cwd=root,text=True,timeout=30).strip()
            runtime_dir=HERE.parents[2]/'runtime'
            warrior_transform['correctedPrivateBootHostsOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedPrivateBootHostsTest'],cwd=root,text=True,timeout=30).strip()
            warrior_transform['correctedProgressionPreclaimOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.huntxp.CorrectedProgressionPreclaimTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedProgressionNativeWire']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.huntxp.CorrectedProgressionWireTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedClassFieldFactoryOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedClassFieldFactoryTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedSupportFieldCooldownOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.partybond.root.CorrectedSupportFieldCooldownLedgerTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedManifestPreflightOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedPrivateRuntimeManifestTest'],cwd=root,text=True,timeout=25).strip()
            warrior_transform['correctedSixClassTalentMatrixOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.partybond.root.CorrectedSixClassTalentMatrixTest',str(HERE.parents[2]/'combat'/'stage33_nine_talent_native_tree.json'),str(HERE.parents[2]/'combat'/'corrected_woodland_nine_talent_tree.json')],cwd=root,text=True,timeout=60).strip()
            if 'PASS all six role talent trees, exact 108 branches' not in warrior_transform['correctedSixClassTalentMatrixOffline']:raise ValueError('exact six-role talent matrix missing')
            for label,klass,marker in [('correctedGuardArbitrationOffline','CorrectedClassGuardChoiceTest','checks=14'),('correctedSphealCooldownOffline','CorrectedSphealInstantCooldownLedgerTest','checks=12'),('correctedSphealBraceOffline','SphealBreakwaterBraceTest','checks=16'),('correctedSquirtleBraceOffline','SquirtleShellBraceTest','checks=36'),('correctedGuardianSelfStanceOffline','NativeGuardianSelfStanceTest','checks=33'),('correctedOnixCrossingOffline','OnixDirectionalCrossingTest','checks=26')]:
                value=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.partybond.root.'+klass],cwd=root,text=True,timeout=25).strip()
                if marker not in value:raise ValueError('missing exact guard policy fixture '+klass)
                warrior_transform[label]=value


            warrior_transform['correctedFieldRetaliationReviewOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedFieldRetaliationTest',str(HERE.parents[2]/'wildlife'/'corrected-class-field-defensive-swinub-review.json')],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedProfessionDirectCommandOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.workshop.CorrectedProfessionCommandIngressTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedSignatureVisualReviewOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.equipment.CorrectedSignatureVisualReviewTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedSignatureVisualSpoolOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.equipment.CorrectedSignatureVisualSpoolTest'],cwd=root,text=True,timeout=20).strip()


            warrior_transform['correctedFieldLethalWindow']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedFieldLethalWindowTest'],cwd=root,text=True,timeout=20).strip()
            root_env={**os.environ,'PYTHONPATH':os.pathsep.join(str(HERE.parents[2]/x) for x in ('encounters','runtime','wildlife','economy','equipment'))}
            subprocess.run([sys.executable,'-B','-m','unittest','test_corrected_progression_worker.Test.test_progression_worker_exact_dual_lane'],cwd=root,env=root_env,check=True,timeout=45)
            subprocess.run([sys.executable,'-B','-m','unittest','test_corrected_owner_cache_publisher','test_corrected_integrated_worker_bootstrap','test_corrected_class_field_combat_journal','test_corrected_class_field_v3_journal','test_corrected_support_field_journal'],cwd=root,env=root_env,check=True,timeout=60)
            warrior_transform['correctedOwnerFirstPhaseAndClassFieldOffline']='Actual SQLite pre-mux read-only owner cache handoff and independently shared physical mode class-field custody; no live authenticated runtime'

            warrior_transform['correctedProgressionRewardAndXpOffline']='Actual signed native-shaped file ingress, exact selected SQLite guardian/ordinary journals and common owner reserve/freeze/start/receipt/release; no authenticated native grant'
            wire=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.huntxp.CorrectedProgressionWireTest','frame'],cwd=root,text=True,timeout=20).strip().splitlines()
            fixture=root/'progression-java-frame.txt';fixture.write_text('\n'.join(wire)+'\n')
            subprocess.run([sys.executable,'-B','-c',"from pathlib import Path; from native_stage33_scheduler import signed; import sys; r,t=Path(sys.argv[1]).read_text().splitlines(); v=signed(bytes.fromhex(r),t,bytes([1])*32,'ORIGINS-CORRECTED-PROGRESSION-NATIVE-FRAME-V1'); assert v['observed']==1<<34 and v['freshOrigin'] is None; w=v['ordinaryXp']; assert signed(bytes.fromhex(w['raw']),w['tag'],bytes([3])*32,'ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-PROFILE-V1')['xp']==4",str(fixture)],cwd=root,env=root_env,check=True,timeout=20)
            warrior_transform['correctedProgressionCrossWire']='Actual Java encoder → Python canonical signature verification; 64-bit saved tick and explicit null'

            warrior_transform['correctedDungeonRoomGeometryOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedPartyDungeonRoomGeometryTest',str(HERE.parents[2]/'encounters/native_pair')],cwd=root,text=True,timeout=30).strip()
            warrior_transform['correctedHudPacketsOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.equipment.CorrectedHudPacketArbiterTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['correctedHudTransformsOffline']=corrected_hud_transform_review(root,wildlife,out,test_cp,java)
            warrior_transform['correctedCombatAssemblyOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.partybond.root.CorrectedCombatRuntimeAssemblyTest',str(exact_roots),str(bonds/'root_policy'/'corrected_combat_base_curve_v2.tsv'),str(HERE.parents[2]/'combat/stage33_nine_talent_native_tree.json'),str(HERE.parents[2]/'combat/corrected_woodland_nine_talent_tree.json')],cwd=root,text=True,timeout=40).strip()
            flight_worker=wildlife/'renewable_population'/'test_corrected_flight_lifecycle_worker.py'
            subprocess.run([sys.executable,'-B',str(flight_worker)],cwd=root,env={**os.environ,'ORIGINS_FLIGHT_PORT_CP':frostpine_cp},check=True,timeout=90)
            warrior_transform['correctedFlightLifecycleOffline']='Actual native compiled port, Python SQLite source and independent saved-absence fixture passed; no live mount'

            origin_fixture=root/'origin-control-fixture'
            subprocess.run([sys.executable,'-B',str(runtime_dir/'test_corrected_origin_worker_loop.py')],cwd=root,env={**os.environ,'ORIGIN_WORKER_CONTROL_FIXTURE':str(origin_fixture)},check=True,timeout=45)
            subprocess.run([sys.executable,'-B',str(runtime_dir/'test_corrected_origin_worker.py')],cwd=root,check=True,timeout=45)
            warrior_transform['correctedOriginGateProfileOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedOriginProfileTest'],cwd=root,text=True,timeout=30).strip()
            warrior_transform['correctedOriginWorkerFrameOffline']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedOriginWorkerControlFixtureTest',str(origin_fixture)],cwd=root,text=True,timeout=20).strip()
            subprocess.run([sys.executable,'-B',str(HERE.parents[2]/'encounters'/'test_selected_hunt_xp.py'),'Test.test_shared_corrected_whole_terminal_ingress'],cwd=root,check=True,timeout=45)
            warrior_transform['correctedEarnedLatestJournalOffline']='Actual shared corrected XP fixture latest-profile and changed revision/refusals passed; no native player'

            owner_fixture=root/'owner-cache-fixture';owner_mailbox=root/'owner-cache-private'/'frame';world_fixture=root/'owner-cache-world';world_fixture.mkdir()
            subprocess.run([sys.executable,'-B',str(runtime_dir/'test_corrected_owner_cache.py')],cwd=root,env={**os.environ,'ORIGINS_CORRECTED_OWNER_CACHE_FIXTURE':str(owner_fixture),'ORIGINS_CORRECTED_OWNER_CACHE_MAILBOX':str(owner_mailbox)},check=True,timeout=30)
            warrior_transform['correctedOwnerCacheOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.CorrectedOwnerCoordinatorCacheTest',str(owner_fixture),str(owner_mailbox),str(world_fixture)],cwd=root,text=True,timeout=25).strip()
            death_cache=root/'death-owner-cache-fixture.txt'
            death_env={**os.environ,'ORIGINS_DEATH_OWNER_CACHE_FIXTURE':str(death_cache),'PYTHONPATH':os.pathsep.join(str(HERE.parents[2]/x) for x in ('runtime','equipment','economy','encounters'))}
            subprocess.run([sys.executable,'-B','-m','unittest','test_corrected_gear_death_journal.DeathHold.test_death_hold_persists_beyond_ordinary_window_and_exact_replacement'],cwd=root,env=death_env,check=True,timeout=45)
            warrior_transform['correctedOwnerDeathRosterOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.CorrectedDeathOwnerCacheTest',str(death_cache)],cwd=root,text=True,timeout=25).strip()

            signer_request=root/'boot-signing-request';signer_response=root/'boot-signing-response'
            signer_java=[java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedWoodlandBootSignerTest']
            subprocess.run([*signer_java,'request',str(signer_request)],cwd=root,check=True,timeout=20)
            subprocess.run([sys.executable,'-B',str(runtime_dir/'test_corrected_woodland_boot_signer.py')],cwd=root,env={**os.environ,'ORIGINS_WOODLAND_BOOT_SIGNER_JAVA_REQUEST':str(signer_request),'ORIGINS_WOODLAND_BOOT_SIGNER_JAVA_RESPONSE':str(signer_response)},check=True,timeout=40)
            warrior_transform['correctedIndependentBootSignerOffline']=subprocess.check_output([*signer_java,'response',str(signer_response)],cwd=root,text=True,timeout=20).strip()
            talent_fixture=root/'talent-mailbox-fixture'
            subprocess.run([sys.executable,'-B',str(runtime_dir/'test_corrected_talent_worker.py')],cwd=root,env={**os.environ,'ORIGINS_TALENT_JAVA_FIXTURE':str(talent_fixture)},check=True,timeout=30)
            warrior_transform['correctedTalentWorkerOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.huntxp.CorrectedTalentTransportTest',str(talent_fixture)],cwd=root,text=True,timeout=20).strip()
            subprocess.run([sys.executable,'-B', '-c', 'from pathlib import Path;from corrected_talent_worker import unpack,IN;import sys;x=unpack(b"I"*32,IN,Path(sys.argv[1]).read_bytes());assert x["kind"]=="PROFILE" and x["body"]["profile"]["raw"]=="7b7d" and x["body"]["marker"]=="none"',str(talent_fixture/'java-event')],cwd=root,env={**os.environ,'PYTHONPATH':str(runtime_dir)},check=True,timeout=20)

            menu=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedCombatMenuTest',str(exact_roots)],cwd=root,text=True,timeout=25).strip()
            if 'PASS actual signed combat menu command projection=' not in menu:raise ValueError('corrected native skill menu regression')
            warrior_transform['correctedCombatMenuOffline']=menu
            base_curve=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedCombatBaseCurveTest',str(bonds/'root_policy'/'corrected_combat_base_curve.tsv')],cwd=root,text=True,timeout=25).strip()
            if 'PASS unmounted gear-neutral B/H curve pin' not in base_curve:raise ValueError('corrected candidate base curve regression')
            warrior_transform['correctedCombatBaseCurveOffline']=base_curve
            base_curve_v2=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedCombatBaseCurveV2Test',str(bonds/'root_policy'/'corrected_combat_base_curve.tsv'),str(bonds/'root_policy'/'corrected_combat_base_curve_v2.tsv')],cwd=root,text=True,timeout=25).strip()
            if 'PASS V2 candidate exact B curve separate explicit pin' not in base_curve_v2:raise ValueError('corrected separate stock-calibrated B curve regression')
            warrior_transform['correctedCombatBaseCurveV2Offline']=base_curve_v2


            guardian_selected=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedGuardianRootNativeTest'],cwd=root,text=True,timeout=25).strip()
            if '28' not in guardian_selected:raise ValueError('selected Guardian root native detached regression')
            warrior_transform['correctedGuardianSelectedRootsOffline']=guardian_selected
            duskull_selected=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedDuskullNativeTest'],cwd=root,text=True,timeout=25).strip()
            if '25' not in duskull_selected:raise ValueError('selected Duskull native detached regression')
            warrior_transform['correctedDuskullSelectedRootOffline']=duskull_selected
            sewaddle_selected=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedSewaddleNativeTest'],cwd=root,text=True,timeout=25).strip()
            if '43' not in sewaddle_selected:raise ValueError('selected Sewaddle native detached regression')
            warrior_transform['correctedSewaddleSelectedRootOffline']=sewaddle_selected

            bond_deck=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CorrectedBondDeckTest'],cwd=root,text=True,timeout=25).strip()
            if 'PASS corrected exact Bond cap deck Python parity' not in bond_deck:raise ValueError('selected Bond native cap deck regression')
            warrior_transform['correctedBondDeckOffline']=bond_deck





            corrected_ordinary_wire=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedOrdinaryTerminalWireTest'],cwd=root,text=True,timeout=25).strip()
            if not corrected_ordinary_wire.startswith('PASS corrected actual ordinary terminal canonical Boolean'):raise ValueError('corrected ordinary terminal native wire drift')
            warrior_transform['correctedOrdinaryTerminalWireOffline']=corrected_ordinary_wire
            guardian_transport=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedGuardianLifecyclePortTest'],cwd=root,text=True,timeout=40).strip()
            if 'PASS bounded 180k exact guardian source transport' not in guardian_transport:raise ValueError('corrected guardian file transport regression')
            warrior_transform['correctedGuardianLifecyclePortOffline']=guardian_transport

            corrected_drop=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-ea','-cp',test_cp,'origins.wilddrops.CorrectedDropReceiptTest',str(wildlife/'corrected-drop-book-153.json')],cwd=root,text=True,timeout=60).strip()
            if 'exact corrected DROP canonical 153 native codec' not in corrected_drop:raise ValueError('corrected DROP native detached inventory fixture missing')
            warrior_transform['correctedDropGrantNativeOffline']=corrected_drop
            drop_custody=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.wilddrops.CorrectedDropCustodyTest'],cwd=root,text=True,timeout=30).strip()
            if 'exact typed sorted persistent-custody hashing' not in drop_custody:raise ValueError('corrected native drop custody regression')
            warrior_transform['correctedDropCustodyOffline']=drop_custody
            world_source=HERE.parents[2]
            if canonical_catalog is None:
                warrior_transform['correctedDropJournalNativeSqlOffline']='NOT RUN: independently pinned Stage II source required'
            else:
                catalog_path=Path(canonical_catalog).resolve(strict=True)
                if sha(catalog_path.read_bytes())!='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2':raise ValueError('wrong exact Stage II catalog for corrected DROP wire')
                drop_env={**os.environ,'ORIGINS_DROP_JAVA_CP':frostpine_cp,'ORIGINS_DROP_CATALOG':str(catalog_path),'PYTHONPATH':os.pathsep.join(map(str,[world_source,world_source/'runtime',world_source/'economy',world_source/'encounters',wildlife,world_source/'equipment']))}
                drop_run=subprocess.run([sys.executable,'-B',str(wildlife/'test_corrected_drop_journal.py')],cwd=root,env=drop_env,timeout=80,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                drop_journal=drop_run.stdout.strip()
                if drop_run.returncode or 'Ran 2 tests' not in drop_journal or not drop_journal.endswith('OK'):raise ValueError('corrected DROP terminal to native same-file SQLite wire regression: '+drop_journal)
                warrior_transform['correctedDropJournalNativeSqlOffline']=drop_journal




            ordinary_offline=wildlife/'native'/'renewable_population'/'offline'
            ordinary_out=root/'corrected-ordinary-transform-check';ordinary_out.mkdir()
            ordinary_cfg=ordinary_offline/'origins.corrected-ordinary.offline-test.mixins.json';(ordinary_out/ordinary_cfg.name).write_bytes(ordinary_cfg.read_bytes())
            ordinary_cp=os.pathsep.join((test_cp,str(ordinary_out)))
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',ordinary_cp,'-d',str(ordinary_out),str(ordinary_offline/'CorrectedOrdinaryTransformCheck.java')],cwd=root,check=True,timeout=40)
            ordinary_mix=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-Dfabric.development=false','-cp',ordinary_cp,'CorrectedOrdinaryTransformCheck',str(ordinary_out/'transformed')],cwd=root,text=True,timeout=60)
            if ordinary_mix.count('PASS actual offline corrected ordinary transform')!=2:raise ValueError('missing actual corrected ChallengeHandler and ServerWorld save transform')
            warrior_transform['correctedOrdinaryNativeTransformOffline']=ordinary_mix.strip()
            warrior_transform['correctedOrdinaryNativeMounted']=False
            flight_policy=HERE.parents[2]/'qa'/'evidence'/'Dec22-Corrected-Woodland-Flight-Corridors-OFF.json'
            flight_pure=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.nativeproof.CorrectedFlightCorridorGateTest',str(flight_policy)],cwd=root,text=True,timeout=30)
            if 'PASS 65 exact native-flight corridor edges' not in flight_pure:raise ValueError('corrected flight geometry and target source drift')
            flight_out=root/'corrected-flight-transform-check';flight_out.mkdir()
            flight_cfg=ordinary_offline/'origins.corrected-flight.offline-test.mixins.json';(flight_out/flight_cfg.name).write_bytes(flight_cfg.read_bytes())
            flight_cp=os.pathsep.join((test_cp,str(flight_out)))
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-cp',flight_cp,'-d',str(flight_out),str(ordinary_offline/'CorrectedFlightWanderTransformCheck.java')],cwd=root,check=True,timeout=60)
            flight_mix=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-Dfabric.development=false','-cp',flight_cp,'CorrectedFlightWanderTransformCheck'],cwd=root,text=True,timeout=60)
            if 'PASS released Mixin0.8.7 actual flight-wander target' not in flight_mix:raise ValueError('exact released flight target redirect missing')
            warrior_transform['correctedFlightGeometryOffline']=flight_pure.strip()
            warrior_transform['correctedFlightWanderTransformOffline']=flight_mix.strip()
            warrior_transform['correctedFlightNativeMounted']=False
            corrected_capture_native=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedCaptureNativeBridgeTest'],cwd=root,text=True,timeout=60)
            if 'corrected native capture scope' not in corrected_capture_native:raise ValueError('corrected capture native source or economy join drift')
            warrior_transform['correctedCaptureNativeBridgeOffline']=corrected_capture_native.strip()
            capture_transport=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.CorrectedCaptureTransportSourceTest'],cwd=root,text=True,timeout=30).strip()
            if 'Corrected capture transport detached wire/no-clobber cases=' not in capture_transport:raise ValueError('actual capture transport detached wire regression')
            warrior_transform['correctedCaptureTransportOffline']=capture_transport
            fishing_entity=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.fishing.CorrectedFishingEntityReadbackTest'],cwd=root,text=True,timeout=30).strip()
            if 'PASS native RegionFile exact detached entity and Pokémon NBT' not in fishing_entity:raise ValueError('corrected fishing detached native entity readback absent')
            warrior_transform['correctedFishingNativeEntityReadbackOffline']=fishing_entity
            fishing_terminal=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.fishing.CorrectedFishingTerminalReadbackTest'],cwd=root,text=True,timeout=30).strip()
            if 'PASS exact native 1.21.1 Fishing entity absence RegionFile test' not in fishing_terminal:raise ValueError('corrected fishing terminal absence parse regression')
            warrior_transform['correctedFishingTerminalReadbackOffline']=fishing_terminal





            faction=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',frostpine_cp,'origins.nativeproof.FactionHealthNativeLeaseTest'],cwd=root,text=True,timeout=60)
            warrior_transform['stage33FactionHealthLeaseOffline']=faction.strip()

            tree_path=HERE.parents[2]/'combat'/'stage33_nine_talent_native_tree.json'
            nine_talents=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',frostpine_cp,'origins.huntxp.Stage33NineTalentBudgetTest',str(tree_path)],cwd=root,text=True,timeout=60)
            if 'PASS 294 native nine-talent exact choices' not in nine_talents:raise ValueError('native alternate nine-node budget/receipt failure')
            talent_golden=root/'nine-talents-golden.txt';talent_golden.write_text(nine_talents)
            subprocess.run([sys.executable,'-B',str(HERE.parents[2]/'runtime'/'test_stage33_nine_talent_bridge.py')],cwd=root,env={**os.environ,'ORIGINS_NINE_TALENT_JAVA_GOLDEN':str(talent_golden)},check=True,timeout=60)
            warrior_transform['stage33NineTalentBudgetOffline']=nine_talents.strip()
            warrior_transform['stage33NineTalentMounted']=False
            mode_control=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.ModeV2NativeControlTest'],cwd=root,text=True,timeout=30)
            warrior_transform['stage33ModeV2NativeControlOffline']=mode_control.strip()
            mode_proofs=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.ModeCaptureSpawnProofTest'],cwd=root,text=True,timeout=30).strip()
            mode_observer=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.ModeCaptureNativeObserverTest'],cwd=root,text=True,timeout=30).strip()
            mode_wire=root/'capture-mode-wire.txt'
            mode_wire.write_text(subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.ModeCaptureSpawnProofTest','--wire'],cwd=root,text=True,timeout=30))
            mode_wire_review=subprocess.check_output([sys.executable,'-B',str(wildlife/'renewable_population'/'verify_mode_capture_spawn_wire.py'),str(mode_wire)],cwd=root,text=True,timeout=30).strip()
            if 'PASS all 8 Java/Python wire' not in mode_wire_review:raise ValueError('native capture P/B wire drift')
            mode_scope=wildlife/'native'/'renewable_population'/'offline'
            mode_out=root/'mode-capture-transform-check';mode_out.mkdir()
            mode_classes=root/'mode-capture-transformed';mode_classes.mkdir()
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',test_cp,'-d',str(mode_out),str(mode_scope/'ModeCaptureSpawnTransformCheck.java')],cwd=root,check=True,timeout=60)
            (mode_out/'origins.mode-capture-spawn.offline-test.mixins.json').write_bytes((mode_scope/'origins.mode-capture-spawn.offline-test.mixins.json').read_bytes())
            transform_report=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(mode_out),test_cp)),'ModeCaptureSpawnTransformCheck',str(mode_classes)],cwd=root,text=True,timeout=90)
            if transform_report.count('PASS actual offline transform')!=12:raise ValueError('missing exact native capture transformed targets')
            mode_bci=subprocess.check_output([sys.executable,'-B',str(mode_scope/'verify_mode_capture_spawn_transform.py'),str(mode_classes),'--java',java],cwd=root,text=True,timeout=60).strip()
            if 'PASS transformed collision' not in mode_bci:raise ValueError('native capture callback BCI drift')
            warrior_transform.update(modeCaptureSpawnOffline=mode_proofs,modeCaptureObserverOffline=mode_observer,modeCaptureWireOffline=mode_wire_review,modeCaptureMixinTransformOffline=mode_bci,modeCaptureMounted=False)
            miss_result=subprocess.check_output([java,'-Xmx260m','-XX:+UseSerialGC','-ea','-cp',frostpine_cp,'origins.nativeproof.ModeCaptureMissInventoryTest'],cwd=root,text=True,timeout=60)
            if 'PASS 24 native inventory conservation' not in miss_result:raise ValueError('missed ball exact inventory proof missing')
            warrior_transform['modeCaptureMissInventoryOffline']=miss_result.strip()
            ordinary_result=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.ModeOrdinaryV2ProofTest'],cwd=root,text=True,timeout=30).strip()
            if 'PASS 36 shared V2 ordinary/capture scope' not in ordinary_result:raise ValueError('missing exact ordinary/capture shared-mode tests')
            ordinary_wire=root/'ordinary-mode-v2-wire.txt'
            ordinary_wire.write_text(subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.nativeproof.ModeOrdinaryV2ProofTest','--wire'],cwd=root,text=True,timeout=30))
            ordinary_cross=subprocess.check_output([sys.executable,'-B',str(wildlife/'renewable_population'/'verify_mode_ordinary_v2_wire.py'),str(ordinary_wire)],cwd=root,text=True,timeout=30).strip()
            if 'PASS 17 exact Java/Python ordinary V2' not in ordinary_cross:raise ValueError('native ordinary mode canonical wire drift')
            warrior_transform.update(modeOrdinaryV2Offline=ordinary_result,modeOrdinaryV2WireOffline=ordinary_cross,modeOrdinaryV2Mounted=False)
            mode_worker=subprocess.check_output([sys.executable,'-B',str(wildlife/'renewable_population'/'verify_mode_v2_worker_roundtrip.py'),frostpine_cp],cwd=root,text=True,timeout=60)
            if 'PASS actual off-thread mixed Java P/B' not in mode_worker:raise ValueError('actual shared mode worker roundtrip missing')
            warrior_transform['stage33SharedModeWorkerOffline']=mode_worker.strip()
            save_roundtrip=subprocess.check_output([sys.executable,'-B',str(wildlife/'renewable_population'/'verify_mode_capture_save_roundtrip.py'),frostpine_cp],cwd=root,text=True,timeout=90)
            if save_roundtrip.count('native Java source terminal correctly refused without stock')!=2:raise ValueError('capture stock/save receipt wire mismatch')
            warrior_transform['stage33CaptureSaveRoundtripOffline']=save_roundtrip.strip()



            corrected_owner=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.CorrectedOwnerPermitTest'],cwd=root,text=True,timeout=25)
            if 'PASS corrected owner permits separate stage/geometry/packset' not in corrected_owner:raise ValueError('corrected owner fence proof missing')
            corrected_wire=root/'corrected-owner-wire.txt'
            corrected_wire.write_text(subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.CorrectedOwnerPermitTest','--wire'],cwd=root,text=True,timeout=25))
            subprocess.run([sys.executable,'-B',str(HERE.parents[2]/'runtime'/'test_corrected_owner_fence.py')],cwd=root,env={**os.environ,'ORIGINS_CORRECTED_OWNER_WIRE':str(corrected_wire)},check=True,timeout=30)
            warrior_transform['correctedOwnerFenceOffline']=corrected_owner.strip()
            owner_permit=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.qa.lifecycle.Stage33OwnerPermitTest'],cwd=root,text=True,timeout=25)
            if 'PASS 16 owner-fence coordinator HMAC' not in owner_permit:raise ValueError('shared owner fence proof missing')
            warrior_transform['stage33OwnerPermitOffline']=owner_permit.strip()
            owner_scope=HERE.parents[2]/'qa'/'native'/'private_lifecycle'/'offline'
            owner_check=root/'owner-freeze-test-classes';owner_check.mkdir()
            owner_transformed=root/'owner-freeze-capture-combined';owner_transformed.mkdir()
            subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',test_cp,'-d',str(owner_check),str(owner_scope/'Stage33OwnerFreezeTransformCheck.java')],cwd=root,check=True,timeout=60)
            (owner_check/'origins.stage33-owner-freeze.offline-test.mixins.json').write_bytes((owner_scope/'origins.stage33-owner-freeze.offline-test.mixins.json').read_bytes())
            (owner_check/'origins.mode-capture-spawn.offline-test.mixins.json').write_bytes((mode_scope/'origins.mode-capture-spawn.offline-test.mixins.json').read_bytes())
            owner_transform=subprocess.check_output([java,'-ea','-cp',os.pathsep.join((str(owner_check),test_cp)),'Stage33OwnerFreezeTransformCheck',str(owner_transformed),'capture-combined'],cwd=root,text=True,timeout=90)
            if owner_transform.count('PASS exact owner freeze native transform')!=3:raise ValueError('missing owner shared freeze transform')
            owner_bci=subprocess.check_output([sys.executable,'-B',str(owner_scope/'verify_stage33_owner_freeze_transform.py'),str(owner_transformed),'--java',java],cwd=root,text=True,timeout=60).strip()
            if 'PASS owner freeze + capture combined' not in owner_bci:raise ValueError('shared freeze/capture combined BCI drift')
            warrior_transform['stage33OwnerFreezeCombinedOffline']=owner_bci
            warrior_transform['stage33OwnerFenceMounted']=False
            warrior_transform['meltwaterNativePaceClosed']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.fishing.MeltwaterSpawnPaceTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['meltwaterOutstandingClosed']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.fishing.MeltwaterOutstandingFenceTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['meltwaterPacedWorkerClosed']=subprocess.check_output([java,'-ea','-cp',frostpine_cp,'origins.fishing.MeltwaterPacedWorkerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['currentLifecycleCombatCallbackRegistered']=False
            warrior_transform['seelNativeDivingRescueClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSeelDivingRescueTest'],cwd=root,text=True,timeout=15).strip()
            writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeSeelDivingRescue$HostImpl'],text=True,timeout=15)
            if writer.count('method_6025:')!=1 or writer.count('method_6016:')!=1 or 'method_6112:' not in writer or 'method_6032:' not in writer:
                raise ValueError('F020 native single heal/cleanse and readback mismatch')
            warrior_transform['seelNativeSingleHealAndCleanseCalls']=True
            warrior_transform['seelNativeRescueObserved']=False
            warrior_transform['earnedTalentLedgerOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.EarnedTalentLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['nativeEarnedTalentLedgerClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeEarnedTalentLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['nativeResistanceReceiptOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeResistanceReceiptTest'],cwd=root,text=True,timeout=15).strip()
            receipt=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeResistanceReceipt'],text=True,timeout=15)
            if 'method_5584:()I' not in receipt or 'method_5578:()I' not in receipt or receipt.index('method_5584:()I')>receipt.index('method_5578:()I'):
                raise ValueError('native Resistance duration/amplifier ABI order changed')
            warrior_transform['nativeResistanceDurationBeforeAmplifier']=True
            warrior_transform['nativeTalentProductionEffectsActivated']=False
            warrior_transform['nativeDamageReadbackOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeDamageReadbackTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['sneaselShadowOutOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SneaselShadowOutTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['sneaselNativeShadowOutClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSneaselShadowOutTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['nativeTeleportReceiptOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeTeleportReceiptTest'],cwd=root,text=True,timeout=15).strip()
            writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeSneaselShadowOut$1'],text=True,timeout=15)
            if writer.count('method_5859:')!=1 or 'NativeTeleportReceipt.issued:' not in writer or 'method_19538:' not in writer:
                raise ValueError('F022 native one movement/readback mismatch')
            handler=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(runtime),
                'net.minecraft.class_3244'],text=True,timeout=20)
            confirm=handler.split('public void method_12050(',1)[1].split('public ',1)[0]
            request=handler.split('public void method_14360(double, double, double, float, float,',1)[1].split('public ',1)[0]
            for token in ('method_12086:()I','field_14123:I','if_icmpne','aconst_null','field_14119:Lnet/minecraft/class_243;'):
                if token not in confirm:raise ValueError('native teleport confirmation ABI drift '+token)
            for token in ('field_14119:Lnet/minecraft/class_243;','field_14123:I','iadd','2147483647','iconst_0'):
                if token not in request:raise ValueError('native teleport issuance ABI drift '+token)
            warrior_transform['sneaselNativeSingleTeleportCall']=True
            warrior_transform['sneaselNativeEscapeObserved']=False
            warrior_transform['spikeVolleyNativeDamageTypeCodec']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSpikeVolleyDamageTypeTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['shellderNativeSpikeVolleyClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeShellderSpikeVolleyTest'],cwd=root,text=True,timeout=15).strip()
            writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeShellderSpikeVolley$HostImpl'],text=True,timeout=15)
            if writer.count('method_5643:')!=1 or 'NativeSpikeVolleyDamageType.followup:' not in writer or 'method_6032:' not in writer or 'method_6067:' not in writer:
                raise ValueError('F021 native isolated pulse type/single damage/readback mismatch')
            warrior_transform['shellderNativeSinglePulseCall']=True
            warrior_transform['shellderNativePulseObserved']=False
            warrior_transform['f023NativeExactSlowOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeExactMovementSlowTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['f023NativeSlowLeaseOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeF023SlowLeaseBankTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['f023NativeSilkLineClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSnomSilkLineTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['f023NativeSilkLineMounted']=False
            warrior_transform['wildFieldHpEvidenceOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeWildDamageEvidenceTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['wildFieldDamageProvesCaptureWeakening']=False
            warrior_transform['snoruntNativeSnowHollowClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSnoruntSnowHollowTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['snoruntNativeSnowHollowMounted']=False
            warrior_transform['privateIceMarkerOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PrivateIceMarkerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['privateIceMarkerObservedLive']=False
            warrior_transform['togepiNativeWishClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeTogepiWishTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['wishDurableCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.WishCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            wish_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeTogepiWish$HostImpl'],text=True,timeout=15)
            if wish_writer.count('method_6025:')!=1 or 'NativeTogepiWish.receipt:' not in wish_writer:
                raise ValueError('F029 exact native single heal/no-Favor receipt boundary drift')
            wish_clock=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeWishCooldownCustody'],text=True,timeout=15)
            if 'class_3218.method_8510:()J' not in wish_clock or 'MinecraftServer.method_3780:()I' not in wish_clock:
                raise ValueError('F029 saved vs live native clock boundary drift')
            warrior_transform['wishNativeSingleHealCall']=True
            warrior_transform['wishNativeDelayMounted']=False
            warrior_transform['wishNativeFavorObserved']=False
            warrior_transform['vanilliteNativeIceBeamClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeVanilliteIceBeamTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['f030NativeWeaponCustodyOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeF030WeaponCustodyTest'],cwd=root,text=True,timeout=20).strip()
            ice_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeVanilliteIceBeam$HostImpl'],text=True,timeout=15)
            if ice_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in ice_writer or 'NativeVanilliteIceBeam.receipt:' not in ice_writer:
                raise ValueError('F030 one native field hit + receipt boundary drift')
            warrior_transform['iceBeamNativeSingleHitCall']=True
            warrior_transform['iceBeamNativeMounted']=False
            warrior_transform['zubatNativeSupersonicClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeZubatSupersonicTest'],cwd=root,text=True,timeout=15).strip()
            sonar_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeZubatSupersonic$HostImpl'],text=True,timeout=15)
            if sonar_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in sonar_writer or 'NativeZubatSupersonic.receipt:' not in sonar_writer:
                raise ValueError('F032 exact single native outward/lock field hit ABI drift')
            warrior_transform['zubatNativeSingleDamageCall']=True
            warrior_transform['zubatNativeEchoReturnMounted']=False
            warrior_transform['zubatNativeFletchActivated']=False
            warrior_transform['beldumNativePolarityClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeBeldumPolarityTest'],cwd=root,text=True,timeout=15).strip()
            polarity_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeBeldumPolarity$HostImpl'],text=True,timeout=15)
            if polarity_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in polarity_writer or 'NativeBeldumPolarity.receipt:' not in polarity_writer:
                raise ValueError('F034 once-per-prepared-target native field receipt boundary drift')
            warrior_transform['beldumNativeSingleCallPerTarget']=True
            warrior_transform['beldumNativePolarityMounted']=False
            warrior_transform['budewNativeDewbudMendClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeBudewDewbudMendTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['dewpatchVoluntaryFenceOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.DewpatchVoluntaryMotionFenceTest'],cwd=root,text=True,timeout=15).strip()
            mend_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeBudewDewbudMend$HostImpl'],text=True,timeout=15)
            if mend_writer.count('method_6025:')!=1 or 'NativeBudewDewbudMend.receipt:' not in mend_writer:
                raise ValueError('F035 single heal / no Natural Cure receipt ABI drift')
            movement_handler=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(runtime),
                'net.minecraft.class_3244'],text=True,timeout=15).split('public void method_12063(net.minecraft.class_2828);',1)[1].split('\n\n',1)[0]
            movement_call='net/minecraft/class_3222.method_5784:(Lnet/minecraft/class_1313;Lnet/minecraft/class_243;)V'
            if movement_handler.count(movement_call)!=1 or 'class_1313.field_6305' not in movement_handler or 'method_14363:(DDDFF)V' not in movement_handler.split(movement_call,1)[1]:
                raise ValueError('F035 original player-input movement / later correction boundary drift')
            warrior_transform['budewNativeSingleHealCall']=True
            warrior_transform['budewNativeMendMounted']=False
            warrior_transform['dewpatchNativeMotionHookRegistered']=False
            warrior_transform['dewpatchNativeVoluntaryMotionObserved']=False
            warrior_transform['dewpatchNativeMotionCustodyClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeDewpatchMotionCustodyTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['bulbasaurNativeSeedHarvestClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeBulbasaurSeedHarvestTest'],cwd=root,text=True,timeout=15).strip()
            seed_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeBulbasaurSeedHarvest$HostImpl'],text=True,timeout=15)
            if seed_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in seed_writer or 'NativeBulbasaurSeedHarvest.receipt:' not in seed_writer \
                or 'NativeBulbasaurSeedHarvest.unresolvedOvergrow:' not in seed_writer or seed_writer.index('NativeBulbasaurSeedHarvest.unresolvedOvergrow:')>seed_writer.index('method_5643:'):
                raise ValueError('F036 safe native Seed/Harvest field receipt / pre-write Overgrow closure drift')
            warrior_transform['bulbasaurNativeSingleCallPerTarget']=True
            warrior_transform['bulbasaurNativeOvergrowMounted']=False
            warrior_transform['bulbasaurNativeHarvestMounted']=False
            warrior_transform['caterpieNativeThreadClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeCaterpieThreadLineTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['caterpieDurableCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CaterpieCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            thread_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCaterpieThreadLine$HostImpl'],text=True,timeout=15)
            if thread_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in thread_writer or 'NativeCaterpieThreadLine.receipt:' not in thread_writer \
                or 'NativeF023SlowLeaseBank.canOffer:' not in thread_writer or 'NativeF023SlowLeaseBank.apply:' not in thread_writer:
                raise ValueError('F037 exact native field hit / shared typed control ABI drift')
            thread_clock=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCaterpieCooldownCustody'],text=True,timeout=15)
            if 'class_3218.method_8510:()J' not in thread_clock or 'MinecraftServer.method_3780:()I' not in thread_clock:
                raise ValueError('F037 saved vs callback clock boundary drift')
            warrior_transform['caterpieNativeSingleHitCall']=True
            warrior_transform['caterpieNativeThreadMounted']=False
            warrior_transform['caterpieNativeBossControlGranted']=False
            warrior_transform['chikoritaNativeSootheWindClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeChikoritaSootheWindTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['sootheDurableCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SootheWindCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            soothe_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeChikoritaSootheWind$HostImpl'],text=True,timeout=15)
            if soothe_writer.count('method_6025:')!=1 or 'NativeChikoritaSootheWind.receipt:' not in soothe_writer:
                raise ValueError('F038 one native heal per prepared recipient / no Leaf Guard receipt drift')
            soothe_clock=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeSootheWindCooldownCustody'],text=True,timeout=15)
            if 'class_3218.method_8510:()J' not in soothe_clock or 'MinecraftServer.method_3780:()I' not in soothe_clock:
                raise ValueError('F038 saved vs live clock drift')
            warrior_transform['sootheNativeSingleHealPerRecipient']=True
            warrior_transform['sootheNativePulseMounted']=False
            warrior_transform['sootheNativeLeafGuardGranted']=False
            warrior_transform['bagonNativeCliffClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeBagonCliffStrikeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['bagonCliffCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.BagonCliffCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['bagonForwardSweepOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.BagonForwardSweepTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['bagonNativeSweepObservationClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeBagonSweepObservationTest'],cwd=root,text=True,timeout=15).strip()
            bagon_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeBagonCliffStrike'],text=True,timeout=15)
            bagon_sweep=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeBagonSweepObservation'],text=True,timeout=15)
            if bagon_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in bagon_writer or 'method_5859:' in bagon_sweep or 'method_5643:' in bagon_sweep:
                raise ValueError('F064 exact direct writer versus read-only forward sweep boundary drift')
            warrior_transform['bagonCliffMounted']=False
            warrior_transform['bagonRamlineMovementMounted']=False
            warrior_transform['axewNativeNotchClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeAxewNotchTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['axewNotchCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.AxewNotchCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['axewNotchWindowOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.AxewNotchWindowTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['rectangularLaneContactOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.RectangularLaneContactTest'],cwd=root,text=True,timeout=15).strip()
            axew_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeAxewNotch'],text=True,timeout=15)
            if axew_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in axew_writer or 'AxewNotchWindow.consume:' not in axew_writer or axew_writer.find('AxewNotchWindow.consume:')>axew_writer.find('method_5643:'):
                raise ValueError('F063 exact native one-hit and Notch preconsume drift')
            warrior_transform['axewNotchMounted']=False
            warrior_transform['axewRectangleVerticalPolicyProven']=False
            warrior_transform['dwebbleRubbleClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeDwebbleRubbleFanTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['dwebbleRubbleCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.DwebbleRubbleCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            dwebble_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeDwebbleRubbleFan'],text=True,timeout=15)
            if dwebble_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in dwebble_writer or 'verifiedReservedGuardian:' not in dwebble_writer:
                raise SystemExit('F069 reserved Guardian writer/authority changed')
            warrior_transform['dwebbleRubbleMounted']=False
            warrior_transform['dwebbleGuardianSelectable']=False
            warrior_transform['deinoBiteClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeDeinoBiteTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['deinoBiteCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.DeinoBiteCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            deino_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeDeinoBite'],text=True,timeout=15)
            if deino_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in deino_writer or 'DeinoReadWindow.arm:' not in deino_writer:
                raise SystemExit('F068 native first bite/Read receipt changed')
            warrior_transform['deinoBiteMounted']=False
            warrior_transform['deinoMovementOrGearMounted']=False
            warrior_transform['cyndaquilQuillsClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeCyndaquilQuillsTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['cyndaquilQuillsCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CyndaquilQuillsCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            cyndaquil_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCyndaquilQuills'],text=True,timeout=15)
            if cyndaquil_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in cyndaquil_writer or 'CyndaquilQuillsCooldownLedger.releaseMiss:' not in cyndaquil_writer:
                raise SystemExit('F067 native writer/first-hit fallback receipt changed')
            warrior_transform['cyndaquilQuillsMounted']=False
            warrior_transform['cyndaquilEvadePrimeMounted']=False
            warrior_transform['cherubiFruitMendClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeCherubiFruitMendTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['cherubiMendCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CherubiMendCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            cherubi_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCherubiFruitMend'],text=True,timeout=15)
            if cherubi_writer.count('method_6025:')!=1 or 'method_8311:' not in cherubi_writer or 'method_8530:' not in cherubi_writer or 'NativeSeelDivingRescue.exactHeal:' not in cherubi_writer:
                raise SystemExit('F066 native writer/sky readback changed')
            warrior_transform['cherubiMendMounted']=False
            warrior_transform['southernDirectClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSouthernDirectTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['southernDirectSavedClock']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SouthernDirectCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            southern_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeSouthernDirect'],text=True,timeout=15)
            if southern_writer.count('method_5643:')!=1 or southern_writer.count('NativeWildDamageEvidence.settle:')!=1 or 'NativeF023SlowLeaseBank.apply:' not in southern_writer:
                raise ValueError('F072–F076 direct native writer/settlement drift')
            warrior_transform['southernDirectMounted']=False
            warrior_transform['happinyNativePatchClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeHappinyPatchUpTest'],cwd=root,text=True,timeout=15).strip()
            happiny_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeHappinyPatchUp'],text=True,timeout=15)
            if happiny_writer.count('method_6025:')!=2 or happiny_writer.count('NativeSeelDivingRescue.exactHeal:')!=2 or 'SouthernSupportWardBank.install:' not in happiny_writer or 'SouthernSupportWardBank.discard:' not in happiny_writer:
                raise ValueError('F074 native heal/readback drift')
            warrior_transform['happinyNativePatchMounted']=False
            warrior_transform['houndourPackCueClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.HoundourPackCueWindowTest'],cwd=root,text=True,timeout=15).strip()
            pack_observer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativePackCueObservation'],text=True,timeout=15)
            if pack_observer.count('NativeWildDamageEvidence.observe:')!=2 or pack_observer.count('NativeWildDamageEvidence.settle:')!=1 or 'method_5643:' in pack_observer:
                raise ValueError('F075 read-only native pre/post observer drift')
            warrior_transform['houndourPackCueMounted']=False
            warrior_transform['larvitarNativeBraceClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeLarvitarBraceMaulTest'],cwd=root,text=True,timeout=15).strip()
            larvitar_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeLarvitarBraceMaul'],text=True,timeout=15)
            larvitar_debit=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeLarvitarBraceDebit'],text=True,timeout=15)
            if larvitar_writer.count('method_5643:')!=1 or larvitar_writer.count('NativeWildDamageEvidence.settle:')!=1 or 'LarvitarBraceBank.install:' not in larvitar_writer or 'NativeRaltsWardDebit.boundedReadback:' not in larvitar_debit:
                raise ValueError('F076 native brace/maul/readback drift')
            warrior_transform['larvitarNativeBraceMounted']=False
            warrior_transform['gibleNativeFissureClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGibleFissureLineTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['gibleReflectionTypeOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGibleReflectionTypeTest'],cwd=root,text=True,timeout=15).strip()
            gible_fixture=root/'gible-reflection-private-off.zip'
            gible_fixture_receipt=subprocess.check_output([sys.executable,str(bonds/'root_policy'/'build_private_gible_reflection_fixture.py'),str(gible_fixture)],cwd=root,text=True,timeout=15).strip()
            if gible_fixture_receipt!='67d4a83c5f15fe3e61145e442224f8e20075d218c6f2991b576f80fb0f25a0dc' or hashlib.sha256(gible_fixture.read_bytes()).hexdigest()!=gible_fixture_receipt:
                raise ValueError('F072 zero-tag reflection fixture drift')
            gible_host=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeGibleFissureLine$HostImpl'],text=True,timeout=15)
            if gible_host.count('method_5643:')!=1 or gible_host.count('NativeWildDamageEvidence.settle:')!=1 or 'NativeGibleReflectionType.reflection:' not in gible_host or 'method_14166:' not in gible_host:
                raise ValueError('F072 native reflection/private cue drift')
            warrior_transform['gibleReflectionFixtureSHA']=gible_fixture_receipt
            warrior_transform['gibleNativeFissureMounted']=False
            warrior_transform['growlitheNativeKeenNoseClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGrowlitheKeenNoseTest'],cwd=root,text=True,timeout=15).strip()
            growlithe_sight=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeGrowlitheKeenNose'],text=True,timeout=15)
            if 'method_14166:' not in growlithe_sight or 'method_5829:' not in growlithe_sight or 'method_17742:' not in growlithe_sight or 'method_5643:' in growlithe_sight:
                raise ValueError('F073 native private bearing/collider drift')
            warrior_transform['growlitheNativeKeenNoseMounted']=False
            warrior_transform['growlitheNativeAreaClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGrowlitheAreaTest'],cwd=root,text=True,timeout=15).strip()
            growlithe_area=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeGrowlitheArea'],text=True,timeout=15)
            if growlithe_area.count('method_5643:')!=1 or growlithe_area.count('NativeWildDamageEvidence.settle:')!=1 or 'NativeSouthernDirect.refreshScent:' not in growlithe_area or 'DreepyLaneContact.growlitheVolleyContact:' not in growlithe_area:
                raise ValueError('F073 native area/shared mark drift')
            warrior_transform['growlitheNativeAreaMounted']=False
            warrior_transform['southernHealingClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSouthernHealingTest'],cwd=root,text=True,timeout=15).strip()
            southern_healing=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeSouthernHealing'],text=True,timeout=15)
            if southern_healing.count('method_6025:')!=1 or southern_healing.count('NativeSeelDivingRescue.exactHeal:')!=1 or southern_healing.count('method_6016:')!=1 or 'NativeParasPatch.still:' not in southern_healing or 'PetililNativeGrainBank.earnHeal:' not in southern_healing or 'PetililNativeGrainBank.earnField:' not in southern_writer:
                raise ValueError('F077/F079 native heal/Grain evidence drift')
            warrior_transform['southernHealingMounted']=False
            warrior_transform['numelNativePinsClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeNumelPinAreaTest'],cwd=root,text=True,timeout=15).strip()
            numel_area=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeNumelPinArea'],text=True,timeout=15)
            numel_direct=combat_method(numel_area,'cast')
            numel_pulse=combat_method(numel_area,'pulse')
            numel_tick=combat_method(numel_area,'advance')
            if not combat_calls(numel_area,{'method_5643:':2,'NativeWildDamageEvidence.settle:':2}) or not combat_calls(numel_direct,{'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeF023SlowLeaseBank.apply:':1,'NumelNativePins.consume:':1},('NativePackCueObservation.directSource:','SouthernDirectCooldownLedger.reserve:')) or not combat_calls(numel_pulse,{'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'pulseAccepted:':3},('NativePackCueObservation.directSource:','SouthernDirectCooldownLedger.retains:'),('NativeF023SlowLeaseBank.apply:','NumelNativePins.consume:','NumelNativePins.earn:','method_5859:')) or not combat_calls(numel_tick,{'Method pulseDue:':1,'Method pulse:':1},(),('method_5643:',)):
                raise ValueError('F078 old exact direct pin/area/consume and separate Steam 1-write-per-pulse/callback custody drift')
            warrior_transform['numelSteamLeakMounted']=False
            warrior_transform['numelNativePinsMounted']=False
            warrior_transform['nacliNativeBrineClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeNacliBrineDrawTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['nacliPurifyPairClock']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NacliPurifyCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            nacli_draw=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeNacliBrineDraw'],text=True,timeout=15)
            support_debit=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeSouthernSupportWardDebit'],text=True,timeout=15)
            if nacli_draw.count('method_6016:')!=1 or nacli_draw.count('method_6025:')!=1 or 'method_6088:' not in nacli_draw or 'SouthernSupportWardBank.install:' not in nacli_draw or 'NativeRaltsWardDebit.boundedReadback:' not in support_debit:
                raise ValueError('F077 exact native cleanse/ward drift')
            warrior_transform['nacliNativeBrineMounted']=False
            warrior_transform['nacliGrainCircleClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGrainCircleTest'],cwd=root,text=True,timeout=15).strip()
            grain_zone=combat_native('NativeGrainCircle')
            grain_dot=combat_native('NativeGrainDotDebit')
            if not combat_calls(combat_method(grain_zone,'heal'),{'method_6025:':1,'NativeSeelDivingRescue.exactHeal:':1},('Method survey:','retained:'),('method_6016:','method_5643:')) or not combat_calls(combat_method(grain_zone,'entrySurvey'),{'Method snapshot:':1},('everEntered','presentNow')) or not combat_calls(combat_method(grain_zone,'snapshot'),{'dots:':1,'currentDot:':1},('method_6088:','method_5578:','NativeNacliBrineDraw.hidden:')) or not combat_calls(combat_method(grain_zone,'protection'),{'dotHit:':1,'currentDot:':1,'exclusiveDot:':1},('method_6088:','method_5578:'),('Method snapshot:','method_6016:')) or not combat_calls(combat_method(grain_dot,'afterNativeDamage'),{'NativeGrainCircle.still:':1,'NativeRaltsWardDebit.boundedReadback:':1}) or 'F077_GRAIN_DOT' not in southern_dispatch or 'method_14166:' not in grain_zone:
                raise ValueError('F077 Grain Circle exact first native heal, immutable entry DOT snapshot and separate mitigation drift')
            warrior_transform['nacliGrainCircleMounted']=False
            warrior_transform['petililNativeWardClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativePetililWardTest'],cwd=root,text=True,timeout=15).strip()
            petilil_ward=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativePetililWard'],text=True,timeout=15)
            if 'SouthernSupportWardBank.install:' not in petilil_ward or 'PetililNativeGrainBank.spend:' not in petilil_ward or 'SouthernSupportWardBank.discard:' not in petilil_ward or 'method_6025:' in petilil_ward:
                raise ValueError('F079 exact shared Grain/ward writer drift')
            warrior_transform['petililNativeWardMounted']=False
            warrior_transform['ponytaNativeStrideClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativePonytaStrideTest'],cwd=root,text=True,timeout=15).strip()
            ponyta_stride=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativePonytaStride'],text=True,timeout=15)
            if 'NativeTeleportReceipt.sameIdle:' not in ponyta_stride or 'PonytaRunWindow.qualifies:' not in ponyta_stride or 'NativePonytaStride.consume:' not in southern_writer:
                raise ValueError('F080 native motion/recovery-only custody drift')
            warrior_transform['ponytaNativeStrideMounted']=False
            warrior_transform['ponytaNativeFieldClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativePonytaFieldTest'],cwd=root,text=True,timeout=15).strip()
            ponyta_field=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativePonytaField'],text=True,timeout=15)
            if ponyta_field.count('method_5643:')!=1 or ponyta_field.count('NativeWildDamageEvidence.settle:')!=1 or 'NativePonytaStride.gate:' not in ponyta_field or 'NativeF023SlowLeaseBank.apply:' not in ponyta_field:
                raise ValueError('F080 actual field/ground gate custody drift')
            warrior_transform['ponytaNativeFieldMounted']=False
            warrior_transform['sandileNativeMoxieClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSandileMoxieTest'],cwd=root,text=True,timeout=15).strip()
            sandile_moxie=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeSandileMoxie'],text=True,timeout=15)
            if 'method_36454:' not in sandile_moxie or 'SandileFlankWindow.side:' not in sandile_moxie or 'NativeSandileMoxie.settle:' not in southern_writer:
                raise ValueError('F082 native facing/mark settlement drift')
            warrior_transform['sandileNativeMoxieMounted']=False
            warrior_transform['southernChargeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSouthernChargeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['southernChargeAreaClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSouthernChargeAreaTest'],cwd=root,text=True,timeout=15).strip()
            water_absorb=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativePoliwagWaterAbsorb'],text=True,timeout=15)
            southern_charge_area=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeSouthernChargeArea'],text=True,timeout=15)
            if 'NativePoliwagEddy.beginWater:' not in water_absorb or 'NativeRaltsWardDebit.boundedReadback:' not in water_absorb or 'NativeTorchicHeat.earn:' not in southern_writer or 'NativePoliwagEddy.hit:' not in southern_writer:
                raise ValueError('F084/F088 exact native charge custody drift')
            if southern_charge_area.count('method_5643:')!=1 or southern_charge_area.count('NativeWildDamageEvidence.settle:')!=1 or 'NativeTorchicHeat.spend:' not in southern_charge_area or 'NativePoliwagEddy.spend:' not in southern_charge_area:
                raise ValueError('F084/F088 exact native area charge settlement drift')
            warrior_transform['southernChargeMounted']=False
            warrior_transform['torchicHearthStanceClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeTorchicHearthTest'],cwd=root,text=True,timeout=15).strip()
            hearth=combat_native('NativeTorchicHearth')
            hearth_debit=combat_native('NativeTorchicHearthDebit')
            hearth_heat=combat_native('NativeTorchicHeat')
            if not combat_calls(combat_method(hearth,'cast'),{'method_26835:':1,'NativeTorchicHeat.armHearth:':1},('SouthernDirectCooldownLedger.reserve:','Method exactRatio:'),('method_5643:','method_5859:')) or not combat_calls(combat_method(hearth,'remove'),{'method_6202:':1},('Method exactRatio:',)) or not combat_calls(combat_method(hearth_debit,'afterNativeDamage'),{'NativeRaltsWardDebit.boundedReadback:':1}) or not combat_calls(combat_method(hearth_heat,'completePeck'),{'NativeChargeWindow.preserve:':1,'NativeWildDamageEvidence$Evidence.confirmedTarget:':1}) or not combat_calls(combat_method(southern_writer,'cast'),{'NativeTorchicHeat.startPeck:':1,'NativeTorchicHeat.completePeck:':1,'NativeTorchicHeat.earn:':1}) or 'F084_HEARTH_STANCE' not in southern_dispatch or 'NativeTorchicHearthDebit' not in southern_dispatch:
                raise ValueError('F084 exact native Hearth movement penalty, mitigation and one stationary Peck Heat preservation drift')
            warrior_transform['torchicHearthStanceMounted']=False
            warrior_transform['parasNativeMyceliumClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeParasMyceliumTest'],cwd=root,text=True,timeout=15).strip()
            paras_mycelium=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeParasMycelium'],text=True,timeout=15)
            if southern_writer.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in southern_writer or 'NativeParasMycelium.primary:' not in southern_healing or paras_mycelium.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in paras_mycelium:
                raise ValueError('F087 exact self/ally/delayed native heal receipt drift')
            warrior_transform['parasNativeMyceliumMounted']=False
            warrior_transform['trapinchNativePitClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeTrapinchPitTest'],cwd=root,text=True,timeout=15).strip()
            trapinch_pit=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),
                'origins.partybond.root.NativeTrapinchPit'],text=True,timeout=15)
            if trapinch_pit.count('method_5643:')!=1 or trapinch_pit.count('NativeWildDamageEvidence.settle:')!=1 or 'NativeTrapinchPit.settle:' not in southern_writer or 'NativeF023SlowLeaseBank.apply:' not in trapinch_pit:
                raise ValueError('F085 exact pit/area/mark custody drift')
            warrior_transform['trapinchNativePitMounted']=False
            warrior_transform['vulpixNativeFireClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeVulpixFireTest'],cwd=root,text=True,timeout=15).strip()
            vulpix_fire=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeVulpixFire','origins.partybond.root.NativeVulpixFireDebit'],text=True,timeout=15)
            if vulpix_fire.count('method_5643:')!=1 or vulpix_fire.count('NativeWildDamageEvidence.settle:')!=1 or 'method_14166:' not in vulpix_fire or 'NativeVulpixFire.consume:' not in southern_writer or 'NativeRaltsWardDebit.boundedReadback:' not in vulpix_fire:
                raise ValueError('F086 exact native marker/burst/charge/mitigation custody drift')
            warrior_transform['vulpixNativeFireMounted']=False
            warrior_transform['diglettNativeBurrowClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeDiglettBurrowTest'],cwd=root,text=True,timeout=15).strip()
            diglett_burrow=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeDiglettBurrow'],text=True,timeout=15)
            if diglett_burrow.count('method_5859:')!=1 or 'NativeTeleportReceipt.issued:' not in diglett_burrow or 'NativeTeleportReceipt.acknowledged:' not in diglett_burrow or 'NativeDiglettBurrow.consume:' not in southern_writer:
                raise ValueError('F090 exact surface route and one charge custody drift')
            warrior_transform['diglettNativeBurrowMounted']=False
            warrior_transform['parasNativePatchClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeParasPatchTest'],cwd=root,text=True,timeout=15).strip()
            paras_patch=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeParasPatch'],text=True,timeout=15)
            if paras_patch.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in paras_patch or 'NativeParasPatch$PulseWindow.reserve:' not in paras_patch or 'method_14166:' not in paras_patch:
                raise ValueError('F087 exact area heal, global pulse lock and visible cue drift')
            warrior_transform['parasNativePatchMounted']=False
            warrior_transform['houndourNativePenClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeHoundourPenTest'],cwd=root,text=True,timeout=15).strip()
            houndour_pen=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeHoundourPen'],text=True,timeout=15)
            houndour_entry=combat_method(houndour_pen,'entry')
            houndour_voice=combat_method(houndour_pen,'voice')
            if not combat_calls(houndour_pen,{'method_5643:':3,'NativeWildDamageEvidence.settle:':3},('method_14166:',)) or not combat_calls(houndour_entry,{'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeF023SlowLeaseBank.apply:':1},('NativePackCueObservation.directSource:',),('NativeStage33ClassPaceBank.apply:',)) or not combat_calls(houndour_voice,{'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeStage33ClassPaceBank.apply:':1,'voiceSettled:':1,'Method clearPen:':1,'retainVoicePace:':3},('SouthernDirectCooldownLedger.reserve:','NativePackCueObservation.directSource:'),('NativeF023SlowLeaseBank.apply:','HoundourPackCueWindow.')) or not combat_calls(combat_method(houndour_pen,'cast'),{'Method voice:':1},(),('method_5643:',)):
                raise ValueError('F075 original exact Dusk sweep/Fire/slow and separate Gathering Voice/Dark/pace/consume custody drift')
            warrior_transform['houndourGatheringVoiceMounted']=False
            fence=combat_method(houndour_pen,'fence')
            fence_bank=combat_native('NativeFenceInterruptBank')
            if not combat_calls(fence,{'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeFenceInterruptBank.arm:':1,'NativeFenceInterruptBank.canArm:':1},('NativePackCueObservation.directSource:','SouthernDirectCooldownLedger.reserve:','NativeHoundourPen$FenceHit'),('NativeStage33ClassPaceBank.apply:','NativeF023SlowLeaseBank.apply:')) or not combat_calls(combat_method(fence_bank,'arm'),{'NativeHoundourPen$FenceHit.exact:':1,'Method eligible:':1},('exactManagedCast:',)) or not combat_calls(combat_method(fence_bank,'admit'),{'Method eligible:':1},('exactManagedCast:',)) or not combat_calls(combat_method(fence_bank,'claimDue'),{'exactManagedCast:':1},('INTERRUPTED','DUE')):
                raise ValueError('F075 exact Fence line damage and owner-bound managed interrupt scheduling drift')
            warrior_transform['houndourFenceFlareMounted']=False
            warrior_transform['houndourNativePenMounted']=False
            # Independently test all later source-only closed candidates, not a gameplay claim.
            for key,test in (
                ('happinyTravelCareClosed','NativeHappinyTravelTest'),
                ('whiteSealApplicationClosed','NativeWhiteSealBankTest'),
                ('southernPaceStepClosed','NativeSouthernPaceStepTest'),
                ('southernOrdinaryBasicWeakenClosed','NativeSouthernWeakenTest'),
                ('southernDashStrikeGeometryClosed','NativeSouthernDashStrikeTest'),
            ):
                warrior_transform[key]=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.'+test],cwd=root,text=True,timeout=15).strip()
            travel=combat_native('NativeHappinyTravel')
            if not combat_calls(combat_method(travel,'cast'),{'method_6025:':1,'NativeSeelDivingRescue.exactHeal:':1,'NativeStage33ClassPaceBank.apply:':1},('F074_TRAVEL','SouthernDirectCooldownLedger.reserve:','survey:'),('method_6016:','method_5643:','method_5859:')):
                raise ValueError('F074 Travel Care exact capped native ally heal/pace drift')
            healing_cast=combat_method(southern_healing,'cast')
            if not combat_calls(healing_cast,{'method_6025:':1,'NativeSeelDivingRescue.exactHeal:':1,'method_6016:':1,'NativeStage33ClassPaceBank.apply:':1,'NativeWhiteSealBank.install:':1,'PetililNativeGrainBank.earnHeal:':1},('F079_SPROUT','reserveSprout:','reserveWhiteSeal:'),('method_5643:',)):
                raise ValueError('F079 Sprout/F077 White Seal exact healing shared pace and separate ward drift')
            seal=combat_native('NativeWhiteSealBank')
            hook=combat_native('PrivateWhiteSealHook')
            seal_mixin=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-v','-p','-c','-classpath',str(out),'origins.partybond.root.mixin.WhiteSealApplicationMixin'],text=True,timeout=15)
            seal_runtime=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(runtime),'net.minecraft.class_1309'],text=True,timeout=15)
            seal_stock=combat_method(seal_runtime,'method_37222')
            if not combat_calls(combat_method(seal,'possible'),{'method_5583:':2,'method_5590:':1},('NativeNacliBrineDraw.hidden:',)) or not combat_calls(combat_method(seal,'block'),{'method_6049:':1,'Method possible:':1,'approveCancel:':1},('method_6112:','Method serialized:'),('method_6016:','method_26082:','method_5643:')) or not combat_calls(seal_stock,{'method_6049:':1,'method_5590:':1},('java/util/Map.put:',)) or 'method_37222(Lnet/minecraft/class_1293;Lnet/minecraft/class_1297;)Z' not in seal_mixin or 'cancellable=true' not in seal_mixin or 'CallbackInfoReturnable.setReturnValue:' not in seal_mixin or 'PrivateWhiteSealHook.block:' not in seal_mixin or 'NativeWhiteSealBank.block:' not in hook:
                raise ValueError('F077 exact ordinary Slowness possible/native call and OFF cancellable Mixin descriptor drift')
            pace_step=combat_native('NativeSouthernPaceStep')
            if not combat_calls(combat_method(pace_step,'finish'),{'method_5859:':1,'method_5784:':1,'NativeTeleportReceipt.issued:':1,'NativeTeleportReceipt.sameIdle:':1,'NativeStage33ClassPaceBank.apply:':1,'NativeTrapinchPit.extendRetreat:':1,'retreatObserved:':1},('NativePiplupTideSlideWriter.arrived:','SouthernDirectCooldownLedger.reserve:','field_6308:'),('method_5643:','method_6025:')) or 'NativeDiglettBurrow.sweep:' not in pace_step or 'F082_DUNE' not in combat_native('NativeSouthernPaceStep$Skill') or 'F088_SLIPSTREAM' not in combat_native('NativeSouthernPaceStep$Skill') or 'F085_RETREAT' not in combat_native('NativeSouthernPaceStep$Skill'):
                raise ValueError('F082/F088 exact native swept step and F085 stock SELF movement/pace/Pit extension drift')
            if not combat_calls(combat_method(combat_native('NativeTrapinchPit'),'extendRetreat'),{'NativeSouthernPaceStep$RetreatMotion.current:':1,'Method visible:':1},('bipush        20',),('method_5859:','method_5643:')):
                raise ValueError('F085 exact one native retreat-visible Pit extension drift')
            warrior_transform['trapinchRetreatLineMounted']=False
            weaken_cast=combat_native('NativeSouthernWeakenCast')
            weaken_debit=combat_native('NativeSouthernWeakenDebit')
            if not combat_calls(combat_method(weaken_cast,'cast'),{'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeSouthernWeakenBank.install:':1},('NativePackCueObservation.directSource:',),('method_6016:','method_5859:')) or not combat_calls(combat_method(weaken_debit,'beforeNativeAbsorption'),{'NativeSouthernWeakenBank.debit:':1}) or not combat_calls(combat_method(weaken_debit,'afterNativeDamage'),{'NativeSouthernWeakenBank.finish:':1,'NativeRaltsWardDebit.boundedReadback:':1}) or 'SOUTH_BASIC_WEAKEN' not in southern_dispatch or 'NativeSouthernWeakenDebit' not in southern_dispatch:
                raise ValueError('F082/F086 exact native outgoing next-basic weakness/shared mitigation drift')
            dash=combat_native('NativeSouthernDashStrike')
            if not combat_calls(combat_method(dash,'finish'),{'method_5859:':1,'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'NativeTeleportReceipt.issued:':1},('NativePackCueObservation.directSource:','NativePiplupTideSlideWriter.arrived:','SouthernDirectCooldownLedger.reserve:'),('NativeTorchicHeat.earn:','NativePonytaStride.gate:')) or not combat_calls(combat_method(dash,'route'),{'NativePonytaField.crosses:':2},('Method feint:','Method contact:','method_8333:')) or not combat_calls(combat_method(dash,'feint'),{'NativeVanilliteIceBeam.contact:':1,'method_8333:':1}) or not combat_calls(combat_method(dash,'contact'),{'SouthernDashGeometry.closest:':1},('NativeBeldumPolarity.nearest:',)) or 'method_8333:' not in combat_method(dash,'end') or 'gateView:' not in dash:
                raise ValueError('F080/F084/F086 exact swept native dash/alternate Gate and final first ray drift')
            warrior_transform['happinyTravelCareMounted']=False
            warrior_transform['petililSproutStepMounted']=False
            warrior_transform['whiteSealApplicationMounted']=False
            warrior_transform['southernPaceStepMounted']=False
            scent_direct=combat_native('NativeSouthernDirect')
            scheduler=combat_native('PrivateCombatInputScheduler')
            bound_handler=combat_native('PrivateNativeCombatInputGate$BoundHandler')
            if not combat_calls(combat_method(pace_step,'finish'),{'NativeSouthernDirect.armWatchfire:':1,'watchfireObserved:':1},('NativeSouthernPaceStep$WatchfireMotion.current:',)) or not combat_calls(combat_method(scent_direct,'armWatchfire'),{'NativeSouthernPaceStep$WatchfireMotion.current:':2,'NativeBeldumPolarity.nearest:':2,'NativeHoothootDreamEater.intersects:':1},('Method stillScent:','Method ray:'),('method_5643:','method_5859:')) or not combat_calls(combat_method(scent_direct,'cast'),{'Method scentWindup:':1,'PrivateCombatInputScheduler$Cue.due:':1,'PrivateCombatInputScheduler$Cue.start:':1}) or not combat_calls(combat_method(bound_handler,'windup'),{'NativeSouthernDirect.previewScent:':1}) or not combat_calls(combat_method(scheduler,'stage'),{'PrivateCombatInputScheduler$Handler.windup:':1}):
                raise ValueError('F073 Watchfire exact movement/Scent visibility and constrained shared scheduler 3/5t preparation drift')
            warrior_transform['growlitheWatchfireMounted']=False
            warrior_transform['southernOrdinaryBasicWeakenMounted']=False
            warrior_transform['southernDashStrikeMounted']=False

            warrior_transform['gibleNativeAreaClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGibleAreaTest'],cwd=root,text=True,timeout=15).strip()
            gible_area=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeGibleArea'],text=True,timeout=15)
            if gible_area.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in gible_area or 'NativeGibleFissureLine.still:' not in gible_area or 'NativeF023SlowLeaseBank.apply:' not in gible_area:
                raise ValueError('F072 exact cone/cross/slow and shared original line custody drift')
            warrior_transform['gibleNativeAreaMounted']=False
            warrior_transform['gibleNativeLeapClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGibleEdgeLeapTest'],cwd=root,text=True,timeout=15).strip()
            gible_leap=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeGibleEdgeLeap'],text=True,timeout=15)
            if gible_leap.count('method_5859:')!=1 or gible_leap.count('method_5643:')!=1 or 'NativeTeleportReceipt.issued:' not in gible_leap or 'NativeWildDamageEvidence.settle:' not in gible_leap or 'NativeGibleEdgeLeap.still:' not in southern_writer:
                raise ValueError('F072 exact native leap/first damage/Chomp custody drift')
            warrior_transform['gibleNativeLeapMounted']=False
            warrior_transform['happinyNativePocketClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeHappinyPocketTest'],cwd=root,text=True,timeout=15).strip()
            happiny_pocket=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeHappinyPocket'],text=True,timeout=15)
            if happiny_pocket.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in happiny_pocket or 'method_14166:' not in happiny_pocket:
                raise ValueError('F074 exact two native zone heal and finite cue drift')
            warrior_transform['happinyNativePocketMounted']=False
            warrior_transform['larvitarNativeScreeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeLarvitarScreeTest'],cwd=root,text=True,timeout=15).strip()
            larvitar_scree=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeLarvitarScree'],text=True,timeout=15)
            if larvitar_scree.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in larvitar_scree or 'NativeF023SlowLeaseBank.apply:' not in larvitar_scree:
                raise ValueError('F076 exact Scree native damage and slow drift')
            warrior_transform['larvitarNativeScreeMounted']=False
            warrior_transform['larvitarMountainBreakClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeLarvitarMountainTest'],cwd=root,text=True,timeout=15).strip()
            mountain=combat_native('NativeLarvitarMountain')
            if not combat_calls(combat_method(mountain,'cast'),{'method_26835:':1,'method_5643:':1,'NativeWildDamageEvidence.settle:':1,'method_5784:':1,'SouthernDirectCooldownLedger.reserve:':1},('reservePush:','retainPush:','rootPermit:','rootedMotion:','field_6308:'),('method_5859:',)) or not combat_calls(combat_method(mountain,'releaseRoot'),{'method_6202:':1},('method_26839:',)) or not combat_calls(combat_method(mountain,'advance'),{'rootedMotion:':1,'Method releaseRoot:':1},('NativeTeleportReceipt.sameIdle:',)) or 'SouthernDashGeometry.mountainCorridor:' not in mountain or 'Method pushPath:' not in mountain:
                raise ValueError('F076 exact transient native root, single damage and normal-target SELF displacement drift')
            warrior_transform['larvitarMountainBreakMounted']=False
            warrior_transform['sandileNativeCrossingClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSandileCrossingTest'],cwd=root,text=True,timeout=15).strip()
            sandile_crossing=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeSandileCrossing'],text=True,timeout=15)
            if sandile_crossing.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in sandile_crossing or 'NativeSandileMoxie.settle:' not in sandile_crossing or 'NativeSandileMoxie.still:' not in sandile_crossing:
                raise ValueError('F082 exact arc and first Moxie target custody drift')
            warrior_transform['sandileNativeCrossingMounted']=False
            warrior_transform['diglettNativeAreaClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeDiglettAreaTest'],cwd=root,text=True,timeout=15).strip()
            diglett_area=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(out),'origins.partybond.root.NativeDiglettArea'],text=True,timeout=15)
            if diglett_area.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in diglett_area or 'NativeDiglettBurrow.acknowledgedExit:' not in diglett_area or 'method_5859:' in diglett_area:
                raise ValueError('F090 exact lane/crescent and shared exit custody drift')
            warrior_transform['diglettNativeAreaMounted']=False
            warrior_transform['fuecocoChorusClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeFuecocoChorusTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['fuecocoChorusCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.FuecocoChorusCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            fuecoco_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeFuecocoChorus'],text=True,timeout=15)
            if fuecoco_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in fuecoco_writer or 'FuecocoBeatWindow.consume:' not in fuecoco_writer:
                raise SystemExit('F071 native exact chorus receipt changed')
            warrior_transform['fuecocoChorusMounted']=False
            warrior_transform['fuecocoSunSipMounted']=False
            warrior_transform['ekansNativeDoseClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeEkansDoseTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['ekansDoseCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.EkansDoseCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['ekansDotTypeOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeEkansDoseDamageTypeTest'],cwd=root,text=True,timeout=15).strip()
            ekans_fixture=root/'ekans-dose-private-off.zip'
            ekans_fixture_receipt=subprocess.check_output([sys.executable,str(bonds/'root_policy'/'build_private_ekans_dose_fixture.py'),str(ekans_fixture)],cwd=root,text=True,timeout=15).strip()
            if ekans_fixture_receipt!='582c76373e77ad7e3cd9b00f4b4f194327e0e7334bb48ed06a016823c2bc6c0d' or hashlib.sha256(ekans_fixture.read_bytes()).hexdigest()!=ekans_fixture_receipt:
                raise ValueError('F062 no-bypass private dot fixture drift')
            warrior_transform['ekansDotFixtureSHA']='582c76373e77ad7e3cd9b00f4b4f194327e0e7334bb48ed06a016823c2bc6c0d'
            ekans_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeEkansDose'],text=True,timeout=15)
            if ekans_writer.count('method_5643:')!=2 or ekans_writer.count('NativeWildDamageEvidence.settle:')!=2 or 'NativeEkansDoseDamageType.periodic:' not in ekans_writer:
                raise ValueError('F062 exact separate direct/periodic field writer drift')
            warrior_transform['ekansDoseMounted']=False
            warrior_transform['ekansDotFixtureInstalled']=False
            warrior_transform['charmanderNativeHeatClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeCharmanderHeatTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['charmanderHeatCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CharmanderHeatCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['charmanderHeatWindowOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CharmanderHeatWindowTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['charmanderDotTypeOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeCharmanderEmberDamageTypeTest'],cwd=root,text=True,timeout=15).strip()
            charmander_fixture=root/'charmander-ember-private-off.zip'
            charmander_fixture_receipt=subprocess.check_output([sys.executable,str(bonds/'root_policy'/'build_private_charmander_ember_fixture.py'),str(charmander_fixture)],cwd=root,text=True,timeout=15).strip()
            if charmander_fixture_receipt!='46ec7253683167c78fadf067b0ad795e440ea0248acdf506634a068bc25ffea8' or hashlib.sha256(charmander_fixture.read_bytes()).hexdigest()!=charmander_fixture_receipt:
                raise ValueError('F062 no-bypass private dot fixture drift')
            warrior_transform['charmanderDotFixtureSHA']='46ec7253683167c78fadf067b0ad795e440ea0248acdf506634a068bc25ffea8'
            charmander_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCharmanderHeat'],text=True,timeout=15)
            if charmander_writer.count('method_5643:')!=2 or charmander_writer.count('NativeWildDamageEvidence.settle:')!=2 or 'NativeCharmanderEmberDamageType.periodic:' not in charmander_writer:
                raise ValueError('F062 exact separate direct/periodic field writer drift')
            warrior_transform['charmanderHeatMounted']=False
            warrior_transform['charmanderDotFixtureInstalled']=False
            warrior_transform['weedleNativeVenomClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeWeedleVenomTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['weedleVenomCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.WeedleVenomCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['weedleVenomBookOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.WeedleVenomBookTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['weedleDotTypeOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeWeedleDotDamageTypeTest'],cwd=root,text=True,timeout=15).strip()
            weedle_fixture=root/'weedle-dot-private-off.zip'
            weedle_fixture_receipt=subprocess.check_output([sys.executable,str(bonds/'root_policy'/'build_private_weedle_dot_fixture.py'),str(weedle_fixture)],cwd=root,text=True,timeout=15).strip()
            if weedle_fixture_receipt!='012534a211ca0c114b8e24012b125e44dd58fbecda2002c4778508de18ea85fa' or hashlib.sha256(weedle_fixture.read_bytes()).hexdigest()!=weedle_fixture_receipt:
                raise ValueError('F062 no-bypass private dot fixture drift')
            warrior_transform['weedleDotFixtureSHA']='012534a211ca0c114b8e24012b125e44dd58fbecda2002c4778508de18ea85fa'
            weedle_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeWeedleVenom'],text=True,timeout=15)
            if weedle_writer.count('method_5643:')!=2 or weedle_writer.count('NativeWildDamageEvidence.settle:')!=2 or 'NativeWeedleDotDamageType.periodic:' not in weedle_writer:
                raise ValueError('F062 exact separate direct/periodic field writer drift')
            warrior_transform['weedleVenomMounted']=False
            warrior_transform['weedleDotFixtureInstalled']=False
            warrior_transform['turtwigNativeRazorClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeTurtwigRazorLeafTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['turtwigRazorCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.TurtwigRazorCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            turtwig_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeTurtwigRazorLeaf'],text=True,timeout=15)
            if turtwig_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in turtwig_writer or 'verifiedReservedGuardian:' not in turtwig_writer:
                raise ValueError('F061 exact native one-hit/field boundary/reserved Guardian authority drift')
            warrior_transform['turtwigRazorMounted']=False
            warrior_transform['turtwigGuardianSelectable']=False
            warrior_transform['taillowGutsClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeTaillowGutsTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['taillowGutsCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.TaillowGutsCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['taillowGutsAttributeOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeF060GutsAttributeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['taillowGutsMounted']=False
            warrior_transform['taillowCompleteDirectDamageAuthorityProven']=False
            warrior_transform['taillowNativeTwinClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeTaillowTwinCutTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['taillowTwinCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.TaillowTwinCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['taillowTwinMaskOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.TaillowTwinMaskTest'],cwd=root,text=True,timeout=15).strip()
            taillow_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeTaillowTwinCut'],text=True,timeout=15)
            if taillow_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in taillow_writer or 'TaillowTwinMask.settle:' not in taillow_writer:
                raise ValueError('F060 exact native one-hit/pulse, field boundary and duplicate mask drift')
            warrior_transform['taillowTwinMounted']=False
            warrior_transform['taillowGutsOrRelicProven']=False
            warrior_transform['spearowNativeReadClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSpearowReadTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['spearowReadCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SpearowReadCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['spearowReadBookOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SpearowReadBookTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['spearowStillnessOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SpearowStillnessTest'],cwd=root,text=True,timeout=15).strip()
            spearow_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeSpearowRead'],text=True,timeout=15)
            if spearow_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in spearow_writer or 'SpearowStillness.exact:' not in spearow_writer:
                raise ValueError('F059 exact native one-hit, field boundary and stationary cast proof drift')
            warrior_transform['spearowReadMounted']=False
            warrior_transform['spearowGroundedDrawMounted']=False
            warrior_transform['solosisNativePressureClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeSolosisPressureTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['solosisPressureCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SolosisPressureCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['solosisPressureBookOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.SolosisPressureBookTest'],cwd=root,text=True,timeout=15).strip()
            solosis_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeSolosisPressure'],text=True,timeout=15)
            if solosis_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in solosis_writer or solosis_writer.find('SolosisPressureBook.consume:')>solosis_writer.find('method_5643:') or 'SolosisPressureBook.consume:' not in solosis_writer:
                raise ValueError('F058 exact native one-hit, field boundary and Pressure preconsume drift')
            warrior_transform['solosisPressureMounted']=False
            warrior_transform['solosisGelBoundaryMounted']=False
            warrior_transform['shroomishNativeBedClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeShroomishSporeBedTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['shroomishPulseBoardOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.ShroomishBedPulseBoardTest'],cwd=root,text=True,timeout=15).strip()
            spore_bed_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeShroomishSporeBed$Bank'],text=True,timeout=15)
            if spore_bed_writer.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in spore_bed_writer or 'ShroomishBedPulseBoard.paid:' not in spore_bed_writer:
                raise ValueError('F057 exact native one periodic healing operation/recipient and shared payment replay drift')
            warrior_transform['shroomishSporeBedMounted']=False
            warrior_transform['shroomishAsyncArbitrationAuthorityProven']=False
            warrior_transform['shroomishNativeStunClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeShroomishStunSporeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['shroomishCombatCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.ShroomishCombatCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            shroomish_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeShroomishStunSpore'],text=True,timeout=15)
            if shroomish_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in shroomish_writer:
                raise ValueError('F057 exact native one-hit and field boundary drift')
            warrior_transform['shroomishStunMounted']=False
            warrior_transform['shinxNativePursuitClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeShinxPursuitTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['shinxPursuitCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.ShinxPursuitCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['shinxPursuitGroundOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.ShinxPursuitGroundTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['shinxStaticAttributeOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeF056StaticAttributeTest'],cwd=root,text=True,timeout=15).strip()
            shinx_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeShinxPursuit'],text=True,timeout=15)
            if shinx_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in shinx_writer or shinx_writer.count('method_14166:')!=1 or shinx_writer.count('NativeF056StaticAttribute.add:')!=1:
                raise ValueError('F056 exact native one-hit, field boundary, temporary speed and owner cue drift')
            warrior_transform['shinxPursuitMounted']=False
            warrior_transform['shinxVoluntaryHostProven']=False
            warrior_transform['scytherNativeCutClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeScytherCutTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['scytherCutCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.ScytherCutCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['scytherCutWindowOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.ScytherCutWindowTest'],cwd=root,text=True,timeout=15).strip()
            scyther_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeScytherCut'],text=True,timeout=15)
            if scyther_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in scyther_writer or 'field_6283:' not in scyther_writer:
                raise ValueError('F054 exact native one-hit, field boundary and torso snapshot drift')
            warrior_transform['scytherCutMounted']=False
            warrior_transform['scytherBiasAuthorityProven']=False
            warrior_transform['rowletNativeQuillClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeRowletQuillTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['rowletQuillCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.RowletQuillCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            rowlet_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeRowletQuill'],text=True,timeout=15)
            if rowlet_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in rowlet_writer or rowlet_writer.count('method_14166:')!=1:
                raise ValueError('F053 exact native one-hit, field boundary and owner-only marker packet drift')
            warrior_transform['rowletQuillMounted']=False
            warrior_transform['rowletOvergrowOrRoostProven']=False
            warrior_transform['rookideeNativeStrikeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeRookideeStrikeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['rookideeStrikeCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.RookideeStrikeCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            rookidee_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeRookideeStrike'],text=True,timeout=15)
            if rookidee_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in rookidee_writer:
                raise ValueError('F052 exact native one-hit and field boundary drift')
            warrior_transform['rookideeStrikeMounted']=False
            warrior_transform['rookideeUnnerveOrVaultProven']=False
            warrior_transform['rioluNativeStrikeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeRioluStrikeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['rioluStrikeCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.RioluStrikeCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            riolu_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeRioluStrike'],text=True,timeout=15)
            if riolu_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in riolu_writer:
                raise ValueError('F051 exact native one-hit and field boundary drift')
            warrior_transform['rioluStrikeMounted']=False
            warrior_transform['rioluAuraOrMissBonusProven']=False
            warrior_transform['pichuNativeStaticClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativePichuStaticTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['pichuStaticCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.PichuStaticCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            pichu_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativePichuStatic'],text=True,timeout=15)
            if pichu_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in pichu_writer:
                raise ValueError('F050 exact native one-hit and field boundary drift')
            warrior_transform['pichuStaticMounted']=False
            warrior_transform['pichuThirdStrainProven']=False
            warrior_transform['oddishNativePowderClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeOddishPowderTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['oddishPowderModeOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.OddishPowderModeLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['oddishDirectCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.OddishDirectCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            oddish_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeOddishPowder'],text=True,timeout=15)
            if oddish_writer.count('method_5643:')!=1 or oddish_writer.count('method_6025:')!=1 or 'NativeWildDamageEvidence.settle:' not in oddish_writer:
                raise ValueError('F049 exact one native hit per target / one capped Absorb heal / field boundary drift')
            warrior_transform['oddishPowderMounted']=False
            warrior_transform['mareepNativeCottonClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeMareepCottonSporeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['mareepNativeWoolClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeMareepWoolDressingTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['mareepCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.MareepCombatCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['mareepFleeceHistoryOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.MareepFleeceHistoryTest'],cwd=root,text=True,timeout=15).strip()
            mareep_cotton=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeMareepCottonSpore'],text=True,timeout=15)
            mareep_wool=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeMareepWoolDressing'],text=True,timeout=15)
            if mareep_cotton.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in mareep_cotton or mareep_wool.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in mareep_wool:
                raise ValueError('F048 native exact per-target damage/heal and field receipt drift')
            warrior_transform['mareepNativeMounted']=False
            warrior_transform['mareepInsulatingRingMounted']=False
            warrior_transform['magnemiteNativePolarClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeMagnemitePolarBridgeTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['magnemitePolarCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.MagnemitePolarCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            magnemite_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeMagnemitePolarBridge'],text=True,timeout=15)
            if magnemite_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in magnemite_writer:
                raise ValueError('F047 exact single native hit per target / field boundary drift')
            warrior_transform['magnemitePolarMounted']=False
            warrior_transform['machopNativeFocusKickClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeMachopFocusKickTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['machopCombatCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.MachopCombatCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            machop_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeMachopFocusKick'],text=True,timeout=15)
            if machop_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in machop_writer:
                raise ValueError('F046 exact single native damage / field receipt drift')
            warrior_transform['machopGuardMutationProven']=False
            warrior_transform['machopNativeCombatMounted']=False
            warrior_transform['lotadNativeLilyClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeLotadLilyReturnTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['lotadLilyCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.LotadLilyCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            lotad_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeLotadLilyReturn'],text=True,timeout=15)
            if lotad_writer.count('method_6025:')!=1 or 'NativeSeelDivingRescue.exactHeal:' not in lotad_writer:
                raise ValueError('F045 exact capped native heal / receipt boundary drift')
            warrior_transform['lotadLilyMounted']=False
            warrior_transform['lotadAtomicSplitProven']=False
            warrior_transform['joltikThreadNativeClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeJoltikClingThreadTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['joltikThreadCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.JoltikThreadCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            joltik_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeJoltikClingThread'],text=True,timeout=15)
            if joltik_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in joltik_writer or 'method_18799:' in joltik_writer:
                raise ValueError('F044 exact single native field hit / no-force boundary drift')
            warrior_transform['joltikThreadMounted']=False
            warrior_transform['gastlyNativeFogClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeGastlyFogLensTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['gastlyCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.GastlyFogCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            gastly_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeGastlyFogLens'],text=True,timeout=15)
            if gastly_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in gastly_writer:
                raise ValueError('F043 exact single native hit / field receipt boundary drift')
            warrior_transform['gastlyFogMounted']=False
            warrior_transform['fletchlingNativeDirectClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeFletchlingDirectTest'],cwd=root,text=True,timeout=15).strip()
            fletchling_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeFletchlingDirect'],text=True,timeout=15)
            if fletchling_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in fletchling_writer:
                raise ValueError('F042 exact single native damage / field receipt boundary drift')
            warrior_transform['fletchlingNativeDirectMounted']=False
            warrior_transform['fletchlingGroundRouteOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.FletchlingVoluntaryGroundRouteTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['fletchlingNativeGroundCustodyClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeFletchlingGroundMotionTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['fletchlingVoluntaryMotionMounted']=False
            warrior_transform['fletchlingNativeRallyClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeFletchlingRallyChirpTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['fletchlingRallyCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.FletchlingRallyLedgerTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['fletchlingRallyNativeAttribute']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeF042RallyAttributeTest'],cwd=root,text=True,timeout=20).strip()
            warrior_transform['fletchlingRallyMounted']=False
            warrior_transform['dreepyNativeLaneClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeDreepyDriftlineTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['dreepyLaneContactOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.DreepyLaneContactTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['dreepyCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.DreepyCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            dreepy_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeDreepyDriftline'],text=True,timeout=15)
            if dreepy_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in dreepy_writer:
                raise ValueError('F040 one native hit per prepared target / field receipt drift')
            warrior_transform['dreepyNativeGuideMounted']=False
            warrior_transform['croagunkNativeDirectClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeCroagunkDirectTechniquesTest'],cwd=root,text=True,timeout=15).strip()
            direct_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCroagunkDirectTechniques'],text=True,timeout=15)
            if direct_writer.count('method_5643:')!=1 or direct_writer.count('method_6025:')!=1 or 'NativeCroagunkTechniqueReceiptLedger.deliver:' not in direct_writer:
                raise ValueError('F039 direct single native damage/heal writer or Pressure receipt ingress drift')
            warrior_transform['croagunkNativeDirectMounted']=False
            warrior_transform['croagunkNativePressureClosed']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.NativeCroagunkPressureVentTest'],cwd=root,text=True,timeout=15).strip()
            warrior_transform['croagunkDurableCooldownOffline']=subprocess.check_output([java,'-ea','-cp',test_cp,'origins.partybond.root.CroagunkCooldownLedgerTest'],cwd=root,text=True,timeout=15).strip()
            vent_writer=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCroagunkPressureVent$HostImpl'],text=True,timeout=15)
            if vent_writer.count('method_5643:')!=1 or 'NativeWildDamageEvidence.settle:' not in vent_writer or 'NativeCroagunkPressureVent.receipt:' not in vent_writer:
                raise ValueError('F039 single native hit per prepared Vent target / field receipt boundary drift')
            vent_clock=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(out),
                'origins.partybond.root.NativeCroagunkCooldownCustody'],text=True,timeout=15)
            if 'class_3218.method_8510:()J' not in vent_clock or 'MinecraftServer.method_3780:()I' not in vent_clock:
                raise ValueError('F039 saved vs live clock drift')
            warrior_transform['croagunkNativeSingleHitPerTarget']=True
            warrior_transform['croagunkNativePressureMounted']=False
            warrior_transform['croagunkNativePoisonStatusGranted']=False
        if review_class_directory is not None:
            if not include_root_bond or review_class_directory.exists() or any(part.lower() in ('mods','plugins') for part in review_class_directory.absolute().parts):
                raise ValueError('new detached OFF class review directory required')
            review_class_directory.mkdir(mode=0o700,parents=False)
            inventory={}
            for clsfile in sorted(out.rglob('*.class')):
                relative=clsfile.relative_to(out)
                if not relative.parts or relative.parts[0]!='origins':continue
                raw=clsfile.read_bytes()
                if raw[:4]!=b'\xca\xfe\xba\xbe':raise ValueError('not actual native JVM bytecode')
                dest=review_class_directory/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
                inventory[relative.as_posix()]=sha(raw)
            if len(inventory)<100:raise ValueError('incomplete actual runtime class export')
            source_files={str(src.relative_to(HERE.parents[2])):sha(src.read_bytes()) for src in sources if src.is_relative_to(HERE.parents[2]) and src.is_file()}
            export={'schema':'origins/detached-native-compiled-class-review/1','classFiles':inventory,'sourceFiles':source_files,'actualNativeInputs':PINS,'freshOfficialRemap':retained_remap_review is None,'runtimeActivated':False,'nativeClientObserved':False}
            raw=json.dumps(export,sort_keys=True,separators=(',',':')).encode()
            (review_class_directory/'review-class-manifest.json').write_bytes(raw)
            warrior_transform['reviewClassDirectoryManifest']=sha(raw)
            warrior_transform['reviewClassFileCount']=len(inventory)
        return {'sourceInputs':PINS,'derivedJarSha256':sha(runtime.read_bytes()),'freshOfficialRemapPerformed':retained_remap_review is None,'retainedCompileReferenceOnly':retained_remap_review is not None,**blink,**hunter,**frostpine,**rushwater,**ember,**snowcap,**hunt_control,**gustbreak,**gustbreak_insert,**signed_population,**l6_return,**capstone_contacts,**canonical_pair,**warrior_transform,
            'typedPublisherSha256':sha((out/'origins/fishing/MeltwaterReadyPublisher.class').read_bytes()),
            'typedClosedHostSha256':sha((out/'origins/fishing/MeltwaterClosedHost.class').read_bytes()),
            'closedFactoryTest':fact,'typedCompile':True,'historicalRuntimePinChanged':False,'minecraftLaunched':False,'modActivated':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in (*PINS,'loader-libs'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--java',default='java')
    p.add_argument('--retained-remap-review',type=Path,help='exact previously derived compile-only reference; no fresh-remap or staged jar claim')
    p.add_argument('--include-root-bond',action='store_true',help='compile and refusal-test the unregistered native Bond gateways and Hunter damage ingress too')
    p.add_argument('--hunter-private-review-jar',type=Path,help='write only the fully verified, labeled private transform-review candidate; never mount it')
    p.add_argument('--review-class-directory',type=Path,help='export exact detached compiled origins classes after all checks pass; never install')
    p.add_argument('--canonical-catalog',type=Path,help='independent exact Stage II source for integrated DROP wire test')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
