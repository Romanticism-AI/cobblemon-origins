"""Bind approved workshop recipes to the three canonical courts, private test only."""
from argparse import ArgumentParser
import json
from hashlib import sha256
from pathlib import Path
import re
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


MOLTRES_RESERVE_SOURCE='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'


def protect_moltres_repair(data,files):
    if sha256(recipes.BASE.read_bytes()).hexdigest()!=MOLTRES_RESERVE_SOURCE or data!=json.loads(recipes.BASE.read_bytes()):
        raise ValueError('Review the exact Moltres repair reserve recipe source')
    blackglass=Path(__file__).with_name('moltres')/'canonical_blackglass.py'
    if (sha256(blackglass.read_bytes()).hexdigest()!='c4dd839417a4aaa6bf0e066fb3de6b09acd77b132fb0098f5d2b433c7d0dfc7d'
            or recipes.MASTER[1]!=0):
        raise ValueError('Review the cost and Q1 access before enabling the repair reserve')
    TOOL='minecraft:wooden_pickaxe[custom_model_data=423232,custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
    NEEDS=('owca_gate','owpa_gate','owxt_gate','owxb_gate')
    ELIGIBLE='gamemode=adventure,tag=owxt.issued,tag=owrh.issued3,scores={owz_realm=3,owrh_id=1..,owrh_rank=1..}'
    count='owrp_mreserve'
    pick='owrh_uses3'
    f=[
        'execute unless entity @s[tag=owrh.issued3] run return 1',
        f'execute unless score @s {pick} matches 0..12 run return 0',
        'execute unless score #armed owca_gate matches 1 run return 0',
        'execute unless score #moltres owrp_gate matches 1 run return 0',
        f'execute unless function {recipes.N}:court/moltres run return 0',
        f'scoreboard players set @s {count} 0',
        f'execute store result score @s {count} run clear @s {TOOL} 0',
        f'execute unless score @s {count} matches 1.. run return 0',
        f'scoreboard players set @s {count} 0',
    ]
    for q in (1,2,3):
        copper=recipes.canonical_pred(data,'blackglass_copper',q)
        f.extend(('scoreboard players set @s owrp_grade 0',
                  f'execute store result score @s owrp_grade run clear @s {copper} 0',
                  f'scoreboard players operation @s {count} += @s owrp_grade'))
    # A completed Rivet order spends exactly two legitimate units, so a third
    # of any grade plus the resulting Rivet always supports a mastery-free Q1.
    f.append(f'execute if score @s {count} matches 3.. run return 1')
    # Future eligible Copper is an alternative, not a free repair or new grant.
    gates=' '.join(f'if score #armed {g} matches 1' for g in NEEDS)
    f.append(f'execute if score @s {pick} matches 3..12 {gates} if entity @s[{ELIGIBLE}] if function origins_canonical_class:eligible/starter_slot_1 run return 1')
    for q in (1,2,3):
        gain=min(12,8+2*q)
        fitting=recipes.canonical_pred(data,'cistern_fitting',q)
        f.extend((f'scoreboard players set @s {count} 0',
                  f'execute store result score @s {count} run clear @s {fitting} 0',
                  f'execute if score @s {count} matches 1.. if score @s {pick} matches 0..{12-gain} run return 1'))
    files['safety/moltres_reserve']='\n'.join((*f,'return 0'))+'\n'
    message=json.dumps({'text':'Carry your Ashford Pick and keep a Blackglass Copper or a Fitting it can use. Nothing spent.'})
    for q in (1,2,3):
        k=f'craft/blackglass_rivet/{q}'
        needle=f'execute unless function {recipes.N}:space'
        if files[k].count(needle)!=1:
            raise ValueError('Review the exact Rivet delivery boundary')
        files[k]=files[k].replace(needle,f'execute unless function {recipes.N}:safety/moltres_reserve run return run tellraw @s {message}\n'+needle)
    files['load']+=f'scoreboard objectives add {count} dummy\n'


# Keep the inspection path incapable of issuing/debiting an item, granting
# practice, or calling arbitrary future helper functions.
PREFLIGHT_LINE=re.compile(
    r'(?:scoreboard players set @s owrp_(?:count|grade) 0'
    r'|scoreboard players operation @s owrp_count \+= @s owrp_grade'
    r'|execute store result score @s owrp_(?:count|grade) run clear @s .+ 0'
    r'|execute unless (?:score @s owrp_(?:count|[123]_[a-z]+) matches \d+\.\.'
    r'|entity @s\[tag=owzf\.qualified,scores=\{owzf_mining=1\.\.\}\]'
    r'|function origins_professions:(?:space|safety/(?:stormfern_reserve|moltres_reserve)))'
    r' run return run tellraw @s \{.+\})'
)
CHECK_OFFSET=200


