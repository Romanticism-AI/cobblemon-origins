"""Private fixture ledger for a realm-wide first Alpha egg achievement; no stat effect."""
from dataclasses import dataclass
from hashlib import sha256
import json
import re
if __package__:
    from .scheduler import Scheduler
    from .ownership_gate import settled_egg_members
else:
    from scheduler import Scheduler
    from ownership_gate import settled_egg_members

CAPSTONES={'articuno':'whiteout','zapdos':'thunderhead','moltres':'ashencrown'}
RULE='fixture:first-egg-v1'

@dataclass(frozen=True)
class Blessing:
    world:str
    realm:str
    run:str
    egg_event:str
    victory_event:str
    members:tuple[str,...]
    attained:int
    receipt:str

class FactionBlessing:
    def __init__(self,scheduler,*,fixture=False):
        if fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True:
            raise PermissionError('fixture-only faction achievement')
        self.s=scheduler
        self.db=scheduler.db
        if self.db.in_transaction:raise RuntimeError('own transaction required')
        self.db.execute('''CREATE TABLE IF NOT EXISTS faction_blessing_fixture(
             world TEXT NOT NULL, realm TEXT NOT NULL, run TEXT NOT NULL UNIQUE,
             egg_event TEXT NOT NULL UNIQUE,victory_event TEXT NOT NULL UNIQUE,
             members TEXT NOT NULL,attained INTEGER NOT NULL,receipt TEXT NOT NULL UNIQUE,
             PRIMARY KEY(world,realm))''')
        self.db.commit()

    def _get(self,world,realm):
        row=self.db.execute('SELECT world,realm,run,egg_event,victory_event,members,attained,receipt '
                            'FROM faction_blessing_fixture WHERE world=? AND realm=?',(world,realm)).fetchone()
        if row is None:return None
        return Blessing(*row[:5],tuple(json.loads(row[5])),*row[6:])

    def review_first(self,world,realm,now):
        """Deposit a fixture achievement from the earliest settled approved attempt.

        The fixture policy has no actual reward, stat, or production activation.
        Group witnesses and the old ordered progression are read from the same
        scheduler transaction, never a caller-provided party or egg list.
        """
        if not isinstance(world,str) or not re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_./-]+',world):
            raise ValueError('invalid fixture world')
        if realm not in CAPSTONES or type(now) is not int or now<0:raise ValueError('invalid faction or tick')
        if self.db.in_transaction:raise RuntimeError('own transaction required')
        with self.db:
            self.s._begin()
            if self.db.execute('SELECT 1 FROM realm_faction_authority_scope WHERE world=? AND realm=?',
                               (world,realm)).fetchone():return None
            old=self._get(world,realm)
            if old is not None:
                if old.attained>now:return None
                current=self.db.execute('SELECT victory_event,observed,policy FROM runs WHERE id=?',(old.run,)).fetchone()
                return old if current==(old.victory_event,old.attained,RULE) and old.members==settled_egg_members(
                    self.db,old.run,world,CAPSTONES[realm],old.egg_event) else None
            candidates=self.db.execute('''SELECT r.id,r.victory_event,e.event,r.observed
                FROM runs r JOIN egg_seals e ON e.run=r.id AND e.sealed=1 AND e.native_victory=r.victory_event
                JOIN proofs v ON v.id=r.victory_event AND v.run=r.id
                JOIN proofs p ON p.id=e.event AND p.run=r.id
                WHERE r.world=? AND r.dungeon=? AND r.status='complete' AND r.policy=? AND r.observed<=?
                ORDER BY r.observed,r.id''',(world,CAPSTONES[realm],RULE,now)).fetchall()
            for run,victory,egg,attained in candidates:
                members=settled_egg_members(self.db,run,world,CAPSTONES[realm],egg)
                if not members:continue
                body=json.dumps(['origins/fixture/faction-first-egg/v1',world,realm,run,egg,victory,members,attained],
                                separators=(',',':'))
                receipt=sha256(body.encode()).hexdigest()
                self.db.execute('INSERT INTO faction_blessing_fixture VALUES(?,?,?,?,?,?,?,?)',
                                (world,realm,run,egg,victory,json.dumps(members,separators=(',',':')),attained,receipt))
                return self._get(world,realm)
            return None
