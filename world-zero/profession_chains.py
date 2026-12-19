"""Conservative recipe graph compiler; disabled until a live realm opts in."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from realm_harvest import dry_reachable, resolve
from stillwing_economy import snbt_string

N='origins_professions'
REALM={'articuno':1,'zapdos':2,'moltres':3}
FORGE='@s[tag=owzf.qualified,scores={owzf_mining=1..}]'
BASE=Path(__file__).with_name('profession_chains.json')
PROFESSION={'Artisan':'art','Blacksmith':'black','Alchemist':'alch','Cook':'cook'}
MASTER={1:0,2:1,3:3}
FIELD_MENU=8
FIELD_HINT={
 'frostiron_brace':'Fit to your Stillwing Hand Axe. Restores 4/6/8 uses.',
 'reedlock_poultice':'Use during a run. Gives Speed I for 3/4/5 seconds.',
 'cistern_fitting':'Fit to your Ashford Pick. Restores 10/12/12 uses.',
}
CANONICAL_CHAINS={'stormfern_wrap','reedlock_poultice','blackglass_rivet','cistern_fitting'}
CANONICAL_INGREDIENT_MODELS={
    'frostpine_timber':423211,'frostiron_ingot':423214,
    'stormfern_fiber':423231,'blackglass_copper':423233,
}
CONSUME_ONE=[{'function':'minecraft:set_count','count':-1,'add':True}]
SORT_SOURCE={
 'articuno':(
   ('frostpine_timber',120,423211,'Frostpine Timber · Q1','stillwing:{timber:1b,quality:1}'),
   ('frostiron_ingot',130,423214,'Frostiron Ingot Q1','origins_forge:{realm:1,quality:1,ingot:1b}')),
 'zapdos':(('stormfern_fiber',140,423231,'Stormfern Fiber Q1','origins_realm_harvest:{realm:2,quality:1,gather:1b}'),),
 'moltres':(('blackglass_copper',100,423233,'Blackglass Copper Q1','origins_realm_harvest:{realm:3,quality:1,gather:1b}'),),
}


def compile_graph(data):
    if data['schema']!='origins.professions.recipes/1':raise ValueError('Unknown graph')
    items=data['items']; recipes=data['recipes']; used=set();made={}
    identifiers=[i['cmd'] for i in items.values() if 'cmd' in i]
    if len(identifiers)!=len(set(identifiers)) or any(not 423240<=v<=423248 for v in identifiers):raise ValueError('Reserved items only')
    for rec in recipes:
        code=rec['code']
        if type(code) is not int or (not 10<=code<=110 or code==100) or code%10 or code in used:raise ValueError('Bad recipe code')
        used.add(code)
        out=rec['output']; target=items[out]
        if out in made or 'external' in target or target['producer']!=rec['profession'] or target['realm']!=rec['realm'] or target['tier']!=rec['tier']:
            raise ValueError('Invalid output identity')
        if not rec['inputs'] or any(type(n) is not int or n<1 for n in rec['inputs'].values()) or sum(rec['inputs'].values())<2:
            raise ValueError('No empty, free or neutral conversion')
        if all(items[k].get('quality','graded') is None for k in rec['inputs']):raise ValueError('An ungraded-only input set cannot establish crafted grade')
        for k in rec['inputs']:
            i=items[k]
            if i['realm']!=rec['realm'] or i['tier']>rec['tier']:raise ValueError('Realm or tier mixing')
        made[out]=rec
    def visit(k,stack):
        if k in stack:raise ValueError('Recipe cycle')
        if k not in made:
            if 'external' not in items[k]:raise ValueError('Missing source')
            return
        for child in made[k]['inputs']:visit(child,(*stack,k))
    for k in made:visit(k,())
    for k,use in data['uses'].items():
        if k not in made or use['code'] in used or use['code']%10 or not 10<=use['code']<100:raise ValueError('Use collision or undefined producer')
        used.add(use['code'])
    return data

def pred(data,key,q):
    a=data['items'][key]
    tags=a.get('external',f'origins_craft:{{key:"{key}",quality:%q}}').replace('%q',str(q))
    return f'minecraft:{a["base"]}[custom_data~{{{tags}}}]'

def result(data,key,q):
    a=data['items'][key];text=snbt_string(json.dumps({'text':a['name']+f' Q{q}'},ensure_ascii=False))
    return f'minecraft:{a["base"]}[custom_model_data={a["cmd"]},custom_data={{origins_craft:{{key:"{key}",quality:{q}}}}},custom_name={text}]'

def canonical_pred(data,key,q):
    item=data['items'][key]
    model=item.get('cmd',CANONICAL_INGREDIENT_MODELS.get(key))
    if model is None:
        raise ValueError('Canonical grade selection needs an approved model: '+key)
    return pred(data,key,q)[:-1]+f',custom_model_data={model}]'


def plan_mixed_stock(data,inputs,q,say):
    # Queries touch no inventory. Check all material types before giving the
    # distinct output. Then consume the least qualifying grades first. Trigger
    # dispatch is synchronous per player, and the graph forbids self-input.
    check=[]; consume=[]
    for ingredient,count in inputs.items():
        if count>4:
            raise ValueError('Canonical workshop recipe exceeds bounded grade debits')
        selectors=[canonical_pred(data,ingredient,grade) for grade in range(q,4)]
        check.append('scoreboard players set @s owrp_count 0')
        for selector in selectors:
            check.extend(['scoreboard players set @s owrp_grade 0',
                          f'execute store result score @s owrp_grade run clear @s {selector} 0',
                          'scoreboard players operation @s owrp_count += @s owrp_grade'])
        label=ingredient.replace('_',' ').title()
        check.append(f'execute unless score @s owrp_count matches {count}.. run return run '+say(
            f'Need {count} authentic {label} Q{q} or better. Nothing spent.'))
        consume.append(f'scoreboard players set @s owrp_due {count}')
        for selector in selectors:
            for _ in range(count):
                consume.extend(['scoreboard players set @s owrp_grade 0',
                  f'execute if score @s owrp_due matches 1.. store result score @s owrp_grade run clear @s {selector} 1',
                  'scoreboard players operation @s owrp_due -= @s owrp_grade'])
        # An impossible debit cannot grant mastery. Do not blindly remove a
        # crafted-looking item, which could be another authentic owned item.
        consume.append('execute unless score @s owrp_due matches 0 run return 0')
    return check,consume


def build(data,stations=None,*,cook_source=False,skin_source=False,canonical_mastery=False):
    compile_graph(data)
    f={}
    def fn(k,*v):f[k]='\n'.join(v)+'\n'
    def say(msg):return 'tellraw @s '+json.dumps({'text':msg},ensure_ascii=False)
    def call(name):return f'function {N}:{name}'
    def clickable(label,code):
        return {'text':label,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger owrp_input set {code}'}}
    def row(*parts):return 'tellraw @s '+json.dumps(list(parts),ensure_ascii=False)
    def practice(realm,profession):return f'owrp_{REALM[realm]}_{PROFESSION[profession]}'

    fn('load','scoreboard objectives add owrp_input trigger','scoreboard objectives add owrp_ok dummy',
       'scoreboard objectives add owrp_hide_ok dummy','scoreboard objectives add owrp_hide_paid dummy',
       'scoreboard objectives add owrp_count dummy','scoreboard objectives add owrp_gate dummy','scoreboard objectives add owrp_rank1 dummy',
       'scoreboard objectives add owrp_rank2 dummy','scoreboard objectives add owrp_rank3 dummy',
       'scoreboard players add #skinning owrp_gate 0',
       *[f'scoreboard players add #{r} owrp_gate 0' for r in REALM],
       *([f'scoreboard objectives add {n} dummy' for n in ('owrp_grade','owrp_due')]
         if canonical_mastery else []),
       *[f'scoreboard objectives add {practice(r,p)} dummy' for r in REALM for p in PROFESSION])
    # Trusted native encounter adapter can set owrp_hide_ok=1 once after a
    # unique authoritative receipt. No player trigger routes here.
    fn('bridge/skinning',
       'execute unless score #skinning owrp_gate matches 1 run return 0',
       'execute unless score #build owz_state matches 2 run return 0','execute unless dimension minecraft:overworld run return 0',
       'execute unless entity @s[gamemode=adventure,scores={owz_realm=1,owrp_hide_ok=1}] run return 0',
       'execute if score @s owrp_hide_paid matches 1.. run return 0',
       'execute unless function origins_professions:skin_space run return 0',
       'execute store success score @s owrp_ok run give @s minecraft:leather[custom_data={origins_skin:{key:"cured_hide"}}] 1',
       'execute unless score @s owrp_ok matches 1 run return 0',
       'scoreboard players set @s owrp_hide_ok 0','scoreboard players set @s owrp_hide_paid 1')
    skin_slots=[f'{kind}.{i}' for kind,n in [('hotbar',9),('inventory',27)] for i in range(n)]
    fn('skin_space','scoreboard players set @s owrp_ok 0',
       *[f'execute unless items entity @s {slot} * run scoreboard players set @s owrp_ok 1' for slot in skin_slots],
       'return run scoreboard players get @s owrp_ok')
    if not stations:
        fn('tick','return 0')
        return f
    for realm,xyz in stations.items():
        r=REALM[realm];x,y,z=xyz
        station=f'x={x+.5},y={y},z={z+.5},distance=..3'
        commands=['scoreboard players enable @s owrp_input',
                  f'execute if entity @s[{station}] if score @s owrp_input matches 1 run '+call('menu/'+realm),
                  f'execute if score @s owrp_input matches {FIELD_MENU} run '+call('field/'+realm)]
        menu=[say(f'{realm.title()} Workshop · Select a result. Must have exact quality inputs.'),
              say('Q1 is open; Q2 requires one completed craft in that profession here; Q3 requires three.'),
              row(clickable('[Field Kit]',FIELD_MENU),{'text':' Workshop goods with an available field action.'})]
        mixed=canonical_mastery and realm in ('zapdos','moltres')
        if mixed:
            menu[0]=say(f'{realm.title()} Workshop · Choose the result grade.')
            menu.insert(2,say('Q+ accepts that grade or better. Lower eligible grades are used first.'))
        for profession in PROFESSION:
            obj=practice(realm,profession)
            commands.append(f'scoreboard players add @s {obj} 0')
            menu.append(row({'text':profession+' completed crafts: '},{'score':{'name':'@s','objective':obj}}))
            if mixed and any(rec['id'] in CANONICAL_CHAINS and rec['realm']==realm
                             and rec['profession']==profession for rec in data['recipes']):
                for progress,rank in [('0','Apprentice · Q1'),('1..2','Journeyman · Q2'),('3..','Specialist · Q3')]:
                    menu.append(f'execute if score @s {obj} matches {progress} run '+say(f'{profession}: {rank}'))

        for rec in data['recipes']:
            if rec['realm']!=realm or (rec.get('dormant_source') and not (skin_source if rec.get('requires')=='skinning' else cook_source)):continue
            k=rec['id'];obj=practice(realm,rec['profession'])
            grades=(1,) if rec.get('requires')=='observed_fishing' else (1,2,3)
            needs=', '.join(f'{n}× {i.replace("_"," ").title()}' for i,n in rec['inputs'].items())
            menu.append(row({'text':f'{rec["profession"]} · {data["items"][rec["output"]]["name"]}: {needs} '},
                          *(clickable(f'[Q{q}] ',rec['code']+q) for q in grades)))
            for q in grades:
                cmds=[]
                if MASTER[q]:
                    cmds.append(f'execute unless score @s {obj} matches {MASTER[q]}.. run return run '+say(f'Practice {rec["profession"]} here before crafting Q{q}.'))
                if rec.get('requires')=='observed_fishing':cmds.append('execute unless score @s owrfish_seen matches 1 run return 0')
                if rec['tier']==2:cmds.append(f'execute unless entity {FORGE} run return run '+say('Tier II workshop qualification required.'))
                if mixed and k in CANONICAL_CHAINS:
                    check,debits=plan_mixed_stock(data,rec['inputs'],q,say)
                    cmds.extend(check)
                else:
                    debits=[]
                    for ingredient,count in rec['inputs'].items():
                        # Canonical Articuno's exact-grade active chain must
                        # recognize the same issued identity as conversion.
                        selector=(canonical_pred if canonical_mastery and not rec.get('dormant_source')
                                  else pred)(data,ingredient,q)
                        cmds.extend([f'execute store result score @s owrp_count run clear @s {selector} 0',
                          f'execute unless score @s owrp_count matches {count}.. run return run '+say(f'Need {count} {ingredient} Q{q}.')])
                        debits.append(f'clear @s {selector} {count}')
                cmds.extend([f'execute unless function {N}:space run return run '+say('Make room for the crafted item.'),
                    f'execute store success score @s owrp_ok run give @s {result(data,rec["output"],q)} 1',
                    'execute unless score @s owrp_ok matches 1 run return 0',
                    *debits,
                    f'scoreboard players add @s owrp_rank{r} 1',f'scoreboard players add @s {obj} 1',say(f'{data["items"][rec["output"]]["name"]} Q{q} crafted.')])
                if rec['output'] in FIELD_HINT:
                    cmds.append(row({'text':'Put the new item in your offhand then open '},clickable('[Field Kit]',FIELD_MENU)))
                fn(f'craft/{k}/{q}',*cmds)
                commands.append(f'execute if entity @s[{station}] if score @s owrp_input matches {rec["code"]+q} run '+call(f'craft/{k}/{q}'))
        for raw,sort_code,cmd,name,tags in SORT_SOURCE[realm]:
            item=data['items'][raw]
            txt=snbt_string(json.dumps({'text':name},ensure_ascii=False))
            low=f'minecraft:{item["base"]}[custom_model_data={cmd},custom_data={{{tags}}},custom_name={txt}]'
            menu.append(row({'text':f'Sort {raw.replace("_"," ")} down to Q1: '},
                            *(clickable(f'[from Q{q}] ',sort_code+q) for q in (2,3))))
            for q in (2,3):
                # Sorting restores the canonical model on output; never
                # accept a differently issued model as the source material.
                before=(canonical_pred if canonical_mastery else pred)(data,raw,q)
                key=f'sort/{("copper" if raw=="blackglass_copper" else raw)}/{q}'
                fn(key,
                   f'execute store result score @s owrp_count run clear @s {before} 0',
                   'execute unless score @s owrp_count matches 1.. run return 0',
                   f'execute unless function {N}:space run return 0',
                   'execute store success score @s owrp_ok run give @s '+low+' 1',
                   'execute unless score @s owrp_ok matches 1 run return 0',
                   f'clear @s {before} 1',say(f'Sorted one {raw.replace("_"," ")} to Q1. The original grade was consumed.'))
                commands.append(f'execute if entity @s[{station}] if score @s owrp_input matches {sort_code+q} run '+call(key))
        field=[say('Field Kit: put a local crafted item in your offhand to see the exact available action.')]
        for k,use in data['uses'].items():
            if data['items'][k]['realm']!=realm:continue
            for q in (1,2,3):
                payload=pred(data,k,q)
                payload=payload[:-1]+f',custom_model_data={data["items"][k]["cmd"]}]'
                code=use['code']+q
                offer=row({'text':FIELD_HINT[k]+' '},clickable(f'[Use {data["items"][k]["name"]} Q{q}]',code))
                def need(condition,note):
                    return 'execute unless '+condition+' run return run '+say(note)
                cmds=[need(f'items entity @s weapon.offhand {payload}', 'Hold that exact grade in your offhand.')]
                effect=use['effect']
                wear=None
                if effect=='frostpine_maintenance':
                    tool='minecraft:wooden_axe[custom_data~{stillwing:{tool:1b}}]'
                    tag,wear,gain='owze.issued','owze_dur',2+2*q
                elif effect=='ashford_maintenance':
                    tool='minecraft:wooden_pickaxe[custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
                    tag,wear,gain='owrh.issued3','owrh_uses3',min(12,8+2*q)
                elif effect=='short_speed':
                    cmds.append('execute if data entity @s active_effects[{id:"minecraft:speed"}] run return run '+say('Your current Speed is still active. No poultice used.'))
                    apply=f'effect give @s minecraft:speed {2+q} 0 true'
                else:raise ValueError('Unapproved use handler')
                if wear:
                    # A matching material tag is not the full issued tool
                    # identity. Repair the same model the native gatherer uses.
                    if canonical_mastery:
                        model=423210 if effect=='frostpine_maintenance' else 423232
                        tool=tool[:-1]+f',custom_model_data={model}]'
                    cmds.extend([need(f'entity @s[tag={tag}]','First obtain the locally issued tool.'),
                                 need(f'items entity @s weapon.mainhand {tool}','Hold the matching tool in your main hand.'),
                                 need(f'score @s {wear} matches 0..{12-gain}',f'Wait until the tool has at least {gain} uses of wear. No item spent.')])
                    apply=f'scoreboard players add @s {wear} {gain}'
                preview=f'field/check/{k}/{q}'
                if canonical_mastery:
                    # Reuse the exact pre-debit rules, never the mutation.
                    # A valid preview is not authorization: the click checks again.
                    fn(preview,*cmds,offer)
                field.append(f'execute if items entity @s weapon.offhand {payload} run '+
                             (call(preview) if canonical_mastery else offer))
                cmds.extend(['scoreboard players set @s owrp_ok 0',
                             f'execute store success score @s owrp_ok run item modify entity @s weapon.offhand {N}:consume_one',
                             'execute unless score @s owrp_ok matches 1 run return 0',apply])
                fn(f'use/{k}/{q}',*cmds,say('Used one prepared item.'))
                commands.append(f'execute if score @s owrp_input matches {code} run '+call(f'use/{k}/{q}'))
        fn('field/'+realm,*field)
        fn('menu/'+realm,*menu)
        fn('player/'+realm,*commands,'scoreboard players set @s owrp_input 0')
    slots=[f'{kind}.{i}' for kind,n in [('hotbar',9),('inventory',27)] for i in range(n)]
    fn('space','scoreboard players set @s owrp_ok 0',
       *[f'execute unless items entity @s {slot} * run scoreboard players set @s owrp_ok 1' for slot in slots],
       'return run scoreboard players get @s owrp_ok')
    fn('tick',*[f'execute if score #build owz_state matches 2 if score #{r} owrp_gate matches 1 as @a[gamemode=adventure,scores={{owz_realm={REALM[r]}}}] at @s if dimension minecraft:overworld run '+call('player/'+r) for r in stations])
    return f

def main():
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--composition',type=Path)
    p.add_argument('--sites',type=Path)
    p.add_argument('--articuno',type=Path)
    p.add_argument('--articuno-proof',type=Path)
    p.add_argument('--fish-pith',action='store_true',help='Retired until there is a verified native River Pith provider')
    p.add_argument('--skinning-receipt',action='store_true',help='Compile candidate Artisan hide recipe; does not enable receipt bridge')
    a=p.parse_args()
    params=(a.composition,a.sites,a.articuno,a.articuno_proof)
    if any(params) and not all(params):p.error('Provide all four geometry-anchored inputs, or build dormant.')
    stations={}
    if all(params):
        manifest=json.loads(a.composition.read_text()); auth=json.loads(a.sites.read_text())
        for realm,station,_ in resolve(manifest,auth,a.composition.parent):stations[realm]=station
        from hashlib import sha256
        g=a.articuno.read_bytes()
        proof=json.loads(a.articuno_proof.read_text())
        if proof['geography_sha256']!=sha256(g).hexdigest() or len(proof['reachable_feet'])<1:
            p.error('Forge placement proof does not match supplied Articuno geometry.')
        station=tuple(proof['reachable_feet'][0]);dry_reachable(json.loads(g),[station])
        districts=[d for d in manifest['districts'] if d['realm']=='articuno' and d['status']=='existing']
        if len(districts)!=1 or districts[0]['size']!=[json.loads(g)['width'],json.loads(g)['depth']]:
            p.error('The composition lacks the exact Articuno extent; do not silently bind other realms.')
        dx,dz=districts[0]['origin'];stations['articuno']=(station[0]+dx,station[1],station[2]+dz)
    if a.fish_pith:p.error('Cook preview stays off until River Pith has a verified native provider.')
    if a.skinning_receipt and not stations:p.error('Skinning requires actual station/terrain proofs.')
    f=build(json.loads(BASE.read_text()),stations,skin_source=a.skinning_receipt)
    with ZipFile(a.output,'w',ZIP_DEFLATED) as z:
        def write(name,data):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Profession chains, disabled by default'}}))
        for tag in ('load','tick'):write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[N+':'+tag]}))
        for k,v in sorted(f.items()):write(f'data/{N}/function/{k}.mcfunction',v)
        if stations:write(f'data/{N}/item_modifier/consume_one.json',json.dumps(CONSUME_ONE))
if __name__=='__main__':main()
