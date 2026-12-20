"""OFF prototype: five Guardian decisions, no native action or effect caller."""
from dataclasses import dataclass
from math import isfinite
from uuid import UUID

XP=(0,1,3,6,10,15,21,28,36,45)
NODES=(2,4,7,10)
# Canonical slot order is 1,3,6,9,2, not sorted by unlock.
SKILLS={
    1: ('Brace',1,160,'self'),
    2: ('Guard Link',3,240,'ally'),
    3: ('Hold the Line',6,280,'self'),
    4: ('Shelter Pulse',9,480,'ally'),
    5: ('Shield Challenge',2,220,'wild'),
}
BRANCHES={
    2: (('Anchored Heel','Brace lasts 8 ticks longer.'),('Outrider Call','Shield Challenge reaches 1 block farther.')),
    4: (('Watchful Link','Guard Link reaches 1 block farther.'),('Shelter Keeper','Shelter Pulse lasts 8 ticks longer.')),
    7: (('Front Rampart','Hold the Line protects 30% instead of 25% from frontal hits.'),
        ('Crossguard','Guard Link costs 40 fewer cooldown ticks.')),
    10: (('Keepsake Shield','Shelter Pulse costs 60 fewer cooldown ticks.'),
         ('Measured Challenge','Shield Challenge ends 8 ticks later.')),
}


@dataclass(frozen=True)
class Actor:
    account: UUID
    session: UUID
    authority: object
    tick: int
    realm: int
    issued_role: int
    newly_enrolled_guardian: bool
    valid_adventure_grounded: bool
    offhand_shield: bool
    crouched: bool
    level: int
    xp: int
    points: int
    branches: tuple  # exact (L2, L4, L7, L10) scoreboard choices, 0 means unset
    party: UUID | None
    guarding: bool


@dataclass(frozen=True)
class Target:
    entity: UUID
    authority: object
    tick: int
    realm: int
    kind: str
    distance: float
    visible: bool
    active_alive: bool
    guarded: bool
    party: UUID | None = None
    consenting_to: UUID | None = None
    consent_session: UUID | None = None
    # Trusted managed original state only, never an NBT tag, AI target, selector or owner-supplied data.
    managed_hostile: bool = False
    wild_ownerless: bool = False
    in_battle: bool = False
    focus_free: bool = False
    boss: bool = False


@dataclass(frozen=True)
class Intent:
    name: str
    actor: UUID
    target: UUID
    tick: int
    kind: str
    duration: int
    mitigation_pct: int
    frontal_only: bool
    cooldown: int


def _id(v):
    return type(v) is UUID and v.int!=0


