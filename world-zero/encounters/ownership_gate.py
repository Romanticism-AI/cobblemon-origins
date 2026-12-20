"""Dormant durable Alpha egg -> ownership -> boon entitlement gate.

This is not a Fabric addon and does not set realm or grant a boon. Fixture
policy values are symbolic, never amounts or game-side effect IDs.
"""
from dataclasses import dataclass
import hashlib
import json

OWNERSHIP_SCHEMA = """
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

    def _independent_returns(self,run):
        counted=self.db.execute(
            'SELECT count(*) FROM return_witness w JOIN proofs p ON p.id=w.event AND p.run=w.run '
            'JOIN egg_witness e ON e.run=w.run AND e.player=w.player '
            'JOIN roster r ON r.run=w.run AND r.player=w.player AND r.qualified=1 '
            'WHERE w.run=? AND w.settled=1',(run,)).fetchone()[0]
        return counted>=2

    def claim(self,p):
        self.scheduler._gate()
        if (p.source!='realm-authority' or (p.world,p.realm,p.policy) not in self.policies
                or not all((p.event_id,p.world,p.realm,p.faction,p.run,p.egg_event))):
            return 'rejected'
        with self.db:
            self.scheduler._begin()
            row=self.db.execute(
                'SELECT world,realm,faction,run,policy FROM realm_ownership WHERE event=?',
                (p.event_id,)).fetchone()
            raid=self.db.execute(
                'SELECT r.dungeon,r.world,r.status,r.victory_event,e.event,e.native_victory,e.sealed '
                'FROM runs r JOIN egg_seals e ON e.run=r.id WHERE r.id=?',(p.run,)).fetchone()
            if (not raid or raid[1]!=p.world or raid[2]!='complete'
                    or not raid[3] or raid[3]!=raid[5] or raid[4]!=p.egg_event or not raid[6] or not self._independent_returns(p.run)):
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
        row=self.db.execute(
            'SELECT b.receipt,b.policy,b.run FROM boon_entitlement b '
            'JOIN realm_ownership o ON o.run=b.run AND o.world=b.world AND o.realm=b.realm '
            'AND o.faction=b.faction AND o.policy=b.policy '
            'WHERE b.world=? AND b.realm=? AND b.faction=?',
            (world,realm,verified_faction)).fetchone()
        return row[:2] if row and (world,realm,row[1]) in self.policies and self._independent_returns(row[2]) else None
