"""Build bounded wide wilderness fields for the canonical continental preview."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import shutil
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from sparse_world import bounded_read,parse_job,parse_masks,strict

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import job_dirs


def compile_fields(continent,macro,landmarks,hunts,dungeons,neutral,out):
    out.mkdir(parents=True,exist_ok=False)
    mask=continent/'Continental-Masks.json.gz'
    raw=bounded_read(mask)
    masks=parse_masks(strict(raw))
    mask_sha=sha256(raw).hexdigest()
    def call(script,*args):
        subprocess.run([sys.executable,str(ROOT/script),'--mask',str(mask),*map(str,args)],check=True)
    call('continental/rushwater_washlands.py','--out',out)
    call('moltres/scoria_foothills.py','--ashford',macro/'emberwell-cinderline','--pocket',
         hunts/'Ashford-Ember-Scrape-Sparse-Job.json','--output',out/'scoria')
    for p in sorted((out/'scoria').glob('*')):
        p.rename(out/p.name)
    (out/'scoria').rmdir()
    with TemporaryDirectory(dir=out.parent) as private:
        layout=Path(private)
        for name,source in (('continent',continent),('macro',macro),('landmarks',landmarks),
                            ('hunts',hunts),('dungeons-nine',dungeons),('neutral',neutral)):
            link=layout/name
            if source.is_dir():
                link.symlink_to(source.resolve(),target_is_directory=True)
        call('continental/frostpine_woodland.py','--artifacts',layout,'--out',out)
    # Later fields read the existing verified JSON source inventory only;
    # never point rglob at a workspace that may contain a real server save.
    safe_source_roots=(('continent',continent),('macro',macro),('landmarks',landmarks),
                       ('hunts',hunts),('dungeons',dungeons),('neutral',neutral),('fields',out))
    with TemporaryDirectory(dir=out.parent) as private:
        curated=Path(private)
        for name,source in safe_source_roots:
            for path in sorted(source.rglob('*.json')):
                if path.is_symlink():raise ValueError('Terrain source must not be a symlink')
                dst=curated/name/path.relative_to(source)
                dst.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(path,dst)
        call('continental/hangingwater_cirque.py','--artifacts',curated,'--out',out)
        call('continental/galespine_pasture.py','--prior-root',curated,'--out',out)
        call('moltres/clinker_lee.py','--kilnward',macro/'blackglass-ashen-crown','--baseline',curated,
             '--output',out/'clinker')
        for p in sorted((out/'clinker').glob('*')):
            p.rename(out/p.name)
        (out/'clinker').rmdir()
    return validate(mask_sha,masks,out)


def validate(mask_sha,masks,out):
    sources=job_dirs([out])
    fields={}
    columns={}
    for src in sources:
        data=bounded_read(src)
        job,chunks=parse_job(strict(data),mask_sha,masks)
        n=0
        for c in chunks:
            footprint={(c.cx*16+x,c.cz*16+z) for x,y,z in c.cells}
            for p in footprint:
                if p in columns:raise ValueError(f'{job} overlaps {columns[p]} at {p}')
                columns[p]=job
            n+=len(c.cells)
        fields[job]={'src':src.name,'sha256':sha256(data).hexdigest(),
                     'dry_blocks':n,'realm':chunks[0].realm}
    read=lambda p:json.loads(bounded_read(out/p))
    forest=read('Frostpine-Woodland-Proof.json')
    wetlands=read('Rushwater-Washlands-Proof.json')
    foothills=read('Scoria-Foothills-Proof.json')
    waypoints={'Frostpine Woodland':list(forest['waypoints'].values()),
               'Rushwater Washlands':wetlands['measured_width_endpoints'],
               'Scoria Foothills':list(foothills['area_evidence']['sector_waypoints'].values())}
    if (out/'Hangingwater-Cirque-Proof.json').is_file():
        glacial=read('Hangingwater-Cirque-Proof.json')
        pasture=read('Galespine-Pasture-Proof.json')
        clinker=read('Clinker-Lee-Proof.json')
        waypoints.update({
            'Hangingwater Cirque':[contact['new'] for contact in glacial['contacts'].values()]+list(glacial['sheltered_bay_feet'].values()),
            'Galespine Pasture':pasture['span_endpoints'],
            'Clinker Lee':list(clinker['field_checks']['sector_waypoints'].values()),
        })
    if not all(len(points)>=2 for points in waypoints.values()):
        raise ValueError('Missing reviewed access to a new wilderness field')
    result={'schema':'origins/wilderness-fields/1','mask_sha256':mask_sha,'sources':fields,
            'installed':False,'verified_live':False,'visited_waypoints':waypoints}
    (out/'Wilderness-Fields-Manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('continent','macro','landmarks','hunts','dungeons','neutral','out'):
        p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(compile_fields(a.continent,a.macro,a.landmarks,a.hunts,a.dungeons,a.neutral,a.out),indent=2))
