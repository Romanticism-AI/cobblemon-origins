"""Build the complete current laboratory stack; optional districts remain inert."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from build_articuno_playtest import ROOT, build as build_articuno, write_json
from compose_districts import export as compose
from qa.check_pack_set import inspect

# Explicit throwaway fixture coordinates, not canonical world positions.
TEST_ORIGINS = {'stormlee': [-1024,768], 'emberwell': [1024,768]}


def checked_local(out, argv):
    subprocess.run([sys.executable,*map(str,argv)], check=True, cwd=ROOT)
    return json.loads(out.read_text(encoding='utf-8'))


def build(out, *, training_catalog=None, java=None, server_jar=None, upper_pass=False, frostwake=False):
    out = out.resolve()
    result = build_articuno(out, training_catalog=training_catalog, upper_pass=upper_pass,frostwake=frostwake)
    core = out/'ORIGINS-World-Zero-1.21.1.zip'
    packs = [core, *(out/n for n in result['pack_files'] if n != core.name)]

    manifest = {'schema':'origins.world-zero.compose.v1','districts':[]}
    primary = json.loads((out/result['geometry_file']).read_text(encoding='utf-8'))
    manifest['districts'].append({'id':'articuno','realm':'articuno','status':'existing','origin':[0,0],
                                  'size':[primary['width'],primary['depth']]})
    for ident, realm, argv, discard in (
        ('stormlee','zapdos',[ROOT/'zapdos/stormlee_terrain.py',
         '--architecture',ROOT/'zapdos/stormlee_art.py','--output',out/'Stormlee-Sanctuary.json'],False),
        ('emberwell','moltres',[ROOT/'moltres/ashford_descent.py',out/'Emberwell-Ashford.json'],True),
    ):
        path = argv[-1]
        data = checked_local(path,argv)
        manifest['districts'].append({
            'id':ident,'realm':realm,'status':'preview','origin':TEST_ORIGINS[ident],
            'size':[data['width'],data['depth']], 'geometry':path.name,
            'sha256':sha256(path.read_bytes()).hexdigest(), 'discard_local_fixture_realm':discard,
        })
    layout = out/'non-canonical-layout.json'
    write_json(layout,manifest)
    report = compose(layout, out)
    if report['realms_activated'] or any(d['can_activate_realm'] for d in report['districts']):
        raise ValueError('Laboratory placement must not activate unready realms')
    packs.append(out/'ORIGINS-District-Composition.zip')
    funcs,tags,references = inspect(packs)
    if java:
        validate = [sys.executable,str(ROOT/'qa/verify_with_minecraft.py'),str(core),'--java',java]
        for path in packs[1:]:
            validate += ['--addon-pack',str(path)]
        if server_jar is not None:
            validate += ['--server-jar',str(server_jar)]
        subprocess.run(validate,check=True)
    result.update({'scope':'isolated World Zero test laboratory; not public or production',
                   'playable_realm_candidates':['Articuno'],
                   'inactive_geometry':['Stormlee Sanctuary','Emberwell Sanctuary and Ashford Descent'],
                   'non_canonical_offsets':TEST_ORIGINS,'realms_activated_by_composer':[],
                   'server_booted':False,'client_playtest':False,'native_parser_run':bool(java),
                   'offline_functions':funcs,'offline_function_tags':tags,'offline_function_references':references,
                   'pack_files':{p.name:sha256(p.read_bytes()).hexdigest() for p in packs}})
    write_json(out/'world-lab-manifest.json',result)
    return result


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--output-dir',required=True,type=Path)
    cli.add_argument('--training-catalog',type=Path)
    cli.add_argument('--java',help='JDK 21 executable for the Minecraft parser; never boots a server')
    cli.add_argument('--server-jar',type=Path)
    cli.add_argument('--frostwake',action='store_true')
    cli.add_argument('--upper-pass',action='store_true')
    args = cli.parse_args()
    print(json.dumps(build(args.output_dir,training_catalog=args.training_catalog,java=args.java,server_jar=args.server_jar,upper_pass=args.upper_pass,frostwake=args.frostwake),indent=2))
