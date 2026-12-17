"""Validate Stage II input and refuse to turn design completeness into runtime claims."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

ROLES={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'}
STAGES={'user_approved','agent_reviewed','pending'}

def validate(catalog):
    registry=catalog['registry']; batch=catalog['batch']
    assert len(registry)==90 and {x['id'] for x in registry}=={f'F{i:03}' for i in range(1,91)}
    assert len({x['species'].casefold() for x in registry})==90
    by_id={x['id']:x for x in registry}
    assert {x['class'] for x in registry}==ROLES
    for x in registry:
        assert x['approval'] in STAGES and x['implementation']=='not_verified'
        assert 1<=len(x['types'])<=2 and len(set(x['realms']))==len(x['realms'])
        assert set(x['realms'])<={'Articuno','Zapdos','Moltres'}
    assert len({x['id'] for x in batch})==len(batch)
    for kit in batch:
        assert kit['id'] in by_id
        assert kit.get('identity') and kit.get('passive',{}).get('effect') and kit.get('equipment')
        assert len(kit['skills'])==5 and len({s['name'].casefold() for s in kit['skills']})==5
        for skill in kit['skills']:
            assert type(skill['cooldown_s']) in (int,float) and 0<skill['cooldown_s']<=120
            assert type(skill['cast_s']) in (int,float) and 0<=skill['cast_s']<=12
            assert skill.get('target') and skill.get('effect')
            # Range or explicit single-target rules are legitimate. Arbitrary target caps on
            # true radius/cone/line geometry are not. This lint is conservative by design.
            if re.search(r'\b(?:radio|con[oe]|cuña|segmento|línea)\b',skill['target'],re.I):
                assert not re.search(r'(?:máximo|hasta)\s+\d+\s+(?:enemigos|hostiles|blancos|objetivos)',skill['target'],re.I),skill
    approvals=Counter(x['approval'] for x in registry)
    note=next(n for n in catalog['approvedNotes'] if n.startswith('F004:'))
    assert 'Quick Attack' in note and by_id['F004']['approval']=='user_approved'
    return {'roster':len(registry),'class_counts':dict(Counter(x['class'] for x in registry)),
            'approved_directions':approvals['user_approved'],'structured_kits':len(batch),
            'approval_notes':len(catalog['approvedNotes']),'proven_minecraft_kits':0,
            'implemented_by_current_optional_datapack':['F004: Quick Attack prototype'],
            'unproven_or_unimplemented':['F004: Keen Eye','Native Pokemon death attribution',
                                        'All complete five-skill class kits']}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path)
    a=p.parse_args();print(json.dumps(validate(json.loads(a.catalog.read_text())),ensure_ascii=False,indent=2))
