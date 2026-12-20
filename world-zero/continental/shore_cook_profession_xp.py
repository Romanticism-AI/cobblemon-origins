"""OFF option: one global Cook receipt after an exact settled Shore Pith workshop order."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import crafting_profession_levels as cpx

PRACTICE='46d063a3f889951b1a2a01eef34773ba441fc2ab37a7525b1baaa12d81c24b18'
FIELD='df6859b9d88e75360cfd8a4d0955bc2911fa4ad9778bfe2cc42c9892be72ba25'
COMPANION='bdaf94c847c42b5c998f189064228c8e2452a575daa158207910c0377d9c1f71'
COMPANION_SCOPED='a239db367481d20db7503e5f23543c795121be76e45bde2ca44ea7fd46b0f277'
N='origins_private_shore_pith'
P=f'data/{N}/function/'
PREFIX='cook/profession/'
REQ='owcx_req';GAIN='owcx_gain';OLD='owcx_old'
XP=cpx.xp('cook');LV=cpx.lv('cook');FIRST=cpx.first(60)
WEIGHT=8
CAKE='minecraft:bread[custom_model_data=423245,custom_data={origins_craft:{key:"meltwater_cake",quality:1}}'
STOCK='minecraft:wheat[custom_data={origins_seed:{key:"river_pith",quality:1}},!minecraft:custom_model_data]'
SLOTS=tuple(f'{k}.{i}' for k,n in [('hotbar',9),('inventory',27)] for i in range(n))


def digest(raw): return sha256(raw).hexdigest()
def require(condition,error):
    if not condition:raise ValueError(error)
def read(raw):
    with ZipFile(BytesIO(raw)) as z:
        require(len(z.namelist())==len(set(z.namelist())),'repeated Cook package member')
        return {k:z.read(k) for k in z.namelist()}
def call(k):return f'function {N}:{PREFIX}{k}'


def _extend(files,companion,source_sha,companion_sha=COMPANION):
    """Structural transformation shared by tests. Only build() is the qualified output entry point."""
    files=dict(files)
    def put(k,*lines):
        path=P+PREFIX+k+'.mcfunction'
        require(path not in files,'Cook profession function collision')
        files[path]=('\n'.join(lines)+'\n').encode()
    def out(s):return cpx.text(s)
    member=P+'cook/order.mcfunction'
    order=files[member].decode().splitlines()
    stock=f'execute store result score @s owxsh_count run clear @s {STOCK} 0'
    debit=f'execute store result score @s owxsh_paid run clear @s {STOCK} 2'
    rollback=f'execute unless score @s owxsh_paid matches 2 run return run function {N}:cook/rollback'
    practice='execute if score @s owxsh_pract matches 0..2 run scoreboard players add @s owxsh_pract 1'
    capacity='execute unless score @s owxsh_slot matches 1..36 run return run tellraw @s '
    normal=('execute unless function '+N+':cook/eligible run return 0',
            'execute unless score @s owxsh_order matches 1 run return 0')
    require(tuple(order[:2])==normal and all(order.count(x)==1 for x in (stock,debit,rollback,practice)),
            'review exact paid Cook order')
    gate=[i for i,line in enumerate(order) if line.startswith(capacity)]
    require(len(gate)==1 and order.index(stock)<gate[0]<order.index(debit)<order.index(rollback)<order.index(practice),
            'Cake placement, exact two-Pith debit and local practice order must settle first')
    require([line for line in order if ' run clear ' in line]==[stock,debit],
            'unexpected additional Cook debit')
    require(not any('clear ' in line or 'give @s' in line or 'item replace' in line
                for line in order[order.index(practice)+1:]),'unexpected post-practice payment/output')
    for i,slot in enumerate(SLOTS,1):
        place=files[P+f'cook/place/{i}.mcfunction'].decode().splitlines()
        command=f'execute if score @s owxsh_slot matches 0 unless items entity @s {slot} * run function {N}:cook/place/{i}'
        require(order.count(command)==1 and order.index(stock)<order.index(command)<gate[0],
                'unexpected eligible placement control')
        require(len(place)==3 and place[1].startswith(
            f'execute unless items entity @s {slot} * store success score @s owxsh_ok run item replace entity @s {slot} with '+CAKE)
            and place[1].endswith(' 1') and place[2]==
            f'execute if score @s owxsh_ok matches 1 run scoreboard players set @s owxsh_slot {i}',
            'exact native Cake receipt changed')
    k=order.index(practice)+1
    order[k:k]=[f'scoreboard players set @s {REQ} 61',call('award')]
    files[member]=('\n'.join(order)+'\n').encode()
    objectives=(REQ,GAIN,OLD,XP,LV,FIRST)
    require(len(set(objectives))==len(objectives) and all(len(s)<=16 for s in objectives),
            'Cook objective identity conflict')
    for tag in objectives:
        needle=f'objectives add {tag} '.encode()
        for doc in (files,companion):
            require(not any(needle in v for k,v in doc.items() if k.endswith('.mcfunction')),
                    'existing craft pack already owns Cook objective')
    files[P+'load.mcfunction']+=(''.join(f'scoreboard objectives add {s} dummy\n' for s in objectives)
        +f'scoreboard players reset * {REQ}\n').encode()
    need=cpx.refuse
    put('derive',f'scoreboard players set @s {LV} 1',
        *(f'execute if score @s {XP} matches {v}.. run scoreboard players set @s {LV} {n}'
          for n,v in enumerate(cpx.CURVE[1:],2)))
    put('award',
        need(f'score @s {REQ} matches 61'),f'scoreboard players reset @s {REQ}',
        need(f'score #armed {cpx.G} matches 1'),
        need('score #armed owca_gate matches 1'),need('score #armed owpa_gate matches 1'),
        need('dimension minecraft:overworld'),
        need('entity @s[type=minecraft:player,gamemode=adventure,scores={owz_realm=1},nbt={DeathTime:0s}]'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        need(f'function {N}:cook/eligible'),need('score @s owxsh_order matches 1'),
        need('score @s owxsh_slot matches 1..36'),need('score @s owxsh_ok matches 1'),need('score @s owxsh_paid matches 2'),
        f'scoreboard players add @s {FIRST} 0',need(f'score @s {FIRST} matches 0..1'),
        f'scoreboard players add @s {XP} 0',need(f'score @s {XP} matches 0..{cpx.CURVE[-1]}'),
        f'scoreboard players set @s {GAIN} {WEIGHT}',
        f'execute if score @s {FIRST} matches 0 run scoreboard players add @s {GAIN} {WEIGHT}',
        f'scoreboard players set @s {FIRST} 1',
        call('derive'),f'scoreboard players operation @s {OLD} = @s {LV}',
        f'scoreboard players operation @s {XP} += @s {GAIN}',
        f'execute if score @s {XP} matches {cpx.CURVE[-1]+1}.. run scoreboard players set @s {XP} {cpx.CURVE[-1]}',
        call('derive'),
        f'execute if score @s {LV} > @s {OLD} run tellraw @s '+out([{'text':'Cook reached level ','color':'gold'},
             {'score':{'name':'@s','objective':LV}}]),
        'title @s actionbar '+out([{'text':'Cook Lv'},{'score':{'name':'@s','objective':LV}},
             {'text':' · '},{'score':{'name':'@s','objective':XP}},{'text':f'/{cpx.CURVE[-1]} XP'}]),
        'return 1')
    files['origins-shore-cook-profession-xp.json']=(out(dict(schema='origins/cook-profession-levels/1',
        baseShorePackSha256=source_sha,workshopCraftXpSha256=companion_sha,curve=cpx.CURVE,
        professionLevelGlobal=True,paidCookQ1=WEIGHT,firstPaidRecipeBonus=WEIGHT,gradeGateChanged=False,
        localPaidPracticeChanged=False,backfilled=False,fishingXp=False,nativePlayed=False,active=False))+'\n').encode()
    return files


def build(raw,workshop_xp):
    source=digest(raw)
    require(source in {PRACTICE,FIELD},'requires exact reviewed prior Shore Cook package')
    peer_sha=digest(workshop_xp)
    require(peer_sha in {COMPANION,COMPANION_SCOPED},'requires exact optional Workshop Craft XP companion')
    peer=read(workshop_xp)
    evidence=json.loads(peer['origins-crafting-profession-levels.json'])
    require(evidence['curve']==list(cpx.CURVE) and evidence['firstRecipeBaseBonus'] is True
            and evidence['professionLevelsGlobal'] is True and evidence['active'] is False
            and evidence['cookSourceMounted'] is False
            and f'scoreboard players set #armed {cpx.G} 0\n'.encode()
                in peer[cpx.P+'load.mcfunction'],
            'Workshop Craft XP companion semantics differ')
    return _extend(read(raw),peer,source,peer_sha)


def bundle(raw,workshop_xp):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(build(raw,workshop_xp).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('shore','workshop-xp','out'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    data=bundle(a.shore.read_bytes(),a.workshop_xp.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    print(digest(data))
