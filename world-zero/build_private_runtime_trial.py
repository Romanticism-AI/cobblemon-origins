"""Produce one source-verified pack set for a private, opt-in ORIGINS playtest.

This compiler never opens or modifies a Minecraft save, installs a mod,
accepts EULA terms, or arms a realm, class menu, or dungeon.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

from build_exploration_save import zip_item
from canonical_arrival import inputs, pack, write
from gathering_wear_candidate import use_fresh_stock


ROOT=Path(__file__).resolve().parent


def command(*args):
    subprocess.run([sys.executable,*map(str,args)],check=True)


def build(landmarks,neutral,dungeons,catalog,output,core=None,java=None,server_jar=None,evidence_root=None,region_proof=None,*,craft_inspection=False,deferred_gathering_wear=False,scoped_workshop_requests=False,moltres_fitting_regrade=False,blackglass_balance=False):
    if craft_inspection and not evidence_root:
        raise ValueError("Craft inspection requires physical workshop evidence")
    if moltres_fitting_regrade and not (evidence_root and scoped_workshop_requests):
        raise ValueError("Fitting regrade requires physical workshop evidence and scoped requests")
    if scoped_workshop_requests and not evidence_root:
        raise ValueError("Scoped workshop requests require physical workshop evidence")
    if deferred_gathering_wear and not evidence_root:
        raise ValueError("Deferred gathering wear requires physical harvest evidence")
    output.mkdir(parents=True,exist_ok=False)
    realms,archive=inputs(landmarks,neutral)
    arrival=output/'ORIGINS-Canonical-Arrival-OFF.zip'
    receipt=output/'Canonical-Arrival-Proof.json'
    write(arrival,pack(realms,archive))
    receipt.write_text(json.dumps({'runtime_armed':False,'canon':True,'realms':realms,
                                   'archive':archive,'client_verified':False,'server_started':False},indent=2)+'\n')
    classes=output/'ORIGINS-Canonical-Class-OFF.zip'
    command(ROOT/'combat/pack_canonical_class.py','--catalog',catalog,'--arrival-proof',receipt,'--out',classes)
    placement=dungeons/'Starter-Placement-Manifest.json'
    room=output/'room-authority'
    command(ROOT/'encounters/starter/test_starter.py',placement)
    command(ROOT/'encounters/starter/build_starter.py',room,'--manifest',placement,'--private-hooks',
            *(['--blackglass-balance'] if blackglass_balance else []))
    rooms=output/'ORIGINS-Canonical-Room-Authority-OFF.zip'
    with ZipFile(rooms,'x') as z:
        for path in sorted(room.rglob('*')):
            if path.is_file():zip_item(z,path.relative_to(room).as_posix(),path.read_bytes())
    lens=output/'iceglass'
    command(ROOT/'continental/iceglass_observation.py','--geometry',dungeons/'iceglass/Iceglass-Relay-Sparse-Job.json',
            '--proof',dungeons/'iceglass/Iceglass-Relay-Geometry-Proof.json','--out',lens)
    solo_source=output/'solo-authority'
    command(ROOT/'encounters/starter/build_solo_admission.py',placement,solo_source)
    solo=output/'ORIGINS-Canonical-Solo-Admission-OFF.zip'
    with ZipFile(solo,'x') as z:
        for path in sorted(solo_source.rglob('*')):
            if path.is_file():zip_item(z,path.relative_to(solo_source).as_posix(),path.read_bytes())
    archives=[arrival,classes,rooms,lens/'ORIGINS-Iceglass-Observation-Private.zip',solo]
    if blackglass_balance:
        hoist=dungeons/'blackglass'
        balance=output/'ORIGINS-Blackglass-Counterweight-OFF.zip'
        command(ROOT/'encounters/blackglass_balance.py',hoist/'Blackglass-Hoist-L6-Sparse-Job.json',
                hoist/'Blackglass-Hoist-L6-Proof.json',balance)
        archives.append(balance)
    client_assets=[]
    parser_substitutions={}
    if evidence_root:
        issuer=output/'ORIGINS-Canonical-Tools-OFF.zip'
        command(ROOT/'canonical_tool_issue.py',issuer,'--evidence-root',evidence_root)
        archives.append(issuer)
        art=output/'starter-art'
        command(ROOT/'regional/build_canonical_starter_art.py','--issuer',issuer,'--out',art)
        client_assets=[art/n for n in ('ORIGINS-Canonical-Starter-Art.zip','ORIGINS-Canonical-Starter-Blockbench.zip',
                                      'Canonical-Starter-Art-Proof.json')]
        workshop=output/'ORIGINS-Canonical-Workshops-OFF.zip'
        command(ROOT/'canonical_workshops.py',workshop,'--landmarks',landmarks,'--neutral',neutral,
                *(['--craft-inspection'] if craft_inspection else []),
                *(['--scoped-private-requests'] if scoped_workshop_requests else []),
                *(['--moltres-fitting-regrade'] if moltres_fitting_regrade else []))
        archives.append(workshop)
        timber=output/'ORIGINS-Canonical-Frostpine-OFF.zip'
        command(ROOT/'canonical_frostpine.py',timber,'--evidence-root',evidence_root)
        archives.append(timber)
        for name,script in (('Stormfern','canonical_stormfern.py'),
                            ('Blackglass-Copper','moltres/canonical_blackglass.py')):
            regional=output/f'ORIGINS-Canonical-{name}-OFF.zip'
            command(ROOT/script,regional,'--evidence-root',evidence_root)
            archives.append(regional)
        if deferred_gathering_wear:
            use_fresh_stock(archives)
        service=output/'ORIGINS-Canonical-Starter-Service-OFF.zip'
        command(ROOT/'canonical_starter_contracts.py',service,'--evidence-root',evidence_root)
        archives.append(service)
        repair=output/'ORIGINS-Canonical-Repair-Kit-OFF.zip'
        command(ROOT/'canonical_repair_kit.py',repair,'--evidence-root',evidence_root)
        archives.append(repair)
        drills=output/'ORIGINS-Canonical-Drills-OFF.zip'
        command(ROOT/'combat/canonical_drills.py','--proof',evidence_root/'hunts/Frostpine-Hollow-Proof.json',
                '--job',evidence_root/'hunts/Frostpine-Hollow-Sparse-Job.json','--out',drills)
        archives.append(drills)
        signs=output/'ORIGINS-Field-Signs-OFF.zip'
        fixture=output/'Field-Signs-PARSER-DO-NOT-INSTALL.zip'
        command(ROOT/'wildlife/canonical_field_signs.py','--catalog',catalog,
                '--routes',evidence_root/'continent/Continental-Routes.json','--hunts',evidence_root/'hunts',
                '--out',signs,'--parser-fixture',fixture)
        archives.append(signs)
        parser_substitutions[signs]=fixture
    if region_proof:
        discovery=output/'ORIGINS-Canonical-Discovery-OFF.zip'
        command(ROOT/'canonical_discovery.py',discovery,'--region-proof',region_proof,
                *(('--private-entry-profile','--private-survey-brief') if evidence_root else ()))
        archives.append(discovery)
        if evidence_root:
            survey=output/'ORIGINS-Canonical-Expedition-XP-OFF.zip'
            command(ROOT/'canonical_exploration_xp.py',placement,survey)
            archives.append(survey)
            talents=output/'ORIGINS-Canonical-Talents-OFF.zip'
            command(ROOT/'canonical_talent_tree.py',talents)
            archives.append(talents)
            ring=output/'ORIGINS-Canonical-Rift-Ring-OFF.zip'
            command(ROOT/'canonical_rift_ring.py',catalog,ring)
            archives.append(ring)
            ring_art=output/'rift-ring-art'
            command(ROOT/'regional/build_rift_ring_art.py','--gear',ring,'--out',ring_art)
            client_assets.extend(ring_art/n for n in ('ORIGINS-Rift-Ring-Resource-Pack.zip',
                                                       'ORIGINS-Rift-Ring-Blockbench.zip','Rift-Ring-Art-Proof.json'))
    if java:
        if not core:
            raise ValueError('Parser-check requires already built exact World Zero reference core')
        args=[ROOT/'qa/verify_with_minecraft.py',core,'--java',java]
        if server_jar:args+=['--server-jar',server_jar]
        for path in archives:args+=['--addon-pack',parser_substitutions.get(path,path)]
        command(*args)
    report={'schema':'origins/private-runtime-trial/1','verified_native_parser':bool(java),
            'parser_syntax_only_substitutions':[p.name for p in parser_substitutions],
            'live_server':False,'live_client':False,'all_default_gates_unarmed':True,
            'unverified':['authenticated roster issuance','Pokémon battles','boss victory','rewards','respawn playtest'],
            'tested_sites':list(json.loads(placement.read_text())['rooms']),
            'packs':[path.name for path in archives],
            'pack_sha256':{path.name:sha256(path.read_bytes()).hexdigest() for path in archives},
            'region_sha256':json.loads(region_proof.read_text())['sha256'] if region_proof else None,
            'optional_client_assets':[path.name for path in client_assets]}
    if blackglass_balance:
        report['blackglass_balance']={'provider':'Blackglass-Counterweight','canonicalControl':'combine',
                                      'perSeat':True,'live_tested':False}
    if moltres_fitting_regrade:
        report['moltres_fitting_regrade']={'provider':'Canonical-Workshops','input_grades':[2,3],'output_grade':1,'singleton_offhand':True,'live_tested':False}
    if scoped_workshop_requests:
        report['scoped_workshop_requests']={'provider':'Canonical-Workshops','checks':['realm','leave_game','age'],'live_tested':False}
    if deferred_gathering_wear:
        report['deferred_gathering_wear']={'providers':['Frostpine','Stormfern'],'historical_replay':False}
    (output/'Trial-Verification.json').write_text(json.dumps(report,indent=2)+'\n')
    # Preserve a single downloadable payload without exporting the old Lab
    # reference world, binaries, or duplicate packs.
    with ZipFile(output/'ORIGINS-Private-Canonical-Runtime.zip','x') as z:
        for path in archives:zip_item(z,'datapacks/'+path.name,path.read_bytes())
        for path in client_assets:zip_item(z,'client-assets/'+path.name,path.read_bytes())
        zip_item(z,'Trial-Verification.json',(output/'Trial-Verification.json').read_bytes())
        zip_item(z,'READ-ARRIVAL.md',(ROOT/'CANONICAL_ARRIVAL.md').read_bytes())
        zip_item(z,'READ-ROOM-AUTHORITY.md',(ROOT/'encounters/starter/README.md').read_bytes())
        if blackglass_balance:zip_item(z,'READ-BLACKGLASS-BALANCE.md',(ROOT/'encounters/BLACKGLASS_BALANCE.md').read_bytes())
        zip_item(z,'READ-SOLO-ADMISSION.md',(ROOT/'encounters/starter/SOLO_ADMISSION.md').read_bytes())
        if region_proof:zip_item(z,'READ-DISCOVERY.md',(ROOT/'CANONICAL-DISCOVERY.md').read_bytes())
        if region_proof and evidence_root:
            zip_item(z,'READ-SURVEY-XP.md',(ROOT/'CANONICAL-EXPEDITION-XP.md').read_bytes())
            zip_item(z,'READ-TALENTS.md',(ROOT/'CANONICAL-TALENTS.md').read_bytes())
            zip_item(z,'READ-RIFT-RING.md',(ROOT/'CANONICAL-RIFT-RING.md').read_bytes())
            zip_item(z,'READ-DROP-TABLES.md',(ROOT/'wildlife/CANONICAL_DROP_TABLES.md').read_bytes())
        if parser_substitutions:zip_item(z,'READ-FIELD-SIGNS.md',(ROOT/'wildlife/CANONICAL_FIELD_SIGNS.md').read_bytes())
        if evidence_root:
            zip_item(z,'READ-STORMFERN.md',(ROOT/'CANONICAL-STORMFERN.md').read_bytes())
            zip_item(z,'READ-BLACKGLASS-COPPER.md',(ROOT/'moltres/CANONICAL_BLACKGLASS.md').read_bytes())
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for x in ('landmarks','neutral','dungeons','catalog','out'):
        p.add_argument('--'+x,type=Path,required=True)
    p.add_argument('--core',type=Path)
    p.add_argument('--java')
    p.add_argument('--server-jar',type=Path)
    p.add_argument('--evidence-root',type=Path)
    p.add_argument('--region-proof',type=Path)
    p.add_argument('--craft-inspection',action='store_true')
    p.add_argument('--blackglass-balance',action='store_true',help='review-only: Blackglass Hoist physical counterweight control')
    p.add_argument('--moltres-fitting-regrade',action='store_true',help='review-only recovery for a single fine Cistern Fitting')
    p.add_argument('--scoped-workshop-requests',action='store_true',help='review-only guard for realm and connection scope')
    p.add_argument('--deferred-gathering-wear',action='store_true',
                   help='review-only: charge Frostpine and Stormfern wear only at delivery')
    a=p.parse_args()
    print(json.dumps(build(a.landmarks,a.neutral,a.dungeons,a.catalog,a.out,a.core,a.java,a.server_jar,a.evidence_root,
                           a.region_proof,craft_inspection=a.craft_inspection,
                           deferred_gathering_wear=a.deferred_gathering_wear,
                           scoped_workshop_requests=a.scoped_workshop_requests,
                           moltres_fitting_regrade=a.moltres_fitting_regrade,
                           blackglass_balance=a.blackglass_balance),indent=2))
