"""Dormant durable Alpha egg -> ownership -> boon entitlement gate.

This is not a Fabric addon and does not set realm or grant a boon. Fixture
policy values are symbolic, never amounts or game-side effect IDs.
"""
from dataclasses import dataclass
import hashlib
import json

SHARED_FACTION_POLICY="fixture:shared-first-egg-v1"

OWNERSHIP_SCHEMA = """
CREATE TABLE IF NOT EXISTS realm_faction_authority_scope(
 world TEXT NOT NULL, realm TEXT NOT NULL, deployment TEXT NOT NULL, policy TEXT NOT NULL,
 key_pin TEXT NOT NULL, PRIMARY KEY(world,realm)
);
CREATE TABLE IF NOT EXISTS egg_seals(
 run TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE, native_victory TEXT NOT NULL UNIQUE,
 sealed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS egg_witness(
 run TEXT NOT NULL, player TEXT NOT NULL, PRIMARY KEY(run,player)
);
CREATE TABLE IF NOT EXISTS realm_ownership(
 world TEXT NOT NULL, realm TEXT NOT NULL, faction TEXT NOT NULL,
 run TEXT NOT NULL UNIQUE, event TEXT NOT NULL UNIQUE, policy TEXT NOT NULL,
 PRIMARY KEY(world,realm)
);
CREATE TABLE IF NOT EXISTS boon_entitlement(
 receipt TEXT PRIMARY KEY, world TEXT NOT NULL, realm TEXT NOT NULL,
 faction TEXT NOT NULL, policy TEXT NOT NULL, run TEXT NOT NULL UNIQUE
);
"""

# Canonical durable guard shared by faction achievements, milestone admission
# and pending personal delivery. Legacy NULLs cannot prove event chronology.
NATIVE_RETURN_WINDOW=(
    'r.native_entity IS NOT NULL '
    'AND r.native_bound_at BETWEEN r.started AND r.return_opened_at '
    'AND r.return_opened_at BETWEEN r.started AND r.observed AND r.observed<r.expires '
)


def settled_egg_members(db,run,world,dungeon,egg):
    """Reconcile one exact sealed egg with its original independent returns."""
    raid=db.execute(
        'SELECT r.started,r.return_opened_at,r.observed,e.event,r.victory_event '
        'FROM runs r JOIN egg_seals e ON e.run=r.id AND e.sealed=1 AND e.native_victory=r.victory_event '
        'JOIN proofs v ON v.id=r.victory_event AND v.run=r.id '
        'JOIN proofs p ON p.id=e.event AND p.run=r.id '
        "WHERE r.id=? AND r.world=? AND r.dungeon=? AND r.status='complete' AND r.stage=5 "
        f'AND e.event=? AND e.event<>r.victory_event AND {NATIVE_RETURN_WINDOW}',
        (run,world,dungeon,egg)).fetchone()
    if not raid:return ()
    _,opened,observed,egg_event,victory=raid
    # Read every settled seat, not just the successful joins. A damaged
    # third seat cannot be silently omitted to leave an apparent good duo.
    rows=db.execute(
        'SELECT w.player,p.id,e.player,k.player,w.observed,w.event '
        'FROM return_witness w LEFT JOIN proofs p ON p.id=w.event AND p.run=w.run '
        'LEFT JOIN egg_witness e ON e.run=w.run AND e.player=w.player '
        'LEFT JOIN roster k ON k.run=w.run AND k.player=w.player AND k.qualified=1 '
        'WHERE w.run=? AND w.settled=1 ORDER BY w.player',(run,)).fetchall()
    if len(rows)<2 or any(p is None or e is None or k is None or at<opened or at>observed
                           or ev in (egg_event,victory) for _,p,e,k,at,ev in rows):
        return ()
    return tuple(player for player,*_ in rows)


@dataclass(frozen=True)
class OwnershipProof:
    event_id: str
    world: str
    realm: str
    faction: str
    run: str
    egg_event: str
    policy: str
    source: str='realm-authority'

