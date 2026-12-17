"""Bind approved workshop recipes to the three canonical courts, private test only."""
from argparse import ArgumentParser
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from canonical_arrival import inputs
import profession_chains as recipes


def protect_zapdos_repair(data,files):
    recipes_by_id={rec['id']:rec for rec in data['recipes']}
    wrap=recipes_by_id['stormfern_wrap']
    poultice=recipes_by_id['reedlock_poultice']
    if (wrap['inputs']!={'stormfern_fiber':2} or wrap['output']!='stormfern_wrap'
            or poultice['inputs']!={'stormfern_wrap':1,'stormfern_fiber':1}):
        raise ValueError('Review the genuine Stormfern repair reserve if recipe inputs change')
    # A completed Stormfern node gives one Fiber for three uses. Q1 is open
    # and accepts every authentic grade. Count zero-use clear queries only.
    # Preflight has already proven the exact one-Wrap / one-Fiber debit, so
    # it is immaterial which qualifying grade the order will consume: all
    # remaining Wrap grades are usable at 0 uses and all Fiber grades feed Q1.
    fn=recipes.N+':safety/stormfern_reserve'
    f=[
        'execute unless entity @s[tag=owrh.issued2] run return 1',
        'execute unless score @s owrh_uses2 matches 0..12 run return 1',
    ]
    for ingredient,objective in (('stormfern_wrap','owrp_reserve'),('stormfern_fiber','owrp_nextfiber')):
        f.append(f'scoreboard players set @s {objective} -1')
        for q in (1,2,3):
            selector=recipes.canonical_pred(data,ingredient,q)
            f.extend((
                'scoreboard players set @s owrp_grade 0',
                f'execute store result score @s owrp_grade run clear @s {selector} 0',
                f'scoreboard players operation @s {objective} += @s owrp_grade',
            ))
        if ingredient=='stormfern_wrap':
            f.append('execute if score @s owrp_reserve matches 1.. run return 1')
    f.extend((
        'scoreboard players operation @s owrp_reserve = @s owrh_uses2',
        'scoreboard players operation @s owrp_reserve /= #cut_uses owrp_reserve',
        'scoreboard players operation @s owrp_nextfiber += @s owrp_reserve',
        'execute if score @s owrp_nextfiber matches 2.. run return 1',
        'return 0',
    ))
    files['safety/stormfern_reserve']='\n'.join(f)+'\n'
    caution=json.dumps({'text':'Keep a Stormfern Wrap for your shears, or gather enough Fiber first. Nothing spent.'})
    for q in (1,2,3):
        key=f'craft/reedlock_poultice/{q}'
        old=f'execute unless function {recipes.N}:space'
        if files[key].count(old)!=1:
            raise ValueError('Review the reserve guard against the workshop craft transaction')
        files[key]=files[key].replace(old,f'execute unless function {fn} run return run tellraw @s {caution}\n'+old)
    files['load']+=('scoreboard objectives add owrp_reserve dummy\n'
                    'scoreboard objectives add owrp_nextfiber dummy\n'
                    'scoreboard players set #cut_uses owrp_reserve 3\n')


def build(data,realms):
    stations={realm:tuple(p['anchor']) for realm,p in realms.items()}
    files=recipes.build(data,stations,canonical_mastery=True)
    if "zapdos" in realms:
        protect_zapdos_repair(data,files)
    gate='if score #build owz_state matches 2'
    text=files['tick']
    if text.count(gate)!=len(realms):
        raise ValueError('Unsupported upstream workshop dispatcher')
    lines=['execute store result score #now owrp_seen run time query gametime']
    for realm,info in realms.items():
        code=info['code']
        # Craft/menu proximity remains the recipe compiler's exact court
        # center radius. Field actions still use the existing item predicate.
        guard=['execute unless dimension minecraft:overworld run return 0']
        for x,y,z,block in info['pad']:
            guard.extend([f'execute unless loaded {x} {y} {z} run return 0',
                          f'execute unless block {x} {y} {z} minecraft:{block} run return 0',
                          f'execute unless block {x} {y+1} {z} minecraft:air run return 0',
                          f'execute unless block {x} {y+2} {z} minecraft:air run return 0'])
        guard.append('return 1')
        files['court/'+realm]='\n'.join(guard)+'\n'
        lines.append(f'execute if score #armed owca_gate matches 1 if score #{realm} owrp_gate matches 1 '
                     f'as @a[gamemode=adventure,scores={{owz_realm={code},owz_entry_safe=..0}}] at @s '
                     f'if function {recipes.N}:court/{realm} run function {recipes.N}:player/{realm}')
        # Real trigger authorization belongs to the preceding active tick,
        # not to a cached click after a disconnect or a remote return.
        player='player/'+realm
        files[player]=(f'execute if score @s owrp_input matches 1.. run function {recipes.N}:request/fresh\n'
                       +files[player]
                       +'scoreboard players operation @s owrp_seen = #now owrp_seen\n')
    files['request/fresh']='\n'.join((
        'execute unless score @s owrp_seen matches 0.. run return run scoreboard players reset @s owrp_input',
        'scoreboard players operation @s owrp_age = #now owrp_seen',
        'scoreboard players operation @s owrp_age -= @s owrp_seen',
        'execute unless score @s owrp_age matches 0..1 run scoreboard players reset @s owrp_input',
        'return 0',
    ))+'\n'
    # Unprocessed clicks must not survive a closed gate, missing room,
    # unauthorized mode/dimension or blocked physical court.
    lines.extend('scoreboard players reset @a[scores={owrp_input='+span+'}] owrp_input'
                 for span in ('1..','..-1'))
    files['tick']='\n'.join(lines)+'\n'
    # Respect the distinct live gate semantics. A restart cannot arm the
    # addon or carry over a queued craft request.
    for key in (*realms,'skinning'):
        src=f'scoreboard players add #{key} owrp_gate 0'
        dst=f'scoreboard players set #{key} owrp_gate 0'
        if files['load'].count(src)!=1:
            raise ValueError('Unsupported upstream workshop gate')
        files['load']=files['load'].replace(src,dst)
    files['load']+=('scoreboard objectives add owrp_seen dummy\n'
                    'scoreboard objectives add owrp_age dummy\n'
                    'scoreboard players reset * owrp_input\n'
                    'scoreboard players reset * owrp_seen\n')
    # No canonical authenticated hunt adapter exists for this slot yet.
    files['bridge/skinning']='return 0\n'
    return files


def write(out,realms,files):
    def member(z,name,data):
        z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(out,'x') as z:
        member(z,'pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Canonical Workshops OFF'}}))
        for name in ('load','tick'):
            member(z,f'data/minecraft/tags/function/{name}.json',json.dumps({'values':[f'{recipes.N}:{name}']}))
        for name,commands in sorted(files.items()):
            member(z,f'data/{recipes.N}/function/{name}.mcfunction',commands)
        member(z,f'data/{recipes.N}/item_modifier/consume_one.json',json.dumps(recipes.CONSUME_ONE))
        member(z,'origins-canonical-workshop-proof.json',json.dumps({
            'courts':{realm:dict(anchor=p['anchor'],source_sha256=p['source_sha256']) for realm,p in realms.items()},
            'canonical':True,'off_default':True,'new_stock_issuance':False,'client_tested':False},sort_keys=True))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--landmarks',type=Path,required=True)
    p.add_argument('--neutral',type=Path,required=True)
    args=p.parse_args()
    realms,_=inputs(args.landmarks,args.neutral)
    write(args.output,realms,build(json.loads(recipes.BASE.read_text()),realms))
