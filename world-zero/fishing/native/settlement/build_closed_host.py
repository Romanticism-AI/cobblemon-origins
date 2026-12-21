"""Build the pinned closed library only. Never starts Minecraft or installs the artifact."""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import json
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import check_abi as prior

HERE=Path(__file__).resolve().parent
KOTLIN="1a3dd1a77a39b7484331fcfbb52e41d2fb25eb8468fdd8096f74c244df084496"
MODULES=("fabric-api-base","fabric-events-interaction-v0","fabric-lifecycle-events-v1","fabric-networking-api-v1")

def need(ok, label):
    if not ok:
        raise ValueError(label)

def build(server,cobblemon,fabric,kotlin,libraries,jdk,output):
    for f,h in ((server,prior.SERVER),(cobblemon,prior.COBBLEMON),(fabric,prior.FABRIC),(kotlin,KOTLIN)):
        prior.exact(f,h)
    if output.exists():
        raise ValueError("new output only")
    def abi(path,klass):
        return subprocess.check_output([str(jdk/'javap'),'-p','-c','-classpath',str(path),klass],text=True,timeout=20)
    login=abi(server,'net.minecraft.class_3248$1')
    for name in ('MinecraftSessionService.hasJoinedServer','MinecraftServer.method_3724:()Z',
                 'multiplayer.disconnect.unverified_username','multiplayer.disconnect.authservers_down'):
        need(name in login,'native auth ABI '+name)
    effective=abi(server,'net.minecraft.class_3176').split('boolean method_43500();',1)[1].split('ireturn',1)[0]
    need(all(x in effective for x in ('field_39018','field_16813','method_55595')),'effective secured listener check')
    ch=abi(server,'net.minecraft.class_2535')
    need('method_10771' in ch and 'Cipher' in ch,'encrypted channel ABI')
    with TemporaryDirectory(prefix='origins-closed-host-build-') as temp:
        root=Path(temp)
        jars=[server,cobblemon,kotlin,*sorted(libraries.rglob('*.jar'))]
        with ZipFile(fabric) as archive:
            for name in MODULES:
                nested=root/(name+'.jar')
                nested.write_bytes(archive.read('META-INF/jars/'+name+'-0.116.19.jar'))
                jars.append(nested)
        cp=':'.join(map(str,jars))
        lifecycle=abi(root/'fabric-networking-api-v1.jar',
                      'net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents$Join')
        need('onPlayReady(net.minecraft.class_3244,' in lifecycle,'native ready JOIN signature')
        net=root/'fabric-networking-api-v1.jar'
        inject=abi(net,'net.fabricmc.fabric.mixin.networking.PlayerManagerMixin')
        detail=subprocess.check_output([str(jdk/'javap'),'-p','-v','-classpath',str(net),
             'net.fabricmc.fabric.mixin.networking.PlayerManagerMixin'],text=True,timeout=20)
        addon=abi(net,'net.fabricmc.fabric.impl.networking.server.ServerPlayNetworkAddon')
        need('ServerPlayNetworkAddon.onClientReady' in inject and 'PlayerAbilitiesS2CPacket;<init>' in detail
             and 'ServerPlayConnectionEvents.JOIN' in addon and 'Join.onPlayReady' in addon,
             'Fabric JOIN stage changed')
        native_join=abi(server,'net.minecraft.class_3324').split('void method_14570(',1)[1].split('private void',1)[0]
        ability=native_join.find('class_2696."<init>"')
        manager=native_join.find('InterfaceMethod java/util/Map.put:',ability)
        need(0<ability<manager,'native map ordering changed: avoid a false early JOIN assertion')

        classes=root/'classes'
        files=[*HERE.glob('*.java'),*HERE.glob('store/*.java'),*HERE.parent.glob('*.java'),*HERE.parent.glob('psyduck/*.java')]
        subprocess.run([str(jdk/'javac'),'-proc:none','-Werror','-Xlint:all,-classfile','-g:none','--release','21',
            '-cp',cp,'-d',str(classes),*map(str,sorted(files))],check=True,timeout=40)
        witness=abi(classes,'origins.fishing.MeltwaterClosedHost')
        for name in ('method_43500','method_10771','method_14602','method_14587','method_14569','Event.register',
                     'ServerPlayConnectionEvents.JOIN','ServerPlayConnectionEvents.DISCONNECT',
                     'ServerTickEvents.END_WORLD_TICK','ServerLifecycleEvents.SERVER_STOPPING',
                     'UseItemCallback.EVENT','managedSpawnCandidateOnly','PrivateMeltwaterLeaseService.retire',
                     'prepareWorldClockCandidate','closedClockCutoverStillExact','worldClockCandidateOnly'):
            need(name in witness,'typed host ABI '+name)
        for forbidden in ('onInitialize','System.getProperty','executeCommand','giveItem','method_8652','field_15082'):
            need(forbidden not in witness,'unexpected host capability '+forbidden)
        tests={}
        for test in ('ClosedMeltwaterSessionTest','ClosedWorldClockFactoryTest','MeltwaterReadyWindowTest','PrivateMeltwaterLeaseServiceTest',
                     'F005ManagedHandoffTest','ReelSettlementTest','PsyduckPlacementGateTest','MeltwaterSpawnPaceTest','MeltwaterOutstandingFenceTest','MeltwaterPacedWorkerTest'):
            tests[test]=subprocess.check_output([str(jdk/'java'),'-cp',str(classes)+':'+cp,'origins.fishing.'+test],
                text=True,timeout=45 if test=='PrivateMeltwaterLeaseServiceTest' else 25).strip()
        compiled={str(p.relative_to(classes)):p.read_bytes() for p in sorted(classes.rglob('*.class'))
                  if 'Test' not in p.name}
        need('origins/fishing/MeltwaterClosedHost.class' in compiled,'host class missing')
        # Resource is metadata for the reviewed *external* supervisor, not a Fabric modifier.
        compiled['META-INF/origins-private/REQUIRES-EXPLICIT-PRIVATE-HOST.txt']=(
            b'No Fabric entrypoint, registration metadata, flags or launch config.\n'
            b'Exact unregistered library. Install only via deliberate reviewed supervisor.\n')
        with ZipFile(output,'x',compression=ZIP_STORED) as packed:
            for name,data in sorted(compiled.items()):
                entry=ZipInfo(name,(1980,1,1,0,0,0))
                entry.external_attr=0o100644<<16
                packed.writestr(entry,data)
    with output.open('rb') as f:
        return {'schema':'origins/closed-f005-host/1','compiled':True,'artifactSha256':file_digest(f,'sha256').hexdigest(),
                'nativeOnlineLoginAndSecureProfileAbi':True,'joinBeforeNativeManagerRechecked':True,'tests':tests,'autoRegistration':False,'minecraftStarted':False}

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('server','cobblemon','fabric','kotlin','libraries','jdk','output'):
        cli.add_argument('--'+name,type=Path,required=True)
    print(json.dumps(build(**vars(cli.parse_args())),indent=2))