class OwnershipGate:
    def __init__(self, scheduler, policies=()):
        self.scheduler=scheduler
        self.db=scheduler.db
        # Only an explicitly selected policy may produce an entitlement.
        # Production provisioning, authorization and sink are not wired.
        self.policies=set(policies)

    def claim(self,p):
        self.scheduler._gate()
        if (p.source!='realm-authority' or p.policy==SHARED_FACTION_POLICY or (p.world,p.realm,p.policy) not in self.policies
                or not all((p.event_id,p.world,p.realm,p.faction,p.run,p.egg_event))):
            return 'rejected'
        with self.db:
            self.scheduler._begin()
            if self.db.execute('SELECT 1 FROM realm_faction_authority_scope WHERE world=? AND realm=?',
                               (p.world,p.realm)).fetchone():return 'rejected'
            row=self.db.execute(
                'SELECT world,realm,faction,run,policy FROM realm_ownership WHERE event=?',
                (p.event_id,)).fetchone()
            raid=self.db.execute(
                'SELECT r.dungeon,r.world,r.status,r.victory_event,e.event,e.native_victory,e.sealed,r.policy '
                'FROM runs r JOIN egg_seals e ON e.run=r.id WHERE r.id=?',(p.run,)).fetchone()
            if (not raid or raid[1]!=p.world or raid[2]!='complete' or raid[7]==SHARED_FACTION_POLICY
                    or not raid[3] or raid[3]!=raid[5] or raid[4]!=p.egg_event or not raid[6] or not settled_egg_members(self.db,p.run,p.world,raid[0],p.egg_event)):
                return 'rejected'
            d=self.scheduler.entries[raid[0]]
            if d['realm']!=p.realm or not d['egg'] or d['level']!=10:
                return 'rejected'
            key=(p.world,p.realm,p.faction,p.run,p.policy)
            if row:return 'repeat' if row==key else 'conflict'
            # No implicit transfer. One settled owner per world+realm until
            # separate transfer policy and provenance are actually approved.
            occupied=self.db.execute(
                'SELECT 1 FROM realm_ownership WHERE (world=? AND realm=?) OR run=?',
                (p.world,p.realm,p.run)).fetchone()
            if occupied:return 'conflict'
            self.db.execute(
                'INSERT INTO realm_ownership(world,realm,faction,run,event,policy) VALUES(?,?,?,?,?,?)',
                (p.world,p.realm,p.faction,p.run,p.event_id,p.policy))
            receipt=hashlib.sha256(json.dumps(['realm-boon',p.world,p.realm,p.run],
                                               separators=(',',':')).encode()).hexdigest()
            self.db.execute('INSERT INTO boon_entitlement VALUES(?,?,?,?,?,?)',
                            (receipt,p.world,p.realm,p.faction,p.policy,p.run))
            return 'settled'

    def entitlement(self,world,realm,verified_faction):
        self.scheduler._gate()
        # No query by a player-claimed tag at this boundary. The future
        # adapter must derive faction from authenticated realm authority.
        # Both lookups must use the same SQLite snapshot; a concurrent
        # writer cannot move an entitlement to a different epoch in between.
        if self.db.in_transaction:return self._entitlement_locked(world,realm,verified_faction)
        with self.db:
            self.db.execute('BEGIN')
            return self._entitlement_locked(world,realm,verified_faction)

    def _entitlement_locked(self,world,realm,verified_faction):
        if self.db.execute('SELECT 1 FROM realm_faction_authority_scope WHERE world=? AND realm=?',
                           (world,realm)).fetchone():return None
        row=self.db.execute(
            'SELECT b.receipt,b.policy,b.run,r.dungeon,e.event FROM boon_entitlement b '
            'JOIN realm_ownership o ON o.run=b.run AND o.world=b.world AND o.realm=b.realm '
            'AND o.faction=b.faction AND o.policy=b.policy '
            'JOIN runs r ON r.id=o.run JOIN egg_seals e ON e.run=r.id '
            'WHERE b.world=? AND b.realm=? AND b.faction=?',
            (world,realm,verified_faction)).fetchone()
        if row is None or (world,realm,row[1]) not in self.policies:return None
        d=self.scheduler.entries.get(row[3])
        if not d or d['realm']!=realm or not d['egg'] or d['level']!=10:return None
        return row[:2] if settled_egg_members(self.db,row[2],world,row[3],row[4]) else None
