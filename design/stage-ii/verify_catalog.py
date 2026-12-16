#!/usr/bin/env python3
"""Validate the designed catalog structurally; does not validate Minecraft behavior."""
import json, re, sys
from collections import Counter
from pathlib import Path
x = json.loads(Path(sys.argv[1]).read_text())
roster = x['registry']
batch = x['batch']
assert [i['id'] for i in roster] == [f'F{j:03d}' for j in range(1,91)]
assert len({(r['species'], tuple(r['types'])) for r in roster}) == 90
assert len({s['id'] for s in batch}) == len(batch)
assert [b['id'] for b in batch] == sorted([b['id'] for b in batch])
assert {s['id'] for s in batch} == {r['id'] for r in roster if r['approval']=='agent_reviewed'}
assert set(r['class'] for r in roster) == {'Guardian','Warrior','Rogue','Hunter','Mage','Priest'}
assert not any(r['implementation']!='not_verified' or r['validation']!='not_verified' for r in roster)
for b in batch:
    k=b['id']
    for key in ('title','habitat','identity','passive','skills','equipment','drops','recipe','group','dependencies','sources','reviews'):
        assert b.get(key), (k,key)
    assert b['passive']['name'] and b['passive']['effect'], k
    assert len(b['skills'])==len({s['name'] for s in b['skills']})==5, k
    for s in b['skills']:
        for q in ('name','target','effect'):
            assert isinstance(s[q],str) and s[q].strip(), (k,q,s)
        assert 0 < s['cooldown_s'] <= 180 and 0 <= s['cast_s'] <= 10, (k,s)
        assert not re.search(r'(?:máximo|hasta|tope de)\s+\d+\s+(?:enemigos|objetivos)',s['target']+' '+s['effect'],re.I), (k,s)
    for i in b['equipment']:
        assert all(i.get(j) for j in ['item','slot','interaction','effect','art']), (k,i)
    for j in b['drops']:
        assert j['name'].strip() and 0 < j['chance_pct'] <= 100 and j['units']>0, (k,j)
    assert all(isinstance(s,str) and s.startswith('https://') for s in b['sources']),k
    assert all(isinstance(s,str) and s.strip() for s in b['reviews']),k
print('Structural validation passed.')
print(Counter(r['approval'] for r in roster))
print(f'{len(batch)*5} revised Bond Skills; implementation and play tests unverified.')