def add_craft_inspection(data,realms,files):
    """Switch the existing menu to inspect before the existing paid craft."""
    for realm,info in realms.items():
        dispatch=f'player/{realm}'
        menu=f'menu/{realm}'
        x,y,z=info['anchor']
        nearby=f'if entity @s[x={x+.5},y={y},z={z+.5},distance=..3]'
        rows=[]
        for rec in data['recipes']:
            if rec['realm']!=realm or rec.get('dormant_source'):
                continue
            for q in (1,2,3):
                code=rec['code']+q
                preview_code=CHECK_OFFSET+code
                path=f'{rec["id"]}/{q}'
                source=files[f'craft/{path}'].splitlines()
                give=next(i for i,line in enumerate(source) if line.startswith(
                    'execute store success score @s owrp_ok run give @s '))
                checks=source[:give]
                if not checks or not all(PREFLIGHT_LINE.fullmatch(line) for line in checks):
                    raise ValueError(f'Unsafe workshop inspection prefix: {path}')
                if not checks[-1].startswith(f'execute unless function {recipes.N}:space '):
                    raise ValueError(f'Workshop inspection requires the delivery-space guard: {path}')
                menu_rows=files[menu].splitlines()
                matches=0
                for i,line in enumerate(menu_rows):
                    if not line.startswith('tellraw @s ['):
                        continue
                    parts=json.loads(line.removeprefix('tellraw @s '))
                    for part in parts:
                        if part.get('clickEvent')=={'action':'run_command','value':f'/trigger owrp_input set {code}'}:
                            part['text']=f'[Check Q{q}] '
                            part['clickEvent']['value']=f'/trigger owrp_input set {preview_code}'
                            menu_rows[i]='tellraw @s '+json.dumps(parts,ensure_ascii=False)
                            matches+=1
                if matches!=1:
                    raise ValueError(f'Expected exactly one workbench menu click for {path}')
                files[menu]='\n'.join(menu_rows)+'\n'
                response=json.dumps([
                    {'text':f'Ready: {data["items"][rec["output"]]["name"]} Q{q}. Nothing spent. '},
                    {'text':'[Craft one]', 'color':'green','clickEvent':{'action':'run_command','value':f'/trigger owrp_input set {code}'}},
                    {'text':' Requirements are checked again when you pay.'},
                ],ensure_ascii=False)
                files[f'craft/check/{path}']='\n'.join((*checks,'tellraw @s '+response))+'\n'
                rows.append(f'execute {nearby} if score @s owrp_input matches {preview_code} run function {recipes.N}:craft/check/{path}')
        files[menu]+='tellraw @s {"text":"Checks do not spend materials. Choose [Craft one] to place the order."}\n'
        # Keep the same fresh-request, court and reset discipline as paid clicks.
        reset='scoreboard players set @s owrp_input 0\n'
        if files[dispatch].count(reset)!=1:
            raise ValueError(f'Unknown workshop dispatch reset for {realm}')
        files[dispatch]=files[dispatch].replace(reset,'\n'.join(rows)+'\n'+reset)


def bind_workshop_request_scope(files, realms):
    fresh=files['request/fresh']
    reject='run return run scoreboard players reset @s owrp_input'
    files['request/fresh']='\n'.join((
        f'execute unless score @s owrp_wrealm = @s owz_realm {reject}',
        f'execute unless score @s owrp_leaves = @s owrp_wleaves {reject}',
        fresh.rstrip('\n'),
    ))+'\n'
    for realm in realms:
        k='player/'+realm
        files[k]=('scoreboard players add @s owrp_leaves 0\n'+files[k]
                  +'scoreboard players operation @s owrp_wrealm = @s owz_realm\n'
                  +'scoreboard players operation @s owrp_wleaves = @s owrp_leaves\n')
    files['load']+=('scoreboard objectives add owrp_leaves minecraft.custom:minecraft.leave_game\n'
                    'scoreboard objectives add owrp_wrealm dummy\n'
                    'scoreboard objectives add owrp_wleaves dummy\n'
                    'scoreboard players reset * owrp_wrealm\n'
                    'scoreboard players reset * owrp_wleaves\n')


