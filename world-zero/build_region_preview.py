"""Bundle the terrain directly as native region geometry, without editing any save."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import export, job_dirs
sys.path.insert(0,str(ROOT/'continental'))
from threshold_archive import ARCHIVE
from moraine_approach import unpack
from articuno.stillwing_windlip import compose as stillwing_windlip
from articuno.iceglass_calving_shoulder import compose as iceglass_calving
from moltres.ashford_channel import independent_walk
from moltres.ashen_crown_collapse import compose as ashen_collapse
from moltres.emberwell_firecrest import compose as emberwell_firecrest
from moltres.blackglass_bearing import compose as blackglass_bearing
from moltres.ember_scrape_wayfinding import compose as ember_wayfinding
from moltres.scoria_survey_gantry import compose as scoria_survey
from zapdos.stormlee_rainshoe import compose as stormlee_rainshoe
from zapdos.rushwater_chalk_scar import compose as rushwater_chalk_scar
from zapdos.rushwater_floodscar import compose as rushwater_floodscar
from zapdos.siltbell_embankment import compose as siltbell_embankment
from stormlee_first_hunt import PROOF as STORMLEE_TRAIL, prove as stormlee_trail
from world_waypoints import attest, candidates, home_routes, REALM_SITE


def build(continent,macro,neutral,landmarks,output,java=None,hunts=None,server_jar=None,dungeons=None,fields=None,hoist_bearing=False,iceglass_shoulder=False,ashen_crown_collapse=False,siltbell=False):
    if not output.parent.is_dir():
        raise ValueError('Choose an existing output folder; no save roots')
    old=macro/'Macro-Corridor-Manifest.json'
    new=landmarks/'Canonical-Landmarks-Manifest.json'
    old_proof=json.loads(old.read_text())
    new_proof=json.loads(new.read_text())
    if old_proof['installed'] or new_proof['status']!='geometry_only_no_install':
        raise ValueError('Archive builder only accepts uninstalled authoring sources')
    jobs=job_dirs([continent,*sorted(p for p in macro.iterdir() if p.is_dir()),landmarks])
    if len(jobs)!=new_proof['combined_normal_jobs']:
        raise ValueError('Selected source count differs from composed audits')
    if hunts:
        new_hunts=job_dirs([hunts])
        if {json.loads(p.read_text())['job_id'] for p in new_hunts}!={'frostpine_hollow','rushwater_flats','ember_scrape'}:
            raise ValueError('Three exact starter geometry pockets required')
        jobs.extend(new_hunts)
    dungeon_rows=[]
    interior_rooms=[]
    interior_count=0
    if dungeons:
        dproof=json.loads((dungeons/'Canonical-Dungeon-Geometry.json').read_text())
        djobs=job_dirs([dungeons])
        if dproof.get('installed') or dproof.get('client_tested'):
            raise ValueError('Expected dormant source-only dungeon geometry')
        expected=dproof['jobs']
        for p in djobs:
            data=p.read_bytes()
            job=json.loads(data)['job_id']
            if job not in expected or sha256(data).hexdigest()!=expected[job]['sha256']:
                raise ValueError(f'Unexpected dungeon job: {job}')
        if len(djobs)!=len(expected):
            raise ValueError('Missing exact interior geometry')
        dungeon_rows=dproof['rooms']
        for site in dungeon_rows:
            interior_rooms.extend(tuple(p) for p in site['rooms'])
        interior_count=len(dproof['rooms'])
        jobs.extend(djobs)
    field_waypoints={}
    field_positions=[]
    field_count=0
    if fields:
        fw=json.loads((fields/'Wilderness-Fields-Manifest.json').read_text())
        fjobs=job_dirs([fields])
        if fw.get('installed') or fw.get('verified_live') or len(fjobs)!=len(fw['sources']):
            raise ValueError('Expected the exact offline wilderness field sources')
        for p in fjobs:
            raw=p.read_bytes()
            j=json.loads(raw)['job_id']
            if sha256(raw).hexdigest()!=fw['sources'][j]['sha256']:
                raise ValueError(f'Unexpected wilderness job: {j}')
        field_waypoints=fw['visited_waypoints']
        field_count=len(field_waypoints)
        if field_count not in (3,6):
            raise ValueError('Expected three or six reviewed wilderness fields')
        for points in fw['visited_waypoints'].values():field_positions.extend(tuple(p) for p in points)
        jobs.extend(fjobs)
    neutral_pairs=[
        (neutral/'Threshold-Archive-Neutral-Mask.json',neutral/'Threshold-Archive-Neutral-Job.json'),
        (landmarks/'Redwater-Join-Neutral-Mask.json',landmarks/'Redwater-Join-Neutral-Job.json'),
        (landmarks/'Folded-Slate-Neutral-Mask.json',landmarks/'Folded-Slate-Neutral-Job.json'),
    ]
    # Verify the emitted world network, independent of the individual source
    # proofs and with the exact same materialized blocks given to Anvil.
    dry={}
    named_sources={}
    for source in jobs:
        info=json.loads(source.read_text())
        job_id=info['job_id']
        if job_id in named_sources:
            raise ValueError(f"Duplicate sparse job {job_id} in {named_sources[job_id].name} and {source.name}")
        named_sources[job_id]=source
        dry.update(unpack(info))
    for _,source in neutral_pairs:
        dry.update(unpack(json.loads(source.read_text())))
    windlip=stillwing_windlip(continent/'Continental-Masks.json.gz',
                              landmarks/'stillwing_court.json',landmarks/'Stillwing-Court-Proof.json',dry)
    dry.update(unpack(windlip[0]))
    firecrest=emberwell_firecrest(continent/'Continental-Masks.json.gz',
                                 landmarks/'emberwell_court.json',landmarks/'Emberwell-Court-Proof.json',dry)
    dry.update(unpack(firecrest[0]))
    rainshoe=stormlee_rainshoe(continent/'Continental-Masks.json.gz',
                              landmarks/'Stormlee-Court-Sparse-Job.json',landmarks/'Stormlee-Court-Proof.json',dry)
    dry.update(unpack(rainshoe[0]))
    bearing=None
    if hoist_bearing:
        if not dungeons or 'blackglass_l6' not in named_sources:
            raise ValueError('--hoist-bearing requires the exact canonical dungeon bundle')
        bearing=blackglass_bearing(continent/'Continental-Masks.json.gz',
                                  named_sources['blackglass_l6'],
                                  dungeons/'blackglass'/'Blackglass-Hoist-L6-Proof.json',dry)
        dry.update(unpack(bearing[0]))
    calving=None
    if iceglass_shoulder:
        if not dungeons or 'iceglass_relay' not in named_sources:
            raise ValueError('--iceglass-calving-shoulder requires the exact canonical dungeon bundle')
        calving=iceglass_calving(continent/'Continental-Masks.json.gz',
                                 named_sources['iceglass_relay'],
                                 dungeons/'iceglass'/'Iceglass-Relay-Geometry-Proof.json',dry)
        dry.update(unpack(calving[0]))
    collapse=None
    if ashen_crown_collapse:
        if not dungeons or 'ashen_crown_l10' not in named_sources:
            raise ValueError('--ashen-crown-collapse requires the exact canonical dungeon bundle')
        collapse=ashen_collapse(continent/'Continental-Masks.json.gz',
                                named_sources['ashen_crown_l10'],
                                dungeons/'ashencrown'/'Ashen-Crown-L10-Proof.json',dry)
        dry.update(unpack(collapse[0]))
    overlay=None
    if hunts:
        overlay=ember_wayfinding(continent/'Continental-Masks.json.gz',
                                 hunts/'Ashford-Ember-Scrape-Sparse-Job.json',
                                 hunts/'Ashford-Ember-Scrape-Proof.json',dry)
        dry.update(unpack(overlay[0]))
    rushwater=None
    chalk=None
    if hunts:
        rushwater=rushwater_floodscar(continent/'Continental-Masks.json.gz',
                                    hunts/'Rushwater-Flats-Sparse-Job.json',
                                    hunts/'Rushwater-Flats-Hunt-Proof.json',dry)
        dry.update(unpack(rushwater[0]))
        chalk=rushwater_chalk_scar(continent/'Continental-Masks.json.gz',
                                    hunts/'Rushwater-Flats-Sparse-Job.json',
                                    hunts/'Rushwater-Flats-Hunt-Proof.json',
                                    hunts/'Rushwater-Flats-Retained-Water-Preview.json',dry)
        dry.update(unpack(chalk[0]))
    survey=None
    if hunts and fields:
        survey=scoria_survey(continent/'Continental-Masks.json.gz',named_sources['scoria_field'],
                             hunts/'Ashford-Ember-Scrape-Sparse-Job.json',dry)
        dry.update(unpack(survey[0]))
        field_positions.append(tuple(survey[1]['feet']))
    embankment=None
    if siltbell:
        embankment=siltbell_embankment(continent/'Continental-Masks.json.gz',dry)
        dry.update(unpack(embankment[0]))
    sites={'stillwing':tuple(new_proof['stillwing']['arrival']),
           'stormlee':tuple(new_proof['folded_slate']['court_spawn']),
           'emberwell':tuple(new_proof['emberwell']['arrival'])}
    milestones=[tuple(anchor) for route in old_proof['verified_emitted_dry_chain'].values()
                for anchor in route['candidate_anchors'][1:]]
    waypoints=candidates(sites,hunts,dungeon_rows,field_waypoints)
    embankment_points=[] if embankment is None else [tuple(embankment[1][k])
              for k in ('west_contact','east_contact','landmark_feet')]
    main=independent_walk(dry,ARCHIVE,sites['stillwing'],
                         [sites['stormlee'],sites['emberwell'],*milestones,*interior_rooms,*field_positions,*embankment_points,
                          *(tuple(w['feet']) for w in waypoints)])
    waypoints=attest(waypoints,dry,main['checked_decision_sites'])
    distances={'stillwing':main['shortest_four_neighbour_steps']}
    distances.update({k:v['approach_steps'] for k, v in
                      zip(('stormlee','emberwell'),main['checked_decision_sites'])})
    by_home={}
    for realm,label in REALM_SITE.items():
        home=[tuple(w['feet']) for w in waypoints if w['realm']==realm]
        walk=independent_walk(dry,sites[label],ARCHIVE,home)
        if walk['shortest_four_neighbour_steps']!=distances[label]:
            raise ValueError(f'Dry connection is not reciprocal: {label}')
        by_home[realm]={tuple(v['feet']):v['approach_steps'] for v in walk['checked_decision_sites']}
    if embankment:
        from_stormlee=independent_walk(dry,sites['stormlee'],ARCHIVE,embankment_points)
        embankment[1]['stormlee_dry_steps']={key: row['approach_steps'] for key,row in
            zip(('west_contact','east_contact','landmark_feet'),from_stormlee['checked_decision_sites'])}
    progression=home_routes(waypoints,by_home)
    stormlee_route=stormlee_trail(dry) if hunts else None
    del dry
    with TemporaryDirectory(prefix='origins-native-wayfinding-') as tmp:
        export_jobs=list(jobs)
        drain=Path(tmp)/'Stormlee-Rainshoe-Sparse-Job.json'
        drain.write_text(json.dumps(rainshoe[0],separators=(',',':'))+'\n')
        export_jobs.append(drain)
        wind=Path(tmp)/'Stillwing-Windlip-Sparse-Job.json'
        wind.write_text(json.dumps(windlip[0],separators=(',',':'))+'\n')
        export_jobs.append(wind)
        relief=Path(tmp)/'Emberwell-Firecrest-Sparse-Job.json'
        relief.write_text(json.dumps(firecrest[0],separators=(',',':'))+'\n')
        export_jobs.append(relief)
        if bearing:
            collar=Path(tmp)/'Blackglass-Hoist-L6-With-Bearing-Sparse-Job.json'
            collar.write_text(json.dumps(bearing[2],separators=(',',':'))+'\n')
            # Same original column owner; the standard exporter still rejects any overlap.
            export_jobs[export_jobs.index(named_sources['blackglass_l6'])]=collar
        if calving:
            shoulder=Path(tmp)/'Iceglass-Calving-Shoulder-Sparse-Job.json'
            shoulder.write_text(json.dumps(calving[0],separators=(',',':'))+'\n')
            export_jobs.append(shoulder)
        if collapse:
            lobe=Path(tmp)/'Ashen-Crown-Collapsed-Roof-Sparse-Job.json'
            lobe.write_text(json.dumps(collapse[0],separators=(',',':'))+'\n')
            export_jobs.append(lobe)
        if overlay:
            wayfinding=Path(tmp)/'Ember-Scrape-Wayfinders-Sparse-Job.json'
            wayfinding.write_text(json.dumps(overlay[0],separators=(',',':'))+'\n')
            export_jobs.append(wayfinding)
        if rushwater:
            snag=Path(tmp)/'Rushwater-Floodscar-Snag-Sparse-Job.json'
            snag.write_text(json.dumps(rushwater[0],separators=(',',':'))+'\n')
            export_jobs.append(snag)
        if chalk:
            scar=Path(tmp)/'Rushwater-Chalk-Scar-Sparse-Job.json'
            scar.write_text(json.dumps(chalk[0],separators=(',',':'))+'\n')
            export_jobs.append(scar)
        if survey:
            gantry=Path(tmp)/'Scoria-Survey-Gantry-Sparse-Job.json'
            gantry.write_text(json.dumps(survey[0],separators=(',',':'))+'\n')
            export_jobs.append(gantry)
        if embankment:
            silt=Path(tmp)/'Siltbell-Embankment-Sparse-Job.json'
            silt.write_text(json.dumps(embankment[0],separators=(',',':'))+'\n')
            export_jobs.append(silt)
        result=export(continent/'Continental-Masks.json.gz',export_jobs,output,neutral_pairs)
    if java:
        argv=[sys.executable,str(ROOT/'qa/verify_anvil_with_minecraft.py'),str(output),'--java',java]
        if server_jar:
            argv.extend(('--server-jar',str(server_jar)))
        subprocess.run(argv,check=True)
    summary={key:result[key] for key in ('terrain_chunks','dry_columns','dry_blocks','has_world_metadata',
                                         'region_readback_verified','runtime_client_verified')}
    summary.update(native_minecraft_decode=bool(java),normal_and_neutral_jobs=len(result['jobs']),
                   region_files=len(result['regions']),sha256=sha256(output.read_bytes()).hexdigest(),
                   neutral_to_sanctuary_dry_steps=distances,milestone_approaches_reachable=len(milestones),
                   hunt_terrain_pockets=3 if hunts else 0,spawn_rules_activated=False,
                   dungeon_interiors=interior_count,dungeon_chambers_reachable=len(interior_rooms),
                   wilderness_fields=field_count,wilderness_walk_points=len(field_positions)-bool(survey),
                   complete_campaign_runtime=False,waypoints=waypoints,home_progression_steps=progression)
    if stormlee_route:summary[STORMLEE_TRAIL]=stormlee_route
    summary['stillwing_windlip']=windlip[1]
    summary['emberwell_firecrest']=firecrest[1]
    summary['stormlee_rainshoe']=rainshoe[1]
    if bearing:summary['blackglass_hoist_bearing']=bearing[1]
    if calving:summary['iceglass_calving_shoulder']=calving[1]
    if collapse:summary['ashen_crown_collapse']=collapse[1]
    if overlay:summary['hunt_wayfinding']=overlay[1]
    if rushwater:summary['rushwater_floodscar']=rushwater[1]
    if chalk:summary['rushwater_chalk_scar']=chalk[1]
    if survey:summary['scoria_survey_gantry']=survey[1]
    if embankment:summary['siltbell_embankment']=embankment[1]
    (output.parent/'Region-Preview-Verification.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('continent','macro','neutral','landmarks','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--java')
    p.add_argument('--hunts',type=Path)
    p.add_argument('--dungeons',type=Path)
    p.add_argument('--fields',type=Path)
    p.add_argument('--server-jar',type=Path)
    p.add_argument('--hoist-bearing',action='store_true',
                   help='review-only additive geometry for the exact canonical Blackglass Anchor Gallery')
    p.add_argument('--iceglass-calving-shoulder',action='store_true',
                   help='review-only Articuno landform at the preserved Iceglass entrance')
    p.add_argument('--ashen-crown-collapse',action='store_true',
                   help='review-only volcanic roof collapse at the preserved Ashen Crown L10 entrance')
    p.add_argument('--siltbell-embankment',action='store_true',
                   help='review-only optional Zapdos dry floodbank circuit')
    a=p.parse_args()
    print(json.dumps(build(a.continent,a.macro,a.neutral,a.landmarks,a.output,a.java,a.hunts,a.server_jar,a.dungeons,a.fields,a.hoist_bearing,a.iceglass_calving_shoulder,a.ashen_crown_collapse,a.siltbell_embankment),indent=2))
