"""Exact candidate stat projection from ordinary equipment. Never a native effect or issuance."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import digest
from types import MappingProxyType
from uuid import UUID
from stage33_basic_gear_catalog import ROLES,SLOTS,CAP,Q_ROLL

DOMAIN=b"origins/stage33-basic-gear-quality/1\0"
def valid_id(u):return type(u) is UUID and u.int!=0
def need(v,m):
    if not v:raise ValueError(m)
@dataclass(frozen=True)
class Roll:
    owner:UUID;serial:UUID;identity:str;grade:int;quality_percent:int
def quality_roll(owner,serial,definition,grade,key):
    need(valid_id(owner) and valid_id(serial) and owner!=serial and type(grade) is int and grade in Q_ROLL and type(key) is bytes and len(key)==32 and any(key),"invalid issued gear quality authority")
    item=definition['identity'];need(type(item) is str and item.startswith("origins_equipment:"),"wrong general gear definition")
    lo,hi=Q_ROLL[grade];count=hi-lo+1
    # Stable exact uniform selection, no deterministic modulo bias or reroll on wear/re-equip.
    n=0;limit=(1<<256)-((1<<256)%count)
    seed=(str(serial)+"\n"+item+"\n"+str(grade)+"\n").encode('ascii')
    while n<64:
        value=int.from_bytes(digest(key,DOMAIN+seed+n.to_bytes(4,'big'),"sha256"),'big')
        if value<limit:return Roll(owner,serial,item,grade,lo+value%count)
        n+=1
    raise ValueError("quality roll failed")
def index(catalog):
    need(catalog['schema']=='origins/stage33-basic-gear-catalog/1' and catalog['activation'] is False and len(catalog['rows'])==126,"unreviewed equipment catalog")
    rows={r['identity']:r for r in catalog['rows']}
    need(len(rows)==126 and catalog['statCapsBasisPoints']==CAP,"basic gear roster/caps changed")
    return MappingProxyType(rows)
def project(book,owner,role,level,bindings,key):
    """Detached exact owned rolls only. Caller supplies independent durable title/affinity verification.
    No raw marker or client claim is authoritative. Duplicate affix group uses strongest roll."""
    need(valid_id(owner) and role in ROLES and type(level) is int and 1<=level<=10 and type(bindings) is dict and len(bindings)<=10,"invalid character gear scope")
    slots={"head","chest","legs","feet","necklace","ring_1","ring_2","relic","weapon","shield"}
    need(set(bindings)<=slots,"unrecognized equipment slot")
    totals={k:0 for k in CAP};groups={};seen=set()
    for slot,roll in bindings.items():
        need(type(roll) is Roll and roll.owner==owner and roll.serial not in seen and valid_id(roll.serial) and roll.identity in book,"invalid unique native gear binding")
        definition=book[roll.identity]
        need(definition['slot']==('ring' if slot.startswith('ring_') else slot) and role in definition['allowedRoles'] and level>=definition['requiredLevel'],"wrong level, class or equipment slot")
        need(quality_roll(owner,roll.serial,definition,roll.grade,key)==roll,"rolled gear quality does not match original issuance")
        seen.add(roll.serial)
        stats={k:v*roll.quality_percent//100 for k,v in definition['maximumStatsBasisPoints'].items()}
        group=definition['affixGroup']
        if group:
            old=groups.get(group)
            # Ring variants only have one stat; choose strictly strongest total, deterministic tie.
            if old is None or (sum(stats.values()),roll.serial.hex)>(sum(old[0].values()),old[1]):groups[group]=(stats,roll.serial.hex)
        else:
            for stat,value in stats.items():totals[stat]+=value
    for stats,_ in groups.values():
        for stat,value in stats.items():totals[stat]+=value
    return {k:min(CAP[k],v) for k,v in totals.items()}
