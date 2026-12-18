"""Compile the OFF native intent adapter and run its pure state tests, never a game JVM."""
from argparse import ArgumentParser
from hashlib import file_digest
from io import BytesIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

SERVER='a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96'
COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
HERE=Path(__file__).resolve().parent

def check(server,cobblemon,libraries,jdk):
    for path,expected in ((server,SERVER),(cobblemon,COBBLEMON)):
        with path.open('rb') as file:
            if file_digest(file,'sha256').hexdigest()!=expected:raise ValueError('Exact native ABI required')
    with TemporaryDirectory(prefix='origins-gustbreak-behavior-') as d:
        # Kotlin is part of the exact pinned Cobblemon distribution, not a new download.
        with ZipFile(cobblemon) as c:
            bundle=c.read('META-INF/jars/fabric-language-kotlin-1.13.6+kotlin.2.2.20.jar')
        with ZipFile(BytesIO(bundle)) as k:
            matches=[n for n in k.namelist() if n.endswith('/kotlin-stdlib-2.2.20.jar')]
            if len(matches)!=1:raise ValueError('Expected one Kotlin runtime inside pinned Cobblemon')
            stdlib=Path(d)/'kotlin.jar'
            stdlib.write_bytes(k.read(matches[0]))
        jars=[server,cobblemon,stdlib,*sorted(libraries.rglob('*.jar'))]
        subprocess.run([str(jdk/'javac'),'-proc:none','--release','21','-Werror','-Xlint:all,-classfile',
                        '-cp',':'.join(map(str,jars)),'-d',d,*map(str,sorted(HERE.glob('*.java')))],
                        check=True,timeout=35)
        def dis(clazz):
            return subprocess.check_output([str(jdk/'javap'),'-c','-p','-classpath',d,
                f'origins.gustbreak.{clazz}'],text=True,timeout=15)
        text=dis('GustbreakNativeBehavior')
        for token in ('getOwnerUUID','getOriginalTrainer','getOriginalTrainerType','getBattleId','isBattling',
                      'getResourceIdentifier','getLevel','method_6057','method_10758','method_10756',
                      'exactLoadedUnoccupiedBed','method_8379','method_18854'):
            if token not in text:raise ValueError(f'Missing typed native proof: {token}')
        for token in ('createEntity','method_8649','teleport','startBattle','giveItem','setVelocity','METHOD_ENTER'):
            if token in text+dis('GustbreakBehavior'):raise ValueError('Intent adapter mutates native state')
        native=dis('BasaltRefugeExecutor')
        for token in ('OmniPathNavigation.method_6334','OmniPathNavigation.method_6340',
                      'OmniPathNavigation.method_6345','OmniPathNavigation.method_6355','class_7.field_12','class_11',
                      'method_12123','method_8320','method_18456','method_8333','getOriginalTrainer',
                      'getOwnerUUID','getBattleId','isBattling','method_5968'):
            if token not in native:raise ValueError(f'Missing native execution guard: {token}')
        for token in ('method_6335','method_6348','method_5980','method_6305','method_5802',
                      'setTarget','teleport','createEntity','startBattle','setVelocity','giveItem',
                      'sendMessage','net/minecraft/server/MinecraftServer.execute'):
            if token in native:raise ValueError(f'Attempted unauthorized execution: {token}')
        tests=[subprocess.check_output([str(jdk/'java'),'-cp',d,f'origins.gustbreak.{test}'],
                                       text=True,timeout=10).strip() for test in
               ('GustbreakBehaviorTest','BasaltRefugePolicyTest')]
    return dict(typed_compile=True,native_registered=False,game_jvm_started=False,
                player_write_or_rewards=False,native_movement_exercised=False,
                bounded_navigation_abi_verified=True,pinned_minecraft_server=SERVER,
                pinned_cobblemon=COBBLEMON,tests=tests)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('server','cobblemon','libraries','jdk'):p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(check(**vars(p.parse_args())),indent=2))
