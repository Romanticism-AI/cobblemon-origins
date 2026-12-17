"""Bind approved workshop recipes to the three canonical courts, private test only."""
from argparse import ArgumentParser
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from canonical_arrival import inputs
import profession_chains as recipes


def build(data,realms):
    stations={realm:tuple(p['anchor']) for realm,p in realms.items()}
    files=recipes.build(data,stations,canonical_mastery=True)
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
