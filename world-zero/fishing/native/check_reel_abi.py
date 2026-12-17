"""Verify and compile the isolated 1.21.1 reel callback. Never emits any mod/JAR."""
from argparse import ArgumentParser
from hashlib import file_digest, sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from zipfile import ZipFile

FABRIC = '45eaea339da225d036151f1781566fd57359679f565e4677e040e448617db86d'
INTERACTION = '0c1d9c2a195f71d4afa9f7095f74d44131cdd0aa504ca21c12b5270c7751920a'
SERVER = 'a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96'
MODULE = 'META-INF/jars/fabric-events-interaction-v0-0.116.19.jar'
SRC = Path(__file__).resolve().parent


def exact(path, digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError('unreviewed exact artifact: '+path.name)


def need(output, *terms):
    if any(token not in output for token in terms):
        raise ValueError('missing expected bytecode: '+repr(terms))


def check(fabric, server, libraries, jdk):
    exact(fabric,FABRIC)
    exact(server,SERVER)
    with TemporaryDirectory(prefix='origins-frostpine-reel-abi-') as root:
        root = Path(root)
        interaction = root/'interaction.jar'
        with ZipFile(fabric) as archive:
            module = archive.read(MODULE)
            if sha256(module).hexdigest()!=INTERACTION:
                raise ValueError('unreviewed interaction module')
            interaction.write_bytes(module)

        def disassemble(jar, name):
            return subprocess.check_output([str(jdk/'javap'),'-p','-c','-v','-classpath',
                str(jar),name],text=True,timeout=30)

        mixin = disassemble(interaction,'net.fabricmc.fabric.mixin.event.interaction.ServerPlayerInteractionManagerMixin')
        use = mixin.split('  public void interactItem(',1)[1].split('\n}',1)[0]
        need(use,'UseItemCallback.interact:', 'field_5811:Lnet/minecraft/class_1269;',
             'CallbackInfoReturnable.setReturnValue:', 'CallbackInfoReturnable.cancel:', 'value="HEAD"',
             'method=["interactItem"]','cancellable=true')
        rod = disassemble(server,'net.minecraft.class_1787')
        need(rod,'class_1657.field_7513:Lnet/minecraft/class_1536;',
             'class_1536.method_6957:(Lnet/minecraft/class_1799;)I')
        entity = disassemble(server,'net.minecraft.class_1297').split('  public final void method_31472();',1)[1]
        need(entity.split('\n  ',1)[1].split('LineNumberTable:',1)[0],'method_5650:',
             'class_1297$class_5529.')
        hook = disassemble(server,'net.minecraft.class_1536')
        remove = hook.split('  public void method_5650(',1)[1].split('  public void method_36209(',1)[0]
        clear = hook.split('  private void method_36210(',1)[1].split('  public net.minecraft.class_1657 method_6947(',1)[0]
        need(remove,'aconst_null','method_36210:')
        need(clear,'method_6947:','putfield','class_1657.field_7513')

        jars = [str(server),str(interaction),*(str(p) for p in sorted(libraries.rglob('*.jar')))]
        compiled = root/'classes'
        subprocess.run([str(jdk/'javac'),'-proc:none','-Werror','-Xlint:all,-classfile','--release','21','-cp',
            ':'.join(jars),'-d',str(compiled),*(str(p) for p in sorted(SRC.glob('*.java')))],check=True,timeout=30)
        unit = subprocess.check_output([str(jdk/'java'),'-cp',str(compiled),
            'origins.fishing.FrostpineReelGateTest'],text=True,timeout=10)
    return {'schema':'origins/frostpine-native-reel-abi/1', 'fabric_sha256':FABRIC,
         'local_verified_intermediary_sha256':SERVER, 'before_vanilla_rod_use':True,
         'native_discard_clears_owner_hook':True, 'actual_callback_compiled':True,
         'pure_tests':unit.strip(), 'listener_registered':False,'live_reel_verified':False,
         'loot_provider_present':False,'server_started':False}


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('fabric','server','libraries','jdk'):
        cli.add_argument('--'+name,type=Path,required=True)
    args=cli.parse_args()
    try:
        print(json.dumps(check(args.fabric,args.server,args.libraries,args.jdk),indent=2))
    except (OSError, ValueError, IndexError, subprocess.SubprocessError) as exc:
        cli.exit(1,f'REFUSED: {exc}\n')
