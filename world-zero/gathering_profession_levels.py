"""Explicit OFF profession level candidate over exact current paid harvest completions."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from gathering_practice_candidate import LANES,fenced

PINS={
 'Frostpine':'0073250a10e432b9685d7ec146feeab5cfedab50c936fe87cf0bc01e6293b828',
 'Stormfern':'544e058ca4ddcbe87607955d4eeb533695bd57440cb7912f5f1eaa45f681232b',
 'Blackglass-Copper':'7ffdf71aa3db2bd0f6f849b23a0ee3ac8a9921b43a79f62a360b5330752ffe83',
}
OPTIONAL_PINS={**PINS,'Frostpine':'57be2e408308f42b907bc46794b85f5a26950f26ed056283a18454700e08813c',
 'Stormfern':'327bf0177e7261eb9d76ff91b05af35275af20feda1e48b77c411880ae58b01f'}
# Equal theoretical three-node, fully saturated cooldown exposure:
# 3 * 1200 / respawn * XP = 36 XP/min in every realm.
CADENCE={1:(600,6),2:(500,5),3:(700,7)}
CURVE=(0,24,54,96,150,222,312,420,558,720)


def replace(raw,lane,scoped=False):
    expected=(OPTIONAL_PINS if scoped else PINS)[lane.label]
    if sha256(raw).hexdigest()!=expected:raise ValueError('exact current canonical harvesting source required')
    src=fenced(raw);ns='origins_canonical_'+lane.provider;prefix=f'data/{ns}/function/'
    gate=f'owpg_g{lane.realm}';xp=f'owpg_x{lane.realm}';level=f'owpg_l{lane.realm}';prior=f'owpg_p{lane.realm}'
    load=prefix+'load.mcfunction';complete=[k for k in src if k.startswith(prefix+lane.final+'/') and k.endswith('.mcfunction')]
    if len(complete)!=3 or load not in src:raise ValueError('missing exact harvesting completions')
    cooldown,weight=CADENCE[lane.realm];out=src.copy()
    for key in complete:
        lines=src[key].decode().splitlines(keepends=True)
        denial=[i for i,line in enumerate(lines) if line.startswith(f'execute unless score @s {lane.receipt} matches 1 run return run ')]
        if len(denial)!=1 or not lines[-1].startswith('tellraw @s '):raise ValueError('missing paid slot receipt')
        for signal in lane.commit:
            where=[i for i,line in enumerate(lines) if signal in line]
            if not where or min(where)<=denial[0] or max(where)>=len(lines)-1:raise ValueError('commit witness misplaced')
        if not any(line.endswith(f' {cooldown}\n') and 'scoreboard players add #' in line for line in lines):raise ValueError('native node respawn drift')
        lines.insert(len(lines)-1,f'function {ns}:profession/award\n')
        out[key]=''.join(lines).encode()
    out[load]+=(''.join(f'scoreboard objectives add {k} dummy\n' for k in (gate,xp,level,prior))+f'scoreboard players set #armed {gate} 0\n').encode()
    def put(name,*lines):
        key=prefix+name+'.mcfunction'
        if key in out:raise ValueError('profession namespace collision')
        out[key]=('\n'.join(lines)+'\n').encode()
    def setv(obj,n):return f'scoreboard players set @s {obj} {n}'
    def call(name):return f'function {ns}:profession/{name}'
    def refuse(cond):return f'execute unless {cond} run return 0'
    put('operator/profession_arm',
        refuse('score #armed owca_gate matches 1'),refuse('score #armed owpa_gate matches 1'),
        f'scoreboard players set #armed {gate} 1','return 1')
    put('operator/profession_disarm',f'scoreboard players set #armed {gate} 0','return 1')
    put('profession/derive',setv(level,1),
        *(f'execute if score @s {xp} matches {required}.. run '+setv(level,n)
          for n,required in enumerate(CURVE[1:],2)))
    # Old rank/quality/tier and class XP fields are deliberately untouched.
    # Receipt guard exists both in final function and here; no player trigger.
    put('profession/award',refuse(f'score #armed {gate} matches 1'),
        refuse('dimension minecraft:overworld'),refuse(f'entity @s[type=minecraft:player,gamemode=adventure,scores={{owz_realm={lane.realm}}},nbt={{DeathTime:0s}}]'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        refuse(f'score @s {lane.receipt} matches 1'),
        f'scoreboard players add @s {xp} 0',refuse(f'score @s {xp} matches 0..{CURVE[-1]}'),
        call('derive'),f'scoreboard players operation @s {prior} = @s {level}',
        # Cap before adding; no experience overflow or extra rank.
        f'execute if score @s {xp} matches ..{CURVE[-1]-weight} run return run {call("add")}',
        f'execute if score @s {xp} matches {CURVE[-1]-weight+1}..{CURVE[-1]-1} run return run {call("final")}',
        'return 0')
    put('profession/add',f'scoreboard players add @s {xp} {weight}',f'return run {call("announce")}')
    put('profession/final',setv(xp,CURVE[-1]),f'return run {call("announce")}')
    action=json.dumps([{'text':lane.profession+' Lv'},{'score':{'name':'@s','objective':level}},
                       {'text':' · '},{'score':{'name':'@s','objective':xp}},{'text':f'/{CURVE[-1]} XP'}],separators=(',',':'))
    gained=json.dumps([{'text':lane.profession+' reached level ','color':'gold'},{'score':{'name':'@s','objective':level}}],separators=(',',':'))
    put('profession/announce',call('derive'),f'execute if score @s {level} > @s {prior} run tellraw @s {gained}',f'title @s actionbar {action}','return 1')
    out['origins-gathering-profession-levels.json']=(json.dumps({'schema':'origins/gathering-profession-levels/1','profession':lane.profession,
        'basePackSha256':expected,'curve':CURVE,'respawnTicks':cooldown,'experiencePerSuccess':weight,'cap':10,
        'startsOff':True,'classXP':False,'tierAuthority':False,'rateBalanceValidated':False},sort_keys=True)+'\n').encode()
    mem=BytesIO()
    with ZipFile(mem,'w') as z:
        for k,v in sorted(out.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return mem.getvalue()


def build(folder,output,scoped=False):
    values={lane.filename:replace((folder/lane.filename).read_bytes(),lane,scoped) for lane in LANES}
    output.mkdir()
    for n,raw in values.items():(output/n).write_bytes(raw)
    return {n:sha256(v).hexdigest() for n,v in values.items()}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('folder',type=Path);p.add_argument('output',type=Path);p.add_argument('--scoped-workshops',action='store_true');a=p.parse_args()
    print(json.dumps(build(a.folder,a.output,a.scoped_workshops),indent=2))
