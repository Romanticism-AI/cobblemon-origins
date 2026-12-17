"""Private F007 equipment preview & bounded use. No item/Bond/affinity issuance."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

N='origins_canonical_rift_ring'
G='owrg_gate'; T='owrg_blink'; CD='owrg_cd'; RESULT='owrg_move'
BOND='origins.native.abra_psychic_bond'
CARRIER='amethyst_shard'; MODEL=427007
ITEM='minecraft:'+CARRIER+'[custom_model_data='+str(MODEL)+',max_stack_size=1,' \
     'custom_data={origins_gear:{family:"F007",id:"rift_ring",rev:1b}}]'
COURT=(-1176,116,-502)
COOLDOWN=500
FLOOR=('polished_andesite','polished_tuff','andesite')
CORNERS=((-0.31,-0.31),(-0.31,0.31),(0.31,-0.31),(0.31,0.31))

def approved(catalog):
    raw=catalog.read_bytes()
    doc=json.loads(raw)
    a=[s for s in doc['registry'] if s['id']=='F007']
    if (len(a)!=1 or {k:a[0].get(k) for k in ('species','types','realms','class','approval')}
            !={'species':'Abra','types':['Psychic'],'realms':['Articuno'],'class':'Mage','approval':'user_approved'}
            or not any(s.startswith('F007:') and 'Rift Ring / Blink' in s and '4 bloques, 25 s, sin invulnerabilidad' in s
                       for s in doc['approvedNotes'])):
        raise ValueError('Need exact reviewed F007 identity and Blink rule')
    return sha256(raw).hexdigest()

def build(catalog):
    reviewed=approved(catalog)
    files={}
    def put(k,v):files[k]=v+'\n'
    def js(k,v):put(k,json.dumps(v,ensure_ascii=False,sort_keys=True))
    def fn(k,*lines):put(f'data/{N}/function/{k}.mcfunction','\n'.join(lines))
    def call(k):return f'function {N}:{k}'
    def need(q):return f'execute unless {q} run return 0'
    def say(msg):return 'tellraw @s '+json.dumps({'text':msg},ensure_ascii=False)
    x,y,z=COURT
    gates=[need('score #armed owca_gate matches 1'),need('score #armed owpa_gate matches 1')]
    active=[need(f'score #armed {G} matches 1'),*gates]
    profile='scores={owz_realm=1,owpa_home=1,owzp_class=4,owzp_lv=2..10,owz_entry_safe=..0}'
    actor='type=minecraft:player,gamemode=adventure'
    life='nbt={OnGround:1b,DeathTime:0s}'
    position=f'x={x+.5},y={y},z={z+.5},distance=..4'
    pad='function origins_canonical_arrival:pad/articuno'
    offhand='items entity @s weapon.offhand '+ITEM
    floor=f'#{N}:landing'
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS · F007 Rift Ring private rehearsal (OFF)'}})
    for k in ('load','tick'):js(f'data/minecraft/tags/function/{k}.json',{'values':[f'{N}:{k}']})
    js('data/origins_canonical_class/tags/function/profile_details.json',
       {'replace':False,'values':[f'{N}:profile/requirements']})
    js(f'data/{N}/tags/block/landing.json',{'replace':False,'values':['minecraft:'+p for p in FLOOR]})
    js('origins-rift-ring.json',dict(name='Rift Ring',family='F007',slot='Ring',projection='offhand_private_trial',
        catalog_sha256=reviewed,signature_model_id=MODEL,blink_blocks=4,active_ticks_cooldown=COOLDOWN,
        invulnerability=False,armed_on_load=False,native_bond_provider_included=False,
        gear_issuance_included=False,player_tested=False,
        profile_requirements_read_only=True))
    fn('load',*(f'scoreboard objectives add {k} dummy' for k in (G,CD,RESULT)),
       f'scoreboard objectives add {T} trigger',f'scoreboard players set #armed {G} 0',
       f'scoreboard players reset * {T}')
    fn('operator/arm',*gates,need('function origins_canonical_arrival:pad/articuno'),
       f'scoreboard players set #armed {G} 1','return 1')
    fn('operator/disarm',f'scoreboard players set #armed {G} 0',f'scoreboard players reset * {T}','return 1')
    fn('scope',*active,need('dimension minecraft:overworld'),
       need(f'entity @s[{actor},tag={BOND},{life},{profile},{position}]'),
       need(pad),need(offhand),'return 1')
    # The class status hook uses existing player-triggered court eligibility.
    # Report only gaps, and never grant the proof or object being diagnosed.
    fn('profile/requirements',*active,need('dimension minecraft:overworld'),
       need(f'entity @s[{actor},{life},{profile},{position}]'),need(pad),
       say('Rift Ring · Blink requirements (private trial).'),
       f'execute unless entity @s[tag={BOND}] run '+say('Verified native Psychic Abra Bond evidence is missing.'),
       f'execute unless {offhand} run '+say('No verified Rift Ring is equipped in the offhand.'),
       say('This trial has no way to acquire the ring and does not add Ring inventory slots.'),
       f'execute if function {N}:scope run '+say('Requirements met. Position and recovery are checked on use.'),
       'return 1')
    fn('tick',*active,
       f'scoreboard players remove @a[scores={{{CD}=1..}}] {CD} 1',
       f'execute as @a[gamemode=adventure,scores={{owz_realm=1,owzp_class=4}}] at @s run '+call('interface'),
       f'scoreboard players reset @a[gamemode=!adventure] {T}')
    fn('interface',
       f'execute if score @s {T} matches 1 run '+call('request'),
       f'execute unless score @s {T} matches 0 run scoreboard players set @s {T} 0',
       f'execute if function {N}:scope run scoreboard players enable @s {T}')
    fn('request',f'scoreboard players set @s {T} 0',need(f'function {N}:scope'),
       f'execute if score @s {CD} matches 1.. run return run '+say('Blink is still recovering.'),
       f'execute rotated ~ 0 unless function {N}:path run return run '+say('The four-block Blink path or landing is blocked.'),
       f'scoreboard players set @s {RESULT} 0',
       f'execute rotated ~ 0 positioned ^ ^ ^4 store success score @s {RESULT} run teleport @s ~ ~ ~',
       need(f'score @s {RESULT} matches 1'),f'scoreboard players set @s {CD} {COOLDOWN}',
       say('Rift Ring · Blink'),'return 1')
    samples=[f'execute positioned ^ ^ ^{i/4:g} unless function {N}:body run return 0' for i in range(17)]
    fn('path',*samples,f'execute positioned ^ ^ ^4 unless function {N}:landing run return 0','return 1')
    fn('body',need('function '+N+':clear_column'),
       *(f'execute positioned ~{u:g} ~ ~{v:g} unless function {N}:clear_column run return 0' for u,v in CORNERS),'return 1')
    fn('clear_column',need('loaded ~ ~ ~'),need('block ~ ~ ~ minecraft:air'),need('block ~ ~1 ~ minecraft:air'),need('block ~ ~1.7 ~ minecraft:air'),'return 1')
    fn('landing',need(f'block ~ ~-0.1 ~ {floor}'),
       *(f'execute positioned ~{u:g} ~ ~{v:g} unless block ~ ~-0.1 ~ {floor} run return 0' for u,v in CORNERS),'return 1')
    return files

def write(catalog,path):
    with ZipFile(path,'x') as z:
        for k,v in sorted(build(catalog).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('catalog',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    write(a.catalog,a.out)
