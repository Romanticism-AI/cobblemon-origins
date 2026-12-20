"""OFF: conserved common-hide recipe and durable Skinning XP after an exact paid native craft."""
from dataclasses import asdict,dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from typing import Protocol
from uuid import UUID

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD),str(WORLD/'wildlife')]
from crafting_profession_levels import CURVE  # noqa: E402
from drop_item_registry import Registry  # noqa: E402
from canonical_drop_outbox import Plan, Conflict  # noqa: E402
from canonical_drop_redemption import _Redemptions  # noqa: E402
from canonical_drop_spawn_ledger import _SpawnLedger  # noqa: E402
from canonical_drop_tables import claim_identity  # noqa: E402
from profession_chains import compile_graph, result  # noqa: E402
from skinning_pace import LEGACY, PACE, SOURCE_MARSH_HIDE_PERCENT  # noqa: E402

GRAPH='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'
FAMILY='F039'; SPECIES='cobblemon:croagunk'; REALM='Zapdos'
HIDE='origins:drop_shared_marsh_hide'
FIBER='material/stormfern_fiber'
WRAP='material/stormfern_wrap'
RECIPE='origins/private-hideworking/marsh-wrap/v1'
HEX=re.compile('[0-9a-f]{64}')


def need(value,reason):
    if not value:raise Conflict(reason)
def uid(raw):
    need(type(raw) is UUID and raw.int!=0,'invalid authoritative identity')
    return raw.hex
