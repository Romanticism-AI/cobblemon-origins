"""OFF paid-delivery replacement for the exact integrated canonical Workshop pack."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from crafting_profession_levels import N,P,RECIPES,REQ

PIN='a239db367481d20db7503e5f23543c795121be76e45bde2ca44ea7fd46b0f277'
SCOPED_BASE='916183fa0150a9f3a17c909adeb114d275d9825a5388d34b7a354dcbd6824b6e'
SLOTS=tuple(f'{k}.{i}' for k,n in [('hotbar',9),('inventory',27)] for i in range(n))
SORT={'frostpine_timber':120,'frostiron_ingot':130,'stormfern_fiber':140,'copper':100}
SLOT='owtx_slot';PAID='owtx_paid';DEBIT='owtx_debit'
OUT='execute store success score @s owrp_ok run give @s '
RECEIPT='execute unless score @s owrp_ok matches 1 run return 0'
SPACE='execute unless function '+N+':space run return '
CLEAR=re.compile(r'clear @s (minecraft:.+) ([1-9][0-9]*)\Z')


def need(test,why):
    if not test:raise ValueError(why)
def call(path):return f'function {N}:conservation/{path}'
def say(text):return 'tellraw @s '+json.dumps(dict(text=text),separators=(',',':'))


def build(raw):
    need(sha256(raw).hexdigest()==PIN,'requires exact integrated scoped Workshop+crafting XP')
    with ZipFile(BytesIO(raw)) as z:
        need(len(z.namelist())==len(set(z.namelist())),'unexpected repeated pack member')
        out={n:z.read(n).decode() for n in z.namelist()}
    opts=json.loads(out['origins-crafting-profession-levels.json'])
    need(opts['basePackSha256']==SCOPED_BASE and opts['active'] is False and
         opts['firstRecipeBaseBonus'] is True and opts['tierOrGradeGateChanged'] is False,
         'unknown integrated paid progression scope')
    def resource(k):return P+k+'.mcfunction'
    def read(k):return out[resource(k)].splitlines()
    def write(k,ls):out[resource(k)]='\n'.join(ls)+'\n'
    def fresh(k,ls):
        need(resource(k) not in out,'conservation function collision')
        write(k,ls)
    def select(line):return line.replace('function '+N+':space',call('select_slot'),1)
    def write_delivery(path,code,item):
        fresh('conservation/deliver/'+path,[
            f'execute unless score @s {PAID} matches {code} run return 0',
            f'scoreboard players reset @s {PAID}',
            'scoreboard players set @s owrp_ok 0',
            *(f'execute if score @s {SLOT} matches {i} unless items entity @s {slot} * '
              f'store success score @s owrp_ok run item replace entity @s {slot} with {item} 1'
              for i,slot in enumerate(SLOTS,1)),
            f'scoreboard players reset @s {SLOT}',
            'return run scoreboard players get @s owrp_ok',
        ])

    def order(path,code,cost_mode,finish):
        rows=read(path)
        placements=[i for i,v in enumerate(rows) if v.startswith(OUT)]
        need(len(placements)==1 and rows.count(RECEIPT)==1,'missing unique original output receipt '+path)
        i=placements[0];j=finish(rows)
        need(i>=1 and rows[i-1].startswith(SPACE) and rows[i+1]==RECEIPT and j>i+2
            and rows[i].endswith(' 1'),'changed payment or delivery shape '+path)
        payload=rows[i].removeprefix(OUT).removesuffix(' 1')
        debits=rows[i+2:j]
        if cost_mode=='exact':
            converted=[]
            expected_count=1 if path.startswith('sort/') else 2
            need(len(debits)==expected_count,'wrong exact cost length '+path)
            target_items=set()
            for v in debits:
                match=CLEAR.fullmatch(v)
                need(match is not None and match[2]=='1' and match[1] not in target_items,
                     'unreviewed individual native debit '+path)
                target_items.add(match[1])
                converted.extend((f'scoreboard players set @s {DEBIT} 0',
                    f'execute store result score @s {DEBIT} run '+v,
                    f'execute unless score @s {DEBIT} matches 1 run return run '+say(
                        'Workshop payment could not be verified. No item or practice was issued.')))
            debits=converted
        else:
            initial=[i for i,v in enumerate(debits) if v.startswith('scoreboard players set @s owrp_due ')]
            gates=[i for i,v in enumerate(debits) if v=='execute unless score @s owrp_due matches 0 run return 0']
            need(len(initial)==len(gates) in (1,2) and gates[-1]==len(debits)-1 and all(
                 a<b for a,b in zip(initial,gates,strict=True)) and any('run clear @s ' in x for x in debits),
                 'unreviewed mixed-grade cost receipts '+path)
            need(all(not ('give ' in v or 'item replace' in v) for v in debits),
                 'payment segment must not grant stock')
        write_delivery(path,code,payload)
        out_lines=[f'scoreboard players reset @s {PAID}',f'scoreboard players reset @s {SLOT}',
            *rows[:i-1],select(rows[i-1]),*debits,
            f'scoreboard players set @s {PAID} {code}',call('deliver/'+path),
            'execute unless score @s owrp_ok matches 1 run return run '+say(
                'Workshop output slot became invalid. No item or practice was issued.'),
            *rows[j:]]
        write(path,out_lines)

    def start_recipe(rows,realm,profession):
        rank=f'scoreboard players add @s owrp_rank{realm} 1'
        practice=f'scoreboard players add @s owrp_{realm}_{profession} 1'
        need(rows.count(rank)==rows.count(practice)==1 and rows.index(practice)==rows.index(rank)+1,
             'unknown local mastery boundary')
        return rows.index(rank)

    def start_sort(rows):
        need(rows[-1].startswith('tellraw @s {"text": "Sorted one '),'unreviewed sort settlement note')
        return len(rows)-1

    for recipe,(r,_,_,prof,_,code) in RECIPES.items():
        for q in (1,2,3):
            path=f'craft/{recipe}/{q}'
            present=read(path)
            need(present.count(f'scoreboard players set @s {REQ} {code+q}')==1,
                 'one-shot crafting XP request changed')
            order(path,code+q,'exact' if r==1 else 'mixed',lambda rows:start_recipe(rows,r,prof))

    for material,code in SORT.items():
        for q in (2,3):order(f'sort/{material}/{q}',code+q,'exact',start_sort)
    objectives=(SLOT,PAID,DEBIT)
    need(not any(f'objectives add {v} ' in data for v in objectives for data in out.values()),'transaction namespace occupied')
    write('load',[*read('load'),*(f'scoreboard objectives add {obj} dummy' for obj in objectives),
                  *(f'scoreboard players reset * {obj}' for obj in objectives)])
    fresh('conservation/select_slot',[f'scoreboard players set @s {SLOT} 0',
          *(f'execute if score @s {SLOT} matches 0 unless items entity @s {slot} * '
            f'run scoreboard players set @s {SLOT} {i}' for i,slot in enumerate(SLOTS,1)),
          f'execute unless score @s {SLOT} matches 1..36 run return 0','return 1'])
    out['origins-workshop-paid-delivery.json']=json.dumps(dict(schema='origins/workshop-paid-delivery/1',
         basedOn=PIN,paidRecipes=15,gradeSorts=8,capacityBeforePay=True,confirmedPaymentsBeforeOutput=True,
         independentOutputSlot=True,automaticPartialRefund=False,pricesUnchanged=True,scopeUnchanged=True,
         oncePaidProgressionUnchanged=True,atomicCrashRecovery=False,nativePlayed=False,startsOff=True),
         sort_keys=True,separators=(',',':'))+'\n'
    return out


def bundle(raw):
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for k,v in sorted(build(raw).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    data=bundle(a.source.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    print(sha256(data).hexdigest())
