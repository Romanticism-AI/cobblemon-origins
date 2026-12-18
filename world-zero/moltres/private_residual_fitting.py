"""Deterministic OFF replacement of the exact private, already guarded workshop."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

BASE='264116552cdc3b458d3d8ec79adeab479295bf2794eb204c5c951fe9db1b97fd'
PROOF='origins-private-residual-fitting-proof.json'
PREFIX='data/origins_professions/function/'
USE='use/cistern_fitting/'
NS='origins_professions'
WEAR='owrh_uses3'
PICK='minecraft:wooden_pickaxe[custom_model_data=423232,custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
ANCHOR=(-896,104,673)

def fitting(q):
    return f'minecraft:copper_ingot[custom_data~{{origins_craft:{{key:"cistern_fitting",quality:{q}}}}},custom_model_data=423244]'

def say(t):
    return 'tellraw @s '+json.dumps({'text':t})

def branch(q):
    if q not in (2,3): raise ValueError('high-grade residual rescue only')
    x,y,z=ANCHOR
    terms=(
        'dimension minecraft:overworld',
        'score #armed owca_gate matches 1',
        'score #moltres owrp_gate matches 1',
        f'entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owrh.issued3,scores={{owz_realm=3,owz_entry_safe=..0,owrh_id=1..,owrh_rank=1..}},x={x+.5},y={y},z={z+.5},distance=..3]',
        f'function {NS}:court/moltres',
        'function origins_canonical_class:eligible/starter_slot_1',
        f'score @s {WEAR} matches 1..2',
        f'items entity @s weapon.mainhand {PICK}',
        f'items entity @s weapon.offhand {fitting(q)}',
    )
    return '\n'.join((
        *(f'execute unless {term} run return 0' for term in terms),
        'scoreboard players set @s owrp_ok 0',
        f'execute store success score @s owrp_ok run item modify entity @s weapon.offhand {NS}:consume_one',
        'execute unless score @s owrp_ok matches 1 run return 0',
        f'scoreboard players set @s {WEAR} 12',
        say(f'One Cistern Fitting Q{q} spent. Your Ashford Pick is back to 12 uses.'),
    ))+'\n'

def build(raw):
    if sha256(raw).hexdigest()!=BASE:
        raise ValueError('exact tested Moltres-reserve Workshop source required')
    with ZipFile(BytesIO(raw)) as z:
        if len(set(z.namelist()))!=len(z.namelist()): raise ValueError('duplicate source member')
        files={k:z.read(k) for k in z.namelist()}
    verify=json.loads(files['origins-canonical-workshop-proof.json'])
    if not verify['off_default'] or tuple(verify['courts']['moltres']['anchor'])!=ANCHOR:
        raise ValueError('exact Emberwell Workshop required')
    for q in (2,3):
        use=PREFIX+USE+str(q)+'.mcfunction'
        fallback=USE+'residual/'+str(q)
        key=PREFIX+fallback+'.mcfunction'
        old=files[use].decode()
        rule=f'execute unless score @s {WEAR} matches 0..0 run return run '
        if old.count(rule)!=1 or key in files or fitting(q) not in old or f'players add @s {WEAR} 12' not in old:
            raise ValueError('exact high-fitting debit/repair handler drift')
        files[use]=old.replace(rule,f'execute if score @s {WEAR} matches 1..2 run return run function {NS}:{fallback}\n'+rule).encode()
        files[key]=branch(q).encode()
    field=PREFIX+'field/moltres.mcfunction'
    current=files[field].decode()
    listing=current.splitlines()
    for q in (2,3):
        rows=[n for n,line in enumerate(listing) if f'[Use Cistern Fitting Q{q}]' in line]
        if len(rows)!=1 or 'Restores 10/12/12 uses.' not in listing[rows[0]]:
            raise ValueError('review explicitly on changed Workshop hint')
        n=rows[0]
        listing[n]=listing[n].replace('Restores 10/12/12 uses.',
            'Restores 12 from empty. At Emberwell, also restores a stuck 1-2-use pick to 12.')
    files[field]=('\n'.join(listing)+'\n').encode()
    files[PROOF]=(json.dumps({'source_workshop_sha256':BASE,'off_default':True,'replace_not_coinstall':True,
        'new_nodes_or_items':False,'canonical_runtime_promotion':False,'syntactic_review_only':True,
        'last_cut_cost':3,'eligible_residual_uses':[1,2],'exact_fit_grades':[2,3],'cap':12},sort_keys=True)+'\n').encode()
    return files

def write(path,raw):
    files=build(raw)
    with ZipFile(path,'x') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exact_workshop',type=Path); p.add_argument('out',type=Path)
    a=p.parse_args(); write(a.out,a.exact_workshop.read_bytes())
