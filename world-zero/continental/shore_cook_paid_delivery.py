"""Offline exact replacement for Shore Cook with the integrated paid Workshop peer."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import shore_cook_profession_xp as cook

SHORE='a9364af724896cd06fd17014bc50ac474d91eda48af79ba64b941599361b6e70'
WORKSHOP='52e5c08c8d05143eb0f50f862f82952ba5ddc3cbf1133511344a2732c0df4421'
MARK='owcx_cake_paid'
XP_META='origins-shore-cook-profession-xp.json'
P=cook.P
N=cook.N
S=cook.SLOTS
DEBIT=f'execute store result score @s owxsh_paid run clear @s {cook.STOCK} 2'
REFUSE='execute unless score @s owxsh_paid matches 2 run return run tellraw @s {"text":"Craft withheld; exact ingredient debit did not complete."}'
RECEIPT='execute unless score @s owxsh_ok matches 1 run return run tellraw @s {"text":"Cake could not be placed; no practice or Cook XP awarded."}'


def encode(v):
    return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()


def build(raw, workshop):
    require=cook.require
    require(cook.digest(raw)==SHORE and cook.digest(workshop)==WORKSHOP,
            'exact scoped Shore Cook and paid Workshop peers required')
    files,peer=cook.read(raw),cook.read(workshop)
    meta=json.loads(files[XP_META])
    witness=json.loads(peer['origins-workshop-paid-delivery.json'])
    require(meta['workshopCraftXpSha256']==cook.COMPANION_SCOPED
            and witness['basedOn']==cook.COMPANION_SCOPED
            and witness['confirmedPaymentsBeforeOutput'] is True
            and meta['active'] is False, 'unreviewed payment companion')
    def lines(path):
        return files[P+path+'.mcfunction'].decode().splitlines()
    def put(path,arr):
        files[P+path+'.mcfunction']=('\n'.join(arr)+'\n').encode()
    order=lines('cook/order')
    require(order.count(DEBIT)==1 and order.count(f'scoreboard players set @s {cook.REQ} 61')==1,
            'order/award boundary changed')
    start=order.index('scoreboard players set @s owxsh_slot 0')
    debit=order.index(DEBIT)
    require(debit==start+39 and order[debit+1]==f'execute unless score @s owxsh_paid matches 2 run return run function {N}:cook/rollback',
            'Cook stock/debit layout changed')
    gate=order[debit-2]
    require(gate.startswith('execute unless score @s owxsh_slot matches 1..36 '),'capacity check changed')
    reserve=[]
    dispatch=[]
    for i,slot in enumerate(S,1):
        require(order[start+i]==f'execute if score @s owxsh_slot matches 0 unless items entity @s {slot} * run function {N}:cook/place/{i}',
                'Cook slot dispatch changed')
        reserve.append(f'execute if score @s owxsh_slot matches 0 unless items entity @s {slot} * run scoreboard players set @s owxsh_slot {i}')
        dispatch.append(f'execute if score @s owxsh_slot matches {i} run function {N}:cook/place/{i}')
        place=lines(f'cook/place/{i}')
        require(len(place)==3 and place[1].startswith(
           f'execute unless items entity @s {slot} * store success score @s owxsh_ok run item replace entity @s {slot} with '+cook.CAKE),
           'Cook delivery body changed')
        put(f'cook/place/{i}',[
            f'execute unless score @s owxsh_slot matches {i} run return 0',
            f'execute unless score @s {MARK} matches 1 run return 0',
            f'scoreboard players reset @s {MARK}',
            'execute unless score @s owxsh_paid matches 2 run return 0',
            place[0],place[1],
        ])
        del files[P+f'cook/rollback/{i}.mcfunction']
    del files[P+'cook/rollback.mcfunction']
    put('cook/order',order[:2]+[
        f'scoreboard players reset @s {MARK}',f'scoreboard players reset @s {cook.REQ}',
        'scoreboard players set @s owxsh_ok 0',
    ]+order[2:start+1]+reserve+[gate,order[debit-1],DEBIT,REFUSE,
        f'scoreboard players set @s {MARK} 1',
    ]+dispatch+[f'scoreboard players reset @s {MARK}',RECEIPT]+order[debit+2:])
    put('load',lines('load')+[f'scoreboard objectives add {MARK} dummy',f'scoreboard players reset * {MARK}'])
    meta['workshopCraftXpSha256']=WORKSHOP
    files[XP_META]=encode(meta)
    files['origins-shore-cook-paid-delivery.json']=encode(dict(
        schema='origins/shore-cook-paid-delivery/1',shorePredecessor=SHORE,workshopPeer=WORKSHOP,
        exactRiverPithDebit=2,slotBeforeDebit=True,outputAfterDebit=True,paidReceiptConsumed=True,
        practiceChanged=False,professionXpChanged=False,crashAtomic=False,active=False,nativePlayed=False))
    return files


def bundle(raw,workshop):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for name,data in sorted(build(raw,workshop).items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('shore','paid-workshop','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    data=bundle(a.shore.read_bytes(),a.paid_workshop.read_bytes())
    with a.out.open('xb') as f:
        f.write(data)
    print(cook.digest(a.out.read_bytes()))
