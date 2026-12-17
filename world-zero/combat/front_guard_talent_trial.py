"""Optional Warrior branch effects in the exact private baked drill; no default change."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

from canonical_drills import NS, build as base, verify

GATE='owgt_gate'
CHOICE='owgt_pick'
ACTIVE=f'score #armed {GATE} matches 1'
BAKED='score #baked owad_gate matches 1'
TALENT='function origins_canonical_talents:eligible'
BRANCHES={'A':'Braced Guard','B':'Ready Guard'}


def candidate(proof,job):
    digest=sha256(proof.read_bytes()).hexdigest()
    files=base(verify(proof,job),digest)
    k=f'data/{NS}/function/'
    def fn(path,*body):
        files[k+path+'.mcfunction']='\n'.join(body)+'\n'
    def call(p):
        return f'function {NS}:{p}'
    def need(v):
        return 'execute unless '+v+' run return 0'
    def say(label):
        return 'tellraw @s '+json.dumps({'text':label,'color':'yellow'})
    def inject(path,before,after):
        name=k+path+'.mcfunction'
        if files[name].count(before)!=1:
            raise ValueError('Review exact base drill before changing this candidate: '+path)
        files[name]=files[name].replace(before,after,1)
    # Keep the normal game variant byte-exact by exporting a different ZIP.
    # This replacement cannot coexist with the base pack of the same namespace.
    files[k+'load.mcfunction']+=(
        f'scoreboard objectives add {GATE} dummy\nscoreboard objectives add {CHOICE} dummy\n'
        f'scoreboard players set #armed {GATE} 0\nscoreboard players reset * {CHOICE}\n')
    inject('operator/disarm','scoreboard players set #armed owad_gate 0',
           f'scoreboard players set #armed {GATE} 0\nscoreboard players set #armed owad_gate 0')
    fn('talent/arm',need(BAKED),need('score #armed owad_gate matches 1'),
       need('score #talents owtal_gate matches 1'),need(call('geometry/witness')),
       f'scoreboard players set #armed {GATE} 1','return 1')
    fn('talent/disarm',f'scoreboard players set #armed {GATE} 0',
       f'scoreboard players reset * {CHOICE}','return 1')
    fn('talent/eligible',need(ACTIVE),need(BAKED),need(call('session')),
       need('score @s owzp_class matches 1'),need('score @s owzp_lv matches 2..10'),need(TALENT),'return 1')
    fn('talent/choose',f'scoreboard players set @s {CHOICE} 0',need(call('bound_cast')),
       need(call('talent/eligible')),
       f'execute if score @s owzp_t2 matches 1..2 run scoreboard players operation @s {CHOICE} = @s owzp_t2')
    impact='execute store success score @s owad_valid run effect give @s minecraft:resistance 2 0 true'
    replacement='\n'.join([
        call('talent/choose'),
        f'execute unless score @s {CHOICE} matches 1 store success score @s owad_valid run effect give @s minecraft:resistance 2 0 true',
        f'execute if score @s {CHOICE} matches 1 store success score @s owad_valid run effect give @s minecraft:resistance 3 0 true',
        f'execute if score @s {CHOICE} matches 2 if score @s owad_valid matches 1 run scoreboard players set @s owad_cool 160',
        f'scoreboard players set @s {CHOICE} 0',
    ])
    inject('role/1',impact,replacement)
    status='tellraw @s ["Remaining cooldown (ticks): ",'
    inject('status',status,
           f'execute if {call("talent/eligible")} run '+say(
               'Private trial: Level 2 A holds Resistance I for 3s; B recovers 1s sooner after successful guard.')+'\n'+status)
    files['origins-front-guard-talent-trial.json']=json.dumps({
        'replace_existing_pack_never_coinstall':True,'private_only':True,'armed_on_load':False,
        'proof_sha256':digest,'node':2,'base_guard_ticks':40,'base_cooldown_ticks':180,
        'opposing_candidates':{'A':{'name':BRANCHES['A'],'guard_ticks':60,'cooldown_ticks':180},
                               'B':{'name':BRANCHES['B'],'guard_ticks':40,'cooldown_ticks':160}},
        'touches_points_xp_or_bond':False,'native_player_tested':False,
        'canonical_balance_approved':False,
    },sort_keys=True)+'\n'
    return files


def write(out,proof,job):
    files=candidate(proof,job)
    with ZipFile(out,'x') as z:
        for name,content in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,compress_type=ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('proof','job','out'):
        cli.add_argument('--'+name,type=Path,required=True)
    args=cli.parse_args()
    write(args.out,args.proof,args.job)
