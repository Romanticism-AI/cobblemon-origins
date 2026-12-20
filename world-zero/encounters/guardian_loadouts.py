"""Compile exact, non-authorizing pre-battle Guardian loadout proposals."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

from rooted_guardians import compile_contract, native_index

TABLE={
    'moraine': ('swinub',('powdersnow','tackle'),'Ice pressure and a simple neutral fallback.'),
    'iceglass': ('snorunt',('powdersnow','astonish','leer'),'Ice pressure, low-power flinch and one defense tell.'),
    'whiteout': ('sneasel',('scratch','leer'),'Fast physical guardian; Feint Attack is Past-format in this jar. Do not invent early Ice/Dark attacks.'),
    'reedglass': ('poliwag',('watergun',),'Low-power Water primer. Exclude sleep; Bubble and Water Sport are Past-format.'),
    'fulgar': ('magnemite',('thundershock','tackle'),'Electric pressure without magnet-bomb or extra guaranteed paralysis.'),
    'thunderhead': ('luxray',('thundershock','tackle','leer'),'High native Attack already matters; no Electric Terrain or Charge stacking.'),
    'cinderline': ('numel',('ember','tackle','growl'),'Conservative Fire primer, without Magnitude.'),
    'blackglass': ('rhyhorn',('smackdown','tackle','tailwhip'),'Rock and defense pressure without multi-strike or later Bulldoze.'),
    'ashencrown': ('camerupt',('ember','tackle','growl'),'Fire and mass at capstone; exclude Fissure, Magnitude, Eruption and higher-power coverage.'),
}
NATIVE_LEVEL={3:5,6:8,10:10}
FORBIDDEN={'fissure','eruption','magnitude','guillotine','sheercold','horndrill',
           'hypnosis','spore','sleeppowder','electricterrain','charge','doubleteam','minimize','taunt'}
STATUS={'leer','growl','tailwhip'}
KEY=re.compile(r'[a-z][a-z0-9]{0,35}')
LEVEL_MOVE=re.compile(r'([0-9]{1,3}):([a-z][a-z0-9]{0,35})')
MOVE_BLOCK=re.compile(r'^  (?:"([a-z0-9]+)"|([a-z0-9]+)): \{\n(.*?)^  \},?$',re.M|re.S)


def native_move(move, body):
    def field(name):
        m=re.findall(r'^    '+name+r': ([^,\n]+),?$',body,re.M)
        if len(m)!=1:
            raise ValueError('missing or ambiguous native move field: '+move+'/'+name)
        return json.loads(m[0])
    if not KEY.fullmatch(move) or move in FORBIDDEN or re.search(
            r'^    (?:isNonstandard|ohko|damage(?:Callback)?|basePowerCallback|multihit|selfdestruct|forceSwitch|weather|terrain|pseudoWeather):',
            body,re.M):
        raise ValueError('disallowed battle metadata: '+move)
    fields={k:field(k) for k in ('name','basePower','category','type','pp','priority','target','accuracy')}
    power,category=fields['basePower'],fields['category']
    if fields['priority']!=0 or type(fields['pp']) is not int or not 10<=fields['pp']<=40:
        raise ValueError('unexpected native tempo: '+move)
    if fields['accuracy']!=100 or ((category=='Status')!=(move in STATUS)):
        raise ValueError('undesired move accuracy or status policy: '+move)
    # Powder Snow is the only damaging spread move in these proposals:
    # exactly 40 BP, on the two early Ice families, never in capstones.
    explicit_spread=move=='powdersnow' and power==40 and fields['target']=='allAdjacentFoes'
    if (category=='Status' and power!=0 or category!='Status' and
            (type(power) is not int or not 30<=power<=50 or fields['target']!='normal' and not explicit_spread)):
        raise ValueError('reviewed damage budget exceeded: '+move)
    block=body.splitlines()
    if '    secondary: {' in block:
        i=block.index('    secondary: {')
        chance=re.fullmatch(r'      chance: ([0-9]+),',block[i+1])
        effect=re.fullmatch(r'      (status|volatileStatus): "([a-z]+)",?',block[i+2])
        if chance and effect:
            fields['secondaryEffect']={'chancePct':int(chance[1]),'kind':effect[1],'id':effect[2]}
    return fields


def rows_for(contract, species, moves):
    if contract['activation'] is not False or len(contract['rows'])!=9:
        raise ValueError('only nine dormant rooted proposals are supported')
    result=[];used=set()
    for original in contract['rows']:
        dungeon=original['dungeon']
        if dungeon in used or original['status']!='proposed' or original['rewardPolicy'] is not None:
            raise ValueError('no duplicate, activation, or reward policy permitted')
        used.add(dungeon)
        name,selected,note=TABLE[dungeon]
        if (original['species']!='cobblemon:'+name or original['form']!='standard' or
                len(selected)!=len(set(selected)) or not 1<=len(selected)<=3):
            raise ValueError('unsupported rooted identity or loadout')
        native=NATIVE_LEVEL[original['level']]
        learn={}
        for entry in species[name]['moves']:
            if m:=LEVEL_MOVE.fullmatch(entry):
                prior=learn.get(m[2],10_000)
                learn[m[2]]=min(prior,int(m[1]))
        out=[]
        for move in selected:
            if move not in learn or learn[move]>native:
                raise ValueError('move not naturally available at native level: '+name+'/'+move)
            out.append({'id':move,'learnedAt':learn[move],**native_move(move,moves[move])})
        if not any(r['basePower'] for r in out) or sum(not r['basePower'] for r in out)>1:
            raise ValueError('need actual attack and at most one debuff')
        result.append({**original,'characterGate':original['level'],'nativeLevel':native,'moveOrder':out,
                       'scopeNote':note,'canAuthorizeOrAssign':False})
    if used!=set(TABLE):
        raise ValueError('missing exact Guardian proposal')
    return result


def compile_loadouts(catalog,jar,milestones):
    contract=compile_contract(catalog,jar,milestones)
    index=native_index(jar)
    with ZipFile(jar) as c:
        data={s:json.loads(c.read(index[s])) for s,_,_ in TABLE.values()}
        with ZipFile(BytesIO(c.read('data/cobblemon/showdown.zip'))) as sd:
            raw=sd.read('data/moves.js')
    seen={}
    for match in MOVE_BLOCK.finditer(raw.decode()):
        key=match[1] or match[2]
        if key in seen:
            raise ValueError('duplicate native move metadata')
        seen[key]=match[3]
    compiled=rows_for(contract,data,seen)
    return {'schema':'origins/native-guardian-loadout-proposals/1','sources':{
                **contract['sources'],'showdownMovesSha256':sha256(raw).hexdigest()},
            'activation':False,'runtimeAssignment':False,'legalNativeLearnsetsChecked':True,
            'nativeCombatBalancedInClient':False,'rows':compiled}


def java_table(contract):
    """Generated exact expected observation profile; authority is deliberately absent."""
    lines=['package origins.nativeproof;','','import java.util.List;','',
           'final class GuardianLoadoutSpec {',
           '    record MoveSpec(String id,int pp) {}',
           '    record Target(String species,int nativeLevel,List<MoveSpec> moves) {}',
           '    static Target target(String dungeon) {',
           '        return switch (dungeon) {']
    for row in contract['rows']:
        moves=', '.join(f'new MoveSpec("{m["id"]}",{m["pp"]})' for m in row['moveOrder'])
        lines.append(f'            case "{row["dungeon"]}" -> new Target("{row["species"]}",{row["nativeLevel"]},List.of({moves}));')
    lines+=['            default -> null;','        };','    }','}']
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('catalog','jar','out'):
        p.add_argument('--'+n,required=True,type=Path)
    p.add_argument('--milestones',type=Path,default=Path(__file__).with_name('milestones.json'))
    p.add_argument('--java-out',type=Path)
    a=p.parse_args()
    report=compile_loadouts(a.catalog,a.jar,a.milestones)
    with a.out.open('x') as f:json.dump(report,f,indent=2,sort_keys=True);f.write('\n')
    if a.java_out:
        with a.java_out.open('x') as f:f.write(java_table(report))
