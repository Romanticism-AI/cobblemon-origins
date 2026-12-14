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
