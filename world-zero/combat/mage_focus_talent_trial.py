"""Two aimed Mage trade-offs, private and OFF on the exact existing Frostpine drill."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from canonical_drills import DRILLS, NS, build, verify

GATE='owmft_gate'
PICK='owmft_pick'
ROOT=f'data/{NS}/function/'
BRANCHES={
    'A':{'name':'Long Focus','choice':1,'power':2,'steps':22,'recovery':180},
    'B':{'name':'Condensed Pulse','choice':2,'power':5,'steps':13,'recovery':180},
}


def candidate(proof, job):
    digest=sha256(proof.read_bytes()).hexdigest()
    source=build(verify(proof,job),digest)
    _,_,cool,power,range_,minimum,_=next(row for row in DRILLS if row[0]==4)
    if (cool,power,range_,minimum)!=(180,3,17,0):
        raise ValueError('canonical Mage drill changed; private scope requires review')
    files=source.copy()

    def name(key):return ROOT+key+'.mcfunction'
    def fn(key,*lines):files[name(key)]='\n'.join(lines)+'\n'
    def need(rule):return 'execute unless '+rule+' run return 0'
    def call(key):return 'function '+NS+':'+key
    def change(key, old, new):
        path=name(key)
        if files[path].count(old)!=1:
            raise ValueError('unreviewed drill syntax: '+key)
        files[path]=files[path].replace(old,new,1)

    files[name('load')]+=(f'scoreboard objectives add {GATE} dummy\n'
                         f'scoreboard objectives add {PICK} dummy\n'
                         f'scoreboard players set #armed {GATE} 0\n'
                         f'scoreboard players reset * {PICK}\n')
    change('operator/disarm','scoreboard players set #armed owad_gate 0',
           f'scoreboard players set #armed {GATE} 0\nscoreboard players reset * {PICK}\n'
           'scoreboard players set #armed owad_gate 0')
    fn('mage_focus/arm',need('score #armed owad_gate matches 1'),
       need('score #baked owad_gate matches 1'),need(call('geometry/witness')),
       need('score #talents owtal_gate matches 1'),
       f'scoreboard players set #armed {GATE} 1','return 1')
    fn('mage_focus/disarm',f'scoreboard players set #armed {GATE} 0',
       f'scoreboard players reset * {PICK}','return 1')
    fn('mage_focus/eligible',need(f'score #armed {GATE} matches 1'),
       need('score #baked owad_gate matches 1'),need(call('session')),
       need('score @s owzp_class matches 4'),need('score @s owzp_lv matches 2..10'),
       need('function origins_canonical_talents:eligible'),'return 1')
    fn('mage_focus/choose',f'scoreboard players set @s {PICK} 0',need(call('bound_cast')),
       need(call('mage_focus/eligible')),
       f'execute if score @s owzp_t2 matches 1..2 run scoreboard players operation @s {PICK} = @s owzp_t2')
    shot='execute anchored eyes positioned ^ ^ ^0.5 anchored feet run '+call('trace')
    modifiers=[
        f'execute if score @s {PICK} matches {v["choice"]} run scoreboard players set @s owad_{key} {v[key]}'
        for v in BRANCHES.values() for key in ('power','steps')
    ]
    change('role/4',shot,'\n'.join([call('mage_focus/choose'),*modifiers,shot,
        f'scoreboard players set @s {PICK} 0',
        'scoreboard players set @s owad_power 3','scoreboard players set @s owad_steps 0']))
    # One additional, equally bound damage rule. Reuse the exact normal dummy selector,
    # then recheck Mage and B. The inherited trace and fixed-target guards remain first.
    stock=[line for line in source[name('impact')].splitlines() if 'owad_power matches 3 ' in line]
    if len(stock)!=1 or 'owad.frostpine_dummy' not in stock[0] or 'minecraft:husk' not in stock[0]:
        raise ValueError('reviewed target binding unavailable')
    old=stock[0]
    harder=old.replace('owad_power matches 3 ',
        f'owad_power matches 5 if score @s {PICK} matches 2 if score @s owzp_class matches 4 ',1
    ).replace(' 3 minecraft:player_attack by @s',' 5 minecraft:player_attack by @s',1)
    if ' 5 minecraft:player_attack by @s' not in harder:raise ValueError('review target impact')
    change('impact',old,old+'\n'+harder)
    status='tellraw @s ["Remaining cooldown (ticks): ",'
    txt=json.dumps({'text':'Private Mage trial: A extends the ray at lower power. B shortens it for a stronger hit.',
                    'color':'aqua'})
    change('status',status,f'execute if {call("mage_focus/eligible")} run tellraw @s {txt}\n'+status)
    files['origins-mage-focus-talent-trial.json']=json.dumps({
        'private_only':True,'replaces_existing_drills':True,'default_armed':False,
        'authored_Frostpine_proof_sha256':digest,'canonical_balance_approved':False,
        'native_player_tested':False,'target_unchanged':True,'writes_xp_or_points_or_bond':False,
        'ray_step_blocks':.5,'base':{'power':3,'steps':18,'recovery':180},
        'branches':BRANCHES,
    },sort_keys=True)+'\n'
    return files


def export(out,proof,job):
    files=candidate(proof,job)
    with ZipFile(out,'x') as pack:
        for path,data in sorted(files.items()):
            pack.writestr(ZipInfo(path,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('proof','job','out'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    export(a.out,a.proof,a.job)
