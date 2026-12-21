"""Shared first-egg fixture authority: original signed faction, one realm receipt.

No production membership host, transfer policy, global buff, native reward
or item mapping is configured. Legacy independent fixture lanes cannot
issue/serve this scoped authority.
"""
from dataclasses import dataclass
import hashlib
import hmac
import json
import re
import uuid

if __package__:
    from .scheduler import Scheduler
    from .ownership_gate import SHARED_FACTION_POLICY,settled_egg_members
    from .faction_blessing import FactionBlessing,CAPSTONES
else:
    from scheduler import Scheduler
    from ownership_gate import SHARED_FACTION_POLICY,settled_egg_members
    from faction_blessing import FactionBlessing,CAPSTONES

POLICY=SHARED_FACTION_POLICY
FORMAT='ORIGINS-SHARED-FACTION-BINDING-1'
SCHEMA="""
CREATE TABLE IF NOT EXISTS realm_faction_original_binding(
 run TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE, payload BLOB NOT NULL, mac TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS realm_faction_shared_settlement(
 world TEXT NOT NULL, realm TEXT NOT NULL, deployment TEXT NOT NULL, faction TEXT NOT NULL,
 run TEXT NOT NULL UNIQUE, egg TEXT NOT NULL UNIQUE, victory TEXT NOT NULL UNIQUE,
 members TEXT NOT NULL, attained INTEGER NOT NULL, receipt TEXT NOT NULL UNIQUE,
 PRIMARY KEY(world,realm)
);
"""

def valid_uuid(s):
    try:return isinstance(s,str) and str(uuid.UUID(s))==s and uuid.UUID(s).int!=0
    except ValueError:return False
