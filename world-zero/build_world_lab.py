"""Build the complete current laboratory stack; optional districts remain inert."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from build_articuno_playtest import ROOT, build as build_articuno, write_json, zip_members
from compose_districts import export as compose
from qa.check_pack_set import inspect

# Explicit throwaway fixture coordinates, not canonical world positions.
TEST_ORIGINS = {'stormlee': [-1024,768], 'emberwell': [1024,768]}


def checked_local(out, argv):
    subprocess.run([sys.executable,*map(str,argv)], check=True, cwd=ROOT)
    return json.loads(out.read_text(encoding='utf-8'))


def build(out, *, training_catalog=None, java=None, server_jar=None, upper_pass=False, frostwake=False, reedlock=False, cinderline=False, full_zapdos=False, moltres_hoist=False, full_moltres=False):
    moltres_hoist=moltres_hoist or full_moltres
    reedlock = reedlock or full_zapdos
    cinderline = cinderline or moltres_hoist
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
        ('emberwell','moltres',([ROOT/'moltres/cinderline_quarry.py',out/'Moltres-Emberwell-to-Cinderline.json']
          if cinderline else [ROOT/'moltres/ashford_descent.py',out/'Emberwell-Ashford.json']),True),
    ):
        path = argv[-1]
        data = checked_local(path,argv)
        if realm=='zapdos' and reedlock:
            initial=path
            path=out/'Zapdos-Stormlee-to-Reedglass.json'
            data=checked_local(path,[ROOT/'zapdos/reedlock_fen.py','--stormlee',initial,
                                     '--dungeon',ROOT/'zapdos/reedglass_sluice.py','--output',path,
                                     '--manifest',out/'Reedlock-Fen-Content.json'])
        if realm=='zapdos' and full_zapdos:
            reed=path
            galescar=out/'Zapdos-Stormlee-to-Galescar.json'
            checked_local(galescar,[ROOT/'zapdos/galescar_shelf.py','--reedlock',reed,
                          '--dungeon',ROOT/'zapdos/fulgar_runworks.py','--output',galescar,
                          '--manifest',out/'Galescar-Shelf-Content.json'])
            path=out/'Zapdos-Stormlee-to-Thunderhead.json'
            data=checked_local(path,[ROOT/'zapdos/thunderhead_divide.py','--galescar',galescar,
                          '--dungeon',ROOT/'zapdos/thunderhead_array.py','--output',path,
                          '--manifest',out/'Thunderhead-Divide-Content.json'])
        if realm=='moltres' and moltres_hoist:
            path=out/'Moltres-Emberwell-to-Blackglass.json'
            data=checked_local(path,[ROOT/'moltres/blackglass_hoist.py',path])
        if realm=='moltres' and full_moltres:
            path=out/'Moltres-Emberwell-to-Ashen-Crown.json'
            data=checked_local(path,[ROOT/'moltres/ashen_crown.py',path])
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
    if reedlock and cinderline:
        # Even the extra authored resource candidate ships disabled for both
        # realms; a separate private selector build and explicit pin are required.
        dormant_harvest=out/'ORIGINS-Realm-Harvest-Dormant.zip'
        subprocess.run([sys.executable,str(ROOT/'realm_harvest.py'),str(dormant_harvest),
                        '--composition',str(layout),'--sites',str(ROOT/'realm-harvest-preview-sites.json')],check=True)
        packs.append(dormant_harvest)

    optional = []
    if reedlock:
        optional.append(('stormlee','reedglass_sluice','zapdos/build_reedglass_pack.py',
                         'ORIGINS-Reedglass-Sluice-Dormant.zip',['--face','west']))
    if cinderline:
        optional.append(('emberwell','cinderline_quarry','moltres/build_cinderline_pack.py',
                         'ORIGINS-Cinderline-Quarry-Dormant.zip',[]))
    if full_zapdos:
        optional.extend([
            ('stormlee','fulgar_runworks','zapdos/build_fulgar_pack.py','ORIGINS-Fulgar-Runworks-Dormant.zip',[]),
            ('stormlee','thunderhead_array','zapdos/build_thunderhead_pack.py','ORIGINS-Thunderhead-Array-Dormant.zip',[]),
        ])
    if moltres_hoist:
        optional.append(('emberwell','blackglass_hoist','moltres/build_blackglass_pack.py','ORIGINS-Blackglass-Hoist-Dormant.zip',[]))
    if full_moltres:
        optional.append(('emberwell','ashen_crown','moltres/build_ashen_crown_pack.py','ORIGINS-Ashen-Crown-Dormant.zip',[]))
    district_reports={d['id']:d for d in report['districts']}
    for district,site,script,filename,opts in optional:
        site=district_reports[district]['world_sites'][site]
        with TemporaryDirectory(prefix='origins-inactive-milestone-') as t:
            p=Path(t)/'pack'
            subprocess.run([sys.executable,str(ROOT/script),str(p),('--lookout' if district=='emberwell' and filename.startswith('ORIGINS-Ashen') else '--entry'),
                            str(site['x']),str(site['feet_y']),str(site['z']),*opts],check=True)
            for hook in ('load','tick'):
                record=json.loads((p/f'data/minecraft/tags/function/{hook}.json').read_text())
                if record.get('values') != []:
                    raise ValueError('Dormant district milestone has live runtime hooks')
            addon=out/filename
            zip_members(addon,{f.relative_to(p).as_posix():f.read_bytes() for f in p.rglob('*') if f.is_file()})
            packs.append(addon)
    if full_zapdos and full_moltres and frostwake:
        subprocess.run([sys.executable,str(ROOT/'qa/campaign_coverage.py'),
                        '--articuno',str(out/result['geometry_file']),
                        '--zapdos',str(out/'Zapdos-Stormlee-to-Thunderhead.json'),
                        '--moltres',str(out/'Moltres-Emberwell-to-Ashen-Crown.json'),
                        '--output',str(out/'world-route-coverage.json')],check=True)
    if reedlock and cinderline:
        underlay=out/'ORIGINS-Frostpine-Field-Combined.zip'
        if not underlay.is_file():
            underlay=out/'ORIGINS-Stillwing-Starter-Pack.zip'
        subprocess.run([sys.executable,str(ROOT/'regional/build_regional_art.py'),'--output',str(out),
                        '--underlay',str(underlay)],check=True)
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
                   'inactive_geometry':[
                       'Stormlee Sanctuary to Thunderhead Array' if full_zapdos else
                         'Stormlee Sanctuary to Reedglass Sluice' if reedlock else 'Stormlee Sanctuary',
                       'Emberwell Sanctuary to Ashen Crown' if full_moltres else
                         'Emberwell Sanctuary to Blackglass Hoist' if moltres_hoist else
                         'Emberwell Sanctuary to Cinderline Quarry' if cinderline else 'Emberwell Sanctuary and Ashford Descent',
                   ],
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
    cli.add_argument('--full-zapdos',action='store_true',help='Dormant Zapdos levels 1–10 geometry and fixtures')
    cli.add_argument('--full-moltres',action='store_true',help='Dormant Moltres levels 1–10 geometry and fixtures')
    cli.add_argument('--moltres-hoist',action='store_true',help='Dormant Moltres levels 1–6 geology and fixtures')
    cli.add_argument('--cinderline',action='store_true',help='Add dormant Moltres Cinderline Quarry geometry')
    cli.add_argument('--reedlock',action='store_true',help='Add dormant Zapdos levels 1–3 geometry; no runtime activation')
    cli.add_argument('--frostwake',action='store_true')
    cli.add_argument('--upper-pass',action='store_true')
    args = cli.parse_args()
    print(json.dumps(build(args.output_dir,training_catalog=args.training_catalog,java=args.java,server_jar=args.server_jar,upper_pass=args.upper_pass,frostwake=args.frostwake,reedlock=args.reedlock,cinderline=args.cinderline,full_zapdos=args.full_zapdos,moltres_hoist=args.moltres_hoist,full_moltres=args.full_moltres),indent=2))
