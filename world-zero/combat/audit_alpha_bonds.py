"""Compare approved catalog roles with actual Alpha adoption, without enabling any Bonds."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

BASE=('Warrior','Rogue','Hunter','Mage','Priest')
REALMS=('Articuno','Zapdos','Moltres')
ALPHA={name:i for i,name in enumerate(BASE,1)}
REGISTRY={**ALPHA,'Guardian':6}
CAT_ROLE=re.compile(r'F[0-9]{3}\Z')


def audit(catalog,pack):
    raw=catalog.read_bytes()
    data=json.loads(raw)
    with ZipFile(pack) as z:
        key='origins-class-capabilities.json'
        members=[e for e in z.infolist() if e.filename==key]
        if len(members)!=1 or members[0].file_size>64_000:
            raise ValueError('No exact class capabilities member')
        classes=json.loads(z.read(members[0]))
    if (classes.get('selectableRoleIds')!=ALPHA or classes.get('roleIds')!=REGISTRY
            or classes.get('reservedRoleIds')!=[6] or classes.get('nativeCombatVerified') is not False):
        raise ValueError('Class roster changed: review which catalog roles the Alpha can really adopt')
    families=data.get('registry')
    if not isinstance(families,list) or len(families)!=90:
        raise ValueError('Expected the exact ninety-family design inventory')
    profiles=[]
    seen=set()
    for family in families:
        id_=family.get('id')
        name=family.get('species')
        role=family.get('class')
        approval=family.get('approval')
        rr=family.get('realms')
        if (not isinstance(id_,str) or not CAT_ROLE.fullmatch(id_) or id_ in seen
                or not isinstance(name,str) or not name or role not in REGISTRY
                or approval not in ('user_approved','agent_reviewed') or not isinstance(rr,list)
                or not rr or len(set(rr))!=len(rr) or any(r not in REALMS for r in rr)):
            raise ValueError('Invalid family role, source approval or habitat identity')
        seen.add(id_)
        profiles.append({'id':id_,'name':name,'role':role,'approval':approval,'realms':rr})
    if seen!={f'F{i:03d}' for i in range(1,91)}:
        raise ValueError('Changed family index')
    missing=[p for p in profiles if p['role'] not in ALPHA]
    user_blocked=[p['name'] for p in missing if p['approval']=='user_approved']
    matrix={}
    for realm in REALMS:
        choices=[p for p in profiles if realm in p['realms']]
        all_roles=Counter(p['role'] for p in choices)
        reviewed_roles=Counter(p['role'] for p in choices if p['approval']=='user_approved')
        matrix[realm]={role:{'catalog_families':all_roles[role],'user_approved_designs':reviewed_roles[role],
                             'player_can_select_role':role in ALPHA} for role in REGISTRY}
    return {'schema':'origins/alpha-bond-roster-gap/1','catalog_sha256':sha256(raw).hexdigest(),
            'canonical_class_pack_sha256':sha256(pack.read_bytes()).hexdigest(),
            'selectable_roles':list(ALPHA),'working_bonds_certified_by_this_report':0,
            'reserved_role_families':missing,'user_approved_reserved_role_species':user_blocked,
            'realm_design_counts':matrix,'class_assignments_changed':False,
            'scope':'catalog-versus-menu only; design approval does not prove native availability or acquisition'}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('catalog',type=Path)
    p.add_argument('pack',type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.catalog,a.pack),ensure_ascii=False,indent=2))