def valid_world(s):return isinstance(s,str) and re.fullmatch('[a-z0-9_.-]+:[a-z0-9_./-]+',s) is not None
def valid_tick(t):return type(t) is int and 0<=t<2**63
def stable(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()

@dataclass(frozen=True)
class Binding:
    deployment:str
    world:str
    realm:str
    run:str
    faction:str
    owners:tuple
    issued:int
    event:str

@dataclass(frozen=True)
class SharedEntitlement:
    world:str
    realm:str
    deployment:str
    faction:str
    run:str
    egg:str
    victory:str
    members:tuple
    attained:int
    receipt:str

class SharedRealmAuthority:
    def __init__(self,scheduler,key,approved,*,fixture=False):
        if fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True:
            raise PermissionError('shared realm fixture only')
        if not isinstance(key,bytes) or len(key)<32:raise ValueError('private fixture membership key required')
        self.s,self.db,self.key=scheduler,scheduler.db,key
        self.pin=hashlib.sha256(key).hexdigest()
        self.approved=dict(approved)
        if any(not isinstance(k,tuple) or len(k)!=2 or not valid_world(k[0]) or k[1] not in CAPSTONES
               or not valid_uuid(v) for k,v in self.approved.items()):raise ValueError('exact world/realm/deployment required')
        if self.db.in_transaction:raise RuntimeError('requires idle connection')
        FactionBlessing(scheduler,fixture=True)  # create the legacy receipt schema only
        self.db.executescript(SCHEMA)

    def register_scope(self,world,realm):
        dep=self.approved.get((world,realm))
        if not dep:return False
        with self.db:
            self.s._begin()
            old=self.db.execute('SELECT deployment,policy,key_pin FROM realm_faction_authority_scope WHERE world=? AND realm=?',
                                (world,realm)).fetchone()
            if old:return old==(dep,POLICY,self.pin)
            # Old independent ledgers cannot be silently promoted or merged.
            if (self.db.execute('SELECT 1 FROM realm_ownership WHERE world=? AND realm=?',(world,realm)).fetchone()
                or self.db.execute('SELECT 1 FROM faction_blessing_fixture WHERE world=? AND realm=?',(world,realm)).fetchone()
                or self.db.execute('SELECT 1 FROM boon_entitlement WHERE world=? AND realm=?',(world,realm)).fetchone()):
                return False
            self.db.execute('INSERT INTO realm_faction_authority_scope VALUES(?,?,?,?,?)',
                            (world,realm,dep,POLICY,self.pin))
            return True

    def _scope(self,world,realm):
        dep=self.approved.get((world,realm))
        if not dep:return None
        got=self.db.execute('SELECT deployment,policy,key_pin FROM realm_faction_authority_scope WHERE world=? AND realm=?',
                            (world,realm)).fetchone()
        return dep if got==(dep,POLICY,self.pin) else None

    def _packet(self,raw,mac):
        if (not isinstance(raw,bytes) or len(raw)>2048 or not isinstance(mac,str)
                or not re.fullmatch('[a-f0-9]{64}',mac) or not hmac.compare_digest(hmac.digest(self.key,raw,'sha256').hex(),mac)):
            return None
        try:header,dep,world,realm,run,faction,owners,issued,event,policy=raw.decode('ascii').split('\n')
        except (ValueError,UnicodeError):return None
        members=tuple(owners.split(','))
        if (header!=FORMAT or policy!=POLICY or not valid_world(world) or realm not in CAPSTONES
                or not re.fullmatch('[a-f0-9]{32}',run) or not valid_uuid(dep) or not valid_uuid(faction)
                or not valid_uuid(event) or len(members)!=2 or members!=tuple(sorted(set(members)))
                or not all(valid_uuid(p) for p in members) or not re.fullmatch('0|[1-9][0-9]{0,18}',issued)
                or not valid_tick(int(issued))):return None
        return Binding(dep,world,realm,run,faction,members,int(issued),event)

    def _run_matches(self,b):
        r=self.db.execute('SELECT dungeon,world,started,observed,stage,status,policy,expires,victory_event '
                          'FROM runs WHERE id=?',(b.run,)).fetchone()
        if r is None or r[:3]!=(CAPSTONES[b.realm],b.world,b.issued) or r[6]!=POLICY:return None
        roster=tuple(x for x, in self.db.execute('SELECT player FROM roster WHERE run=? ORDER BY player',(b.run,)))
        if roster!=b.owners:return None
        return r

    def bind_original(self,raw,mac,now):
        b=self._packet(raw,mac)
        if b is None or not valid_tick(now) or not b.issued<=now<=b.issued+1:return 'rejected'
        with self.db:
            self.s._begin()
            if self._scope(b.world,b.realm)!=b.deployment:return 'rejected'
            r=self._run_matches(b)
            if not r or r[3:6]!=(b.issued,0,'running') or now>=r[7]:return 'rejected'
            if self.db.execute('SELECT 1 FROM roster WHERE run=? AND (present!=1 OR qualified!=0)',(b.run,)).fetchone():
                return 'rejected'
            old=self.db.execute('SELECT run,event,payload,mac FROM realm_faction_original_binding WHERE run=? OR event=?',
                                (b.run,b.event)).fetchall()
            if old:return 'repeat' if old==[(b.run,b.event,raw,mac)] else 'conflict'
            self.db.execute('INSERT INTO realm_faction_original_binding VALUES(?,?,?,?)',(b.run,b.event,raw,mac))
            return 'fixture-bound'

    def original_matches(self,run,world,realm,deployment,faction,owners,now):
        # The egg/return handoff can join the original signed membership
        # inside its existing transaction. No new authority is minted.
        if not valid_tick(now):return False
        def check():
            row=self.db.execute('SELECT event,payload,mac FROM realm_faction_original_binding WHERE run=?',(run,)).fetchone()
            if row is None:return False
            b=self._packet(row[1],row[2])
            if (b is None or b.event!=row[0] or b.run!=run
                    or (b.world,b.realm,b.deployment,b.faction)!=(world,realm,deployment,faction)
                    or len(owners)!=2 or set(b.owners)!=set(owners) or self._scope(world,realm)!=deployment):return False
            r=self._run_matches(b)
            return r is not None and r[2]<=now<r[7] and r[5] in ('running','complete')
        if self.db.in_transaction:return check()
        with self.db:
            self.s._begin()
            return check()

    def _candidate(self,run,world,realm,now):
        row=self.db.execute('SELECT event,payload,mac FROM realm_faction_original_binding WHERE run=?',(run,)).fetchone()
        if row is None:return None
        b=self._packet(row[1],row[2])
        if (b is None or b.run!=run or b.event!=row[0] or (b.world,b.realm)!=(world,realm)
                or self._scope(world,realm)!=b.deployment):return None
        r=self._run_matches(b)
        if not r or r[4:6]!=(5,'complete') or r[3]>now or not r[2]<=r[3]<r[7]:return None
        row=self.db.execute('SELECT event,native_victory,sealed FROM egg_seals WHERE run=?',(run,)).fetchone()
        if row is None or row[1:]!=(r[8],1):return None
        egg=row[0];members=settled_egg_members(self.db,run,world,CAPSTONES[realm],egg)
        if members!=b.owners:return None
        receipt=hashlib.sha256(stable(['origins/shared-faction/v1',world,realm,b.deployment,b.faction,run,egg,r[8],members,r[3],b.event])).hexdigest()
        return SharedEntitlement(world,realm,b.deployment,b.faction,run,egg,r[8],members,r[3],receipt)

    def _old(self,world,realm,now):
        row=self.db.execute('SELECT * FROM realm_faction_shared_settlement WHERE world=? AND realm=?',(world,realm)).fetchone()
        if row is None:return False,None
        try:old=SharedEntitlement(*row[:7],tuple(json.loads(row[7])),*row[8:])
        except (TypeError,ValueError):return True,None
        got=self._candidate(old.run,world,realm,now)
        if got!=old:return True,None
        ownership=self.db.execute('SELECT faction,run,event,policy FROM realm_ownership WHERE world=? AND realm=?',
                                  (world,realm)).fetchone()
        boon=self.db.execute('SELECT receipt,world,realm,faction,policy,run FROM boon_entitlement WHERE world=? AND realm=?',
                             (world,realm)).fetchall()
        achievement=self.db.execute('SELECT run,egg_event,victory_event,members,attained,receipt FROM faction_blessing_fixture '
                                    'WHERE world=? AND realm=?',(world,realm)).fetchone()
        if (ownership!=(old.faction,old.run,'origins-shared-faction:'+old.receipt,POLICY)
                or boon!=[(old.receipt,world,realm,old.faction,POLICY,old.run)]
                or achievement!=(old.run,old.egg,old.victory,json.dumps(old.members,separators=(',',':')),old.attained,old.receipt)):
            return True,None
        return True,old

    def review_first(self,world,realm,now):
        if not valid_tick(now):return None
        with self.db:
            self.s._begin()
            if not self._scope(world,realm):return None
            exists,old=self._old(world,realm,now)
            if exists:return old
            # Fail closed if a previously unknown independent row exists.
            if (self.db.execute('SELECT 1 FROM realm_ownership WHERE world=? AND realm=?',(world,realm)).fetchone()
                or self.db.execute('SELECT 1 FROM faction_blessing_fixture WHERE world=? AND realm=?',(world,realm)).fetchone()
                or self.db.execute('SELECT 1 FROM boon_entitlement WHERE world=? AND realm=?',(world,realm)).fetchone()):
                return None
            runs=self.db.execute('SELECT r.id FROM runs r JOIN realm_faction_original_binding b ON b.run=r.id '
                                 'WHERE r.world=? AND r.dungeon=? AND r.policy=? AND r.status=\'complete\' '
                                 'AND r.observed<=? ORDER BY r.observed,r.id',(world,CAPSTONES[realm],POLICY,now)).fetchall()
            for (run,) in runs:
                value=self._candidate(run,world,realm,now)
                if value is None:continue
                v=value;members=json.dumps(v.members,separators=(',',':'))
                self.db.execute('INSERT INTO realm_faction_shared_settlement VALUES(?,?,?,?,?,?,?,?,?,?)',
                                (world,realm,v.deployment,v.faction,v.run,v.egg,v.victory,members,v.attained,v.receipt))
                self.db.execute('INSERT INTO realm_ownership(world,realm,faction,run,event,policy) VALUES(?,?,?,?,?,?)',
                                (world,realm,v.faction,v.run,'origins-shared-faction:'+v.receipt,POLICY))
                self.db.execute('INSERT INTO boon_entitlement VALUES(?,?,?,?,?,?)',
                                (v.receipt,world,realm,v.faction,POLICY,v.run))
                self.db.execute('INSERT INTO faction_blessing_fixture VALUES(?,?,?,?,?,?,?,?)',
                                (world,realm,v.run,v.egg,v.victory,members,v.attained,v.receipt))
                return v
            return None

    def entitlement(self,world,realm,verified_faction,now):
        # Fixture callers must supply the already verified faction; this
        # method is not a production member authentication source.
        if not valid_tick(now) or not valid_uuid(verified_faction):return None
        with self.db:
            self.s._begin()
            if not self._scope(world,realm):return None
            _,old=self._old(world,realm,now)
            return old if old and old.faction==verified_faction else None
