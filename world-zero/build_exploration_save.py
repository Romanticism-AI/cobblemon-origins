"""Create a NEW vanilla Java 1.21.1 world for visual inspection, never an MMO server."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from export_minecraft import make_preset
from world_waypoints import guide
from private_rehearsal_policy import PACKS

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import field, i32, i64, root, compound, string, tag_list, zip_item


def serialize(name, val):
    if isinstance(val, bool):
        return field(1,name,bytes((val,)))
    if isinstance(val, int):
        return field(4,name,i64(val)) if name in {'seed','Time','DayTime','LastPlayed'} else field(3,name,i32(val))
    if isinstance(val, str):
        return field(8,name,string(val))
    if isinstance(val, dict):
        return field(10,name,compound(serialize(k,v) for k,v in val.items()))
    if isinstance(val, list) and all(isinstance(v,str) for v in val):
        return field(9,name,tag_list(8,[string(s) for s in val]))
    if isinstance(val, list) and all(isinstance(v,dict) for v in val):
        return field(9,name,tag_list(10,[compound(serialize(k,u) for k,u in v.items()) for v in val]))
    raise ValueError('Unsupported metadata type')


TRIAL_PACKS=frozenset(('ORIGINS-Canonical-Arrival-OFF.zip','ORIGINS-Canonical-Class-OFF.zip',
                       'ORIGINS-Canonical-Room-Authority-OFF.zip','ORIGINS-Iceglass-Observation-Private.zip'))


def make_level(spawn, *, survival_trial=False, pack_names=None, assembled_trial=False):
    if assembled_trial and (not survival_trial or tuple(pack_names or ())!=PACKS):
        raise ValueError('The assembled private trial requires the exact ordered pack policy')
    if not assembled_trial and pack_names is not None and (not survival_trial or not set(pack_names)<=TRIAL_PACKS
                                   or len(pack_names)!=len(set(pack_names))):
        raise ValueError('Only the four reviewed private trial packages can be named')
    packs=['vanilla']
    if survival_trial:
        names=pack_names if pack_names is not None else ('ORIGINS-Canonical-Arrival-OFF.zip',)
        packs += ['file/'+name for name in names]
    x,y,z=spawn
    return gzip.compress(root([serialize('Data',dict(
        DataVersion=3955, version=19133, LevelName='ORIGINS | Private Canonical Arrival' if survival_trial else 'ORIGINS | Terrain Review',
        Version={'Name':'1.21.1','Id':3955,'Snapshot':False,'Series':'main'},
        GameType=2 if survival_trial else 1, Difficulty=0, difficultyLocked=True, allowCommands=False,
        initialized=True, hardcore=False, WasModded=False,
        SpawnX=x, SpawnY=y, SpawnZ=z, Time=6000, DayTime=6000,
        LastPlayed=0,
        # A fresh world hasn't scanned the End or beaten its dragon. The
        # pinned 1.21.1 server otherwise logs a missing-compound error on
        # first boot before applying these same native defaults.
        DragonFight={'NeedsStateScanning':True,'DragonKilled':False,'PreviouslyKilled':False},
        GameRules={'spawnRadius':'0','doMobSpawning':'false','doDaylightCycle':'false',
                   'doWeatherCycle':'false','doFireTick':'false'},
        DataPacks={'Enabled':packs,'Disabled':[]},
        WorldGenSettings={'seed':0,'generate_features':False,'bonus_chest':False,
                          'dimensions':make_preset()['dimensions']},
    ))]),mtime=0)


def native_metadata(folder,level,spawn,java,pinned=None,mode=1):
    from qa.verify_with_minecraft import SERVER_SHA256,server,JAR_PATH
    blob=pinned.read_bytes() if pinned else server()
    if sha256(blob).hexdigest()!=SERVER_SHA256:
        raise ValueError('Official Minecraft Java 1.21.1 binary digest mismatch')
    jar=folder/'server.jar'
    jar.write_bytes(blob)
    level_path=folder/'level.dat';level_path.write_bytes(level)
    with ZipFile(jar) as bundled:
        cp=os.pathsep.join(bundled.extract(p,folder) for p in bundled.namelist()
                           if JAR_PATH.fullmatch(p) and '..' not in Path(p).parts)
    subprocess.run([java,'-Xmx900m','-cp',cp,str(ROOT/'qa/VanillaExplorationAudit.java'),
                    str(level_path),*map(str,spawn),str(mode)],cwd=folder,check=True,timeout=70)


def build(regions,proof,landmarks,output,java=None,pinned=None):
    verified=json.loads(proof.read_text())
    receipt=json.loads(landmarks.read_text())
    if not verified.get('native_minecraft_decode') or verified.get('sha256')!=sha256(regions.read_bytes()).hexdigest():
        raise ValueError('Choose the exact region archive checked by Minecraft Java 1.21.1')
    if receipt.get('status')!='geometry_only_no_install' or len(verified['neutral_to_sanctuary_dry_steps'])!=3:
        raise ValueError('All three authored sanctuary connections must be verified')
    spawn=tuple(receipt['stillwing']['arrival'])
    prefix='ORIGINS - Terrain Review'
    if output.suffix!='.zip' or os.path.lexists(output):
        raise ValueError('Expected a new output ZIP; never reuse a save folder')
    with TemporaryDirectory(dir=output.parent) as d:
        folder=Path(d)
        temp=folder/'candidate.zip'
        level=make_level(spawn)
        with ZipFile(regions) as original, ZipFile(temp,'x') as save:
            for name in original.namelist():
                if re.fullmatch(r'region/r[.]-?\d+[.]-?\d+[.]mca',name):
                    zip_item(save,prefix+'/'+name,original.read(name))
            zip_item(save,prefix+'/level.dat',level)
            note=(
                'Inspección visual de ORIGINS. Solo Minecraft Java 1.21.1.\n\n'
                'Extrae la carpeta ORIGINS - Terrain Review como una partida NUEVA en la carpeta saves. '
                'No reemplaces una partida. Empieza en Stillwing Sanctuary; el modo creativo permite '
                'volar y ver el terreno sin instalar Cobblemon. No hay monstruos, reclutamiento, '
                'servidor, rangos, profesiones ni progreso en esta partida.\n\n'
                'El mapa todavía tiene espacios sin construir fuera del sistema de senderos. '
                'Esto no es la alfa del MMO. El cliente gráfico todavía no se ha probado.\n\n'
                'Threshold Archive: -90, 76, -101\n'
                'Stillwing Sanctuary: -1176, 116, -502\n'
                'Stormlee Sanctuary: 672, 79, 290\n'
                'Emberwell Sanctuary: -896, 104, 673\n'
            )
            zip_item(save,'LEEME.txt',note.encode())
            if verified.get('waypoints'):
                text=guide(verified['waypoints'])
                if survey:=verified.get('scoria_survey_gantry'):
                    pos=', '.join(map(str,survey['feet']))
                    mouth=' / '.join(', '.join(map(str,x)) for x in survey['entries'])
                    face=', '.join(map(str,survey['dry_fan_copper_stance']))
                    text+=(
                        f"\nMoltres · {survey['name']} (opcional)\n"
                        f"- Mirador: {pos}. Dos accesos desde el borde de Ember Scrape: {mouth}.\n"
                        f"- Desde el mirador: {survey['hunt_steps']} pasos a la zona de hunt; "
                        f"{survey['dry_fan_steps']} pasos al punto de Dry Fan ({face}); "
                        f"{survey['ashford_steps']} pasos hasta el acceso Ashford.\n"
                        "- Solo recorrido: la visita no habilita minería ni encuentros.\n"
                    )
                zip_item(save,'RECORRIDO.txt',text.encode())
        if java:
            native_metadata(folder,level,spawn,java,pinned)
        os.link(temp,output)
    result=dict(sha256=sha256(output.read_bytes()).hexdigest(),official_metadata_parser=bool(java),
                java_version='1.21.1',starter_spawn=spawn,creative_inspection_only=True,
                client_opened=False,server_started=False,existing_saves_written=False)
    (output.parent/'Exploration-Save-Verification.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('regions','proof','landmarks','output'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java')
    p.add_argument('--server-jar',type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.regions,a.proof,a.landmarks,a.output,a.java,a.server_jar),indent=2))
