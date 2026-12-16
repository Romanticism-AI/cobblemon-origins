"""Validate every fixed function reference and the dispatch tables of the pack."""
import json
import re
from zipfile import ZipFile
from cosmetics import BUILD, designs, rows, slot
from server import families, sid, PLAYABLE_BONDS
from bond_rules import QUICK_ATTACK_ROOTS

with ZipFile(BUILD/'ORIGINS-Data.zip') as pack:
    assert pack.testzip() is None
    assert len(pack.namelist())==len(set(pack.namelist()))
    assert json.loads(pack.read('pack.mcmeta'))['pack']['pack_format']==48
    prefix='data/origins/function/'
    functions={}
    for name in pack.namelist():
        assert name.startswith('data/') or name=='pack.mcmeta'
        assert name.endswith(('.json','.mcfunction','.mcmeta'))
        if name.endswith('.json'):
            json.loads(pack.read(name))
        if name.endswith('.mcfunction'):
            functions[name[len(prefix):-len('.mcfunction')]]=pack.read(name).decode()
    for name,text in functions.items():
        for line in text.splitlines():
            for x,y in re.findall(r'random value (\d+)\.\.(\d+)',line):
                assert int(x)<int(y),(name,line)
            if not line.startswith('$'):
                for target in re.findall(r'function origins:([a-z0-9_/]+)',line):
                    assert target in functions,(name,target)
            if 'tellraw @s ' in line:
                json.loads(line.split('tellraw @s ')[1])
    for d in designs():
        id=sid(families[d['family']],d['species'])
        craft=functions['builditem/'+d['id']]
        assert f"custom_model_data={d['model']}," in craft and f"species:{id}," in craft
        if slot(d['kind'])=='armor':assert 'origins_rpg:'+d['id'] in craft
    for tree in rows('species'):
        n=sid(families[tree['family']],tree['species'])
        for folder in ('check','cap','link','show','special'):
            assert f'{folder}/{n}' in functions
        for k in ('action','path_a','path_b','follow_a','follow_b'):
            assert 'origins:effect/'+tree[k] in functions[f'link/{n}']
    pidgey_id=sid(families['pidgey'],'Pidgey')
    assert functions[f'special/{pidgey_id}'].strip()=='function origins:bond/quick_attack'
    assert len([k for k in functions if k.startswith('skill/')])==20
    assert len([k for k in functions if k.startswith('rite/')])==15
    for f in families.values():
        for s in f['wild'].split(','):
            assert 'admin/habitat/'+s.lower() in functions and 'study/'+s.lower() in functions
    print('PASS:',len(functions),'functions, 15 rites, 20 class actions,',len(PLAYABLE_BONDS),'enabled base bonds, 12 item routes')

    from trades import SPEC,DROP,CAT,RECIPES,GEAR,skin
    from lands import DATA,HOME,NODES,REALMS
    assert len(SPEC)==len(DROP)==len(rows('drops'))==len({v['name'] for v in DROP.values()})==227
    assert all(CAT[k]['kind']=='node' and s in CAT[k]['name'] for k,s in enumerate(('Alga','Nácar','Seda'),4009))
    for t in range(3):
        assert RECIPES[4160+t]['inputs']=={4009:2,4006+t:1}
        for cat in (4140,4150):assert RECIPES[cat+t]['inputs'][4009+t]==1
    for table in ('fishing','fishing/fish'):
        entries=json.loads(pack.read('data/minecraft/loot_table/gameplay/'+table+'.json'))['pools'][0]['entries']
        assert {e['name'] for e in entries}=={'minecraft:kelp','minecraft:seagrass','minecraft:lily_pad'}
    assert len(GEAR)==len({(g['n'],g['cat']) for g in GEAR})==len({g['model'] for g in GEAR})==12
    assert len({d['pos'] for d in DATA})==len(DATA)==956
    assert {d['name'] for d in DATA if d['kind']=='home'}==set(HOME)==set(families)
    assert len(RECIPES)==36 and len(CAT)==283
    for realm in range(3):
        local=[d for d in DATA if d['r']==realm]
        assert len([d for d in local if d['kind']=='site'])==32+sum(d.get("extra") is not None for d in local)
        assert len([d for d in local if d['kind']=='node'])==150+3*sum(d.get("extra") is not None for d in local)
        assert {d['id'] for d in local if d['kind']=='node'}==set(range(len(NODES)))
        for name,f in families.items():
            allowed=f['realms']=='all' or REALMS[realm].lower() in f['realms'].split(',')
            assert any(d['kind']=='home' and d['name']==name for d in local)==allowed
    assert all(not line.startswith('spawnpokemon ') for proc in functions.values() for line in proc.splitlines())
    for n,d in SPEC.items():
        key='drop/'+str(n)
        a=json.loads(pack.read('data/origins/advancement/'+key+'.json'))
        assert a['rewards']['function']=='origins:'+key
        e=a['criteria']['win']['conditions']['entity']
        if isinstance(e,list):
            assert e[1]['condition']=='minecraft:inverted' and 'fish/win/'+str(n) in functions
            e=e[0]['predicate']
        assert e['type']=='cobblemon:pokemon' and 'or.wild' in e['nbt'] and 'cobblemon:'+d['s'].lower()+'"' in e['nbt']
        assert 'mat:'+str(n)+',' in functions[key] and 'skin/'+str(skin(n)) in functions[key]
        if d['stage']>1: assert 'species:"'+d['s'].lower()+'"' in functions['elite/'+str(n)]
        if d['wild']:assert 'birth/'+d['s'].lower() in functions
        assert 'study/'+d['s'].lower() in functions
    assert not any(k.startswith(('make/','jewel/')) for k in functions)
    assert [g['kind'] for g in GEAR if g['species']=='Blastoise']==['shield']
    assert [sum(g['realm']==r for g in GEAR) for r in REALMS]==[4,4,4]
    assert len({g['command'] for g in GEAR})==len({g['species'] for g in GEAR})==12
    for g in GEAR:
        n=g['n']
        assert g['cost'][n]>0 and SPEC[n]['s']==g['species']
        assert all(k in CAT and q>0 for k,q in g['cost'].items())
        proc=functions['builditem/'+g['id']]
        assert proc.index('or.pattern_')<proc.index('run give ')<proc.index('or.ready matches 1')<proc.rindex('clear ')
        assert all('or.pattern_'+g['id'] in functions['study/'+s.lower()] for s in families[g['family']]['stages'].split(','))
    for tree in rows('species'):
        n=sid(families[tree['family']],tree['species'])
        assert 'mat:'+str(n)+'}' in functions['attune/'+str(n)]
        assert 'weapon.mainhand' not in functions['check/'+str(n)]
    for k,v in RECIPES.items():
        assert all(i in CAT and i<k and q>0 for i,q in v['inputs'].items())
        assert 'mat:'+str(k)+',' in functions['job/'+str(k)]
    for i in range(9):
        for name in ('boss/win','boss/start','boss/keep','boss/reward','warning/','pulse/'):
            assert name+str(i) in functions
    print('PASS: 227 species drops, 12 equipment recipes, 36 workshop recipes, 956 distinct points, 9 guardians')
    from lands import ALPHAS,HUNTS,PLACES,BOSSES,FAMILY
    assert len({n for targets in HUNTS.values() for n in targets})==30
    assert len({s for realm in ALPHAS for s in realm})==9
    for r in range(3):
        for j,s in enumerate(ALPHAS[r]):
            i=r*3+j
            assert s in DROP and 'species:"'+s.lower()+'"' in functions[f'boss/birth{i}']
            assert 'generic.max_health modifier' in functions[f'boss/prepare{i}']
            for k in range(2):assert f'or.res{i}_{k}' in functions[f'boss/start{i}']
        for key,names in HUNTS.items():
            assert sum(x.get('hunt')==True and x['site']==key and x['r']==r and x['name']==names[r] for x in DATA)==3
    for f in FAMILY.values():
        for s in f['wild'].split(','):
            assert 'add or.'+f['behavior'] in functions['birth/'+s.lower()]
    for name in ('ai/think','ai/guard','ai/hunt','ai/step','ai/melee','travel','town','hunt','guild'):
        assert name in functions
    print('PASS: one shared settlement, 30 hunts, 18 resonance triggers, wild behaviors and alpha spawns')
    assert 'as @e[tag=or.champion] at @s run function origins:boss/keep' in functions['tick']
    pools=[r for r in DATA if 'catch' in r]
    assert len(pools)==90 and len({(r['r'],r['site']) for r in pools})==18
    assert 'on origin' in functions['fish/float']
    for r in pools:
        i,s=r['id'],r['catch']
        n=next(n for n,d in SPEC.items() if d['s']==s)
        f=families[SPEC[n]['family']]
        assert f['realms']=='all' or REALMS[r['r']].lower() in f['realms'].split(',')
        assert 'fish/win/'+str(n) in functions and f'fish/land/{i}_{s.lower()}' in functions
        assert 'give ' not in functions['gather/pay'+str(i)]
    print('PASS: 90 pools, 18 piers,',len({r['catch'] for r in pools}),'local encounters')
    for i in range(9):
        assert 'or.lock matches 38..48' in functions['gather/strike'+str(i)]
        assert 'or.roll 12' in functions['gather/pay'+str(i)]
    for p in ('spend','finish2','finish3','repair'):
        assert 'data/origins/item_modifier/'+p+'.json' in pack.namelist()
    assert functions['fine/play'].splitlines()[-2].endswith('origins:spend')
    for k in range(8):
        assert 'or.orders' in functions['guild/pay'+str(k)]
    for k in range(4):
        assert '#commons' in functions['town/pay'+str(k)]

    from lands import LANDMARKS,region,EXTRA,VAULTS,EDGES
    import math,itertools
    guardians=[d['pos'][::2] for d in LANDMARKS if d['site'] in BOSSES]
    mindist=min(math.dist(a,b) for a,b in itertools.combinations(guardians,2))
    from lands import LEVELS,here,resonators,available,boss_spawn
    assert mindist>890
    assert LEVELS==(3,6,10)
    assert all(region(*d['pos'][::2])==d['r'] for d in DATA)
    assert all(FAMILY[key]['realms']=='zapdos' for key in ('lotad','turtwig','dreepy'))
    for r in range(3):
        local=[here(r,k)[::2] for k in BOSSES]
        assert min(math.dist(a,b) for a,b in itertools.combinations(local,2))>970
        radii=[math.hypot(*point) for point in local]
        assert 600<radii[0]<750 and radii[0]<radii[1]<radii[2]
        assert len([d for d in LANDMARKS if d['r']==r and d['hunt']])==10
        assert sum(available(f,r) for f in FAMILY.values())==[35,39,32][r]
        assert f'or.altar{r}' in functions[f'shrine/{r}']
        assert 'or.consecrated' in functions[f'shrine/{r}']
        for j,level in enumerate(LEVELS):
            i=3*r+j
            assert f'or.lv matches {level}..' in functions[f'boss/start{i}']
            assert f'or.lv={level}..' in functions[f'boss/win{i}']
            assert all(f'tag=or.res{i}_{k}' in functions[f'boss/win{i}'] for k in (0,1))
            assert any(f'tag=or.res{i}_0' in line and f'origins:res/{i}_1' in line for line in functions['tick'].splitlines())
            assert math.dist(*resonators(r,j))>16
            sx,sy,sz=boss_spawn(r,j)
            assert (sx//16,sz//16)==tuple(v//16 for v in local[j])
            assert f'positioned {sx+.5} {sy+1} {sz+.5}' in functions[f'boss/start{i}']
            mon=ALPHAS[r][j]
            assert any(available(f,r) and mon in f['stages'].split(',') for f in FAMILY.values())
    print('PASS: level gates, ordered seals, kingdom-specific habitats and altar rewards')
    assert len(EXTRA)==27 and len(LANDMARKS)==124
    for i,d in enumerate(LANDMARKS):
        assert region(*d['pos'][::2])==d['r']
        assert f'discover/spot/{i}' in functions
        assert sum(f'tag=or.found{i}]' in line for p,f in functions.items() if p.startswith('discover/page/') for line in f.splitlines())==2
        if d.get('extra')=='vault':
            assert f'or.solved{i}' in functions[f'discover/solved/{i}']
    print('PASS: 124 discoveries, 9 vaults, 6 frontiers, shortest alpha spacing',round(mindist,2))
    # Link the offline catalogue to the dispatch paths that actually run on the server.
    parts=rows('anatomy')
    assert len({p['species'] for p in parts})==len(parts)==81
    for p in parts:
        assert DROP[p['species']]['name']==p['name']
    for mon in rows('species'):
        n=sid(families[mon['family']],mon['species'])
        special=functions[f'special/{n}']
        if mon['species'] in QUICK_ATTACK_ROOTS:
            assert special.strip()=='function origins:bond/quick_attack'
            assert 'origins:bond/dash_step' in functions['bond/qa_sweep']
            assert 'or.cd5 160' in functions['bond/qa_sweep']
            continue
        stage=n%10
        radius,limit,seconds=[(4,3,16),(5,4,18),(6,6,20)][stage-1]
        assert f'or.cd5 {seconds*20}' in special and f'distance=..{radius},sort=nearest,limit={limit}' in special
        for j,letter in enumerate('ab',1):
            for at,key in [(25,'path_'),(62,'follow_')]:
                assert f'or.bond matches {at}.. run execute if score @s or.path matches {j} run function origins:effect/'+mon[key+letter] in special
        assert special.strip().endswith('origins:build/cd5')
    for r in rows('roles'):
        assert functions['skill/'+r['key']].strip().endswith('origins:build/cd'+r['slot'])
    for i in range(1,5):
        assert 'or.free matches 1..' in functions[f'build/point{i}']
        assert 'or.mastery matches 0' in functions[f'build/master{i}']
    for code in RECIPES:
        job=functions['job/'+str(code)]
        assert job.index('clear ')<job.index('give ')<job.index(f'tag @s add or.made{code}')
    for r in pools:
        n=next(n for n,v in SPEC.items() if v['s']==r['catch'])
        a=functions[f'fish/win/{n}']
        assert a.count('origins:progress')==1 and a.count('give @s ')==1 and f'mat:{n},' in a
    # Audit actual pack branches, not just registry cardinality.
    from server import ROOT_SPECIES
    assert len(ROOT_SPECIES)==90 and len(PLAYABLE_BONDS)==76
    assert 'origins:bond/migrate' in functions['tick']
    migration=functions['bond/migrate']
    permitted={int(i) for i in re.findall(r'or.mate matches (\d+) run return 0',migration)}
    assert permitted=={sid(f,mon) for f in families.values() for mon in f['stages'].split(',') if mon in PLAYABLE_BONDS}
    for fam in families.values():
        for mon in fam['wild'].split(','):
            study=functions['study/'+mon.lower()]
            assert ('or.mate ' in study)==(mon in PLAYABLE_BONDS),(mon,study)
    assert 'origins:bond/evolution_disabled' in functions['menu'] and '73,' not in functions['guide']
    assert 'origins:advance' not in functions['bond/evolution_disabled']
    assert not any(key.startswith('next/') for key in functions)
    assert 'or.lv matches 2..' in functions['slot/5'] and 'or.cd5 matches 0' in functions['slot/5']
    dash=functions['bond/dash_step']
    assert 'unless loaded' in dash and dash.count('#origins:dash_air')==16
    assert dash.index('return 0')<dash.index('tp @s')
    assert 'origins:bond/quick_attack' in functions[f'special/{pidgey_id}']
    assert 'or.qa_until 5' in functions['bond/quick_attack']
    assert 'qa_resolve' in functions['tick'] and 'or.qa_bond = @s or.mate' in functions['bond/qa_resolve']
    assert all(f'or.qa_u{i} = @s or.uuid{i}' in functions['bond/qa_resolve'] for i in range(4))
    assert 'or.roll 16' in functions['bond/qa_sweep']
    assert 'distance=..0.6] add or.target' in dash and 'limit=' not in dash
    assert functions['bond/qa_sweep'].count('origins:damage_physical')==1
    assert 'minecraft:player_attack' in functions['damage_physical'] and 'minecraft:magic' not in functions['damage_physical']
    assert functions['bond/qa_sweep'].count('remove or.target')==2
    print('PASS: 90 canonical roots, 76 pact-enabled; no evolution; shared Quick Attack entry, windup, deduplicated sweep and cooldown')
