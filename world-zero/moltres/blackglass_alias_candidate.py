"""Build a private OFF replacement candidate; the canonical archive is unchanged."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from audit_blackglass_alternate_lane import CANDIDATES, SUGGESTED_POOLS
from blackglass_copper_hosts import NODES
from canonical_blackglass import NS, bind, build

SURVEY_SHA = '350182a879e1401d6a2eb1450cf2af7cd1c8f65b3323ed79b654835f705a7ef9'
HOSTED_SURVEY_SHA = '3d7b42b626c3d64e9155955eeff87c0abf1949e6ce8efbc69827e4d7ad5dd6c3'
SURVEY_PINS = {
    'edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf': SURVEY_SHA,
    '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6': HOSTED_SURVEY_SHA,
}
BASE_PROOF_SHA = '1f5cef354231110e2f462c5a26c8bc20f9c6b6678bbc1d139243fd2c3a0f84be'
ALIAS_CTL = 'owxb_alias'
ALIAS_GATE = f'score #armed {ALIAS_CTL} matches 1'
LEGACY_ON = 'score #armed owxb_gate matches 1'


def proven(root,survey):
    base=bind(root)
    if sha256(json.dumps(base,sort_keys=True).encode()).hexdigest()!=BASE_PROOF_SHA:
        raise ValueError('Original three-site proof differs')
    raw=survey.read_bytes()
    survey_sha=sha256(raw).hexdigest()
    if survey_sha not in SURVEY_PINS.values():
        raise ValueError('Alternate face survey differs from the reviewed authored/Anvil proof')
    report=json.loads(raw)
    if SURVEY_PINS.get(report['rehearsal_sha256'])!=survey_sha:
        raise ValueError('Alternate face survey is not paired with its reviewed rehearsal')
    alt=report['sites']
    for a,(name,host,stance,base_material) in zip(alt,CANDIDATES,strict=True):
        if (a['id'],tuple(a['host']),tuple(a['standing_feet']),a['host_base'])!=(name,host,stance,base_material):
            raise ValueError('Candidate face differs')
        if a['proposal_shares_existing_slot']!=SUGGESTED_POOLS[name] or not a['actual_export_air_before_placement']:
            raise ValueError('The survey does not identify an approved candidate pool')
    return base,alt,survey_sha


def replacement(base, aliases):
    # Original generator deliberately retains exactly three productive sites.
    # Each translated build borrows native physical checks/marker coordinates
    # while keeping the original slot ID. No translated harvest is exported.
    primary_ids=[n[0] for n in NODES]
    if [n['id'] for n in base]!=primary_ids or [a['id'] for a in aliases]!=list(SUGGESTED_POOLS):
        raise ValueError('Expected reviewed fixed primary/alias ordering')
    old=build(base)
    f=dict(old)
    candidates=[]
    displays=[]
    tick=f['tick'].splitlines()
    def put(name,lines):f[name]='\n'.join(lines)+'\n'
    def detach_display(commands):
        display=[l for l in commands if ' run particle minecraft:' in l]
        active=[l for l in commands if l not in display]
        delta=[l for l in active if ' owxb_delta ' in l and 'players operation' in l]
        if len(display)!=3 or len(delta)!=2:
            raise ValueError('Review the legacy visual predicate and delta semantics')
        return active,delta+display
    for slot in primary_ids:
        logic, display=detach_display(old['node/'+slot].splitlines())
        put('node/'+slot,logic)
        put('display/'+slot,display)
        post=[l.replace(f':node/{slot}',f':display/{slot}') for l in tick if l.endswith(f':node/{slot}')]
        if len(post)!=1:
            raise ValueError('Expected one legacy render footprint per face')
        displays.extend(post)
    for alias in aliases:
        name=alias['id']
        slot=SUGGESTED_POOLS[name]
        k=primary_ids.index(slot)
        clone=build(base[:k]+[dict(alias,id=slot)]+base[k+1:])
        def qualify(line,physical):
            for cmd in physical:
                line=line.replace(f':{cmd}/{slot}',f':{cmd}/{name}')
            return line.replace(f'owxb.{slot}',f'owxb.{name}')
        for key in ('ore','empty_or_existing','place','hit'):
            raw=clone[f'{key}/{slot}'].splitlines()
            # Hit may enter only the original shared commit, after physically
            # verifying the exact alias; do not rewrite release/harvest.
            guards=([f'execute unless {ALIAS_GATE} run return 0'] if key=='hit' else [])
            put(key+'/'+name,guards+[qualify(l,('ore','empty_or_existing')) for l in raw])
        logic, display=detach_display(clone['node/'+slot].splitlines())
        put('node/'+name,[qualify(l,('hit',)) for l in logic])
        put('display/'+name,display)
        physical=[l for l in clone['tick'].splitlines() if f'owxb.{slot}' in l]
        if len(physical)!=3:
            raise ValueError('Expected exactly one set of native marker commands')
        candidates.extend(l.replace('execute in minecraft:overworld ',
                                    f'execute if {ALIAS_GATE} in minecraft:overworld ',1)
                          for l in (qualify(l,('ore','node')) for l in physical))
        displays.append(candidates[-1].replace(f':node/{name}',f':display/{name}'))
        candidates.insert(-3,f'execute unless {ALIAS_GATE} in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxb.{name}]')
    put('tick',[f'execute unless {LEGACY_ON} run scoreboard players set #armed {ALIAS_CTL} 0']+tick+candidates+displays)
    f['load']+=(f'scoreboard objectives add {ALIAS_CTL} dummy\nscoreboard players set #armed {ALIAS_CTL} 0\n')
    f['operator/disarm']=(f'scoreboard players set #armed {ALIAS_CTL} 0\n'+f['operator/disarm'])
    put('operator/arm_aliases',[
        'execute unless dimension minecraft:overworld run return 0',
        f'execute unless {LEGACY_ON} run return 0',
        *(f'execute unless function {NS}:ore/{a["id"]} run return 0' for a in aliases),
        f'scoreboard players set #armed {ALIAS_CTL} 1','return 1',
    ])
    put('operator/disarm_aliases',[
        f'scoreboard players set #armed {ALIAS_CTL} 0',
        *(f'execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxb.{a["id"]}]' for a in aliases),
        'return 1',
    ])
    # Do not clear shared claims or cooldowns on alias disarm/re-arm.
    put('operator/place_alias_hosts',[
        'execute unless dimension minecraft:overworld run return 0',
        'execute if entity @a run return 0',
        f'execute if {LEGACY_ON} run return 0',
        f'execute if {ALIAS_GATE} run return 0',
        *(f'execute unless function {NS}:empty_or_existing/{a["id"]} run return 0' for a in aliases),
        *(f'function {NS}:place/{a["id"]}' for a in aliases),
        *(f'execute unless function {NS}:ore/{a["id"]} run return 0' for a in aliases),
        'return 1',
    ])
    return f


def write(out,base,aliases,survey_sha=SURVEY_SHA):
    if survey_sha not in SURVEY_PINS.values(): raise ValueError('Only the exact reviewed survey digest may be emitted')
    commands=replacement(base['nodes'],aliases)
    def emit(z,name,content):
        z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(out,'x') as z:
        emit(z,'pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Blackglass alias replacement candidate (OFF)'}}))
        for tag in ('load','tick'):
            emit(z,f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for name,cmd in sorted(commands.items()):
            emit(z,f'data/{NS}/function/{name}.mcfunction',cmd)
        emit(z,'origins-canonical-blackglass-evidence.json',json.dumps(base,sort_keys=True))
        emit(z,'origins-blackglass-alias-candidate.json',json.dumps({
            'replace_existing_pack_never_coinstall':True,'auto_enabled':False,'physical_faces':5,
            'productive_slots':3,'shared_pools':SUGGESTED_POOLS,'original_proof_sha256':BASE_PROOF_SHA,
            'alternate_survey_sha256':survey_sha,'server_tested':False,'client_tested':False,
        },sort_keys=True))
    return sha256(out.read_bytes()).hexdigest()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('--evidence-root',type=Path,required=True)
    p.add_argument('--reviewed-survey',type=Path,required=True)
    a=p.parse_args()
    print(write(a.out,*proven(a.evidence_root,a.reviewed_survey)))
