"""Offline diagnostic for the nine unapproved, immutable Guardian proposals."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
from guardian_loadouts import compile_loadouts
from rooted_guardians import native_index

STAT_PROVIDER='com/cobblemon/mod/common/pokemon/stat/CobblemonStatProvider.class'
STATS=('hp','attack','defence','special_attack','special_defence','speed')
APPROVED_SCOPE=False  # This script must not authorize an encounter.


def neutral_stat(stat, base, level, iv):
    """Default pinned Cobblemon provider, neutral Nature, EV=0, effective IV."""
    if (stat not in STATS or type(base) is not int or not 1<=base<=255
            or type(level) is not int or not 1<=level<=100 or type(iv) is not int or not 0<=iv<=31):
        raise ValueError('outside neutral comparison domain')
    if stat=='hp':
        return (2*base+iv+100)*level//100+10
    return (2*base+iv)*level//100+5


def report(catalog,jar,milestones):
    original=compile_loadouts(catalog,jar,milestones)
    if original['activation'] is not False or original['runtimeAssignment'] is not False:
        raise ValueError('comparison cannot consume an active authority')
    index=native_index(jar)
    rows=[]
    with ZipFile(jar) as z:
        provider=sha256(z.read(STAT_PROVIDER)).hexdigest()
        for row in original['rows']:
            creature=row['species'].partition(':')[2]
            if creature=='shedinja' or row['form']!='standard':
                raise ValueError('non-standard health formula')
            native=json.loads(z.read(index[creature]))
            types=tuple(t for t in (native['primaryType'],native.get('secondaryType')) if t)
            if not types or any(not isinstance(t,str) or not t.islower() for t in types):
                raise ValueError('unexpected native species type')
            level=row['nativeLevel']
            stats={key:{'iv0':neutral_stat(key,native['baseStats'][key],level,0),
                        'iv31':neutral_stat(key,native['baseStats'][key],level,31)} for key in STATS}
            lanes=[]
            for m in row['moveOrder']:
                kind=m['category']
                if kind=='Status':
                    lanes.append({'move':m['id'],'category':kind,'statusOnly':True})
                    continue
                stat={'Physical':'attack','Special':'special_attack'}[kind]
                stab=m['type'].lower() in types
                # Twice the comparison index keeps .5 exact. This is not
                # damage: no target defenses, resistances, abilities, random
                # roll, field conditions, modifiers or turn order are assumed.
                numerator=m['basePower']*(3 if stab else 2)
                lanes.append({'move':m['id'],'category':kind,'stab':stab,'target':m['target'],
                              'basePower':m['basePower'],'relevantStat':stat,
                              'pressureTimesTwo':{iv:numerator*v for iv,v in stats[stat].items()}})
            rows.append({'dungeon':row['dungeon'],'levelGate':row['level'],'proposalSpecies':row['species'],
                         'nativeLevel':level,'minimumParticipants':row['partyMinimum'],
                         'types':types,'neutralStats':stats,'moveLanes':lanes,
                         'topNeutralPressureTimesTwo':{iv:max(m['pressureTimesTwo'][iv] for m in lanes if not m.get('statusOnly'))
                                                      for iv in ('iv0','iv31')},
                         'defaultFormAbilityOptions':native['abilities']})
    return {'schema':'origins/dormant-guardian-neutral-baseline/1','activation':False,
            'authorization':APPROVED_SCOPE,'nativeBattleExecuted':False,
            'source':{**original['sources'],'defaultStatProviderClassSha256':provider},
            'method':{'EV':0,'nature':'neutral','effectiveIV':[0,31],
                      'pressureTimesTwo':'2 * attack-stat * move-base-power * own-type bonus (1 or 1.5); not damage',
                      'spreadRule':'per-target index only; no doubles damage reduction or target-count multiplier'},
            'rows':rows}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('catalog','jar'):p.add_argument(n,type=Path)
    p.add_argument('--milestones',type=Path,default=Path(__file__).with_name('milestones.json'))
    a=p.parse_args()
    print(json.dumps(report(a.catalog,a.jar,a.milestones),indent=2,sort_keys=True))
