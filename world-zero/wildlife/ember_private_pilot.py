"""Compile an OFF-only private native Numel proposal, never an enabled encounter."""
from argparse import ArgumentParser
import json
from pathlib import Path

from audit_counterpart_habitats import audit as audit_habitats
from audit_ember_alternate_stances import audit as audit_bench
from canonical_field_signs import materialize
from continental_hunt import SEEDS, compile_inputs, read
from rushwater_private_pilot import render
from wildlife_bridge import export

NS='origins_ember_pilot'
STAND=(-1012,86,623)
BED=(-1009,87,630)
SPECIES='numel'


def verify(catalog,routes,hunts,geometry,verification):
    evidence=hunts.parent
    if (routes!=evidence/'continent/Continental-Routes.json' or hunts!=evidence/'hunts'):
        raise ValueError('Exact sibling hunt and continental evidence required')
    habitat=audit_habitats(catalog,routes,hunts,geometry,verification)['habitats'][1]
    benches=audit_bench(evidence,geometry,verification)
    row=next((r for r in benches['candidates'] if tuple(r['feet'])==BED),None)
    if (habitat['realm']!='moltres' or habitat['reviewed_species']!='cobblemon:'+SPECIES
            or habitat['encounter_authorized'] or benches['encounter_authorized']
            or STAND not in habitat['exact_observation_stands'] or row is None
            or row['footprint_columns']!=9 or row['clearance_blocks']!=3
            or min(row['footprint_horizontal_margins'].values())<5):
        raise ValueError('Unreviewed Numel bench, native dry route or Copper separation')
    source,_=compile_inputs(catalog,routes,hunts)
    job=source['sites'][2]
    blocks=materialize(json.loads(read(hunts/(SEEDS[2][0]+'-Sparse-Job.json'),job['sparse_job_sha256'])))
    a,b,c=BED
    pins=[(x,y,z,blocks[x,y-1,z]) for x,y,z in [STAND,*[
        (x,b,z) for x in range(a-1,a+2) for z in range(c-1,c+2)]]]
    return dict(catalog_sha256=source['catalog_sha256'],habitat_sha256=job['sparse_job_sha256'],
                native_archive_sha256=benches['native_archive_sha256'],
                realm='moltres',species='cobblemon:'+SPECIES,level=2,pins=pins,
                margins=row['footprint_horizontal_margins'],
                dry_steps_to_existing_field_junction=row['dry_steps_to_existing_field_junction'],
                native_promotion_authorized=False,private_only=True,
                cleanup='disarm and discard disposable save; do not remove Pokémon')


def build(proof,stock=False):
    return render(proof,stand=STAND,bed=BED,species=SPECIES,namespace=NS,
                  prefix='owhb',name='Ember Scrape',realm=3,stock=stock)


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('catalog','routes','hunts','geometry','verification','out'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--parser-fixture',type=Path)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.out.exists() or (a.parser_fixture and (a.parser_fixture==a.out or a.parser_fixture.exists()
                                                or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip'))):
        p.error('Expected exclusive output paths and an explicitly unbuildable fixture name')
    proof=verify(a.catalog,a.routes,a.hunts,a.geometry,a.verification)
    export(build(proof),a.out)
    if a.parser_fixture:export(build(proof,stock=True),a.parser_fixture)


if __name__=='__main__':main()
