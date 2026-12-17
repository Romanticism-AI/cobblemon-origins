"""Prepare one exact, inactive three-realm lab bundle for authenticated playtests.

This process creates archives, not an instance. It never writes eula.txt,
credentials or a Minecraft level, and does not enroll any player.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil
import subprocess
import sys

from build_articuno_playtest import zip_members
from build_private_realm_registry import run as replace_core
from build_profession_trial import build as build_workshops
from encounters.build_duo_lab import validate as verify_duo, build as make_duo
from qa.check_pack_set import inspect
from qa.verify_with_minecraft import audit as native_audit

ROOT=Path(__file__).resolve().parent
CORE='ORIGINS-World-Zero-1.21.1.zip'
COMPOSE='ORIGINS-District-Composition.zip'
OLD_NAMES={CORE,COMPOSE}
REQUIRED_GEOMETRY='Articuno-Stillwing-to-Whiteout-Roost.json'


def read_lab(lab):
    report=json.loads((lab/'world-lab-manifest.json').read_text())
    if (report.get('geometry_file')!=REQUIRED_GEOMETRY or
        report.get('realms_activated_by_composer')!=[]):
        raise ValueError('Exact full, unactivated three-district laboratory required')
    packs=report['pack_files']
    if not OLD_NAMES<=packs.keys():
        raise ValueError('Missing exact core/composition digests')
    for name,expected in packs.items():
        if Path(name).name!=name or sha256((lab/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Unexpected lab pack content or location: {name}')
    return report


def build(lab, catalog, output, java=None, server_jar=None):
    report=read_lab(lab)
    # Check authoritative geometry proofs before copying any pack.
    duo=verify_duo(ROOT,lab)
    output.mkdir(parents=True,exist_ok=False)
    handoff=output/'datapacks'
    private=replace_core(lab/CORE,lab/'non-canonical-layout.json',
                         ROOT/'fixtures/private_two_realms.json',handoff)
    for name in report['pack_files']:
        if name not in OLD_NAMES:
            shutil.copyfile(lab/name,handoff/name)
    trade=output/'profession'
    build_workshops(lab,trade,catalog)
    for pack in trade.glob('*.zip'):
        shutil.copyfile(pack,handoff/pack.name)
    orders=handoff/'ORIGINS-Starter-Work-Orders-OFF.zip'
    subprocess.run([sys.executable,str(ROOT/'starter_work_orders.py'),str(orders),
                    '--composition',str(lab/'non-canonical-layout.json'),
                    '--articuno',str(lab/REQUIRED_GEOMETRY)],check=True)
    with_files=output/'duo-source'
    make_duo(with_files,duo,False)
    zip_members(handoff/'ORIGINS-Duo-Lab-OFF.zip',
                {p.relative_to(with_files).as_posix():p.read_bytes() for p in with_files.rglob('*') if p.is_file()})
    addons=sorted(p for p in handoff.glob('*.zip') if p.name!='ORIGINS-Private-Realm-Core.zip')
    core=handoff/'ORIGINS-Private-Realm-Core.zip'
    count=inspect([core,*addons])
    if java:
        native_audit(core,java,server_jar,addons)
    result={'schema':'origins.world-zero.multirealm-playtest.v1','lab_only':True,
            'private_activation_required':True,'server_booted':False,'real_clients_verified':False,
            'eula_accepted_by_builder':False,'all_gameplay_fixtures_live':False,
            'articuno_primary_retained':True,'realm_candidates':private['candidates'],
            'geometry_is_noncanonical_laboratory':True,'native_parser':bool(java),
            'static_check':{'functions':count[0],'tags':count[1],'references':count[2]},
            'pack_files':{p.name:sha256(p.read_bytes()).hexdigest() for p in (core,*addons)}}
    (output/'private-playtest-manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for x in ('lab','catalog','output-dir'):
        parser.add_argument('--'+x,type=Path,required=True)
    parser.add_argument('--java')
    parser.add_argument('--server-jar',type=Path)
    a=parser.parse_args()
    print(json.dumps(build(a.lab,a.catalog,a.output_dir,a.java,a.server_jar),ensure_ascii=False,indent=2))
