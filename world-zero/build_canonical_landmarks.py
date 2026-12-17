"""Stage exact Stillwing architecture and the first dry Confluence-to-realm connection."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from sparse_world import bounded_read, run as compile_job

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'continental'))
import stillwing_court
import whiteout_gate_disjoint
import emberwell_court
import threshold_emberwell
import threshold_stillwing
import stormlee_court
import threshold_stormlee
from freight_and_outwash import job_for
from build_macro_corridors import inspect_jobs


def build(continent,macro,neutral,out):
    mask=continent/'Continental-Masks.json.gz'
    raw=bounded_read(mask)
    out.mkdir(parents=True,exist_ok=False)
    archive_mask=neutral/'Threshold-Archive-Neutral-Mask.json'
    archive_job=neutral/'Threshold-Archive-Neutral-Job.json'
    court,blocks=stillwing_court.build_geometry(raw,macro/'stillwing-moraine')
    joined,new_neutral,bridge,bands=threshold_emberwell.make(raw,archive_mask.read_bytes(),
            archive_job.read_bytes(),macro/'emberwell-cinderline')
    pairs=[]
    for realm,tag,voxels in [('articuno','stillwing_court',blocks),
                            *[('moltres',tag,v) for tag,v in sorted(bands.items())]]:
        src=out/f'{tag}.json'
        src.write_text(json.dumps(job_for(realm,tag,voxels,raw),separators=(',',':'))+'\n')
        dst=out/tag
        compile_job(mask,src,dst,.90)
        pairs.append((src,dst/'ORIGINS-Sparse-Terrain-Job.zip'))
    (out/'Redwater-Join-Neutral-Mask.json').write_bytes(joined)
    (out/'Redwater-Join-Neutral-Job.json').write_text(json.dumps(new_neutral,separators=(',',':'))+'\n')

    crown,crown_bands=threshold_stillwing.generate(raw,archive_mask.read_bytes(),archive_job.read_bytes(),
                                                  joined,(out/'Redwater-Join-Neutral-Job.json').read_bytes(),
                                                  (out/'stillwing_court.json').read_bytes())
    for tag,voxels in sorted(crown_bands.items()):
        source=out/f'{tag}.json'
        source.write_text(json.dumps(job_for('articuno',tag,voxels,raw),separators=(',',':'))+'\n')
        target=out/tag
        compile_job(mask,source,target,.90)
        pairs.append((source,target/'ORIGINS-Sparse-Terrain-Job.zip'))
    emberwell,patch=emberwell_court.construct(raw,macro/'emberwell-cinderline',out)
    source=out/'emberwell_court.json'
    source.write_text(json.dumps(job_for('moltres','emberwell_court',patch,raw),separators=(',',':'))+'\n')
    target=out/'emberwell_court'
    compile_job(mask,source,target,.90)
    pairs.append((source,target/'ORIGINS-Sparse-Terrain-Job.zip'))

    whiteout_gate_disjoint.build(mask,macro/'iceglass-whiteout',out)
    source=out/'Whiteout-Gate-Disjoint-Sparse-Job.json'
    target=out/'whiteout_gate'
    compile_job(mask,source,target,.90)
    pairs.append((source,target/'ORIGINS-Sparse-Terrain-Job.zip'))
    whiteout=json.loads((out/'Whiteout-Gate-Disjoint-Proof.json').read_text())

    stormlee_court.build(mask,macro/'stormlee-reedglass',out)
    source=out/'Stormlee-Court-Sparse-Job.json'
    target=out/'stormlee_court'
    compile_job(mask,source,target,.90)
    pairs.append((source,target/'ORIGINS-Sparse-Terrain-Job.zip'))
    stormlee=json.loads((out/'Stormlee-Court-Proof.json').read_text())
    slate_mask,slate_neutral,slate_bands,slate=threshold_stormlee.build(
        raw,neutral,out,macro/'stormlee-reedglass',source)
    (out/'Folded-Slate-Neutral-Mask.json').write_bytes(slate_mask)
    (out/'Folded-Slate-Neutral-Job.json').write_text(json.dumps(slate_neutral,separators=(',',':'))+'\n')
    for tag,doc in sorted(slate_bands.items()):
        source=out/f'{tag}.json'
        source.write_text(json.dumps(doc,separators=(',',':'))+'\n')
        target=out/tag
        compile_job(mask,source,target,.90)
        pairs.append((source,target/'ORIGINS-Sparse-Terrain-Job.zip'))

    # Integrate new sources with the exact previous full macro output, without
    # rewriting even a single column of earlier dry terrain.
    previous=[]
    for side in sorted(macro.iterdir()):
        if not side.is_dir():
            continue
        for archive in sorted(side.glob('*/ORIGINS-Sparse-Terrain-Job.zip')):
            previous.append((side/f'{archive.parent.name}.json',archive))
    for name, raw_name in [('moraine-shelf-seam','Moraine-Seam-Sparse-Job.json'),
                           ('lockbank-freight','Lockbank-Freight-Sparse-Job.json'),
                           ('redwash-quarry','Redwash-Quarry-Sparse-Job.json')]:
        previous.append((continent/raw_name,continent/name/'ORIGINS-Sparse-Terrain-Job.zip'))
    digest=sha256(raw).hexdigest()
    checked=inspect_jobs(digest,previous+pairs)
    sub={'status':'geometry_only_no_install','combined_normal_jobs':len(checked),
         'registered_realm_spawns':[],'archived_neutral_only':True,
         'stillwing':court,'emberwell':emberwell,'whiteout':whiteout,'redwater':bridge,'crown_moraine':crown,'stormlee':stormlee,'folded_slate':slate,
         'new_normal_jobs':checked[-len(pairs):]}
    for name,receipt in [('Stillwing-Court-Proof.json',court),
                         ('Threshold-Emberwell-Proof.json',bridge),('Emberwell-Court-Proof.json',emberwell),
                         ('Threshold-Stillwing-Proof.json',crown),('Threshold-Stormlee-Proof.json',slate),('Canonical-Landmarks-Manifest.json',sub)]:
        (out/name).write_text(json.dumps(receipt,indent=2)+'\n')
    return sub


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for x in ('continent','macro','neutral','out'):
        p.add_argument('--'+x,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(build(a.continent,a.macro,a.neutral,a.out),indent=2))
