"""Canonical habitat evidence + explicit dormant Swinub trial. Other cohorts are JSON only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
from wildlife_bridge import AIR, FLOOR, check, _emit, export

CATALOGS={'fd09e00e2bea16dc2cf96a8f3133c7b3c0fd883bd0a947f215959d6d63f9438d',
          '4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'}
ROUTES='a30c598a997b6e3042a378c9c6ddc3464ebea7be118a9a676eebd0855bca650f'
MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
# Frozen region geometry proofs; editing a manifest cannot quietly swap its coordinates or species.
SEEDS=[
 ('Frostpine-Hollow','Frostpine-Hollow-Proof.json','bed_candidates','articuno','frostpine_hollow',
  'F028','swinub','defensive','addeb308c6f7da8a7cd9fd0d6fa2919693b5df31b0639c854b4ff66e092feeff',
  '823274f6aa44502162a47d7daa4042bad57d4af3309884aa998cbb36fd9c1155',
  'c0b253115bedd34e51819c2c60916992dba399500d142d3cd65bc59988ad580a'),
 ('Rushwater-Flats','Rushwater-Flats-Hunt-Proof.json','candidate_ground_cells','zapdos','rushwater_flats',
  'F059','spearow','aggressive','2ac6a61a4056792a9dcde105408b1af57e83090aeb716f6dbc3d3830e6b2d81a',
  'cd0c4888871e18a009aab1ff5d69dfe1c29071313486411ff9bdefb98f52a1f8',
  '1d6d15766be698704e6000047615a9fc1c8c0649276efda57bc197a520052567'),
 ('Ashford-Ember-Scrape','Ashford-Ember-Scrape-Proof.json','habitat_candidate_cells','moltres','ember_scrape',
  'F078','numel','defensive','78ff62c793bc8b9a1e6a3ffd89d08deb7adc7cd4e6340f391b2e2b264fef6dcc',
  'ee53d7f726ab8585664bbbf2daf9912f6958889a354bd6f93ebc2bf0f9d42a0d',
  'c9c4157b794aa2502f4046a72b0ed33c8bf3a44faf6e2652fa1bfbc61f268971'),
]
HUNT_LEVELS={'articuno':3,'zapdos':2,'moltres':2}
FROSTPINE_BEDS=[[-1294,105,-455],[-1295,105,-447],[-1277,105,-449],[-1276,105,-440]]
TRIAL=(-1295,105,-447)
STAGE='execute unless score #frostpine_hollow owzs_stage matches 2 run return 0'


def read(path,digest):
    b=path.read_bytes()
    if sha256(b).hexdigest()!=digest:raise ValueError(f'unreviewed input: {path.name}')
    return b


def read_habitat_proof(path, key, realm, digest):
    if realm != 'articuno':
        data=read(path,digest)
        return json.loads(data),sha256(data).hexdigest()
    # The audit includes human-readable paths to other jobs. Those paths change
    # when the exact route is rebuilt under a CI workdir. Bind the safety-relevant
    # claims and approved pads, not local filenames. Raw jobs and installed pack
    # payloads still require exact digests below.
    data=path.read_bytes()
    proof=json.loads(data)
    expected={'schema':'origins.world-zero.frostpine-hollow.v1','realm':'articuno',
              'installed':False,'mobs_registered':False,'resources_registered':False,
              'parser_verified':True,'overlap_columns':0,'blocks':6759,
              'mouth':[-1285,108,-472],key:FROSTPINE_BEDS}
    if any(type(proof.get(k))!=type(value) or proof.get(k)!=value
           for k,value in expected.items()):
        raise ValueError('unreviewed input: Frostpine-Hollow-Proof.json')
    return proof,sha256(data).hexdigest()


def compile_inputs(catalog_path, routes_path, hunts, *, historical_replay=False):
    raw_catalog=catalog_path.read_bytes()
    catalog_sha=sha256(raw_catalog).hexdigest()
    if catalog_sha not in CATALOGS:raise ValueError('unreviewed input: catalog')
    catalog=json.loads(raw_catalog)
    routes=json.loads(read(routes_path,ROUTES))
    reports=[]
    trial=None
    for folder,proofname,key,realm,job,family,species,behavior,ph,jh,zh in SEEDS:
        proof,proof_sha=read_habitat_proof(hunts/proofname,key,realm,ph)
        raw=json.loads(read(hunts/(folder+'-Sparse-Job.json'),jh))
        zpath=hunts/folder/'ORIGINS-Sparse-Terrain-Job.zip'
        read(zpath,zh)
        done=f'data/origins_compose/function/sparse/{job}/done.mcfunction'
        with ZipFile(zpath) as z:
            if not f'scoreboard players set #{job} owzs_stage 2' in z.read(done).decode().splitlines():raise ValueError('installer completion score contract is missing')
        if proof['realm']!=realm or raw['job_id']!=job or raw['mask_sha256']!=MASK or raw['private_test'] is not True:
            raise ValueError('invalid realm, mask or terrain job identity')
        blocks={}
        for c in raw['chunks']:
            if c['realm']!=realm:raise ValueError('mixed-realm sparse job')
            for x,z,lo,hi,block in c['columns']:
                for y in range(lo,hi+1):
                    point=(16*c['cx']+x,y,16*c['cz']+z)
                    if point in blocks:raise ValueError('overlapping sparse blocks')
                    blocks[point]=block
        legal=[]
        for x,y,z in proof[key]:
            material=blocks.get((x,y-1,z))
            if material not in FLOOR or any(blocks.get((x,y+j,z),'air') not in AIR for j in range(3)):
                raise ValueError(f'candidate lacks dry support in sparse overlay: {realm}')
            legal.append((x,y,z))
        profile=dict(family=family,species=species,level=HUNT_LEVELS[realm],
                     realm=realm.title(),behavior=behavior,medium='land')
        row=check(catalog,profile)
        reports.append(dict(realm=realm,proof_sha256=proof_sha,sparse_job_sha256=jh,sparse_zip_sha256=zh,
                            terrain_job=job,site=folder,registry_family=family,class_name=row['class'],
                            pokemon_id='cobblemon:'+species,behavior=behavior,medium='dry_land',
                            candidate_feet=legal,status='warning_only_private_trial_not_installed' if realm=='articuno'
                            else 'habitat_bound_unverified_native_no_runtime'))
        if realm!='articuno':continue
        if TRIAL not in legal:raise ValueError('trial is not an authored bed')
        x,y,z=TRIAL
        for i in range(x-1,x+2):
            for k in range(z-1,z+2):
                if blocks.get((i,y-1,k)) not in FLOOR or any(blocks.get((i,y+j,k),'air') not in AIR for j in range(3)):
                    raise ValueError('trial bed expected dry 3x3 floor and 3-block clearance')
        sx,_,sz=routes['realms'][realm]['milestones'][0]['feet']
        if max(abs(x-sx),abs(z-sz))-6<24:raise ValueError('sanctuary separation too small')
        if min(abs(x-proof['mouth'][0]),abs(z-proof['mouth'][2]))<=6:
            raise ValueError('leash must not reach the approach')
        trial=_emit(profile,{'backend':'native'},(x-6,z-6,x+6,z+6,x,y,z,blocks[(x,y-1,z)]),
                    installation_gate=STAGE,warning_only=True,historical_replay=historical_replay)
    return {'catalog_sha256':catalog_sha,'routes_sha256':ROUTES,'mask_sha256':MASK,'live_verified':False,
            'sites':reports,'articuno_trial_feet':TRIAL},trial


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('catalog','routes','hunts','report'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--private-warning-trial',type=Path)
    p.add_argument('--historical-replay',action='store_true',help='reproduce the immutable archived warning pack only')
    a=p.parse_args()
    report,trial=compile_inputs(a.catalog,a.routes,a.hunts,historical_replay=a.historical_replay)
    a.report.write_text(json.dumps(report,indent=2)+'\n')
    if a.private_warning_trial:export(trial,a.private_warning_trial)
