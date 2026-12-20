"""Exact-current Class-pack replacement, Guardian candidate OFF with no authority producer."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from guardian_starter_policy import SKILLS, BRANCHES

BASE='c3980ea5c25865dd9b3d270bcc2e180c6618a7a5ce9629038165f88af582d275'
CLASS='3f07d0774414b281cdfc61cced1f497a231584621e550c6f581ea1928c3e98e5'
MEMBER='datapacks/ORIGINS-Canonical-Class-OFF.zip'
NS='origins_canonical_class'
ROOT='data/'+NS+'/function/'
GUARD_FIELDS=('owg6_gate','owg6_session','owg6_seen','owg6_leave','owg6_left','owg6_now','owg6_enrolled')
FRESH=('owzp_class','owpa_home','owpa_slot1','owzc_class','owzp_lv','owzp_xp','owzp_pt',
       'owzp_t2','owzp_t4','owzp_t7','owzp_t10','owg6_enrolled')

def digest(raw):return sha256(raw).hexdigest()
def enc(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def say(text):return 'tellraw @s '+enc({'text':text})
def call(name):return f'function {NS}:{name}'
def need(cond):return f'execute unless {cond} run return 0'

def build(raw):
    if digest(raw)!=BASE:
        raise ValueError('Guardian candidate requires exact current canonical runtime')
    with ZipFile(BytesIO(raw)) as sources:
        baseline=sources.read(MEMBER)
    if digest(baseline)!=CLASS:
        raise ValueError('Guardian candidate requires exact canonical class transaction')
    with ZipFile(BytesIO(baseline)) as old:
        if len(old.namelist())!=len(set(old.namelist())):
            raise ValueError('unexpected duplicate archive member')
        out={n:old.read(n).decode() for n in old.namelist()}
    def path(n):return ROOT+n+'.mcfunction'
    def fn(n,*commands):out[path(n)]='\n'.join(commands)+'\n'
    def splice(name,needle,new):
        loc=path(name)
        if out[loc].count(needle)!=1:
            raise ValueError('review exact canonical control: '+name)
        out[loc]=out[loc].replace(needle,new)
    raw_adopt=out[path('adopt/1')].splitlines()
    rewrites={
        'execute unless score @s owpa_request matches 1 run return 0':
            'execute unless score @s owpa_request matches 6 run return 0',
        'scoreboard players set @s owzp_class 1':'scoreboard players set @s owzp_class 6',
        next(s for s in raw_adopt if s.startswith('tellraw @s {"text":"Class chosen: Warrior.')):
            'scoreboard players set @s owg6_enrolled 1\n'+say(
               'Guardian chosen. Level 1: Brace. Your combat host is not yet connected.'),
    }
    if any(raw_adopt.count(x)!=1 for x in rewrites):
        raise ValueError('canonical fresh adoption changed')
    # These scopes deliberately don't implement either an arm function or a producer for authorization.
    # The OFF pack cannot mint entitlement by filename, class score, raw trigger or legacy fixture.
    out[path('load')]+=''.join(f'scoreboard objectives add {o} dummy\n' for o in GUARD_FIELDS if o!='owg6_leave')
    out[path('load')]+='scoreboard objectives add owg6_leave minecraft.custom:minecraft.leave_game\n'
    restore=['scoreboard players set #guardian owg6_gate 0',
             'scoreboard players reset * owg6_session','scoreboard players reset * owg6_seen',
             'scoreboard players reset * owg6_left']
    out[path('load')]+='\n'.join(restore)+'\n'
    splice('operator/disarm','return 1','\n'.join(restore+['return 1']))
    fn('guardian/authority',
       need('score #guardian owg6_gate matches 1'),need(call('scope')),
       need('score @s owg6_session matches 1..'),need('score @s owg6_left = @s owg6_leave'),
       'execute store result score @s owg6_now run time query gametime',
       need('score @s owg6_seen = @s owg6_now'),'return 1')
    fn('guardian/fresh',
       need(call('court')),need(call('guardian/authority')),
       need('entity @s[nbt={OnGround:1b}]'),
       *(f'execute if score @s {field} matches ..-1 run return 0' for field in FRESH),
       *(f'execute if score @s {field} matches 1.. run return 0' for field in FRESH),'return 1')
    fn('adopt/6',need(call('guardian/fresh')),*(rewrites.get(line,line) for line in raw_adopt))
    old_dispatch=next(v for v in out[path('input')].splitlines() if v.startswith('execute if score @s owpa_request matches 6 '))
    splice('input',old_dispatch,'\n'.join((
        f'execute if score @s owpa_request matches 6 if {call("guardian/fresh")} run return run {call("adopt/6")}',
        'execute if score @s owpa_request matches 6 run return run '+say('Guardian is closed without current private authority.'))))
    old_menu=next(v for v in out[path('menu')].splitlines() if v.startswith('tellraw @s ['))
    option={'text':' [Guardian] ','color':'gold','clickEvent':{'action':'run_command','value':'/trigger owpa_pick set 6'}}
    new_menu='tellraw @s '+enc(json.loads(old_menu.removeprefix('tellraw @s '))+[option])
    splice('menu',old_menu,f'execute if {call("guardian/fresh")} run {new_menu}\n'
        f'execute unless {call("guardian/fresh")} run {old_menu}')
    fn('guardian/profile',need(call('guardian/authority')),need(call('eligible/starter_slot_1')),
       need('score @s owzp_class matches 6'),need('score @s owg6_enrolled matches 1'),'return 1')
    old_status=next(v for v in out[path('status')].splitlines() if v.startswith('execute if score @s owzp_class matches 6 '))
    splice('status',old_status,'\n'.join((
        f'execute if score @s owzp_class matches 6 if {call("guardian/profile")} run {call("guardian/book")}',
        f'execute if score @s owzp_class matches 6 unless {call("guardian/profile")} run '+say(
            'Guardian · Legacy or inactive private profile.'))))
    lines=[need(call('guardian/profile')),say('Guardian · Shield Discipline (preview; no effects applied)')]
    for slot,(name,lv,cd,_) in SKILLS.items():
        lines.append(f'execute if score @s owzp_lv matches {lv}..10 run '+say(f'Slot {slot}: {name} · base cooldown {cd/20:g}s'))
        lines.append(f'execute if score @s owzp_lv matches ..{lv-1} run '+say(f'Slot {slot}: {name} · unlock level {lv}'))
    lines.append(say('Use the canonical earned talent book at /trigger owtal_tree set 1; these are the Guardian branch previews.'))
    for level,choices in BRANCHES.items():
        for n,(title,why) in enumerate(choices,1):
            text=f'Level {level} {"AB"[n-1]}: {title}. {why}'
            lines.append(f'execute if score @s owzp_t{level} matches {n} run '+say(text+' Selected.'))
            lines.append(f'execute unless score @s owzp_t{level} matches {n} run '+say(text))
    fn('guardian/book',*lines,'return 1')
    out['origins-guardian-starter-proof.json']=enc({'base_runtime_sha256':BASE,'base_class_sha256':CLASS,
       'role_id':6,'realm_courts':['Stillwing Sanctuary','Stormlee Sanctuary','Emberwell Sanctuary'],
       'off_on_load':True,'legacy_auto_migrated':False,'authority_producer_installed':False,
       'combat_engine_hook_installed':False,'native_effects_verified':False,'replaces_class_member':MEMBER,
       'talents':BRANCHES,'skills':SKILLS})+'\n'
    return out

def pack(raw):
    data=BytesIO()
    with ZipFile(data,'w') as z:
        for name,body in sorted(build(raw).items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),body,ZIP_DEFLATED,compresslevel=9)
    return data.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--runtime',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    blob=pack(a.runtime.read_bytes())
    with a.out.open('xb') as f:f.write(blob)
    print(digest(blob))
