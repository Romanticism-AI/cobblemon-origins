"""Read the exact shipped Cobblemon target identity/event ABI without a JVM or listener."""
from argparse import ArgumentParser
from hashlib import file_digest
import io
import json
from pathlib import Path
from zipfile import ZipFile

from verify_cobblemon_drop_abi import PIN

C = 'com/cobblemon/mod/common/'
ENTITY = C+'entity/pokemon/PokemonEntity'
POKEMON = C+'pokemon/Pokemon'
SPECIES = C+'pokemon/Species'
REACTIVE = C+'api/reactive/'
EVENT = C+'api/events/entity/'
UUID = 'Ljava/util/UUID;'

def method(result):
    return '()'+result

def cls(name):
    return 'L'+name+';'

CONTENT = {
    'entity/pokemon/PokemonEntity': {'getPokemon': method(cls(POKEMON)),
        'getBattleId': method(UUID), 'isBattling': '()Z', 'isBattleClone': '()Z', 'isUncatchable': '()Z'},
    'pokemon/Pokemon': {'getUuid': method(UUID), 'getOwnerUUID': method(UUID),
        'isPlayerOwned': '()Z', 'isBattleClone': '()Z', 'getOriginalTrainer': '()Ljava/lang/String;',
        'getSpecies': method(cls(SPECIES)), 'getEntity': method(cls(ENTITY)),
        'getForm': method(cls(C+'pokemon/FormData'))},
    'pokemon/Species': {'getResourceIdentifier': '()Lnet/minecraft/class_2960;',
        'getStandardForm': method(cls(C+'pokemon/FormData'))},
    'api/events/entity/PokemonEntityLoadEvent': {'getPokemonEntity': method(cls(ENTITY))},
    'api/events/entity/SpawnEvent': {'getEntity': '()Lnet/minecraft/class_1297;'},
}

FIELDS = {
    ('POKEMON_ENTITY_LOAD',cls(REACTIVE+'CancelableObservable')):
        'L'+REACTIVE+'CancelableObservable<'+cls(EVENT+'PokemonEntityLoadEvent')+'>;',
    ('POKEMON_ENTITY_SPAWN',cls(REACTIVE+'TransformObservable')):
        'L'+REACTIVE+'TransformObservable<L'+EVENT+'SpawnEvent<*>;L'+EVENT+'SpawnEvent<'+cls(ENTITY)+'>;>;'
}

def members(data):
    rd=io.BytesIO(data)
    def n(size):
        raw = rd.read(size)
        if len(raw) != size:
            raise ValueError('truncated classfile')
        return int.from_bytes(raw,'big')
    if n(4)!=0xcafebabe:
        raise ValueError('not a class file')
    n(2); n(2)
    cp={}; index=1; count=n(2)
    while index<count:
        tag=n(1)
        if tag==1:
            cp[index]=rd.read(n(2)).decode('utf8',errors='replace')
        elif tag in (5,6):
            rd.seek(8,1); index+=1
        elif tag in {3,4,9,10,11,12,17,18}:
            rd.seek(4,1)
        elif tag in {7,8,16,19,20}:
            rd.seek(2,1)
        elif tag==15:
            rd.seek(3,1)
        else:
            raise ValueError(tag)
        index+=1
    rd.seek(6,1)
    rd.seek(2*n(2),1)
    groups=[]
    for _ in range(2):
        lines={}
        for _ in range(n(2)):
            access=n(2)
            name,descriptor=cp[n(2)],cp[n(2)]
            sig=None
            for _ in range(n(2)):
                attr,size=cp[n(2)],n(4)
                if attr=='Signature' and size==2:
                    sig=cp[n(2)]
                else:
                    rd.seek(size,1)
            lines[(name,descriptor)]=(access,sig)
        groups.append(lines)
    return groups



def verify(jar):
    with jar.open('rb') as inp:
        if file_digest(inp,'sha256').hexdigest() != PIN:
            raise ValueError('unsupported Cobblemon jar')
    with ZipFile(jar) as archive:
        fields,_ = members(archive.read(C+'api/events/CobblemonEvents.class'))
        for key, signature in FIELDS.items():
            if key not in fields or (fields[key][0] & 0x0009) != 0x0009 or fields[key][1] != signature:
                raise ValueError('unreviewed Cobblemon event ABI: '+key[0])
        for content, required in CONTENT.items():
            _,methods = members(archive.read(C+content+'.class'))
            for name, desc in required.items():
                if (name,desc) not in methods or (methods[name,desc][0] & 0x0009) != 0x0001:
                    raise ValueError('unreviewed Cobblemon getter ABI: '+content+'/'+name)
    return {'schema':'origins/native-wild-identity-abi/1','jar_sha256':PIN,
            'native_spawn_and_load_event_types_checked':True,
            'exact_read_only_getters':sum(map(len,CONTENT.values())),
            'listener_registered':False,'ordinary_action_authorized':False}


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('jar',type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(verify(args.jar),indent=2))
    except (OSError, ValueError, KeyError) as exc:
        cli.exit(1,f'REFUSED: {exc}\n')
