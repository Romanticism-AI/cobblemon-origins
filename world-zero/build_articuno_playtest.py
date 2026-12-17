"""Build a private Articuno integration candidate, never deploy or start Minecraft."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from articuno import moraine_dungeon, shelterwood_sector
from build_stillwing_preview import build as baseline_bundle
from combat import combat_pilot
from export_minecraft import export
from qa.check_stillwing_geometry import audit
from qa.check_pack_set import inspect

ROOT = Path(__file__).resolve().parent
CATALOG_SHA256 = '4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def zip_members(target, files):
    with ZipFile(target, 'w', ZIP_DEFLATED, compresslevel=9) as pack:
        for name, payload in sorted(files.items()):
            info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            pack.writestr(info, payload, ZIP_DEFLATED, compresslevel=9)


def build(out, training_catalog=None, java=None, server_jar=None, *, upper_pass=False, frostwake=False):
    upper_pass = upper_pass or frostwake
    if upper_pass and training_catalog is None:
        raise ValueError('The isolated Tier II trial requires the explicit training catalog so Hunter level 3 is available')
    out.mkdir(parents=True, exist_ok=True)
    base_geometry = out/'Stillwing-Source.json'
    base_zip = baseline_bundle(out/'source-reference', architecture=ROOT/'sanctuary_art.py',
                               geometry_copy=base_geometry)
    base, proof = shelterwood_sector.audit_source(base_geometry, base_zip, strict=False)
    geom = shelterwood_sector.generate(base, moraine_dungeon.architecture, proof)
    world = out/'Shelterwood-Basin.json'
    world.write_text(json.dumps(geom, separators=(',', ':'), ensure_ascii=False), encoding='utf-8')
    content = geom['articuno_sector']
    write_json(out/'Shelterwood-Content.json', content)
    checkpoints = [
        ('Shelterwood Pass', (96, 82, 223)),
        ('Frostpine Hollow', (119, 76, 307)),
        ('Meltwater Bank', (180, 70, 339)),
        ('Moraine Intake', moraine_dungeon.ENTRY),
        ('Intake Valve', moraine_dungeon.INTRO),
        ('Water Gauge', moraine_dungeon.TEST),
        ('Frostline Chamber', moraine_dungeon.BOSS),
        ('Return Ledge', moraine_dungeon.RETURN),
    ]
    nodes = json.loads((ROOT/'articuno/frostpine-nodes.json').read_text())
    authored = [r['use_from'] for r in content['resources']]
    actual = [r['feet'] for r in nodes['nodes']]
    if actual != authored:
        raise ValueError('Frostpine node coordinates drifted from the authored basin')
    checkpoints.extend(('Frostpine Timber', tuple(p)) for p in actual)
    audit(geom, (158,112,116), (143,96,175,130), checkpoints, route_bounds=(1,1,318,430))

    if upper_pass:
        # Terrain growth is an explicit private test option, never a migration
        # of an existing test/production save.
        old_world=world
        world=out/'Articuno-Hangingwater-Pass.json'
        subprocess.run([sys.executable, str(ROOT/'articuno/hangingwater_pass.py'),
                        '--shelterwood',str(old_world),'--dungeon',str(ROOT/'articuno/iceglass_dungeon.py'),
                        '--output',str(world),'--manifest',str(out/'Hangingwater-Content.json')], check=True)
        geom=json.loads(world.read_text(encoding='utf-8'))
    if frostwake:
        previous = world
        world = out/'Articuno-Stillwing-to-Whiteout-Roost.json'
        subprocess.run([sys.executable,str(ROOT/'articuno/frostwake_ascent.py'),
                        '--hangingwater',str(previous),'--dungeon',str(ROOT/'articuno/whiteout_roost.py'),
                        '--output',str(world),'--manifest',str(out/'Whiteout-Roost-Content.json')],check=True)
        geom=json.loads(world.read_text(encoding='utf-8'))
        cap=geom['articuno_capstone']
        entry=tuple(cap['entrance']['feet'])
        cap_points=[('Whiteout Roost',entry),('First threshold',tuple(cap['entrance']['next']))]
        cap_points += [(key,tuple(p)) for key,p in cap['chamber_anchors'].items()]
        audit(geom,(158,112,116),(143,96,175,130),cap_points,route_bounds=(1,1,318,798))
    name, meta = export(world, out)
    core = out/name
    economy = out/'ORIGINS-Frostpine-Economy.zip'
    subprocess.run([sys.executable, str(ROOT/'stillwing_economy.py'), str(ROOT/'articuno/frostpine-nodes.json'), str(economy)], check=True)
    layout = ROOT/'articuno/moraine_addon'
    moraine = out/'ORIGINS-Moraine-Intake.zip'
    zip_members(moraine, {p.relative_to(layout).as_posix():p.read_bytes()
                          for p in [layout/'pack.mcmeta', *sorted((layout/'data').rglob('*'))]
                          if p.is_file()})
    packs = [core, economy, moraine]
    if training_catalog:
        approved = training_catalog.read_bytes()
        if sha256(approved).hexdigest() != CATALOG_SHA256:
            raise ValueError('The optional training pack needs the pinned Stage II v0.22 JSON, not a substitute')
        spec = json.loads((ROOT/'combat/frostpine-training.json').read_text())
        content_hunt = next(h for h in content['hunts'] if h['id']=='frostpine_hollow')
        if spec['site'] != content_hunt['label']:
            raise ValueError('Training site drifted from Shelterwood Content manifest')
        training = out/'ORIGINS-Frostpine-Training.zip'
        zip_members(training, {name:data.encode('utf-8') for name,data in
                              combat_pilot.build(geom,spec,json.loads(approved)).items()})
        packs.append(training)
    if upper_pass:
        from build_forge_candidate import build as build_forge
        packs.append(build_forge(world,ROOT/'articuno/hangingwater-forge-anchors.json',out))
        iceglass = out/'ORIGINS-Iceglass-Relay.zip'
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(prefix='origins-iceglass-') as td:
            package = Path(td)/'datapack'
            x,y,z=geom['articuno_upper_pass']['entrance']['feet']
            subprocess.run([sys.executable,str(ROOT/'articuno/build_iceglass_pack.py'),str(package),
                            str(x),str(y),str(z),'--face','south'],check=True)
            zip_members(iceglass,{p.relative_to(package).as_posix():p.read_bytes() for p in package.rglob('*') if p.is_file()})
        packs.append(iceglass)
    if frostwake:
        whiteout = out/'ORIGINS-Whiteout-Roost.zip'
        with TemporaryDirectory(prefix='origins-whiteout-') as td:
            package = Path(td)/'datapack'
            x,y,z=geom['articuno_capstone']['entrance']['feet']
            subprocess.run([sys.executable,str(ROOT/'articuno/build_whiteout_pack.py'),str(package),
                            '--entry',str(x),str(y),str(z),'--face','west'],check=True)
            zip_members(whiteout,{p.relative_to(package).as_posix():p.read_bytes() for p in package.rglob('*') if p.is_file()})
        packs.append(whiteout)
        from articuno.trail_journal import pack as journal_records
        journal=out/'ORIGINS-Articuno-Trail-Journal.zip'
        zip_members(journal,{name:source.encode('utf-8') for name,source in journal_records(geom).items()})
        packs.append(journal)
    counts = inspect(packs)
    if java:
        command = [sys.executable, str(ROOT/'qa/verify_with_minecraft.py'), str(core), '--java', java]
        for pack in packs[1:]:
            command += ['--addon-pack', str(pack)]
        if server_jar:
            command += ['--server-jar', str(server_jar)]
        subprocess.run(command, check=True)
    subprocess.run([sys.executable, str(ROOT/'articuno/build_starter_art.py'), '--output', str(out)], check=True)
    if upper_pass:
        subprocess.run([sys.executable,str(ROOT/'articuno/build_frostpine_art.py'),'--combined',
                        '--underlay',str(out/'ORIGINS-Stillwing-Starter-Pack.zip'),'--output',str(out)],check=True)
    manifest = {'scope':'private Articuno integration candidate, not playable alpha certification',
                'world':geom.get('title','Shelterwood Basin'),'levels_under_development':list(range(1,11 if frostwake else 7 if upper_pass else 4)), 'geometry_file':world.name,
                'spawn':meta['spawn'], 'terrain_columns':meta['terrain_columns'],
                'core_chunk_count':meta['chunk_count'], 'load_windows':meta['load_windows'],
                'pack_files':{p.name:sha256(p.read_bytes()).hexdigest() for p in packs},
                'offline_functions':counts[0], 'native_parser_run':bool(java), 'server_booted':False,
                'client_playtest':False, 'training_fixture':bool(training_catalog)}
    write_json(out/'articuno-playtest-manifest.json', manifest)
    return manifest


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--training-catalog', type=Path, help='explicit optional vanilla training fixture with pinned Stage II JSON')
    parser.add_argument('--java', help='validate full pack set with Minecraft when given a JDK 21 java executable')
    parser.add_argument('--server-jar', type=Path)
    parser.add_argument('--frostwake',action='store_true',help='explicit 1–10 Articuno route through Whiteout Roost')
    parser.add_argument('--upper-pass',action='store_true',help='explicit levels 4–6 candidate, needs training catalog')
    args = parser.parse_args()
    print(json.dumps(build(args.output_dir, args.training_catalog, args.java, args.server_jar,upper_pass=args.upper_pass,frostwake=args.frostwake), indent=2))
