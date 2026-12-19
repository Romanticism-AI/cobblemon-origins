"""Sealed optional private SOLO admission. Never mints party or victory evidence."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
from build_starter import SITES, load_manifest

NS='origins_solo'
STORE=NS+':ledger'
TEMP=NS+':tmp'
LIMIT=2_147_483_647
SCHEMA='origins/private-solo-admission-policy/1'
OPERATOR_SCOPE='isolated_private_solo_only'
PLAYER_SCOPE='isolated_private_solo_player_request'
SURVEY_NAMES={'moraine':'Moraine Intake','iceglass':'Iceglass Relay','whiteout':'Whiteout Roost',
              'reedglass':'Reedglass Sluice','fulgar':'Fulgar Runworks','thunderhead':'Thunderhead Array',
              'cinderline':'Cinderline Quarry','blackglass':'Blackglass Hoist','ashencrown':'Ashen Crown'}
POLICY_FIELDS={'schema','scope','policy_id','sites','bindingSha256','nonce_low','nonce_high','lease_ticks'}

def stable(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf8')

def load_reviewed_rooms(manifest):
    rooms=load_manifest(manifest)
    for room in rooms.values():
        x,y,z=room['anchors']['start']
        job_names=room['job'] if isinstance(room['job'],list) else [room['job']]
        neighborhoods={}
        for file in job_names:
            for c in json.loads((manifest.parent/file).read_text())['chunks']:
                for a,b,lo,hi,material in c['columns']:
                    px,pz=c['cx']*16+a,c['cz']*16+b
                    if abs(px-x)>1 or abs(pz-z)>1:continue
                    for h in (y-1,y,y+1):
                        if lo<=h<=hi:neighborhoods[px,h,pz]=material
        footprint=[]
        for dx,dz in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1)):
            px,pz=x+dx,z+dz
            floor=neighborhoods.get((px,y-1,pz))
            if (floor and floor not in ('air','water','lava','fire','magma_block','powder_snow')
                    and (px,y,pz) not in neighborhoods and (px,y+1,pz) not in neighborhoods):
                footprint.append((px,y,pz,floor))
            if len(footprint)==3:break
        if len(footprint)!=3 or footprint[0][:3]!=(x,y,z):
            raise ValueError('missing dry source fingerprint near entrance')
        room['entranceWitness']=footprint
    return rooms

def bind_rooms(rooms,sites):
    data={}
    for site in sites:
        spec=rooms[site]
        data[site]={'start':spec['anchors']['start'],'proof':spec['proofSha256'],
                    'jobs':spec['jobSha256'],'footprint':spec['entranceWitness'],'policy':SITES[site]}
    return hashlib.sha256(stable(data)).hexdigest()

def validate_policy(p,rooms):
    if (not isinstance(p,dict) or set(p)!=POLICY_FIELDS or p['schema']!=SCHEMA
            or p['scope'] not in (OPERATOR_SCOPE,PLAYER_SCOPE) or not isinstance(p['policy_id'],str)
            or not re.fullmatch('[a-z0-9_-]{8,48}',p['policy_id'])):
        raise ValueError('private policy format')
    sites=p['sites']
    if (not isinstance(sites,list) or not sites or any(type(x)!=str for x in sites)
            or sites!=sorted(set(sites)) or not set(sites)<=set(rooms)):
        raise ValueError('site not in approved geometry')
    low,high,lease=p['nonce_low'],p['nonce_high'],p['lease_ticks']
    if (any(type(v)!=int for v in (low,high,lease)) or not 1<=low<=high<=LIMIT or not 1<=lease<LIMIT):
        raise ValueError('signed score or lifetime outside representable range')
    if p['bindingSha256']!=bind_rooms(rooms,sites):raise ValueError('policy does not bind these reviewed entrances')
    return p

def verify_policy(p,signature,key,rooms):
    validate_policy(p,rooms)
    if len(key)<32 or not re.fullmatch('[0-9a-f]{64}',signature):raise PermissionError('operator key/signature missing')
    if not hmac.compare_digest(hmac.new(key,stable(p),hashlib.sha256).hexdigest(),signature):
        raise PermissionError('operator seal does not authenticate this policy')
    return p

def build(out,rooms,policy,*,signature=None,key=None,operator_hooks=False):
    if (signature is None)!=(key is None):raise PermissionError('incomplete operator seal')
    sealed=signature is not None
    if sealed:verify_policy(policy,signature,key,rooms)
    if operator_hooks and not sealed:raise PermissionError('operator seal required')
    sites=policy['sites']
    low,high,ttl=policy['nonce_low'],policy['nonce_high'],policy['lease_ticks']
    policy_id=policy['policy_id']
    permitted=sealed and operator_hooks
    player_request=permitted and policy.get('scope')==PLAYER_SCOPE
    def put(path,text):
        p=out/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text+'\n')
    def js(path,x):put(path,json.dumps(x,ensure_ascii=False,indent=2))
    def fn(name,text):
        prefix='return 0\n' if not permitted else ''
        put(f'data/{NS}/function/'+name+'.mcfunction',prefix+text)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS sealed private solo admission; normally inert'}})
    js('scope.json',{'policy':policy_id if permitted else None,'sourceBinding':policy['bindingSha256'],
        'sourceSites':sites,'operatorSealVerified':sealed,'loadHook':permitted,
        'armedOnLoad':False,'soloOnly':True,'public':False,'nativeVictory':False,
        'playerRequestHook':player_request})
    js('data/minecraft/tags/function/load.json',{'values':[f'{NS}:load'] if permitted else []})
    js('data/minecraft/tags/function/tick.json',{'values':[f'{NS}:player/tick'] if player_request else []})
    disarm='scoreboard players set #armed osa_state 0'
    if player_request:
        disarm+='\nscoreboard players reset * osa_enter'
    fn('load','scoreboard objectives add osa_state dummy\nscoreboard objectives add osa_health dummy'
       +('\nscoreboard objectives add osa_enter trigger' if player_request else '')
       +'\n'+disarm)
    ident=f'{{policy:"{policy_id}",floor:{low},ceiling:{high},lease:{ttl}}}'
    fn('operator/bootstrap',f'''execute if data storage {STORE} lease run return 0
execute if score #high osa_state matches -2147483648.. run return 0
data modify storage {STORE} lease set value {ident}
scoreboard players set #high osa_state {low-1}
execute store result storage {STORE} lease.high int 1 run scoreboard players get #high osa_state''')
    def sync():
        return f'''execute unless data storage {STORE} lease.high run return 0
scoreboard players set #mirror osa_state -1
execute store result score #mirror osa_state run data get storage {STORE} lease.high
execute unless data storage {STORE} lease{ident} run return 0
execute unless score #high osa_state = #mirror osa_state run return 0
execute unless score #high osa_state matches {low-1}..{high} run return 0'''
    fn('operator/arm',sync()+'''\nexecute unless score #armed owca_gate matches 1 run return 0
execute unless score #geometry ocs_ctl matches 1 run return 0
execute unless score #armed ocs_ctl matches 1 run return 0
scoreboard players set #armed osa_state 1''')
    fn('operator/disarm',disarm)
    if player_request:
        # The unprivileged input contains no realm, level, room, player or nonce argument.
        fn('player/tick',f'''execute unless score #armed osa_state matches 1 run return 0
execute as @a[scores={{osa_enter=1}}] run function {NS}:player/request
execute as @a[scores={{osa_enter=..-1}}] run scoreboard players reset @s osa_enter
execute as @a[scores={{osa_enter=2..}}] run scoreboard players reset @s osa_enter
scoreboard players enable @a[gamemode=adventure] osa_enter
execute as @a[gamemode=adventure] at @s if function {NS}:player/eligible run function {NS}:player/hint''')
        fn('player/eligible','''execute unless score #armed owca_gate matches 1 run return 0
execute unless score #armed owpa_gate matches 1 run return 0
execute unless score @s owpa_home = @s owz_realm run return 0
execute unless entity @s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s,OnGround:1b},scores={owzp_class=1..6,owz_entry_safe=0,owca_death=0}] run return 0
execute unless function origins_canonical_class:eligible/starter_slot_1 run return 0
execute if score @s ocs_nonce matches 1.. run return 0
execute if score @s ocs_stage matches 0..4 run return 0
return 1''')
        fn('player/request',f'''execute unless score @s osa_enter matches 1 run return 0
scoreboard players reset @s osa_enter
execute at @s if function {NS}:player/eligible if function {NS}:operator/admit run return run function {NS}:player/admitted
tellraw @s {{"text":"Dungeon survey unavailable. Stand on the reviewed local entrance, finish arrival, and meet its level requirement. An active ticket or closed private session also blocks entry.","color":"yellow"}}''')
        fn('player/admitted', 'tellraw @s {"text":"Dungeon survey admitted. Follow the marked stations; this is not a boss clear.","color":"green"}\n'
           'function origins_starter:prompt/current')
    # The optional sealed player trigger delegates to this same private issuer.
    eligible='if score #armed osa_state matches 1 if score #armed ocs_ctl matches 1 if score #geometry ocs_ctl matches 1 if score #armed owca_gate matches 1'
    lines=[
        'execute unless score #armed osa_state matches 1 run return 0',
        'execute unless entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b},scores={owz_entry_safe=..0,owzp_lv=1..10}] run return 0',
        'execute if score @s ocs_nonce matches 1.. run return 0',
        'execute if score @s ocs_stage matches 0..4 run return 0',
        'scoreboard players set @s osa_health 0',
        'execute store result score @s osa_health run data get entity @s Health 100',
        'execute unless score @s osa_health matches 1.. run return 0',
        'execute store result score #now osa_state run time query gametime',
        f'execute unless score #now osa_state matches 0..{LIMIT-ttl} run return 0',
        'execute unless score #now osa_state = #now ocs_clock run return 0',
    ]
    if player_request:
        # Tick tags are merged in pack order; the room controller can run after this hook.
        # Require its clock to be this tick or the previous tick, never a stale controller.
        lines[-1:]=[
            'scoreboard players operation #previous osa_state = #now osa_state',
            'scoreboard players remove #previous osa_state 1',
            'execute unless score #now osa_state = #now ocs_clock unless score #previous osa_state = #now ocs_clock run return 0']
    precheck='\n'.join(lines)
    hints=[]
    for name in sites:
        room=rooms[name];x,y,z=room['anchors']['start'];code,realm,lv=SITES[name]
        def fingerprint(a,b,c,raw):
            material=raw if ':' in raw else 'minecraft:'+raw
            return f'if block {a} {b-1} {c} {material} if block {a} {b} {c} minecraft:air if block {a} {b+1} {c} minecraft:air'
        witness=' '.join(fingerprint(*v) for v in room['entranceWitness'])
        zone=f'at @s if dimension minecraft:overworld positioned {x+.5} {y} {z+.5} {eligible} if score #room_{name} ocs_ctl matches 1 {witness} if entity @s[distance=..0.8,scores={{owz_realm={realm},owzp_lv={lv}..10}}]'
        lines.append(f'execute {zone} run return run function {NS}:issue/{name}')
        if player_request:
            tag=f'osa.hint.{name}'
            hints.append(f'execute {zone} unless entity @s[tag={tag}] run return run function {NS}:player/hint/{name}')
            text=json.dumps([{'text':f'{SURVEY_NAMES[name]} · Level {lv} solo survey. No boss credit. '},
                             {'text':'[Request entry]','color':'gold','underlined':True,
                              'clickEvent':{'action':'run_command','value':'/trigger osa_enter set 1'}}])
            fn(f'player/hint/{name}',f'tellraw @s {text}\ntag @s add {tag}\nreturn 1')
        fn('issue/'+name,precheck+f'\nscoreboard players set #permit osa_state 0\nexecute {zone} run function {NS}:permit\nexecute unless score #permit osa_state matches 1 run return 0\n'+sync()+f'''\nexecute unless score #high osa_state matches ..{high-1} run return 0
scoreboard players add #high osa_state 1
execute store result storage {STORE} lease.high int 1 run scoreboard players get #high osa_state
{sync()}
execute if score @s ocs_seen >= #high osa_state run return 0
execute store result storage {TEMP} nonce int 1 run scoreboard players get #high osa_state
scoreboard players set #unused osa_state 1
function {NS}:macro/collision with storage {TEMP}
execute unless score #unused osa_state matches 1 run return 0
scoreboard players operation @s ocs_nonce = #high osa_state
scoreboard players operation @s ocs_group = #high osa_state
scoreboard players set @s ocs_role 1
scoreboard players set @s ocs_size 1
scoreboard players set @s ocs_site {code}
scoreboard players operation @s ocs_level = @s owzp_lv
scoreboard players operation @s ocs_exp = #now osa_state
scoreboard players add @s ocs_exp {ttl}
function origins_starter:authority/admit
execute unless score @s ocs_stage matches 0 run return run function {NS}:reject
execute unless score @s ocs_seen = #high osa_state run return run function {NS}:reject
return 1''')
    if player_request:
        fn('player/hint','\n'.join((*hints,'return 0')))
    lines.append('return 0')
    fn('operator/admit','\n'.join(lines))
    fn('permit','scoreboard players set #permit osa_state 1')
    fn('macro/collision','$execute if score #r$(nonce) ocs_live matches -2147483648.. run scoreboard players set #unused osa_state 0')
    fn('reject','\n'.join([*(f'scoreboard players reset @s ocs_{k}' for k in ('nonce','group','site','role','size','level','exp')),
                          'return 0']))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('placements',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--policy',type=Path);p.add_argument('--seal',type=Path);p.add_argument('--key-file',type=Path)
    p.add_argument('--operator-hooks',action='store_true')
    a=p.parse_args();rooms=load_reviewed_rooms(a.placements)
    if any((a.policy,a.seal,a.key_file,a.operator_hooks)):
        if not all((a.policy,a.seal,a.key_file)):p.error('require separate policy, seal and operator key')
        policy=json.loads(a.policy.read_text())
        build(a.output,rooms,policy,signature=a.seal.read_text().strip(),key=a.key_file.read_bytes(),operator_hooks=a.operator_hooks)
    else:
        sites=sorted(rooms)
        # A syntax fixture disabled at every method. Numeric values are not policy defaults.
        build(a.output,rooms,{'policy_id':'inertfixture','sites':sites,'bindingSha256':bind_rooms(rooms,sites),
                            'nonce_low':1,'nonce_high':2,'lease_ticks':1})
