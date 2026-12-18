"""Compose an exact new no-auth-bypass disposable ORIGINS rehearsal archive."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build_exploration_save import make_level, native_metadata, zip_item
from canonical_arrival import ARCHIVE
from private_rehearsal_policy import PACKS
from world_waypoints import guide

REGION=re.compile(r'region/r[.]-?\d+[.]-?\d+[.]mca')
HEX=re.compile('[0-9a-f]{64}')
WORLD='ORIGINS-Private-Rehearsal'
CFG={'server-ip':'127.0.0.1','server-port':'25565','online-mode':'true','white-list':'true',
     'enforce-whitelist':'true','enforce-secure-profile':'true','enable-command-block':'false',
     'enable-rcon':'false','enable-query':'false','gamemode':'adventure','force-gamemode':'true',
     'level-name':WORLD,'max-players':'2','view-distance':'5','simulation-distance':'3'}
READ_ME='''ORIGINS · ensayo privado, no publicación ni alfa terminada

Minecraft Java 1.21.1, Fabric y Cobblemon 1.8.4 compatibles se instalan aparte.
Este archivo no contiene ejecutables, mods, credenciales, EULA ni partidas
jugadas. La carpeta del mundo es NUEVA. No sobrescribas un servidor o partida:
en un directorio de servidor vacío, extrae este mundo y usa la configuración
de ejemplo. Conserva online-mode, el perfil seguro y la lista blanca; empieza
vacía. La dirección local 127.0.0.1 no admite jugadores remotos y no publica el
servidor. Un operador debe añadir explícitamente cuentas de prueba autorizadas.

Si tienes el código fuente, puedes revisar la copia recién extraída con
`python world-zero/qa/rehearsal_doctor.py RUTA` antes del primer arranque.

El punto de entrada es Threshold Archive. La preparación de santuarios y las
funciones del juego arrancan desactivadas. Consulta el protocolo de prueba antes
de activarlas. Este paquete comprueba montaje y preparación: no certifica que
un jugador haya iniciado sesión, recolectado, combatido, ganado o recibido XP.
El piloto de Frostpine y el módulo de guardianes no forman parte de este ZIP.
'''

def check_family(archive,max_total):
    names=archive.infolist()
    if len({x.filename for x in names})!=len(names) or sum(x.file_size for x in names)>max_total:
        raise ValueError('Duplicate members or excessive archive size')
    return [x.filename for x in names]

def load_packs(runtime, region_sha):
    names=check_family(runtime,35_000_000)
    raw=runtime.read('Trial-Verification.json')
    audit=json.loads(raw)
    if (audit.get('schema')!='origins/private-runtime-trial/1' or tuple(audit.get('packs',[]))!=PACKS
            or audit.get('verified_native_parser') is not True or audit.get('all_default_gates_unarmed') is not True
            or audit.get('live_server') is not False or audit.get('live_client') is not False
            or audit.get('region_sha256')!=region_sha or not HEX.fullmatch(region_sha)):
        raise ValueError('Need the complete, dormant runtime built against this exact native map')
    expected={'datapacks/'+p for p in PACKS}
    if {n for n in names if n.startswith('datapacks/')}!=expected or set(audit['pack_sha256'])!=set(PACKS):
        raise ValueError('Unexpected private runtime pack set')
    payload={p:runtime.read('datapacks/'+p) for p in PACKS}
    if any(sha256(data).hexdigest()!=audit['pack_sha256'][name] for name,data in payload.items()):
        raise ValueError('Runtime member digest mismatch')
    return payload,raw

LIFECYCLE_NOTE = (
    b'   Existe un [adaptador nativo de ciclo de conexi\xc3\xb3n](native/private_lifecycle/README.md)\n'
    b'   que no se registra ni firma recibos: JOIN/LEAVE por s\xc3\xad solos no prueban\n'
    b'   etapas, persistencia ni una sesi\xc3\xb3n de ensayo completa.\n'
)


def protocol_bytes(*, include_lifecycle_note=False):
    guide = (Path(__file__).parent/'qa/PRIVATE_PLAYER_RUNBOOK.md').read_bytes()
    # The optional source-only collector link is not part of the stable baseline
    # protocol. Reviewed terrain candidates already include that exact note.
    if not include_lifecycle_note:
        if guide.count(LIFECYCLE_NOTE) != 1:
            raise ValueError('Review the exact embedded protocol excerpt before packaging')
        guide = guide.replace(LIFECYCLE_NOTE,b'',1)
    return guide


def build(regions,proof,runtime,output,java,pinned=None,*,include_lifecycle_note=False):
    receipt=json.loads(proof.read_text())
    rsha=sha256(regions.read_bytes()).hexdigest()
    if (receipt.get('native_minecraft_decode') is not True or receipt.get('region_readback_verified') is not True
            or receipt.get('sha256')!=rsha or receipt.get('complete_campaign_runtime') is not False
            or receipt.get('dungeon_interiors')!=9 or receipt.get('dungeon_chambers_reachable')!=27
            or receipt.get('wilderness_fields')!=6 or len(receipt.get('waypoints',[]))!=21):
        raise ValueError('Need the exact fully composed native review region archive')
    if not java or output.suffix!='.zip' or output.exists() or output.is_symlink():
        raise ValueError('Choose a fresh offline verification ZIP')
    with ZipFile(runtime) as z:
        packs,raw=load_packs(z,rsha)
    with TemporaryDirectory(dir=output.parent) as d:
        parent=Path(d)
        level=make_level(ARCHIVE,survival_trial=True,pack_names=PACKS,assembled_trial=True)
        native_metadata(parent,level,ARCHIVE,java,pinned,mode=2)
        temp=parent/'candidate.zip'
        with ZipFile(regions) as src,ZipFile(temp,'x') as z:
            paths=[k for k in check_family(src,96_000_000) if REGION.fullmatch(k)]
            if len(paths)!=receipt['region_files']:raise ValueError('Region count differs from native audit')
            digests={}
            for name in sorted(paths):
                data=src.read(name)
                zip_item(z,WORLD+'/'+name,data)
                digests[name]=sha256(data).hexdigest()
            zip_item(z,'World-Region-SHA256.json',json.dumps(
                {'source_archive_sha256':rsha,'regions':digests},sort_keys=True,indent=2).encode())
            zip_item(z,WORLD+'/level.dat',level)
            for name,data in packs.items():zip_item(z,WORLD+'/datapacks/'+name,data)
            zip_item(z,'server.properties.example',''.join(f'{k}={v}\n' for k,v in CFG.items()).encode())
            zip_item(z,'whitelist.json.example',b'[]\n')
            zip_item(z,'LEEME.txt',READ_ME.encode())
            zip_item(z,'RECORRIDO.txt',guide(receipt['waypoints']).encode())
            zip_item(z,'PROTOCOLO-PRIVADO.md',protocol_bytes(include_lifecycle_note=include_lifecycle_note))
            zip_item(z,'Trial-Verification.json',raw)
            zip_item(z,'Region-Preview-Verification.json',proof.read_bytes())
        from os import link
        link(temp,output)
    return {'sha256':sha256(output.read_bytes()).hexdigest(),'map_sha256':rsha,'packs':list(PACKS),
            'native_metadata':True,'server_started':False,'live_client':False,'all_default_gates_unarmed':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('regions','proof','runtime','out'):p.add_argument('--'+key,required=True,type=Path)
    p.add_argument('--java',required=True)
    p.add_argument('--server-jar',type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.regions,a.proof,a.runtime,a.out,a.java,a.server_jar),indent=2))
