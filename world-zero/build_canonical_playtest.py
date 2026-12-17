"""Package private, unarmed canonical arrival as a separate fresh adventure save."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build_exploration_save import zip_item, make_level, native_metadata
from canonical_arrival import inputs, pack, write, ARCHIVE


def build(regions,verified,landmarks,neutral,out,java=None,pinned=None):
    report=json.loads(verified.read_text())
    if not report.get('native_minecraft_decode') or report.get('sha256')!=sha256(regions.read_bytes()).hexdigest():
        raise ValueError('Require the exact region archive and its Mojang decode report')
    if len(report.get('neutral_to_sanctuary_dry_steps',{}))!=3:
        raise ValueError('Require all three terrain paths')
    realms,archive=inputs(landmarks,neutral)
    if os.path.lexists(out) or out.suffix!='.zip':
        raise ValueError('Refusing to replace a save or an existing archive')
    prefix='ORIGINS - Private Canonical Arrival'
    with TemporaryDirectory(dir=out.parent) as d:
        temp=Path(d)
        candidate=temp/'candidate.zip'
        source=temp/'ORIGINS-Canonical-Arrival-OFF.zip'
        write(source,pack(realms,archive))
        meta=make_level(ARCHIVE,survival_trial=True)
        with ZipFile(regions) as src,ZipFile(candidate,'x') as dst:
            for name in src.namelist():
                if re.fullmatch(r'region/r[.]-?\d+[.]-?\d+[.]mca',name):
                    zip_item(dst,prefix+'/'+name,src.read(name))
            zip_item(dst,prefix+'/level.dat',meta)
            zip_item(dst,prefix+'/datapacks/'+source.name,source.read_bytes())
            zip_item(dst,'LEEME.txt',(
                'PRUEBA PRIVADA: Minecraft Java 1.21.1, partida nueva en Threshold Archive.\n'
                'Modo aventura para proteger la arquitectura. No reemplazar una partida ni usar en un servidor público. La selección y reaparición '
                'están apagadas. Lee CANONICAL_ARRIVAL.md de la rama antes de la prueba autorizada.\n'
                'No incluye clases, oficios, monstruos, combate, recompensas ni mazmorras activadas.\n'
                'No se ha abierto con jugadores reales. No es la alfa del MMO.\n'
            ).encode())
        if java:
            native_metadata(temp,meta,ARCHIVE,java,pinned,mode=2)
        os.link(candidate,out)
    result={'archive_sha256':sha256(out.read_bytes()).hexdigest(),'arrival_pack_armed':False,
            'metadata_parser_verified':bool(java),'live_client_verified':False,'server_started':False,
            'exact_spawn':ARCHIVE,'court_pads':{r:v['anchor'] for r,v in realms.items()}}
    out.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('regions','verified','landmarks','neutral','output'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java')
    p.add_argument('--server-jar',type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.regions,a.verified,a.landmarks,a.neutral,a.output,a.java,a.server_jar),indent=2))
