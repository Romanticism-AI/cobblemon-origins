"""Compile exact unregistered settlement with pinned native ABI; no server run."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'psyduck'),str(HERE.parent)]
from check_psyduck_abi import COBBLEMON, exact
from check_reel_abi import FABRIC, MODULE, SERVER, need
import check_reel_abi as reel_abi


def check(server,cobblemon,libraries,jdk,kotlin,fabric=None):
    exact(server,SERVER)
    exact(cobblemon,COBBLEMON)
    exact(kotlin,"1a3dd1a77a39b7484331fcfbb52e41d2fb25eb8468fdd8096f74c244df084496")
    def abi(path,klass):
        return subprocess.check_output([str(jdk/'javap'),'-c','-p','-classpath',str(path),klass],
                                       text=True,timeout=20)
    native=abi(server,'net.minecraft.class_1297')
    discard=native.split('public final void method_31472();',1)[1].split('return',1)[0]
    need(discard,'field_26999','method_5650')
    bobber=abi(server,'net.minecraft.class_1536')
    remove=bobber.split('public void method_5650(',1)[1].split('return',1)[0]
    owner_bind=bobber.split('private void method_36210(',1)[1].split('return',1)[0]
    need(remove,'aconst_null','method_36210:')
    need(owner_bind,'method_6947:','field_7513:')
    with TemporaryDirectory(prefix='origins-reel-settlement-') as out:
        files=[*[p for p in HERE.glob('*.java') if p.name!='MeltwaterClosedHost.java'],*HERE.glob('store/*.java'),*HERE.parent.glob('Frostpine*.java'),*HERE.parent.glob('psyduck/*.java')]
        jars=[server,cobblemon,kotlin,*libraries.rglob('*.jar')]
        if fabric:
            reel_abi.check(fabric,server,libraries,jdk)
            exact(fabric,FABRIC)
            interaction=Path(out)/'interaction.jar'
            with ZipFile(fabric) as jar:
                interaction.write_bytes(jar.read(MODULE))
            jars.append(interaction)
            files.append(HERE.parent/'FabricFrostpineReel.java')
        else:
            files.remove(HERE/'FrostpineScopedSettlementCallback.java')
            files.remove(HERE/'MeltwaterReadyPublisher.java')
        subprocess.run([str(jdk/'javac'),'-proc:none','-Werror','-Xlint:all,-classfile','--release','21',
            '-cp',':'.join(map(str,jars)),'-d',out,*map(str,sorted(files))],check=True,timeout=35)
        entry=abi(out,'origins.fishing.FrostpineReelSettlement$PreparedCall')
        need(entry,'method_31472','method_35049','method_3780','field_7513','FrostpineNativeBite.readCurrent')
        for classname in ('origins.fishing.FrostpineReelSettlement','origins.fishing.FrostpineReelSettlement$PreparedCall',
                          'origins.fishing.ReelSettlement'):
            d=abi(out,classname)
            if any(word in d for word in ('createEntity','method_8649','method_6957','executeCommand','giveItem','EVENT')):
                raise ValueError('settlement must not register, retrieve loot, or spawn')
        if fabric:
            scope=abi(out,'origins.fishing.FrostpineScopedSettlementCallback')
            need(scope,'field_7513','method_6947','method_26957','method_5799','FrostpineNativeBite.readCurrent',
                 'FrostpineReelSettlement.prepare','PreparedCall.settle','cancelVanilla','method_22431',
                 'onAuthenticatedAdventure','stillWater')
            if any(term in scope for term in ('createEntity','method_8649','method_6957','executeCommand','giveItem','EVENT')):
                raise ValueError('callback must not register, retrieve loot, or spawn')
        test=subprocess.check_output([str(jdk/'java'),'-cp',out,'origins.fishing.ReelSettlementTest'],
                                      text=True,timeout=10)
        handoff=subprocess.check_output([str(jdk/'java'),'-cp',out,'origins.fishing.F005ManagedHandoffTest'],
                                        text=True,timeout=10)
        if fabric:
            need(scope,'managedCandidateOnly','PreparedCall.offer')
            native_guard=abi(out,'origins.fishing.FrostpinePsyduckReadiness')
            need(native_guard,'placementStillClear','getStandardForm','method_8333')
            if any(term in native_guard for term in ('createEntity','method_8649','method_6957','giveItem')):
                raise ValueError('readiness must remain read only')
        spawned=abi(out,'origins.fishing.MeltwaterF005Spawn')
        need(spawned,'claimNativeSpawn','placementStillClear','getStandardForm','isUncatchable',
             'method_18854','method_14190','method_8649','method_8587','method_31472')
        if any(word in spawned for word in ('method_6957','executeCommand','giveItem','EVENT','FileChannel','method_5977','method_5875')):
            raise ValueError('provider may only attempt its single scoped wild insertion')
        durability=subprocess.check_output([str(jdk/'java'),'-cp',out,'origins.fishing.PrivateMeltwaterLeaseServiceTest'],
                                     text=True,timeout=45)
        window=subprocess.check_output([str(jdk/'java'),'-cp',out,'origins.fishing.MeltwaterReadyWindowTest'],
                                     text=True,timeout=10)
        paced={t:subprocess.check_output([str(jdk/'java'),'-cp',out,'origins.fishing.'+t],text=True,timeout=15).strip() for t in ('MeltwaterSpawnPaceTest','MeltwaterOutstandingFenceTest','MeltwaterPacedWorkerTest')}
        if fabric:
            publisher=abi(out,'origins.fishing.MeltwaterReadyPublisher')
            need(publisher,'onAuthenticatedAdventure','method_14602','owz_realm','owpa_home','owz_entry_safe',
                 'readyFromNative','publish','request','burnOnce','disconnected',
                 'worldClockCandidateOnly','method_8510:()J','method_3780:()I')
            if any(term in publisher for term in ('createEntity','method_8649','method_6957','executeCommand','giveItem','EVENT','FileChannel')):
                raise ValueError('publisher may only observe and enqueue immutable native facts')
    return {'pacedOutstandingTests':paced,'publisherWindowTests':window.strip(),'typedPublisherNotRegistered':fabric is not None,'durableJoinTests' :durability.strip(),'nativeProviderCompiledNotRun':True,'typedCompile':True,'nativeDiscardClearsOwnerLinkABI':True,'registered':False,
            'serverBooted':False,'spawnOrReward':False,'tests':test.strip(),'handoffTests':handoff.strip(),'scopedCallbackCompile':fabric is not None}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for arg in ('server','cobblemon','libraries','jdk','kotlin'): p.add_argument('--'+arg,required=True,type=Path)
    p.add_argument("--fabric",type=Path)
    print(json.dumps(check(**vars(p.parse_args())),indent=2))
