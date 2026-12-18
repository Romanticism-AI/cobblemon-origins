"""Unregistered, immutable Frostpine Binding reducer for synthetic host tests.

A verified producer for native Cured Hide inventory payout does not exist in
this fixture. Nothing in this module listens to gameplay, awards loot, makes
a network call or exposes an active factory.
"""
from dataclasses import dataclass, replace, asdict
from enum import Enum
from hashlib import sha256
import json
from pathlib import Path
from uuid import UUID

BASE=Path(__file__).resolve().parents[1]/'profession_chains.json'
TTL=1200

class Witness(Enum):
    NATIVE_HOST_VICTORY_AND_PAID_DROP='native_host_victory_and_paid_drop'

class Asset(Enum):
    CURED_HIDE=('minecraft:leather',None,'{origins_skin:{key:"cured_hide"}}')
    FROSTPINE_TIMBER_Q1=('minecraft:stick',423211,'{stillwing:{timber:1b,quality:1}}')
    FROSTPINE_BINDING_Q1=('minecraft:string',423246,'{origins_craft:{key:"frostpine_binding",quality:1}}')

@dataclass(frozen=True)
class Cell:
    asset: Asset
    count: int
    paid_claim: UUID|None=None

@dataclass(frozen=True)
class PaidDrop:
    host: UUID
    session: UUID
    victory: UUID
    claim: UUID
    witness: Witness
    material: Asset
    units: int
    tick: int

@dataclass(frozen=True)
class Account:
    owner: UUID
    session: UUID
    revision: int
    observations_tick: int
    slots: tuple
    skinning_practice: int
    class_rank: int
    class_xp: int
    artisan_practice: int
    spent_paid_claims: frozenset
    spent_victories: frozenset

@dataclass(frozen=True)
class Order:
    owner: UUID
    session: UUID
    revision: int
    claim: UUID
    hide_slot: int
    timber_slot: int
    authorized_tick: int

@dataclass(frozen=True)
class Outcome:
    account: Account
    dry_receipt_sha256: str

class Refused(ValueError):pass

def require(v,message):
    if not v:raise Refused(message)

def approved_recipe(path=BASE):
    raw=Path(path).read_bytes()
    require(sha256(raw).hexdigest()=='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6','unexpected approved recipe data')
    doc=json.loads(raw)
    recipes=[r for r in doc['recipes'] if r['id']=='frostpine_binding']
    require(len(recipes)==1 and recipes[0]['inputs']=={'cured_hide':1,'frostpine_timber':1}
            and recipes[0]['requires']=='skinning' and recipes[0]['dormant_source'] is True
            and doc['items']['frostpine_binding']['cmd']==423246,'wrong dormant repair material')
    return True

def _simulate(account, order, paid_drop, *, now):
    """Model one commit from a *synthetic trusted-host* snapshot and receipt.

    A real host would have to verify authenticated victory/drop provenance,
    reserve a provenance-tagged inventory slot and persist both inventory and
    receipt in one durable atomic commit. The snapshot alone is not authority.
    """
    approved_recipe()
    require(type(account) is Account and type(order) is Order and type(paid_drop) is PaidDrop,'typed synthetic records required')
    for value in (account.owner,account.session,order.owner,order.session,order.claim,
                  paid_drop.host,paid_drop.session,paid_drop.victory,paid_drop.claim):
        require(type(value) is UUID and value.int!=0,'invalid server IDs')
    require(account.owner==order.owner==paid_drop.host and account.session==order.session==paid_drop.session,'foreign host/session')
    require(type(paid_drop.witness) is Witness and paid_drop.witness is Witness.NATIVE_HOST_VICTORY_AND_PAID_DROP
            and paid_drop.material is Asset.CURED_HIDE and type(paid_drop.units) is int and paid_drop.units==1
            and paid_drop.claim==order.claim,'wrong exact paid native drop enum')
    require(all(type(x) is int and x>=0 for x in (now,account.revision,order.revision,account.observations_tick,
                   order.authorized_tick,paid_drop.tick,account.skinning_practice,account.class_rank,account.class_xp,account.artisan_practice)),'malformed counters')
    require(now==account.observations_tick and account.revision==order.revision and
            max(0,now-TTL)<=paid_drop.tick<=order.authorized_tick<=now,'stale observation or receipt')
    require(type(account.spent_paid_claims) is frozenset and type(account.spent_victories) is frozenset and
            all(type(x) is UUID and x.int!=0 for x in account.spent_paid_claims|account.spent_victories),'invalid persistent ledger snapshot')
    require(order.claim not in account.spent_paid_claims and paid_drop.victory not in account.spent_victories,
            'replayed payment or victory')
    slots=account.slots
    require(type(slots) is tuple and len(slots)==36,'wrong normal slot inventory')
    # Unknown/other occupied items are opaque blockers, never candidates to
    # spend. In this narrow simulator every occupied test cell is modeled.
    require(all(item is None or (type(item) is Cell and type(item.asset) is Asset and type(item.count) is int
        and 1<=item.count<=64 and (item.paid_claim is None or type(item.paid_claim) is UUID)) for item in slots),'invalid inventory snapshot')
    h,t=order.hide_slot,order.timber_slot
    require(all(type(x) is int and 0<=x<36 for x in (h,t)) and h!=t,'invalid distinct input slots')
    require(slots[h]==Cell(Asset.CURED_HIDE,1,paid_drop.claim)
            and sum(c is not None and c.paid_claim==paid_drop.claim for c in slots)==1,
            'one exact current provenance-tagged hide is required')
    timber=slots[t]
    require(timber is not None and timber.asset is Asset.FROSTPINE_TIMBER_Q1 and timber.paid_claim is None,
            'one genuine unbound Q1 Frostpine Timber required')
    free=next((i for i,c in enumerate(slots) if c is None),None)
    require(free is not None,'no independently empty normal slot')
    # Pure replacement: no callback or in-place debit can execute halfway.
    next_slots=list(slots)
    next_slots[h]=None
    next_slots[t]=replace(timber,count=timber.count-1) if timber.count>1 else None
    next_slots[free]=Cell(Asset.FROSTPINE_BINDING_Q1,1)
    result=replace(account,revision=account.revision+1,slots=tuple(next_slots),
                   skinning_practice=account.skinning_practice+1,
                   spent_paid_claims=account.spent_paid_claims|{order.claim},
                   spent_victories=account.spent_victories|{paid_drop.victory})
    data=['origins/private-hideworking-dry/1',str(account.session),str(account.owner),str(order.claim),
          str(paid_drop.victory),account.revision,result.revision,h,t,free,
          timber.count,Asset.FROSTPINE_BINDING_Q1.value,result.skinning_practice]
    digest=sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()
    return Outcome(result,digest)

def open_host_reducer():
    raise PermissionError('No registered authenticated native Cured Hide producer or atomic inventory host')
