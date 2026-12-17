"""Rebuild the three real starter habitat pockets with no spawn or reward hooks."""
from argparse import ArgumentParser
import json
from pathlib import Path
import shutil
import sys

from sparse_world import bounded_read, run

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'continental'))
from frostpine_hollow import cook as frostpine
from rushwater_flats import reports as rushwater
from moltres.ashford_ember_scrape import run as ember_scrape


def build(continent,macro,landmarks,output):
    mask=continent/'Continental-Masks.json.gz'
    output.mkdir(parents=True,exist_ok=False)
    scratch=output/'builder'
    frostpine(mask,macro,continent/'Moraine-Seam-Sparse-Job.json',landmarks,output)
    zapdos, water, proof=rushwater(bounded_read(mask))
    (output/'Rushwater-Flats-Sparse-Job.json').write_text(json.dumps(zapdos,separators=(',',':'))+'\n')
    (output/'Rushwater-Flats-Hunt-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    (output/'Rushwater-Flats-Retained-Water-Preview.json').write_text(json.dumps(water,separators=(',',':'))+'\n')
    ember_scrape(mask,macro/'emberwell-cinderline',scratch)
    for source in scratch.glob('*.json'):
        shutil.move(source,output/source.name)
    scratch.rmdir()
    for filename in ('Frostpine-Hollow','Rushwater-Flats','Ashford-Ember-Scrape'):
        path=output/f'{filename}-Sparse-Job.json'
        run(mask,path,output/filename,.90)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('continent','macro','landmarks','out'):
        p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    build(a.continent,a.macro,a.landmarks,a.out)
