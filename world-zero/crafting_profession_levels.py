"""Private source-only crafting XP, awarded after existing paid workshop transaction."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json

PIN='308a9fe4f9e24b17dd22e3429d6ce1e0b06fbf5c605bfcb7eae78337b234e356'
OPTIONAL_PIN='916183fa0150a9f3a17c909adeb114d275d9825a5388d34b7a354dcbd6824b6e'
P='data/origins_professions/function/'
N='origins_professions'
CURVE=(0,16,40,80,132,196,272,360,460,576)
RECIPES={
 'frostiron_brace':(1,'articuno','Artisan','art',10,10),
 'stormfern_wrap':(2,'zapdos','Artisan','art',8,20),
 'reedlock_poultice':(2,'zapdos','Alchemist','alch',12,30),
 'blackglass_rivet':(3,'moltres','Blacksmith','black',8,40),
 'cistern_fitting':(3,'moltres','Artisan','art',12,50),
}
SUFFIX={'art':'Artisan','alch':'Alchemist','black':'Blacksmith'}
G='owcpx_gate';REQ='owcpx_req';GAIN='owcpx_gain';OLD='owcpx_old'
def xp(k):return f'owcpx_{k}_xp'
def lv(k):return f'owcpx_{k}_lv'
def first(code):return f'owcpx_f{code}'
def need(ok,why):
    if not ok:raise ValueError(why)
def refuse(cond):return f'execute unless {cond} run return 0'
def call(n):return f'function {N}:craft_profession/{n}'
def text(value):return json.dumps(value,separators=(',',':'))

def build(raw,optional=False):
    expected=OPTIONAL_PIN if optional else PIN
    need(sha256(raw).hexdigest()==expected,'Exact paid workshop source required')
    with ZipFile(BytesIO(raw)) as z:
        need(len(z.namelist())==len(set(z.namelist())),'Duplicate workshop member')
        files={n:z.read(n) for n in z.namelist()}
    def put(name,*lines):
        k=P+'craft_profession/'+name+'.mcfunction'
        need(k not in files,'Craft XP namespace collision')
        files[k]=('\n'.join(lines)+'\n').encode()
    objectives=(G,REQ,GAIN,OLD,*(first(r[-1]) for r in RECIPES.values()),*(f'owcpx_{k}_{s}' for k in SUFFIX for s in ('xp','lv')))
    need(len(objectives)==len(set(objectives)) and all(len(o)<=16 for o in objectives),'Invalid scoreboard objectives')
    files[P+'load.mcfunction']+=(''.join(f'scoreboard objectives add {o} dummy\n' for o in objectives)+
        f'scoreboard players set #armed {G} 0\nscoreboard players reset * {REQ}\n').encode()
    put('arm',refuse('score #armed owca_gate matches 1'),refuse('score #armed owpa_gate matches 1'),
        f'scoreboard players set #armed {G} 1','return 1')
    put('disarm',f'scoreboard players set #armed {G} 0',f'scoreboard players reset * {REQ}','return 1')
    for key,name in SUFFIX.items():
        put('derive/'+key,f'scoreboard players set @s {lv(key)} 1',
            *(f'execute if score @s {xp(key)} matches {i}.. run scoreboard players set @s {lv(key)} {n}' for n,i in enumerate(CURVE[1:],2)))
        put('commit/'+key,
            f'scoreboard players add @s {xp(key)} 0',
            refuse(f'score @s {xp(key)} matches 0..{CURVE[-1]}'),
            call('derive/'+key),f'scoreboard players operation @s {OLD} = @s {lv(key)}',
            f'scoreboard players operation @s {xp(key)} += @s {GAIN}',
            f'execute if score @s {xp(key)} matches {CURVE[-1]+1}.. run scoreboard players set @s {xp(key)} {CURVE[-1]}',
            call('derive/'+key),
            f'execute if score @s {lv(key)} > @s {OLD} run tellraw @s '+text([{'text':name+' reached level ','color':'gold'},{'score':{'name':'@s','objective':lv(key)}}]),
            'title @s actionbar '+text([{'text':name+' Lv'},{'score':{'name':'@s','objective':lv(key)}},{'text':' · '},{'score':{'name':'@s','objective':xp(key)}},{'text':f'/{CURVE[-1]} XP'}]),
            'return 1')
    for recipe,(realm,district,profession,suffix,weight,code) in RECIPES.items():
        for q in (1,2,3):
            path=f'{recipe}/{q}';member=P+'craft/'+path+'.mcfunction'
            lines=files[member].decode().splitlines()
            give=[i for i,x in enumerate(lines) if x.startswith('execute store success score @s owrp_ok run give @s ')]
            receipt=[i for i,x in enumerate(lines) if x=='execute unless score @s owrp_ok matches 1 run return 0']
            practice=[i for i,x in enumerate(lines) if x==f'scoreboard players add @s owrp_{realm}_{suffix} 1']
            rank=[i for i,x in enumerate(lines) if x==f'scoreboard players add @s owrp_rank{realm} 1']
            need(len(give)==len(receipt)==len(practice)==len(rank)==1 and give[0]<receipt[0]<rank[0]<practice[0],'Paid practice boundary changed')
            need(any('clear @s ' in x for x in lines[receipt[0]+1:rank[0]]),'No actual payment after successful give')
            need(not any('clear @s ' in x or 'give @s ' in x for x in lines[practice[0]+1:]),'Unexpected post-practice transaction')
            i=practice[0]+1;lines[i:i]=[f'scoreboard players set @s {REQ} {code+q}',call('award/'+path)]
            files[member]=('\n'.join(lines)+'\n').encode()
            # First paid recipe bonus is global to the recipe, never a bonus
            # for repeating Q1->Q2->Q3 or moving between realms.
            gain=weight+2*(q-1);marker=first(code)
            put('award/'+path,
                refuse(f'score @s {REQ} matches {code+q}'),
                f'scoreboard players reset @s {REQ}',refuse(f'score #armed {G} matches 1'),
                refuse(f'score #{district} owrp_gate matches 1'),
                refuse('dimension minecraft:overworld'),refuse(f'entity @s[type=minecraft:player,gamemode=adventure,scores={{owz_realm={realm}}},nbt={{DeathTime:0s}}]'),
                'execute if entity @s[nbt={Health:0.0f}] run return 0',
                refuse(f'function {N}:court/{district}'),
                refuse('score @s owrp_ok matches 1'),
                f'scoreboard players add @s {marker} 0',refuse(f'score @s {marker} matches 0..1'),
                f'scoreboard players add @s {xp(suffix)} 0',refuse(f'score @s {xp(suffix)} matches 0..{CURVE[-1]}'),
                f'scoreboard players set @s {GAIN} {gain}',
                f'execute if score @s {marker} matches 0 run scoreboard players add @s {GAIN} {weight}',
                f'scoreboard players set @s {marker} 1',
                f'return run {call("commit/"+suffix)}')
    files['origins-crafting-profession-levels.json']=(text({'schema':'origins/crafting-profession-levels/1','basePackSha256':expected,
        'curve':CURVE,'professionLevelsGlobal':True,'localPaidPracticeUnchanged':True,'experienceGradeBonus':2,
        'firstRecipeBaseBonus':True,'active':False,'cookSourceMounted':False,'skinningSourceMounted':False,
        'tierOrGradeGateChanged':False,'nativePlayed':False,'recipes':{r[2]+':'+k:r[4] for k,r in RECIPES.items()}})+'\n').encode()
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--scoped-workshops',action='store_true')
    a=p.parse_args();data=build(a.source.read_bytes(),a.scoped_workshops)
    with a.out.open('xb') as f:f.write(data)
    print(sha256(data).hexdigest())
