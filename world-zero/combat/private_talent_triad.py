"""Fail-closed union of independent Warrior/Hunter/Mage training replacements."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

from canonical_drills import NS, build, verify
from front_guard_talent_trial import candidate as warrior
from hunter_aim_talent_trial import candidate as hunter
from mage_focus_talent_trial import candidate as mage

ROOT=f'data/{NS}/function/'
SHARED={ROOT+n+'.mcfunction' for n in ('load','operator/disarm','status','impact')}
IDENTITIES={
    'Warrior':('role/1','talent','owgt_gate','owgt_pick'),
    'Hunter':('role/3','hunter_talent','owhat_gate','owhat_pick'),
    'Mage':('role/4','mage_focus','owmft_gate','owmft_pick'),
}


def require(value,label):
    if not value:raise ValueError(label)


def additions(old,new):
    """A shared function can only add lines between literal stock lines."""
    canonical=old.splitlines()
    alternate=new.splitlines()
    result=defaultdict(list)
    i=0
    for line in alternate:
        if i<len(canonical) and line==canonical[i]:
            i+=1
        else:
            result[i].append(line)
    require(i==len(canonical),'shared canonical rule was removed, rewritten, or reordered')
    return result


def merge(base, specialists):
    keys=list(IDENTITIES)
    require(list(specialists)==keys,'expected exactly the three ordered class specializations')
    edits=defaultdict(dict)
    files=base.copy()
    for role,data in specialists.items():
        own,section,gate,pick=IDENTITIES[role]
        require(base.keys()<=data.keys(),'candidate omitted a canonical entry')
        allowed=SHARED|{ROOT+own+'.mcfunction'}
        for path,value in data.items():
            if path in base and base[path]==value:continue
            if path not in base:
                require(path.startswith(ROOT+section+'/') or
                        (path.startswith('origins-') and path.endswith('-trial.json')),
                        'unexpected new class package member '+path)
                require(path not in files,'duplicate new role-only entry '+path)
                files[path]=value
            elif path in allowed:
                edits[path][role]=value
            else:
                raise ValueError('one class attempted to change another class or target foundation: '+path)
    for path,changes in edits.items():
        if path not in SHARED:
            require(len(changes)==1,'multiple authorities for a private role')
            files[path]=next(iter(changes.values()))
            continue
        canonical=base[path].splitlines()
        inserts=defaultdict(list)
        for role,value in changes.items():
            own,section,gate,pick=IDENTITIES[role]
            delta=additions(base[path],value)
            for index,lines in delta.items():
                for statement in lines:
                    if path.endswith('/load.mcfunction') or path.endswith('/operator/disarm.mcfunction'):
                        require(f' {gate} ' in statement or statement.endswith(' '+pick) or
                            f' {pick} ' in statement,'shared lifecycle wrote outside its own gate or scratch')
                    elif path.endswith('/status.mcfunction'):
                        require(f'function {NS}:{section}/eligible run tellraw @s' in statement,
                                'shared status line does not recheck its own real class eligibility')
                    elif path.endswith('/impact.mcfunction'):
                        # Only two proven role-local damage augmentations are contemplated;
                        # neither can rewrite the fixed target or stock obstruction trace.
                        require(role in ('Hunter','Mage') and f' if score @s {pick} matches ' in statement
                                and 'owzp_class matches '+own[-1]+' ' in statement
                                and '@e[type=minecraft:husk,tag=owad.frostpine_dummy,nbt={NoAI:1b,' in statement
                                and statement.endswith(' 5 minecraft:player_attack by @s'),
                                'shared impact lost its existing private target or class identity')
                    require(statement not in inserts[index],'duplicate shared command')
                    inserts[index].append(statement)
        files[path]='\n'.join(row for i in range(len(canonical)+1)
             for row in (*inserts[i], *(canonical[i:i+1])))+'\n'
    # Leave every original private gate and actual ownership/walk restriction intact.
    for name in ('trace','bound_cast','world','player','session','geometry/witness'):
        require(files[ROOT+name+'.mcfunction']==base[ROOT+name+'.mcfunction'],
                'shared cast authority was changed')
    return files


def export(out,proof,job):
    pin=sha256(proof.read_bytes()).hexdigest()
    base=build(verify(proof,job),pin)
    values={'Warrior':warrior(proof,job),'Hunter':hunter(proof,job),'Mage':mage(proof,job)}
    files=merge(base,values)
    files['origins-private-talent-triad.json']=json.dumps({
      'schema':'origins/private-talent-triad/1','classes':list(IDENTITIES),
      'separate_off_gates':[v[2] for v in IDENTITIES.values()],
      'nativeCombinedGameplayVerified':False,'privateOnly':True,
      'proofSha256':pin,'replaceCanonicalDrillsOnly':True,'coinstallOtherDrills':False,
      'authorityScope':'unchanged Frostpine private Vanilla practice', 'canonicalBalanceApproved':False,
    },sort_keys=True)+'\n'
    with ZipFile(out,'x') as z:
        for path,contents in sorted(files.items()):
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),contents,ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('proof','job','out'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    export(a.out,a.proof,a.job)
