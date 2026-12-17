"""Reduce controlled Minecraft Java 1.21.1 validation logs to anonymous evidence."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re

CAP=32*1024*1024
PACKS=frozenset('ORIGINS-'+name+'.zip' for name in (
    'World-Zero-1.21.1','Frostpine-Economy','Moraine-Intake','Frostpine-Training','District-Composition'
))
SCHEMA='origins.private-preboot.v1'
SERVER=re.compile(r'^\[[0-9:]+\] \[Server thread/INFO\]: (.*)$')
SCORE=re.compile(r'^(#[a-z0-9_]+) has (-?\d+) \[(owz_state|owzm_stage)\]$')
MARK=re.compile(r'^\[(?:Not Secure)\] \[Server\] (ORIGINS_QA_[A-Z0-9_]+)$')
PACK=re.compile(r'\[file/(ORIGINS-[\w.-]+\.zip) \(world\)\]')
FORCE=re.compile(r'^A force loaded chunk was found in minecraft:overworld at: \[(-?\d+), (-?\d+)\]$')
DISTRICTS={'stormlee':'STORMLEE','emberwell':'EMBERWELL'}


def read_log(path):
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rb') as f: raw=f.read(CAP+1)
    if len(raw)>CAP:raise ValueError('Log exceeds limit')
    return sha256(raw),raw.decode('utf-8','replace')


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def chain(events,*predicates):
    it=iter(events)
    return all(any(p(e) for e in it) for p in predicates)


def score(holder,value,obj='owz_state'):
    return lambda msg: msg==f'#{holder} has {value} [{obj}]'


def marker(check):
    return lambda msg:(m:=MARK.fullmatch(msg)) is not None and m[1]=='ORIGINS_QA_'+check


def inspect(log):
    lines=log.splitlines()
    messages=[m[1] for line in lines if (m:=SERVER.fullmatch(line))]
    ready=[i for i,m in enumerate(messages) if re.fullmatch(r'Done \([0-9.]+s\)! For help, type "help"',m)]
    if len(ready)>1:raise ValueError('Supply one uncombined boot per log')
    active=messages[ready[0]+1:] if ready else []
    states={}
    for m in active:
        if s:=SCORE.fullmatch(m):states[(s[1],s[3])]=int(s[2])
    state=states.get(('#build','owz_state'))
    errors=states.get(('#probe_errors','owz_state'))
    phase=[m for m in active if SCORE.fullmatch(m)]
    packs=[sorted(PACK.findall(m)) for m in active if ' data pack(s) enabled:' in m]
    force={tuple(map(int,match.groups())) for m in active if (match:=FORCE.fullmatch(m))}
    stopped=chain(active,lambda m:m=='Stopping server',lambda m:m=='Saving players',
                  lambda m:m.startswith('Saving worlds'),
                  lambda m:m.startswith('ThreadedAnvilChunkStorage: All dimensions are saved'))
    exact_selector=chain(active,lambda m:m=="Added tag 'owzc.smoke_private' to Swinub",
                         marker('COBBLEMON_SELECTOR_PASS'),lambda m:m=='Killed Swinub',
                         lambda m:m=='Unmarked chunk [25, 25] in minecraft:overworld for force loading')
    live_species=any(m.startswith('Swinub has the following entity data: ') and 'Species: "cobblemon:swinub"' in m
                     and re.search(r'PokemonData: \[[^\]]*"uncatchable"',m) and 'PokemonOwnerId:' not in m
                     for m in active)
    realms={}
    for name,upper in DISTRICTS.items():
        stage=states.get(('#'+name,'owzm_stage'))
        realms[name]={'install_stage':stage,'geometry_verified':stage==2,
                      'pad_probe_pass':any(marker(upper+'_PAD_PASS')(m) for m in active),
                      'realm_activation_verified':False}
    # Login receipt may be observed, but no log receipt by itself proves client gameplay.
    auth_services=any(re.search(r'failed to request yggdrasil public key|'
                                r'failed to read from https://api\.minecraftservices\.com/publickeys|'
                                r'UnknownHostException: api\.minecraftservices\.com',l,re.I) for l in lines)
    login_failure=any(re.search(r'Failed to verify username!|Authentication servers are down|'
                                r'Invalid session|Failed to authenticate',l,re.I) for l in lines)
    return {
        'server_done':bool(ready),
        'java_minecraft_version_confirmed':'Starting minecraft server version 1.21.1' in messages,
        'loopback_listener':any(re.fullmatch(r'Starting Minecraft server on 127\.0\.0\.1:\d+',m) for m in messages),
        'fabric_loader_confirmed':any(re.search(r'\[main/INFO\]: Loading Minecraft 1\.21\.1 with Fabric Loader [0-9.]', l) for l in lines),
        'runtime_reported_new_world':any('No existing world data, creating new world' in line for line in lines),
        'all_required_packs_enabled':bool(packs and PACKS.issubset(packs[-1])),
        'origins_pack_names':packs[-1] if packs else [],
        'build_state':state,'probe_errors':errors,
        'fresh_build_transition_observed':chain(phase,score('build',0),score('build',1),score('build',2)),
        'articuno_geometry_verified':state==2 and errors==0 and chain(phase,score('build',2),score('probe_errors',0)),
        'articuno_anchor_chunk_observed':(9,7) in force,
        'articuno_pad_probe_pass':chain(active,score('build',2),score('probe_errors',0),
                                       marker('PAD_CHUNK_LOADED'),marker('ARTICUNO_PAD_PASS')),
        'districts':realms,
        'controlled_cobblemon_smoke':{'species_uncatchable_nbt_observed':live_species,
                                       'selector_and_cleanup_observed':exact_selector,'passed':live_species and exact_selector},
        'clean_stop_logged':stopped,
        'auth_services_key_fetch_failure_logged':auth_services,
        'session_login_failure_logged':login_failure,
        'server_login_receipt_observed':any(re.search(r'logged in with entity id \d+',m) for m in active),
        'client_gameplay_verified':False,
    }


def fresh_attestation(doc, boot_sha):
    """Operator record of absence checks; never recreate it post-boot as independent proof."""
    fields={'schema','first_boot_log_sha256','instance_created_for_test','before_first_boot'}
    if not isinstance(doc,dict) or set(doc)!=fields or doc.get('schema')!=SCHEMA or doc.get('first_boot_log_sha256')!=boot_sha:
        raise ValueError('Freshness record must expressly bind to the first boot log digest')
    flags=doc['before_first_boot']
    if not isinstance(flags,dict) or set(flags)!={'level_dat_absent','level_dat_old_absent','legacy_world_absent','eula_absent'}:
        raise ValueError('Freshness record must describe the exact pre-boot checks')
    if type(doc['instance_created_for_test']) is not bool or any(type(v)is not bool for v in flags.values()):
        raise ValueError('Pre-boot checks must use booleans')
    return doc['instance_created_for_test'] and all(flags.values())


def report(inputs,attestation=None):
    if len(inputs) not in (1,2):raise ValueError('Use first boot and optionally one subsequent restart')
    if len({key for key,_ in inputs})!=len(inputs):raise ValueError('First and restart logs must differ')
    sessions=[inspect(log) for _,log in inputs]
    first=sessions[0]
    fresh=fresh_attestation(attestation,inputs[0][0]) if attestation is not None else None
    second=sessions[1] if len(sessions)>1 else None
    persisted=bool(second and first['clean_stop_logged'] and first['articuno_geometry_verified']
                   and second['server_done'] and second['all_required_packs_enabled']
                   and second['articuno_geometry_verified'] and second['articuno_anchor_chunk_observed']
                   and not second['fresh_build_transition_observed'] and not second['runtime_reported_new_world']
                   and not any('Running function origins_zero:admin/build' in s for s in inputs[1][1].splitlines()))
    return {'scope':'private_server_console_evidence',
            'log_sha256':[digest for digest,_ in inputs],
            'fresh_world_preboot_operator_attested':fresh,
            'fresh_world_generation_inferred':first['runtime_reported_new_world'] and first['fresh_build_transition_observed'],
            'first_boot':first,'restart':second,
            'articuno_restart_persistence_console_pass':persisted,
            'district_restart_stage_persistence_console_pass':{
                key: bool(persisted and first['districts'][key]['geometry_verified'] and second['districts'][key]['geometry_verified'])
                for key in DISTRICTS
            },
            'client_gameplay_verified':False,'player_respawn_verified':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--first-boot',type=Path,required=True)
    p.add_argument('--restart',type=Path)
    p.add_argument('--fresh-attestation',type=Path)
    a=p.parse_args()
    try:
        inp=[read_log(path) for path in (a.first_boot,a.restart) if path is not None]
        doc=json.loads(a.fresh_attestation.read_text()) if a.fresh_attestation else None
        print(json.dumps(report(inp,doc),indent=2,sort_keys=True))
    except (OSError,ValueError) as e:
        p.exit(2,f'ORIGINS console evidence: {e}\n')


if __name__=='__main__':
    main()
