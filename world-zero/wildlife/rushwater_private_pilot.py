"""Generate a separate, OFF-only Spearow proposal for a disposable private save."""
from argparse import ArgumentParser
import json
from pathlib import Path

from audit_counterpart_habitats import audit
from canonical_field_signs import materialize
from canonical_hunt_pilot import NS as FROSTPINE, build as build_one_shot, parser_fixture
from continental_hunt import compile_inputs, read
from wildlife_bridge import export

NS='origins_rushwater_pilot'
STAND=(925,70,571)
BED=(933,70,569)
SPECIES='spearow'


def verify(catalog,routes,hunts,geometry,verification):
    geography=audit(catalog,routes,hunts,geometry,verification)
    row=geography['habitats'][0]
    if (row['realm']!='zapdos' or row['reviewed_species']!='cobblemon:'+SPECIES
            or row['encounter_authorized'] is not False or STAND not in row['exact_observation_stands']
            or BED not in row['clear_candidates_over_four_blocks_from_all_stands']):
        raise ValueError('unreviewed Rushwater footing or roster')
    source,_=compile_inputs(catalog,routes,hunts)
    habitat=source['sites'][1]
    blocks=materialize(json.loads(read(hunts/(habitat['site']+'-Sparse-Job.json'),habitat['sparse_job_sha256'])))
    a,b,c=BED
    pins=[(x,y,z,blocks[x,y-1,z]) for x,y,z in [STAND,*[
        (x,b,z) for x in range(a-1,a+2) for z in range(c-1,c+2)]]]
    return dict(catalog_sha256=source['catalog_sha256'],habitat_sha256=habitat['sparse_job_sha256'],
                native_archive_sha256=geography['native_archive_sha256'],realm='zapdos',
                species='cobblemon:'+SPECIES,level=2,pins=pins,native_promotion_authorized=False,
                private_only=True,cleanup='disarm and discard disposable save; no entity removal')


def render(proof, *, stand, bed, species, namespace, prefix, name, realm, stock=False, level=2, extra_floor=()):
    out=build_one_shot(proof,stand=stand,trial=bed,species=species,level=level,extra_floor=extra_floor)
    if stock:
        out=parser_fixture(out)
    result={}
    for path,content in out.items():
        if path.endswith('.mcfunction') or '/tags/' in path or path=='pack.mcmeta':
            content=(content.replace(FROSTPINE,namespace).replace('owhe',prefix)
                     .replace('Frostpine',name).replace('owz_realm=1',f'owz_realm={realm}'))
        result[path.replace(FROSTPINE,namespace).replace('origins-frostpine-pilot-proof',namespace.replace('_','-')+'-proof')]=content
    return result

def build(proof,stock=False):
    return render(proof,stand=STAND,bed=BED,species=SPECIES,namespace=NS,
                  prefix='owhr',name='Rushwater',realm=2,stock=stock)


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','routes','hunts','geometry','verification','out'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--parser-fixture',type=Path)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.out.exists() or (a.parser_fixture and (a.parser_fixture==a.out or a.parser_fixture.exists()
                                                or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip'))):
        p.error('need new, separate output paths with the fixture marked DO-NOT-INSTALL.zip')
    proof=verify(a.catalog,a.routes,a.hunts,a.geometry,a.verification)
    export(build(proof),a.out)
    if a.parser_fixture:export(build(proof,stock=True),a.parser_fixture)


if __name__=='__main__':main()
