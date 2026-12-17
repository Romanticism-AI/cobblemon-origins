"""Check native command, codec and damage contracts in the pinned Cobblemon artifact."""
import argparse
import hashlib
from pathlib import Path
import subprocess
from zipfile import ZipFile
SHA512='8ba3bc7eb0bb6d52309ca339dfc9fb11adcffebe36d183e0a8df7c8e741edbcbc436c60cc877fd2b42aa224670825cf4f55946676b58ecf0e998f9feae2173c2'

def inspect(jar,javap):
    with jar.open('rb') as f:
        assert hashlib.file_digest(f,'sha512').hexdigest()==SHA512,'Expected pinned 1.8.4 Fabric artifact'
    def code(cls):return subprocess.check_output([javap,'-classpath',str(jar),'-c','-p','com.cobblemon.mod.common.'+cls],text=True)
    def has(cls,*pieces):
        s=code(cls); assert all(x in s for x in pieces),(cls,pieces)
    has('command.SpawnPokemon','String spawnpokemon','PokemonPropertiesArgumentType','createEntity')
    has('entity.pokemon.PokemonEntity','getPlayerDamagePokemon','String PokemonOwnerId','String Pokemon')
    has('util.codec.internal.PokemonP1','String Species','getBY_IDENTIFIER_CODEC')
    has('util.codec.internal.PokemonP2','getCUSTOM_PROPERTIES_CODEC','String PokemonData')
    has('util.codec.internal.PokemonP3','String PokemonOriginalTrainerType','OriginalTrainerType.NONE','optionalFieldOfWithDefault')
    has('pokemon.properties.UncatchableProperty','String uncatchable')
    with ZipFile(jar) as z:
        for root in ('pidgey','swinub','sneasel','snorunt'):
            assert any(n.startswith('data/cobblemon/species/') and n.endswith('/'+root+'.json') for n in z.namelist()),root
    print('PASS pinned Fabric 1.8.4 bytecode: command/property, owner key/damage policy, Species/PokemonData/NONE default and four bundled roots.')
    print('NOT TESTED: registry startup, actual Pokémon NBT, damage/defeat event or native player credit.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('jar',type=Path);p.add_argument('--javap',default='javap')
    a=p.parse_args();inspect(a.jar,a.javap)