def add_moltres_fitting_regrade(data, realms, files):
    """Exchange exactly one held, unusable fine fitting for its Q1 counterpart."""
    if 'moltres' not in realms:
        raise ValueError('Fitting regrade requires the Moltres court')
    key='cistern_fitting'
    result=recipes.result(data,key,1)
    tool='minecraft:wooden_pickaxe[custom_model_data=423232,custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
    x,y,z=realms['moltres']['anchor']
    court=f'entity @s[x={x+.5},y={y},z={z+.5},distance=..3]'
    dispatch='player/moltres'
    menu='menu/moltres'
    b='scoreboard players set @s owrp_input 0\n'
    if files[dispatch].count(b)!=1:
        raise ValueError('Fitting regrade requires the canonical dispatcher')
    for q in (2,3):
        code=110+q
        if any(f'owrp_input matches {code} run ' in f for f in files.values()):
            raise ValueError('Fitting regrade trigger already in use')
        native=recipes.canonical_pred(data,key,q)
        path=f'regrade/cistern_fitting/{q}'
        files[path]='\n'.join((
            f'execute unless function {recipes.N}:court/moltres run return 0',
            f'execute unless {court} run return 0',
            f'execute unless items entity @s weapon.mainhand {tool} run return 0',
            'execute unless score @s owrh_uses3 matches 1 run return 0',
            'scoreboard players set @s owrp_regrade 0',
            f'execute store result score @s owrp_regrade if items entity @s weapon.offhand {native}',
            'execute unless score @s owrp_regrade matches 1 run return run tellraw @s {"text":"Hold exactly one authentic fitting in your offhand."}',
            f'execute store success score @s owrp_regrade run item replace entity @s weapon.offhand with {result} 1',
            'execute unless score @s owrp_regrade matches 1 run return 0',
            'tellraw @s {"text":"One fitting reduced to Q1. It can now restore your pick via Field Kit."}',
        ))+'\n'
        files[dispatch]=files[dispatch].replace(b,f'execute if {court} if score @s owrp_input matches {code} run function {recipes.N}:{path}\n'+b)
        files[menu]+='tellraw @s '+json.dumps([
            {'text':f'At one pick use, permanently regrade one held fitting from Q{q} to Q1. '},
            {'text':f'[Regrade held Q{q}]','color':'gold','clickEvent':{'action':'run_command','value':f'/trigger owrp_input set {code}'}},
        ])+'\n'
    files['load']+='scoreboard objectives add owrp_regrade dummy\n'


def build(data,realms,*,moltres_reserve=False,craft_inspection=False,scoped_requests=False,moltres_fitting_regrade=False):
    stations={realm:tuple(p['anchor']) for realm,p in realms.items()}
    files=recipes.build(data,stations,canonical_mastery=True)
    if "zapdos" in realms:
        protect_zapdos_repair(data,files)
    if moltres_reserve and "moltres" in realms:
        protect_moltres_repair(data,files)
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
        # Damage can set Health to zero before DeathTime increments. Do not
        # run a queued workshop transaction inside that dead-player window.
        lines.append(f'execute if score #armed owca_gate matches 1 if score #{realm} owrp_gate matches 1 '
                     f'as @a[gamemode=adventure,nbt={{DeathTime:0s}},scores={{owz_realm={code},owz_entry_safe=..0}}] at @s '
                     f'unless entity @s[nbt={{Health:0.0f}}] if function {recipes.N}:court/{realm} run function {recipes.N}:player/{realm}')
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
    if craft_inspection:
        add_craft_inspection(data,realms,files)
    if moltres_fitting_regrade:
        add_moltres_fitting_regrade(data,realms,files)
    if scoped_requests:
        bind_workshop_request_scope(files,realms)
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
    p.add_argument('--moltres-repair-reserve',action='store_true',help='Exact private repair-reserve candidate; normal bundle unchanged')
    p.add_argument('--craft-inspection',action='store_true',help='Optional check-before-pay workshop menu; normal bundle unchanged')
    p.add_argument('--scoped-private-requests',action='store_true',help='Bind clicks to prior realm and connection; normal bundle unchanged')
    p.add_argument('--moltres-fitting-regrade',action='store_true',help='Optional exact Moltres fitting regrade; normal bundle unchanged')
    args=p.parse_args()
    realms,_=inputs(args.landmarks,args.neutral)
    write(args.output,realms,build(json.loads(recipes.BASE.read_text()),realms,moltres_reserve=args.moltres_repair_reserve,
                                      craft_inspection=args.craft_inspection,scoped_requests=args.scoped_private_requests,moltres_fitting_regrade=args.moltres_fitting_regrade))
