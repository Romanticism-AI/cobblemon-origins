"""Read the exact paid Tier-II custody record and repair shared wear at the signed court (OFF)."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from canonical_stormfern import NS as FERN, wrap
from stormlee_herbalist_tier2 import NS as QUALIFY, CMD,PROVENANCE

NS='origins_rootweave_paid_service'
P='data/'+NS+'/function/'
QUAL='b70241dab8a6af6d22390aafda491bb8fea4cd9a27dabe77d8f3e5e6fe1703e2'
FERN_PACK='294208e2bcfd386e6183d25ea2b624f621a6733299400a72b0826d6105ccf065'
G='owrr_gate'; INPUT='owrr_service'; SEEN='owrr_seen'; SESSION='owrr_session'
AGE='owrr_age'; OK='owrr_ok'; NOW='owrr_now'; WEAR='owrh_uses2'
STORE=NS+':private'
RESTORE=(8,10,12)


def need(ok,why):
    if not ok:raise ValueError(why)


def read(data,pin):
    need(sha256(data).hexdigest()==pin,'exact prior qualification and alternate Rootweave Bank packs required')
    with ZipFile(BytesIO(data)) as z:
        need(len(set(z.namelist()))==len(z.namelist()),'ambiguous pack members')
        return {k:z.read(k) for k in z.namelist()}


def guard(rule):return f'execute unless {rule} run return 0'
def call(k):return f'function {NS}:{k}'
def score(o,v,who='@s'):return f'score {who} {o} matches {v}'
def setv(o,v,who='@s'):return f'scoreboard players set {who} {o} {v}'
def say(s):return 'tellraw @s '+json.dumps({'text':s},ensure_ascii=False)
def op(o,v):return f'scoreboard players operation @s {o} {v}'
def item(owner='$(owner)'):
    return (f'minecraft:shears[custom_model_data={CMD},custom_data='
            f'{{{PROVENANCE}:{{realm:2,tier:2,issued:1b,owner:{owner}}}}},unbreakable={{}}]')


def build(qualification,provider):
    qual=read(qualification,QUAL);fern=read(provider,FERN_PACK)
    orig_access=qual[f'data/{QUALIFY}/function/access.mcfunction']
    orig_held=qual[f'data/{QUALIFY}/function/held_tier2.mcfunction']
    orig_ticket=qual[f'data/{QUALIFY}/function/held/ticket.mcfunction']
    need(b'owrh_uses2=0..12' in orig_access and b'owrh_uses2 matches 1..12' in orig_held
         and b'owhb_owner = @s owrh_id' in orig_held and b'$(owner)' in orig_ticket
         and b'x=672.5,y=79,z=290.5,distance=..0.75' in orig_access,
         'unexpected held-ticket or exact court ABI')
    for q,gain in enumerate(RESTORE,1):
        original=fern[f'data/{FERN}/function/service/grade/{q}.mcfunction']
        need(f'scoreboard players add @s {WEAR} {gain}'.encode() in original
             and f'score @s {WEAR} matches 0..{12-gain}'.encode() in original,
             'original wear cap, grade dosage or repair scope changed')
    out={}
    def put(k,*rows):out[P+k+'.mcfunction']='\n'.join(rows)+'\n'
    def write(k,v):out[k]=json.dumps(v,separators=(',',':'),sort_keys=True)+'\n'
    gate=guard(score(G,1,'#armed'))
    wipe=tuple(f'scoreboard players reset * {o}' for o in (INPUT,SEEN,SESSION,OK))
    delete=f'data remove storage {STORE} expected'
    put('load',*(f'scoreboard objectives add {o} dummy' for o in (G,SEEN,SESSION,AGE,OK,NOW)),
        f'scoreboard objectives add {INPUT} trigger',setv(G,0,'#armed'),*wipe,delete)
    put('operator/arm',guard('dimension minecraft:overworld'),guard(score('owhb_gate',1,'#armed')),
        guard(score('owxsf_gate',1,'#armed')),guard(f'function {QUALIFY}:court'),setv(G,1,'#armed'),'return 1')
    put('operator/disarm',setv(G,0,'#armed'),*wipe,delete,'return 1')
    put('access',gate,guard(f'function {QUALIFY}:access'),guard(score('owhb_rank',2)),
         guard('score @s owhb_owner = @s owrh_id'),guard(score(WEAR,'0..12')),
         'execute if entity @s[nbt={Health:0.0f}] run return 0','return 1')
    put('held',guard(call('access')),delete,
        f'execute store result storage {STORE} expected.owner int 1 run scoreboard players get @s owrh_id',
        setv(OK,0),f'execute store result score @s {OK} run {call("held/ticket")} with storage {STORE} expected',
        delete,f'return run scoreboard players get @s {OK}')
    put('held/ticket',guard(call('access')),'$'+guard('score @s owrh_id matches $(owner)'),
        '$'+guard('items entity @s weapon.mainhand '+item()),'return 1')
    put('fresh',guard(score(SEEN,'0..')),guard('score @s '+SESSION+' = @s owhb_logout'),
        op(AGE,'= #now '+NOW),op(AGE,'-= @s '+SEEN),
        guard(score(AGE,'0..1')),'return 1')
    put('offer',f'scoreboard players add @s owhb_logout 0',
        op(SEEN,'= #now '+NOW),op(SESSION,'= @s owhb_logout'),f'scoreboard players enable @s {INPUT}',
        f'execute unless entity @s[tag=owrr.intro] run '+say(
            f'Rootweave service: hold your bound shears and one Wrap offhand. /trigger {INPUT} opens choices.'),
        'tag @s add owrr.intro')
    menu=[{'text':'Rootweave service consumes the exact offhand Wrap grade. '}]
    for q,gain in enumerate(RESTORE,1):
        menu.append({'text':f'[Q{q}: +{gain}] ','color':'aqua',
                     'clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {q+1}'}})
    put('menu',guard(score(INPUT,1)),guard(call('fresh')),guard(call('held')),setv(INPUT,0),
        'tellraw @s '+json.dumps(menu,ensure_ascii=False))
    put('tick',f'execute store result score #now {NOW} run time query gametime',
        f'execute if score #armed {G} matches 1 as @a[scores={{{INPUT}=1}}] at @s run '+call('menu'),
        *(f'execute if score #armed {G} matches 1 as @a[scores={{{INPUT}={q+1}}}] at @s run '+call(f'repair/{q}')
          for q in (1,2,3)),
        f'scoreboard players reset * {INPUT}',
        f'execute if score #armed {G} matches 1 in minecraft:overworld positioned 672.5 79 290.5 '
        f'as @a[distance=..0.75] at @s if {call("held")} run {call("offer")}')
    for q,gain in enumerate(RESTORE,1):
        put(f'repair/{q}',guard(score(INPUT,q+1)),guard(call('fresh')),guard(call('held')),setv(INPUT,0),
            guard(f'items entity @s weapon.offhand {wrap(q)}'),
            f'execute unless {score(WEAR,f"0..{12-gain}")} run return run '+say(
                f'The whole Q{q} Wrap restores {gain} uses. Wait until they fit. No Wrap spent.'),
            setv(OK,0),f'execute store success score @s {OK} run item modify entity @s weapon.offhand {FERN}:consume_one',
            guard(score(OK,1)),setv(OK,0),f'scoreboard players add @s {WEAR} {gain}',
            say(f'Rootweave Shears serviced: +{gain} shared uses. One exact Q{q} Wrap spent.'),'return 1')
    write('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS optional paid Rootweave service (OFF)'}})
    for event in ('load','tick'):write(f'data/minecraft/tags/function/{event}.json',{'values':[NS+':'+event]})
    write('origins-rootweave-paid-service.json',{'schema':'origins/rootweave-paid-service/1','qualificationSha256':QUAL,
         'rootweaveBankSha256':FERN_PACK,'active':False,'nativePlayed':False,'requirements':'paid same-owner Tier II title and exact court',
         'canServiceZero':True,'doses':RESTORE,'wearCap':12,'usesOriginalSharedWear':True,
         'legacyServiceChanged':False,'noItemReissue':True,'noRankXpOrStock':True,'commercialClaim':False})
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for k,v in sorted(out.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v.encode(),ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('qualification','provider','out'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();body=build(a.qualification.read_bytes(),a.provider.read_bytes())
    with a.out.open('xb') as f:f.write(body)
    print(sha256(body).hexdigest())


if __name__=='__main__':main()
