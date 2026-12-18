"""Exact private Shore Cook replacement: count only actually settled Q1 batches."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

BASELINE='ef3478f8c03e401f7ff89896ac2a4a5a1e424fc3f7caf921528723afe73a06ba'
NS='origins_private_shore_pith'
PREFIX=f'data/{NS}/function/'
COUNTER='owxsh_pract'
MAX_PRACTICE=3


def unique(s,old,new):
    if s.count(old)!=1:
        raise ValueError('Reviewed Shore Cook transaction differs')
    return s.replace(old,new)


def replace(raw):
    if sha256(raw).hexdigest()!=BASELINE:raise ValueError('Requires exact native-verified private Shore Cook package')
    with ZipFile(BytesIO(raw)) as z:
        names=z.namelist()
        if len(names)!=len(set(names)):raise ValueError('Repeated pack member')
        payload={k:z.read(k) for k in names}
    order=payload[PREFIX+'cook/order.mcfunction'].decode()
    debit='execute unless score @s owxsh_paid matches 2 run return run function '+NS+':cook/rollback\n'
    spend=next((line for line in order.splitlines()
                if line.startswith('execute store result score @s owxsh_paid run clear ')
                and line.endswith(' 2')),None)
    if (not spend or 'owxsh_slot matches 1..36' not in order or not
        order.index('owxsh_slot matches 1..36') < order.index(spend) < order.index(debit)):
        raise ValueError('Expected actual output receipt before exactly two paid Pith')
    telemetry='tellraw @s '+json.dumps([{'text':'Private Cook practice: '},{'score':{'name':'@s','objective':COUNTER}},
                                      {'text':'/3 verified Q1 batches. No rank or reward.'}])+'\n'
    payload[PREFIX+'cook/order.mcfunction']=unique(order,debit,debit+
        f'scoreboard players add @s {COUNTER} 0\n'
        f'execute if score @s {COUNTER} matches 0..2 run scoreboard players add @s {COUNTER} 1\n'+telemetry).encode()
    load=payload[PREFIX+'load.mcfunction'].decode()
    payload[PREFIX+'load.mcfunction']=(load+f'scoreboard objectives add {COUNTER} dummy\n').encode()
    desk=payload[PREFIX+'cook/desk.mcfunction'].decode()
    intro='tag @s add owxsh.intro\n'
    payload[PREFIX+'cook/desk.mcfunction']=unique(desk,intro,
        f'scoreboard players add @s {COUNTER} 0\n'+'execute unless entity @s[tag=owxsh.intro] if score @s '+COUNTER+' matches 0.. run '+telemetry+intro).encode()
    payload['origins-shore-cook-practice.json']=json.dumps({'derived_from':BASELINE,'private_only':True,'already_native_verified':False,
        'experience_or_workshop_rank':False,'fires_only_after_two_pith_debit_and_output':True,
        'maximum_recorded_batches':MAX_PRACTICE,'extra_awards':False},sort_keys=True).encode()
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for k,v in sorted(payload.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('reviewed_shore_pack',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    bundle=replace(a.reviewed_shore_pack.read_bytes())
    with a.output.open('xb') as f:f.write(bundle)
    print(sha256(bundle).hexdigest())
