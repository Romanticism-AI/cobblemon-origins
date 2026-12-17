"""Verify or compile read-only F005 shape readiness; never constructs or inserts Pokémon."""
from argparse import ArgumentParser
from hashlib import file_digest, sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import sys
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC.parent))
from check_reel_abi import FABRIC, INTERACTION, MODULE, SERVER, exact, need

COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
C='com.cobblemon.mod.common.'


def run(fabric,server,cobblemon,libraries,jdk,catalog):
    for path,digest in ((fabric,FABRIC),(server,SERVER),(cobblemon,COBBLEMON),(catalog,CAT)):
        exact(path,digest)
    registry=json.loads(catalog.read_bytes())['registry']
    approved=[r for r in registry if r['id']=='F005']
    if (len(approved)!=1 or approved[0]['species']!='Psyduck' or approved[0]['types']!=['Water']
            or approved[0]['approval']!='user_approved' or 'Articuno' not in approved[0]['realms']):
        raise ValueError('no exact reviewed Articuno F005 species')
    with ZipFile(cobblemon) as mod:
        species=json.loads(mod.read('data/cobblemon/species/generation1/psyduck.json'))
        if (species.get('name')!='Psyduck' or species.get('primaryType')!='water' or species.get('forms')
                or species.get('hitbox')!={'fixed':False,'height':1,'width':.8}):
            raise ValueError('unreviewed Psyduck base geometry')
    def disassemble(path,name):
        return subprocess.check_output([str(jdk/'javap'),'-p','-c','-classpath',str(path),name],text=True,timeout=30)
    native=disassemble(cobblemon,C+'command.SpawnPokemon')
    need(native,'PokemonProperties.createEntity$default:', 'PokemonEntity;', 'class_3218.method_8649:(Lnet/minecraft/class_1297;)Z')
    # Type-check prospective native API paths. No create or spawn invokes from the candidate itself.
    need(disassemble(cobblemon,C+'api.pokemon.PokemonProperties'),
         'PokemonEntity createEntity(net.minecraft.class_1937);')
    need(disassemble(cobblemon,C+'api.pokemon.PokemonSpecies'),
         'Species getByIdentifier(net.minecraft.class_2960);')
    need(disassemble(server,'net.minecraft.class_3218'),
         'boolean method_8649(net.minecraft.class_1297);')
    with TemporaryDirectory(prefix='origins-f005-readiness-') as temp:
        root=Path(temp)
        with ZipFile(fabric) as api:
            interaction=api.read(MODULE)
            if sha256(interaction).hexdigest()!=INTERACTION:
                raise ValueError('unexpected Fabric interaction module')
            (root/'interaction.jar').write_bytes(interaction)
        files=[*sorted(SRC.glob('*.java')),*sorted(SRC.parent.glob('*.java'))]
        jars=[server,cobblemon,root/'interaction.jar',*sorted(libraries.rglob('*.jar'))]
        output=root/'classes'
        subprocess.run([str(jdk/'javac'),'-proc:none','-Werror','-Xlint:all,-classfile','--release','21',
            '-cp',':'.join(map(str,jars)),'-d',str(output),*map(str,files)],check=True,timeout=30)
        candidate=disassemble(output,'origins.fishing.FrostpinePsyduckReadiness')
        if any(word in candidate for word in ('createEntity','method_8649','method_6957','executeCommand','giveItem')):
            raise ValueError('readiness must not allocate, retrieve, insert or reward')
        test=subprocess.check_output([str(jdk/'java'),'-cp',str(output),
                   'origins.fishing.PsyduckPlacementGateTest'],text=True,timeout=10)
    return {'schema':'origins/f005-native-psyduck-placement-preflight/1','catalog_sha256':CAT,
            'native_cobblemon_sha256':COBBLEMON,'reviewed_species':'cobblemon:psyduck',
            'native_entity_creation_and_insertion_return_abi_checked':True,
            'compiled_candidate_reads_only':True,'fixture_probe_executed':False,
            'settlement_authority_present':False,'activation_present':False,'spawn_performed':False,
            'tests':test.strip()}


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('fabric','server','cobblemon','libraries','jdk','catalog'):
        cli.add_argument('--'+name,type=Path,required=True)
    args=cli.parse_args()
    try:
        print(json.dumps(run(**vars(args)),indent=2))
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        cli.exit(1,f'REFUSED: {exc}\n')