def canonical(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(v):return sha256(v).hexdigest()


@dataclass(frozen=True)
class Rule:
    policy: str
    output: str


def compile_rule(catalog,runtime,workshops):
    need(digest(workshops)==GRAPH,'unreviewed canonical workshop graph')
    registry=Registry(catalog,runtime)
    rows=registry.canonical.get(SPECIES,())
    common=[b for b in rows if b.category=='common_shared']
    need(len(common)==1,'unreviewed exact common hide provider')
    b=common[0]
    need((b.family,b.species,b.label,b.identity,b.provenance,b.chance_pct,b.units)==
         (FAMILY,SPECIES,'Marsh Hide',HIDE,'canonical',SOURCE_MARSH_HIDE_PERCENT,1),'unknown exact Marsh Hide')
    need(registry.items[HIDE].origin=='canonical','draft item cannot fund craft')
    policy=registry.policy(SPECIES)
    need(policy.profile.realms==(REALM,),'changed hide provenance realm')
    graph=compile_graph(json.loads(workshops))
    order=next(x for x in graph['recipes'] if x['id']=='stormfern_wrap')
    need(order['output']=='stormfern_wrap' and order['inputs']=={'stormfern_fiber':2}
         and order['realm']=='zapdos' and graph['items']['stormfern_wrap']['cmd']==423241,
         'canonical wrap changed')
    return Rule(policy.exact_mapping()[1],result(graph,'stormfern_wrap',1))


@dataclass(frozen=True)
class Cell:
    key: str
    grade: int
    count: int
    claim: str | None = None  # sidecar only; a caller-provided item tag alone cannot establish it


@dataclass(frozen=True)
class Snapshot:
    owner: UUID
    world: UUID
    session: UUID
    inventory_revision: int
    at_exact_artisan_court: bool
    issued_live_zapdos: bool
    holds_issued_shears: bool
    slots: tuple


@dataclass(frozen=True)
class Quote:
    owner: str
    world: str
    session: str
    revision: int
    request: str
    claim: str
    redemption: str
    delivery_generation: str
    hide_slot: int
    fiber_slot: int
    fiber_after: int
    output_slot: int
    output: str


@dataclass(frozen=True)
class NativePaid:
    quote: Quote
    craft_save_digest: str
    save_revision: int
    removed_hide: tuple[int,int]
    removed_fiber: tuple[int,int]
    placed: tuple[int,str,int]


class Host(Protocol):
    def live_inventory(self,owner: UUID, claim: str)->Snapshot|None:
        """Exact authenticated pose/issued-tool/slots + independently proven item provenance."""
        ...
    def lookup_paid_craft(self,quote: Quote)->NativePaid|None:
        """Read exact atomically stored native marker. Never attempts a craft, debit or payout."""
        ...


def open_marsh_hideworking(path: Path):
    raise PermissionError('no reviewed authenticated inventory host for Marsh Hideworking')


def _quote(rule,world,owner,request,claim,redemption,generation,snap,hide,fiber):
    need(type(snap) is Snapshot and snap.owner==owner and snap.world==world and
         snap.at_exact_artisan_court is True and snap.issued_live_zapdos is True
         and snap.holds_issued_shears is True,'no verified local Hideworking court/issued tools')
    need(type(snap.inventory_revision) is int and 0<=snap.inventory_revision<2**63-1,
         'invalid native inventory revision')
    need(type(snap.slots) is tuple and len(snap.slots)==36,'normal inventory snapshot required')
    for s in snap.slots:
        need(s is None or (type(s) is Cell and isinstance(s.key,str) and type(s.grade) is int and
                           type(s.count) is int and 1<=s.count<=64),'malformed native stock')
    need(type(hide) is int and type(fiber) is int and 0<=hide<36 and 0<=fiber<36 and hide!=fiber,
         'invalid distinct ingredient slots')
    slots=snap.slots
    need(slots[hide]==Cell(HIDE,0,1,claim) and sum(s is not None and s.claim==claim for s in slots)==1,
         'exact singleton redeemed Marsh Hide required')
    paid=slots[fiber]
    need(paid is not None and paid.key==FIBER and paid.grade==1 and paid.claim is None,
         'exact issued Stormfern Fiber Q1 required')
    # The new output cannot fund its own reserve; require a retained Q1 Wrap or two other real fibers.
    kept_fiber=sum(s.count for s in slots if s is not None and s.key==FIBER and s.claim is None
                   and s.grade in (1,2,3))-1
    kept_wrap=any(s is not None and s.key==WRAP and s.grade==1 and s.claim is None for s in slots)
    need(kept_wrap or kept_fiber>=2,'preserve a separate Q1 Wrap or two real fibers for shears repair')
    empty=next((i for i,s in enumerate(slots) if s is None),None)
    need(empty is not None,'native output needs an independently empty slot')
    return Quote(uid(owner),uid(world),uid(snap.session),snap.inventory_revision,uid(request),claim,
                 redemption,generation,hide,fiber,paid.count-1,empty,rule.output)


class _Hidework(_Redemptions):
    """Local durable receipts only. A live host and atomic native inventory writes are not supplied."""
    def __init__(self,path,world,spawn,host,catalog,runtime,workshops,*,pace=LEGACY):
        need(isinstance(spawn,_SpawnLedger) and host is not None,'exact managed source and host required')
        need(type(pace) is str and pace in PACE,'unknown explicitly named Skinning pace lane')
        self._pace=PACE[pace]
        self.rule=compile_rule(catalog,runtime,workshops)
        self._spawn=spawn; self._host=host
        super().__init__(path,world)
        try:
            with self._transaction(write=True):
                self.db.execute('''CREATE TABLE IF NOT EXISTS marsh_hide_orders(
                    request TEXT PRIMARY KEY, claim TEXT NOT NULL UNIQUE REFERENCES drop_receipts(claim),
                    owner TEXT NOT NULL, quote BLOB NOT NULL, native_commit TEXT UNIQUE,
                    awarded_xp INTEGER, CHECK((native_commit IS NULL)=(awarded_xp IS NULL)))''')
                self.db.execute('''CREATE TABLE IF NOT EXISTS marsh_skinning_levels(
                    owner TEXT PRIMARY KEY, xp INTEGER NOT NULL CHECK(xp BETWEEN 0 AND 576),
                    completed INTEGER NOT NULL CHECK(completed>0))''')
                self.db.execute('''CREATE UNIQUE INDEX IF NOT EXISTS marsh_one_pending_per_owner
                    ON marsh_hide_orders(owner) WHERE native_commit IS NULL''')
                self.db.execute('''CREATE TABLE IF NOT EXISTS marsh_skinning_rate(
                        singleton INTEGER PRIMARY KEY CHECK(singleton=1), name TEXT NOT NULL,
                        definition_sha256 TEXT NOT NULL)''')
                pair=(self._pace.name,self._pace.pin)
                previous=self.db.execute('SELECT name,definition_sha256 FROM marsh_skinning_rate WHERE singleton=1').fetchone()
                if previous is None:
                    if self._pace.name!=LEGACY:
                        # Exact old pending/settled XP records may not be interpreted
                        # under changed balancing after a restart or release revision.
                        existing=self.db.execute('''SELECT EXISTS(SELECT 1 FROM marsh_hide_orders)
                            OR EXISTS(SELECT 1 FROM marsh_skinning_levels)''').fetchone()
                        need(existing==(0,),'cannot change pace of existing v1 Hideworking history')
                    self.db.execute('INSERT INTO marsh_skinning_rate VALUES(1,?,?)',pair)
                else:
                    need(previous==pair,'retained Skinning pace identity differs')
        except BaseException:
            self.close()
            raise

    def _check_pace(self):
        need(self.db.execute('SELECT name,definition_sha256 FROM marsh_skinning_rate WHERE singleton=1').fetchone()
             ==(self._pace.name,self._pace.pin),'retained Skinning pace identity differs')

    def _paid_drop(self,claim,owner):
        exact=self._expected(claim,owner)
        state=self._state(exact)
        need(state is not None and state[3] is not None,'combat drop must already be confirmed redeemed')
        items=tuple(self.db.execute('SELECT item_id,units FROM drop_entitlements WHERE claim=? ORDER BY item_id',(claim,)))
        need((HIDE,1) in items,'exact canonical common item did not roll')
        plan=Plan(claim,owner,self.rule.policy,items)
        need(digest(plan.payload())==exact.entitlement_digest,'wrong canonical Croagunk table/item identity')
        with self._spawn._txn():
            row=self._spawn.db.execute('''SELECT species,family,realm,world,battle,specimen,participant
                   FROM drop_spawns WHERE staged_claim=?''',(claim,)).fetchone()
            pay=self._spawn.db.execute('SELECT recipient,digest,payload,state FROM claims WHERE claim=?',(claim,)).fetchone()
            need(row is not None and row[:4]==(SPECIES,FAMILY,REALM,self.world.hex) and row[6]==uid(owner)
                 and claim_identity(UUID(hex=row[4]),UUID(hex=row[5]))==claim
                 and pay==(uid(owner),exact.entitlement_digest,plan.payload(),'done'),
                 'source is not the exact paid managed battle of this world/owner')
        return exact.key,state[3]

    def prepare_hidework(self,owner,request,claim,hide_slot,fiber_slot):
        owner_key=uid(owner); request_key=uid(request)
        with self._transaction():
            paid=self._paid_drop(claim,owner)
        snap=self._host.live_inventory(owner,claim)
        quote=_quote(self.rule,self.world,owner,request,claim,*paid,snap,hide_slot,fiber_slot)
        need(self._host.live_inventory(owner,claim)==snap,'native inventory changed during preparation')
        with self._transaction(write=True):
            self._check_pace()
            need(self._paid_drop(claim,owner)==paid,'exact sourced redemption changed')
            need(not self.db.execute('''SELECT 1 FROM marsh_hide_orders
                 WHERE request=? OR claim=? OR (owner=? AND native_commit IS NULL)''',
                 (request_key,claim,owner_key)).fetchone(),'replayed request/source or unresolved native craft')
            self.db.execute('INSERT INTO marsh_hide_orders VALUES(?,?,?,?,NULL,NULL)',
                            (request_key,claim,owner_key,canonical(asdict(quote))))
        return quote

    def settle(self,quote):
        need(type(quote) is Quote,'exact reviewed Hideworking quote required')
        data=canonical(asdict(quote))
        key=(quote.request,quote.owner,quote.claim,data)
        where=' WHERE request=? AND owner=? AND claim=? AND quote=?'
        with self._transaction():
            row=self.db.execute('SELECT native_commit FROM marsh_hide_orders'+where,key).fetchone()
            need(row is not None,'private craft was not prepared')
            if row[0] is not None:return None
        paid=self._host.lookup_paid_craft(quote)
        if paid is None:return None
        need(type(paid) is NativePaid and paid.quote==quote and isinstance(paid.craft_save_digest,str)
             and HEX.fullmatch(paid.craft_save_digest) and paid.craft_save_digest!=quote.delivery_generation
             and type(paid.save_revision) is int and paid.save_revision==quote.revision+1
             and type(paid.removed_hide) is tuple and type(paid.removed_fiber) is tuple and type(paid.placed) is tuple
             and paid.removed_hide==(quote.hide_slot,1) and paid.removed_fiber==(quote.fiber_slot,1)
             and all(type(v) is int for v in (*paid.removed_hide,*paid.removed_fiber))
             and paid.placed==(quote.output_slot,quote.output,1)
             and type(paid.placed[0]) is int and type(paid.placed[1]) is str and type(paid.placed[2]) is int,
             'no matching durable exact native hide debit and output receipt')
        with self._transaction(write=True):
            self._check_pace()
            row=self.db.execute('SELECT native_commit FROM marsh_hide_orders'+where,key).fetchone()
            need(row is not None,'pending native quote changed')
            if row[0] is not None:return None
            need(self._paid_drop(quote.claim,UUID(hex=quote.owner))==(quote.redemption,quote.delivery_generation),
                 'sourced redemption was quarantined or changed')
            need(not self.db.execute('SELECT 1 FROM marsh_hide_orders WHERE native_commit=?',
                                     (paid.craft_save_digest,)).fetchone(),'native save commit replay')
            old=self.db.execute('SELECT xp,completed FROM marsh_skinning_levels WHERE owner=?',
                                (quote.owner,)).fetchone()
            xp,count=old if old else (0,0)
            gain=self._pace.gain(xp,count)
            self.db.execute('''INSERT INTO marsh_skinning_levels VALUES(?,?,?)
                ON CONFLICT(owner) DO UPDATE SET xp=excluded.xp,completed=excluded.completed''',
                (quote.owner,xp+gain,count+1))
            self.db.execute('UPDATE marsh_hide_orders SET native_commit=?,awarded_xp=?'+where,
                            (paid.craft_save_digest,gain,*key))
            return gain

    def progress(self,owner):
        row=self.db.execute('SELECT xp,completed FROM marsh_skinning_levels WHERE owner=?',(uid(owner),)).fetchone()
        xp,paid=row if row else (0,0)
        return xp,max(i for i,target in enumerate(CURVE,1) if xp>=target),paid
