"""Offline fail-closed feasibility planner; never authorizes or executes barter.

The caller's adapter would need to build ObservedPlayer from trusted server
entity/inventory snapshots. No such resident adapter or trade command exists.
"""
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from uuid import UUID
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from canonical_arrival import ARCHIVE,proof

NEUTRAL='721042ba7160cc7a2dc83943782249543c2f86c85b33d24a1298944351c284d4'
STANDS=((ARCHIVE[0]-1,ARCHIVE[1],ARCHIVE[2]),(ARCHIVE[0]+1,ARCHIVE[1],ARCHIVE[2]))
LEASE=40
# Exact base/model/typed canonical private NBT. Names, untyped float/int
# approximations and partial/prefixed tags are not an inventory witness.
@dataclass(frozen=True)
class Stock:
    base: str
    model: int
    typed_custom_data: str

def timber(q):return Stock('minecraft:stick',423211,f'{{stillwing:{{timber:1b,quality:{q}}}}}')
def copper(q):return Stock('minecraft:raw_copper',423233,f'{{origins_realm_harvest:{{realm:3,quality:{q},gather:1b}}}}')
AXE=Stock('minecraft:wooden_axe',423210,'{stillwing:{tool:1b}}')
PICK=Stock('minecraft:wooden_pickaxe',423232,'{origins_realm_harvest:{realm:3,tier:1,tool:1b}}')

@dataclass(frozen=True)
class Cell:
    item: Stock
    count: int

@dataclass(frozen=True)
class Player:
    uuid: UUID
    realm: int
    issuer_id: int
    feet: tuple
    inventory: tuple
    wear: int
    adventure: bool
    issued: bool
    paid_service: bool
    alive: bool
    overworld: bool

@dataclass(frozen=True)
class Consent:
    actor: UUID
    partner: UUID
    session: UUID
    nonce: UUID
    tick: int

class Refused(ValueError):pass

def need(ok,reason):
    if not ok:raise Refused(reason)

def archive_feet(path):
    raw=Path(path).read_bytes()
    need(sha256(raw).hexdigest()==NEUTRAL,'wrong archive seal')
    doc=json.loads(raw)
    need(doc['schema']=='origins.world-zero.neutral-job.v1' and doc['jurisdiction']=='central','wrong archive')
    foot={(x,y+1,z) for x,y,z,_ in proof(doc,ARCHIVE)}
    need(set(STANDS)<=foot,'stands do not share certified dry headroom')
    return STANDS

def evaluate(pair,consents,*,session,nonce,tick,archive_job,used=frozenset()):
    """Returns an immutable-by-convention dry quote, NOT a settlement receipt."""
    need(type(tick) is int and tick>=0 and type(session) is UUID and type(nonce) is UUID,'bad observation clock or token')
    need(len(pair)==2 and len(consents)==2,'exactly two participants')
    a,b=pair
    need(type(a.uuid) is UUID and type(b.uuid) is UUID and a.uuid!=b.uuid,'duplicate player UUID')
    need((a.realm,b.realm)==(1,3),'one Articuno, one Moltres')
    need(all(type(p.issuer_id) is int and p.issuer_id>0 for p in pair),'missing exact issuer ID')
    # Native counters can coincide across realms: UUID is authoritative
    # identity, (realm,issuer ID) is only a scoped provenance cross-check.
    need((a.feet,b.feet)==archive_feet(archive_job),'incorrect or shared barter feet')
    token=(session,nonce)
    need(token not in used,'already used quote nonce')
    edits=[]
    for p,other,consent,material,incoming,tool,reserve in zip(pair,(b,a),consents,(timber,copper),(copper,timber),(AXE,PICK),(2,3),strict=True):
        need(consent.actor==p.uuid and consent.partner==other.uuid and (consent.session,consent.nonce)==token,'mutual independent opt-in required')
        need(type(consent.tick) is int and max(0,tick-LEASE)<=consent.tick<=tick,'stale/future opt-in')
        need(all(f is True for f in (p.adventure,p.alive,p.overworld,p.issued,p.paid_service)),'ordinary eligible paid profile required')
        need(type(p.wear) is int and 3<=p.wear<=12,'issued starter tool must be healthy')
        cells=p.inventory
        need(type(cells) is tuple and len(cells)==36 and all(c is None or
             (type(c) is Cell and type(c.item) is Stock and type(c.count) is int and 1<=c.count<=64)
             for c in cells),'invalid exact normal slots')
        need(any(c==Cell(tool,1) for c in cells),'genuine issued starter tool required in normal slots')
        # Deliberately do not assume outgoing slot frees up, stacks merge, hotbar
        # swaps occur, another inventory is available, or future gathering works.
        empty=next((i for i,c in enumerate(cells) if c is None),None)
        need(empty is not None,'receiver has no independently empty normal slot')
        exact=tuple(material(q) for q in (1,2,3))
        total=sum(c.count for c in cells if c and c.item in exact)
        need(total>=reserve+1,'would strand the actionable repair reserve')
        debit=next((i for i,c in enumerate(cells) if c and c.item==exact[0]),None)
        need(debit is not None,'one genuine Q1 offered stock is required')
        before=asdict(cells[debit])
        remainder=asdict(Cell(exact[0],cells[debit].count-1)) if cells[debit].count>1 else None
        edits.append(dict(uuid=str(p.uuid),issuer=[p.realm,p.issuer_id],
                          offer=dict(slot=debit,before=before,after=remainder),
                          receive=dict(slot=empty,before=None,after=asdict(Cell(incoming(1),1))),
                          retained_repair_stock=total-1))
    shadow={'schema':'origins/private-barter-dry/1','session':str(session),'nonce':str(nonce),'observation_tick':tick,
            'stand_feet':STANDS,'plan':edits,'settlement_authorized':False,'live_server_writes':0}
    encoded=json.dumps(shadow,sort_keys=True,separators=(',',':')).encode()
    return shadow|{'dry_quote_sha256':sha256(encoded).hexdigest()}