def decide(armed,slot,actor,target,ready):
    """Pure decisions from an independently authorized current host snapshot.

    ready is the host's nonnegative saved-clock next-use fence copied from
    committed effects. A returned intent does not authorize or spend anything.
    """
    if armed is not True or not isinstance(actor,Actor) or type(slot) is not int or slot not in SKILLS:
        return None
    name,level,cd,kind=SKILLS[slot]
    if (not _id(actor.account) or not _id(actor.session) or actor.authority is None
            or type(actor.tick) is not int or type(ready) is not int or not 0<=ready<=actor.tick<=2**63-1-cd
            or type(actor.realm) is not int or actor.realm not in (1,2,3) or type(actor.issued_role) is not int or actor.issued_role!=6
            or actor.newly_enrolled_guardian is not True or actor.valid_adventure_grounded is not True
            or actor.offhand_shield is not True or actor.crouched is not True
            or actor.guarding is not False
            or type(actor.level) is not int or not level<=actor.level<=10
            or type(actor.xp) is not int or not XP[actor.level-1]<=actor.xp<((XP+(46,))[actor.level])
            or type(actor.points) is not int or not 0<=actor.points<=9
            or type(actor.branches) is not tuple or len(actor.branches)!=4
            or any(type(v) is not int or v not in (0,1,2) or (v and actor.level<n)
                   for n,v in zip(NODES,actor.branches))
            or actor.points+sum(v!=0 for v in actor.branches)!=actor.level-1):
        return None
    a,b,c,d=actor.branches
    duration,mitigation,frontal=(36+(8 if a==1 else 0),20,False)
    if slot==2:
        duration,mitigation=40,20
        cd-=40 if c==2 else 0
    elif slot==3:
        duration,mitigation,frontal=44,30 if c==1 else 25,True
    elif slot==4:
        duration,mitigation=40+(8 if b==2 else 0),15
        cd-=60 if d==1 else 0
    elif slot==5:
        duration,mitigation=32+(8 if d==2 else 0),0
    if kind=='self':
        return Intent(name,actor.account,actor.account,actor.tick,'guardian_mitigation',duration,mitigation,frontal,cd) if target is None else None
    reach=(3+(1 if b==1 and slot==2 else 0)) if kind=='ally' else (4+(1 if a==2 else 0))
    if (not isinstance(target,Target) or not _id(target.entity) or target.entity==actor.account
            or target.authority is not actor.authority or type(target.tick) is not int or target.tick!=actor.tick
            or type(target.realm) is not int or target.realm!=actor.realm or target.kind!=kind
            or type(target.distance) not in (int,float) or not 0<=target.distance<=reach or not isfinite(target.distance)
            or target.active_alive is not True or target.visible is not True):
        return None
    if kind=='ally':
        if (not _id(actor.party) or target.party!=actor.party or target.consenting_to!=actor.account
                or target.consent_session!=actor.session or target.guarded is not False):
            return None
        effect='guardian_mitigation'
    else:
        if (target.managed_hostile is not True or target.wild_ownerless is not True or target.in_battle is not False
                or target.focus_free is not True or target.boss is not False):
            return None
        effect='guardian_reserved_focus'
    return Intent(name,actor.account,target.entity,actor.tick,effect,duration,mitigation,frontal,cd)


@dataclass(frozen=True,eq=False)
class Trial:
    slot: int
    intent: Intent
    actor: Actor
    target: Target | None


class Cooldowns:
    """One server-owned actor lifetime. No native action, payment, scheduling or persisted clock."""
    def __init__(self, owner):
        if not _id(owner):
            raise ValueError('exact Guardian owner required')
        self._owner=owner
        self._pending=None
        self._last=-1
        self._shared=0
        self._ready={slot:0 for slot in SKILLS}

    def begin(self, armed, slot, actor, target):
        if (self._pending is not None or not isinstance(actor,Actor) or actor.account!=self._owner
                or type(actor.tick) is not int or actor.tick<self._last
                or type(slot) is not int or slot not in self._ready):
            return None
        plan=decide(armed,slot,actor,target,max(self._ready[slot],self._shared))
        if plan is None:
            return None
        self._last=actor.tick
        self._pending=Trial(slot,plan,actor,target)
        return self._pending

    def current(self, token, actor, target):
        """Must pass immediately before a subsequent trusted callback would apply one intent."""
        if (token is None or self._pending is not token or not isinstance(actor,Actor)
                or token.actor.authority is not actor.authority or token.actor!=actor
                or token.target!=target):
            return False
        return decide(True,token.slot,actor,target,max(self._ready[token.slot],self._shared))==token.intent

    def finish(self, token, actor, target, outcome):
        """A reviewed host only: APPLIED or positively witnessed NO_EFFECT, not UNKNOWN.

        Ambiguous observations never free the slot or permit retry. A future
        host must persist/reconcile the unresolved acknowledgement before
        restart; constructing a new object is not authorized recovery.
        """
        if outcome not in ('APPLIED','NO_EFFECT') or not self.current(token,actor,target):
            return False
        if outcome=='APPLIED':
            self._ready[token.slot]=token.intent.tick+token.intent.cooldown
            self._shared=token.intent.tick+20
        self._pending=None
        return True
