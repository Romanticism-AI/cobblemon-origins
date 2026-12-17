"""Offline compile and pinned read-only lifecycle/authentication bytecode checks."""
from argparse import ArgumentParser
from hashlib import file_digest,sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import subprocess

HERE=Path(__file__).resolve().parent
PINS={
 'server':'a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96',
 'fabric':'45eaea339da225d036151f1781566fd57359679f565e4677e040e448617db86d',
}
NET='7410eed3540128ed24fe9b608c3e75a689a3481f14141d5ab69b70879100c1f2'

def need(test,label):
    if not test: raise ValueError(label)

def run(server,fabric,libraries,jdk,archive):
    for name,path in [('server',server),('fabric',fabric)]:
        with path.open('rb') as f: need(file_digest(f,'sha256').hexdigest()==PINS[name],name+' digest')
    with TemporaryDirectory(prefix='origins-private-lifecycle-') as out:
        root=Path(out)
        def abi(path,name,opts=('-c','-p')):
            return subprocess.check_output([str(jdk/'javap'),*opts,'-classpath',str(path),name],text=True,timeout=20)
        with ZipFile(fabric) as jar:
            net=jar.read('META-INF/jars/fabric-networking-api-v1-0.116.19.jar')
            need(sha256(net).hexdigest()==NET,'nested networking module digest')
            (root/'net.jar').write_bytes(net)
            (root/'base.jar').write_bytes(jar.read('META-INF/jars/fabric-api-base-0.116.19.jar'))
        base='net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents'
        join=abi(root/'net.jar',base+'$Join')
        leave=abi(root/'net.jar',base+'$Disconnect')
        need('onPlayReady(net.minecraft.class_3244,' in join and 'MinecraftServer' in join,'JOIN exact callback')
        need('onPlayDisconnect(net.minecraft.class_3244, net.minecraft.server.MinecraftServer)' in leave,'DISCONNECT exact callback')
        native=abi(server,'net.minecraft.class_3248$1')
        for needle in ('MinecraftSessionService.hasJoinedServer','MinecraftServer.method_3724:()Z',
                       'multiplayer.disconnect.unverified_username','multiplayer.disconnect.authservers_down'):
            need(needle in native,'native online-mode authentication witness missing '+needle)
        dedicated=abi(server,'net.minecraft.class_3176')
        secure=dedicated.split('boolean method_43500();',1)[1].split('ireturn',1)[0]
        for part in ('field_39018','field_16813','method_55595'):
            need(part in secure,'native effective secure-profile witness missing '+part)
        channel=abi(server,'net.minecraft.class_2535')
        need('Cipher' in channel and 'boolean method_10771()' in channel,'encrypted native transport unsupported')
        scores=abi(server,'net.minecraft.class_269')
        readonly=scores.split('method_55430(',1)[1].split('public ',1)[0]
        need('Map.get:' in readonly and 'method_55389:' in readonly
             and 'computeIfAbsent' not in readonly and 'Map.put:' not in readonly,
             'scoreboard API must only resolve an existing score')
        row=abi(server,'net.minecraft.class_9012').split('method_55389(',1)[1].split('public ',1)[0]
        need('Reference2ObjectOpenHashMap.get:' in row and 'computeIfAbsent' not in row,
             'score holder row API must only read')
        handler=abi(server,'net.minecraft.class_3244',('-v','-c','-p'))
        for signature in ('REF_invokeVirtual net/minecraft/class_3244.method_44356:(Lnet/minecraft/class_7472;)V',
                          'REF_invokeVirtual net/minecraft/class_3244.method_58588:(Lnet/minecraft/class_9449;Ljava/util/Optional;)V'):
            need(signature in handler,'missing exact packet runnable '+signature)
        plain=handler.split('public void method_43667(net.minecraft.class_7472);',1)[1].split('private void method_58590(',1)[0]
        signed=handler.split('public void method_58580(net.minecraft.class_9449);',1)[1].split('private void method_45010(',1)[0]
        outer=handler.split('private void method_44337(',1)[1].split('private java.util.Optional',1)[0]
        body=handler.split('private void method_44356(net.minecraft.class_7472);',1)[1].split('private void method_44900(',1)[0]
        need('class_7472.comp_808' in plain and 'method_44337:' in plain,'plain packet path changed')
        need('class_9449.comp_2532' in signed and 'method_45169:' in signed and 'method_44337:' in signed,'signed path changed')
        need('illegal_characters' in outer and 'chat.disabled.options' in outer and 'MinecraftServer.execute:' in outer,
             'validation/executor ordering unavailable')
        need('class_7472.comp_808' in body and 'method_58590:' in body,'plain executor no longer sees original packet')
        trigger=abi(server,'net.minecraft.class_3153').split('public static void method_13813(',1)[1].split('public static ',1)[0]
        for token in ('String trigger','String objective','String set','IntegerArgumentType.integer:','class_2214.method_9391:'):
            need(token in trigger,'native built-in trigger shape missing '+token)
        classes=root/'classes'
        deps=[server,root/'net.jar',root/'base.jar',*sorted(libraries.rglob('*.jar'))]
        cp=':'.join(map(str,deps))
        subprocess.run([str(jdk/'javac'),'-proc:none','-Werror','-Xlint:all,-classfile','--release','21',
                     '-cp',cp,'-d',str(classes),*map(str,sorted(HERE.glob('*.java')))],check=True,timeout=35)
        typed=abi(classes,'origins.qa.lifecycle.FabricPrivateLifecycle')
        need('Event.register' not in typed and 'onInitialize' not in typed,'candidate cannot activate itself')
        observer=abi(classes,'origins.qa.lifecycle.FabricArrivalClassSnapshot')
        for symbol in ('method_1170','method_55430','method_55397','method_3780','method_8510'):
            need(symbol in observer,'missing exact observation API '+symbol)
        for setter in ('method_1180','method_55425','method_1155','Event.register','executeCommand'):
            need(setter not in observer,'observer contains mutating path: '+setter)
        packet_candidate=abi(classes,'origins.qa.lifecycle.FabricPlainTriggerIntent')
        need('class_7472.comp_808:' in packet_candidate and 'method_3780:' in packet_candidate,
             'missing typed packet text or executor tick witness')
        for forbidden in ('class_9449','Event.register','method_58590','method_44356','method_9249','executeCommand'):
            need(forbidden not in packet_candidate,'packet observer activated or invoking native code: '+forbidden)
        intents=subprocess.check_output([str(jdk/'java'),'-cp',str(classes)+':'+cp,
                    'origins.qa.lifecycle.PlainTriggerIntentTest'],text=True,timeout=15)
        snapshots=subprocess.check_output([str(jdk/'java'),'-cp',str(classes)+':'+cp,
                    'origins.qa.lifecycle.ArrivalClassSnapshotTest'],text=True,timeout=15)
        tests=subprocess.check_output([str(jdk/'java'),'-cp',str(classes)+':'+cp,
                    'origins.qa.lifecycle.PrivateLifecycleTest',str(archive)],text=True,timeout=15)
    return {'typedCompiled':True,'guardedOnlineLoginFallbackReviewed':True,
            'effectiveSecureProfileReviewed':True,'legacyAuthNeverSimulated':True,'activated':False,
            'minecraftStarted':False,'peopleObserved':False,'fullJournal':False,'tests':tests.strip(),
            'nativeScoreboardLookupReadOnly':True,'snapshotTests':snapshots.strip(),
            'plainAndSignedNativeExecutorBytecode':True,'inputTests':intents.strip()}

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('server','fabric','libraries','jdk','archive'): cli.add_argument('--'+name,required=True,type=Path)
    print(json.dumps(run(**vars(cli.parse_args())),indent=2))
