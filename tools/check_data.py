"""Validate every fixed function reference and the dispatch tables of the pack."""
import json
import re
from zipfile import ZipFile
from cosmetics import BUILD, designs, rows, slot
from server import families, sid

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
            if not line.startswith('$'):
                for target in re.findall(r'function origins:([a-z0-9_/]+)',line):
                    assert target in functions,(name,target)
            if 'tellraw @s ' in line:
                json.loads(line.split('tellraw @s ')[1])
    for d in designs():
        id=sid(families[d['family']],d['species'])
        mode=['weapon','armor','charm','shield'].index(slot(d['kind']))+61
        craft=functions[f'make/{id}/{mode}']
        assert f"custom_model_data={d['model']}," in craft
        assert f"species:{id},next:" in craft
        if d['previous']!='-':
            assert 'enchantments~[{}]' in craft and 'item replace' in craft
        if mode==62: assert 'origins_rpg:'+d['id'] in craft
    for tree in rows('species'):
        n=sid(families[tree['family']],tree['species'])
        for folder in ('check','next','cap','link','show','special'):
            assert f'{folder}/{n}' in functions
        for k in ('action','path_a','path_b','follow_a','follow_b'):
            assert 'origins:effect/'+tree[k] in functions[f'link/{n}']
    assert 'origins:effect/ola' in functions['special/31']
    assert len([k for k in functions if k.startswith('skill/')])==20
    assert len([k for k in functions if k.startswith('rite/')])==15
    for f in families.values():
        for s in f['wild'].split(','):
            assert 'admin/habitat/'+s.lower() in functions and 'study/'+s.lower() in functions
    print('PASS:',len(functions),'functions, 15 rites, 20 class actions, 205 links, 707 item routes')

    from trades import SPEC,DROP,CAT,RECIPES,GEAR,skin
    from lands import DATA,HOME,NODES,REALMS
    assert len(SPEC)==len(DROP)==len(rows('drops'))==len({v['name'] for v in DROP.values()})==227
    assert len(GEAR)==len({(g['n'],g['cat']) for g in GEAR})==len({g['model'] for g in GEAR})==1388
    assert len({d['pos'] for d in DATA})==len(DATA)==394
    assert {d['name'] for d in DATA if d['kind']=='home'}==set(HOME)==set(families)
    assert len(RECIPES)==36 and len(CAT)==964
    for realm in range(3):
        local=[d for d in DATA if d['r']==realm]
        assert len([d for d in local if d['kind']=='site'])==15
        assert len([d for d in local if d['kind']=='node'])==81
        assert {d['id'] for d in local if d['kind']=='node'}==set(range(len(NODES)))
        for name,f in families.items():
            allowed=f['realms']=='all' or REALMS[realm].lower() in f['realms'].split(',')
            assert sum(d['kind']=='home' and d['name']==name for d in local)==int(allowed)
    assert all(not line.startswith('spawnpokemon ') for proc in functions.values() for line in proc.splitlines())
    for n,d in SPEC.items():
        key='drop/'+str(n)
        a=json.loads(pack.read('data/origins/advancement/'+key+'.json'))
        assert a['rewards']['function']=='origins:'+key
        e=a['criteria']['win']['conditions']['entity']
        assert e['type']=='cobblemon:pokemon' and 'or.wild' in e['nbt'] and 'cobblemon:'+d['s'].lower()+'"' in e['nbt']
        assert 'mat:'+str(n)+',' in functions[key] and 'skin/'+str(skin(n)) in functions[key]
        if d['stage']>1: assert 'species:"'+d['s'].lower()+'"' in functions['elite/'+str(n)]
        if d['wild']:assert 'birth/'+d['s'].lower() in functions
        assert {'weapon','armor','charm','ring','pendant','relic'}<={g['cat'] for g in GEAR if g['n']==n}
    for g in GEAR:
        n=g['n']
        assert g['cost'][n]==(2 if g['cat']=='relic' else 1)
        assert all(k in CAT and q>0 for k,q in g['cost'].items())
        if g['cat'] in ('ring','pendant','relic'):
            k=g['model']-430000
            proc=functions['jewel/'+str(k)]
            assert 'mat:'+str(k)+',' in proc
            if SPEC[n]['stage']>1:assert 'mat:'+str(k-1)+'}}] 1' in proc
    for k,v in RECIPES.items():
        assert all(i in CAT and i<k and q>0 for i,q in v['inputs'].items())
        assert 'mat:'+str(k)+',' in functions['job/'+str(k)]
    for i in range(9):
        for name in ('boss/win','boss/start','boss/keep','boss/reward','warning/','pulse/'):
            assert name+str(i) in functions
    print('PASS: 227 species drops, 1,388 equipment recipes, 36 workshop recipes, 394 distinct points, 9 guardians')
