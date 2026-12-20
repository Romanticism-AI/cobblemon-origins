"""Bounded global Artisan practice for a paid Stillwing Repair Kit (OFF)."""
import argparse
from hashlib import sha256
from pathlib import Path
import re

from stormfern_usable_repair_reserve import WORKSHOP, P, bundle, js, need, read

KIT = '59187fbabb8af8c7012d6f02ea6f8520b913428d2acc8daf83b46b595c3ff458'
WORKSHOPS = frozenset((WORKSHOP,
    '75cd0c64644de79fa84bc9fe9487f9ef519c34d93f49b495dafe6790ad1eb016',
    '0bbf0a2a541402c0afaac0c59475fd75c6f8d330fd12d5c4add6ee98fb5d77d1'))
NS = 'origins_canonical_repair_kit'
K = 'data/'+NS+'/function/'
ONCE = 'owka_first'
PULSE = 'owka_paid'
CURVE = (0,16,40,80,132,196,272,360,460,576)
XP = 6


def build(kit,workshop):
    files = read(kit,KIT)
    peer_sha = sha256(workshop).hexdigest()
    need(peer_sha in WORKSHOPS,'unrecognized Workshop contract')
    peer = read(workshop,peer_sha)
    derive = peer[P+'craft_profession/derive/art.mcfunction']
    need(tuple(int(n) for n in re.findall(rb'owcpx_art_xp matches (\d+)\.\.',derive))==CURVE[1:],
         'global Artisan curve changed')
    commit = peer[P+'craft_profession/commit/art.mcfunction']
    need(b'owcpx_art_xp += @s owcpx_gain' in commit and b'owcpx_art_xp 576' in commit,
         'global Artisan commit changed')
    k = K+'craft.mcfunction'
    craft = files[k].decode().splitlines()
    checked = 'execute unless score @s owxk_paid matches 2 run return run function '+NS+':rollback'
    need(craft.count(checked)==1 and len(craft)==craft.index(checked)+2
         and craft[0]=='execute unless function '+NS+':court run return 0',
         'authorized full paid craft boundary changed')
    for num in range(1,7):
        need('run function '+NS+f':debit/{num}' in '\n'.join(craft),'payment pair missing')
        debit = files[K+f'debit/{num}.mcfunction']
        need(b'scoreboard players set @s owxk_paid 0' in debit and debit.count(b'owxk_paid += @s owxk_take') in (1,2),
             'payment must derive fresh consumption')
    for num in range(1,37):
        slot = files[K+f'place/{num}.mcfunction']
        need(b'owxk_ok run item replace entity @s ' in slot and b'max_stack_size=1] 1' in slot
             and f'owxk_ok matches 1 run scoreboard players set @s owxk_slot {num}\n'.encode() in slot,
             'one exact output slot must already have been proved')
    award = K+'artisan/award.mcfunction'
    need(award not in files and not any(x.encode() in files[K+'load.mcfunction'] for x in (ONCE,PULSE)),
         'kit practice storage collision')
    files[K+'load.mcfunction'] += ('scoreboard objectives add '+ONCE+' dummy\n'
                                   'scoreboard objectives add '+PULSE+' dummy\n'
                                   f'scoreboard players reset * {PULSE}\n').encode()
    craft.insert(1,f'scoreboard players reset @s {PULSE}')
    craft[-1:-1] = [f'scoreboard players set @s {PULSE} 1',
                     f'function {NS}:artisan/award',
                     f'scoreboard players reset @s {PULSE}']
    files[k] = ('\n'.join(craft)+'\n').encode()
    files[award] = ('\n'.join([
        f'execute unless score @s {PULSE} matches 1 run return 0',
        f'scoreboard players reset @s {PULSE}',
        'execute unless score #armed owcpx_gate matches 1 run return 0',
        'execute unless score #articuno owxw_gate matches 1 run return 0',
        'execute unless score #articuno owrp_gate matches 1 run return 0',
        'execute unless score @s owxw_r1 matches 4 run return 0',
        'execute unless entity @s[nbt={OnGround:1b,DeathTime:0s}] run return 0',
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        f'execute unless function {NS}:court run return 0',
        'execute unless score @s owxk_slot matches 1..36 run return 0',
        'execute unless score @s owxk_paid matches 2 run return 0',
        f'scoreboard players add @s {ONCE} 0',
        f'execute unless score @s {ONCE} matches 0..1 run return 0',
        'scoreboard players add @s owcpx_art_xp 0',
        'execute unless score @s owcpx_art_xp matches 0..576 run return 0',
        f'scoreboard players set @s owcpx_gain {XP}',
        f'execute if score @s {ONCE} matches 0 run scoreboard players add @s owcpx_gain {XP}',
        f'scoreboard players set @s {ONCE} 1',
        'return run function origins_professions:craft_profession/commit/art',
    ])+'\n').encode()
    files[K+'menu.mcfunction'] += (
        'execute if score #armed owcpx_gate matches 1 if score #articuno owrp_gate matches 1 '
        'if score #articuno owxw_gate matches 1 if score @s owxw_r1 matches 4 run tellraw @s '
        '{"text":"Craft while standing on the bench floor: 6 Artisan XP per paid kit, 12 on your first. '
        'Applying a kit does not award XP."}\n'
    ).encode()
    files['origins-stillwing-kit-artisan.json']=js({
        'schema':'origins/stillwing-kit-artisan/1','active':False,
        'sourceKitSha256':KIT,'workshopPeerSha256':peer_sha,'paidFrostpineEach':2,
        'priorServiceCompleted':True,'globalArtisanXp':XP,'firstPaidBonus':XP,
        'unchangedMaterialRepairAndGrade':True,'unchangedLocalMastery':True})
    return bundle(files)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('kit','workshop','out'):ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();raw=build(a.kit.read_bytes(),a.workshop.read_bytes())
    with a.out.open('xb') as fp:fp.write(raw)
    print(sha256(raw).hexdigest(),a.out)


if __name__=='__main__':main()
