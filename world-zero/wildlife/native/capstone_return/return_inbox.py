"""Fixture-only signed three-capstone route handoff; never issues an egg.

A future host must independently authenticate the faction/ritual and produce
the typed original Seal. No real altar, guardian approval or native grant
is introduced here.
"""
from dataclasses import dataclass
import hashlib
import hmac
import math
import re

from encounters.scheduler import Proof,Scheduler
from encounters.shared_faction_authority import SharedRealmAuthority,POLICY as SHARED_POLICY
from wildlife.native.guardian_inbox import Inbox
from wildlife.native.l6_return.return_inbox import uuid_value,tick,positive_score,WORLD

FORMAT='ORIGINS-CAPSTONE-RETURN-1'
PADS={
    'whiteout':((-605,162,-2253),(-605,162,-2243),(-639,156,-2246),
                (-675,156,-2325),(-675,156,-2326),(-675,156,-2327)),
    'thunderhead':((1918,138,-905),(1935,138,-899),(1956,137,-918),
                   (1962,137,-918),(1963,137,-918)),
    'ashencrown':((195,161,2141),(195,163,2175),(171,164,2173),(147,164,2174),
                  (126,164,2170),(105,165,2160),(104,165,2160)),
}
FINAL={'whiteout':'-675,156,-2327,polished_tuff','thunderhead':'1963,137,-918,tuff','ashencrown':'104,165,2160,obsidian'}
SCHEMA="""
CREATE TABLE IF NOT EXISTS native_capstone_return_binding(
 run TEXT PRIMARY KEY, deployment TEXT NOT NULL, site TEXT NOT NULL, faction TEXT NOT NULL,
 egg TEXT NOT NULL, ticket INTEGER NOT NULL, party_group INTEGER NOT NULL,
 owners TEXT NOT NULL, egg_actor TEXT NOT NULL, egg_order TEXT NOT NULL,
 guardian_epoch INTEGER NOT NULL, egg_epoch INTEGER NOT NULL,
 victory_tick INTEGER NOT NULL, seal_tick INTEGER NOT NULL, expiry_tick INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS native_capstone_return_applied(
 run TEXT NOT NULL, owner TEXT NOT NULL, role INTEGER NOT NULL,
 event TEXT NOT NULL UNIQUE,payload BLOB NOT NULL,mac TEXT NOT NULL,
 PRIMARY KEY(run,owner), UNIQUE(run,role)
);
"""

@dataclass(frozen=True)
class Binding:
    run:str
    deployment:str
    site:str
    faction:str
    egg:str
    ticket:int
    group:int
    owners:tuple
    egg_actor:str
    egg_order:tuple
    guardian_epoch:int
    egg_epoch:int
    victory_tick:int
    seal_tick:int
    expiry_tick:int

    def values(self):
        return (self.deployment,self.site,self.faction,self.egg,self.ticket,self.group,','.join(self.owners),
                self.egg_actor,','.join(self.egg_order),self.guardian_epoch,self.egg_epoch,
                self.victory_tick,self.seal_tick,self.expiry_tick)

@dataclass(frozen=True)
class Packet:
    deployment:str
    run:str
    site:str
    battle:str
    guardian:str
    faction:str
    egg:str
    ticket:int
    group:int
    owner:str
    role:int
    victory_tick:int
    seal_tick:int
    expiry_tick:int
    marks:tuple
    epoch:int


def valid_marks(site,marks,seal,expiry):
    if len(marks)!=len(PADS[site]) or not all(tick(t) and seal<=t<expiry for t in marks):return False
    # Preserve the native observer's per-tick maximum movement. Grounded
    # checkpoint endpoints permit +/- .36 x/z and .08 Y around the cells.
    for a,b,lo,hi in zip(PADS[site],PADS[site][1:],marks,marks[1:]):
        dx=max(0,abs(a[0]-b[0])-.72);dz=max(0,abs(a[2]-b[2])-.72)
        dy=max(0,abs(a[1]-b[1])-.16)
        if hi<=lo or hi-lo<math.ceil(max(math.hypot(dx,dz)/1.2,dy/1.25)):return False
    return True

class CapstoneInbox:
    def __init__(self,scheduler,guardian,key,*,fixture=False,faction_authority=None):
        if (fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True
                or not isinstance(guardian,Inbox) or guardian.db is not scheduler.db):
            raise PermissionError('exact private fixture guardian/scheduler required')
        if not isinstance(key,bytes) or len(key)<32 or key==guardian.key:
            raise ValueError('separate capstone return key required')
        self.s,self.g,self.db,self.key=scheduler,guardian,scheduler.db,key
        if faction_authority is not None and (not isinstance(faction_authority,SharedRealmAuthority)
                or faction_authority.db is not self.db):
            raise PermissionError('exact same shared faction authority connection required')
        self.faction=faction_authority
        if self.db.in_transaction:raise RuntimeError('requires idle connection')
        self.db.executescript(SCHEMA)

    def _lineage(self,b):
        row=self.db.execute(
            'SELECT i.event,i.digest,i.payload,m.mac,p.digest,r.dungeon,r.status,r.expires,r.return_opened_at,'
            'r.observed,a.applied_at,e.event,e.sealed,q.digest,n.entity,n.pokemon,t.observed,r.policy '
            'FROM native_guardian_inbox i JOIN native_guardian_staged_mac m USING(run) '
            'JOIN native_guardian_fixture_applied a ON a.run=i.run AND a.event=i.event '
            'JOIN runs r ON r.id=i.run AND r.victory_event=i.event '
            'JOIN proofs p ON p.run=r.id AND p.id=i.event '
            'JOIN egg_seals e ON e.run=r.id AND e.native_victory=i.event AND e.event<>i.event '
            'JOIN proofs q ON q.run=r.id AND q.id=e.event '
            'JOIN native_guardian_binding n ON n.run=r.id AND n.world=r.world AND n.entity=r.native_entity '
            'JOIN native_guardian_binding_time t ON t.run=r.id '
            'WHERE r.id=? AND i.fixture=1 AND r.world=? AND r.stage=5 '
            'AND r.native_bound_at BETWEEN r.started AND t.observed',
            (b.run,WORLD)).fetchone()
        if not row:return None
        event,digest,raw,mac,proof_digest,site,status,expiry,opened,observed,applied,egg,sealed,egg_digest,ent,mon,bound,policy=row
        g=self.g._verified(raw,mac)
        if (g is None or hashlib.sha256(raw).hexdigest()!=digest or g[:5]!=(b.run,WORLD,ent,mon,event)
                or site!=b.site or g[5]!=b.guardian_epoch or egg!=b.egg or opened!=b.egg_epoch
                or not bound<=g[5]<=applied<=opened<=observed<expiry
                or (status,sealed) not in (('running',0),('complete',1))):
            return None
        victory=Proof(event,b.run,g[6],'guardian','native-victory',g[5],ent,g[7])
        ritual=Proof(egg,b.run,b.egg_actor,'egg','server-ritual',opened,participants=b.egg_order)
        if (hashlib.sha256(repr(victory).encode()).hexdigest()!=proof_digest
                or hashlib.sha256(repr(ritual).encode()).hexdigest()!=egg_digest):
            return None
        qualified={p for p, in self.db.execute('SELECT player FROM roster WHERE run=? AND qualified=1',(b.run,))}
        egg_owners={p for p, in self.db.execute('SELECT player FROM egg_witness WHERE run=?',(b.run,))}
        frozen=self.g._frozen(b.run,b.site)
        if (frozen is None or not qualified<=frozen or
                qualified!=egg_owners or qualified!=set(b.owners) or qualified!=set(g[7])):
            return None
        realm={'whiteout':'articuno','thunderhead':'zapdos','ashencrown':'moltres'}[b.site]
        if policy==SHARED_POLICY and (self.faction is None or not self.faction.original_matches(
                b.run,WORLD,realm,b.deployment,b.faction,b.owners,observed)):
            return None
        return g,status,expiry

    def bind_fixture(self,b,now):
        if (not isinstance(b,Binding) or not isinstance(b.run,str) or not re.fullmatch('[a-f0-9]{32}',b.run)
                or b.site not in PADS or not uuid_value(b.deployment) or not uuid_value(b.faction)
                or not isinstance(b.egg,str) or not re.fullmatch('[a-z0-9_:-]{1,96}',b.egg)
                or not positive_score(b.ticket) or not positive_score(b.group)
                or not isinstance(b.owners,tuple) or len(b.owners)!=2 or len(set(b.owners))!=2
                or not all(uuid_value(p) for p in b.owners) or b.egg_actor not in b.owners
                or not isinstance(b.egg_order,tuple) or len(b.egg_order)!=2 or set(b.egg_order)!=set(b.owners)
                or not all(tick(t) for t in (b.guardian_epoch,b.egg_epoch,b.victory_tick,b.seal_tick,b.expiry_tick,now))
                or not b.guardian_epoch<=b.egg_epoch<=now<=b.egg_epoch+1
                or not b.victory_tick<=b.seal_tick<b.expiry_tick or b.expiry_tick-b.seal_tick>12000):
            return False
        with self.db:
            self.s._begin()
            g=self._lineage(b)
            if not g or g[1]!='running' or now>=g[2]:return False
            present={p for p, in self.db.execute('SELECT player FROM roster WHERE run=? AND present=1',(b.run,))}
            if not set(b.owners)<=present:return False
            old=self.db.execute('SELECT * FROM native_capstone_return_binding WHERE run=?',(b.run,)).fetchone()
            if old:return old==(b.run,*b.values())
            self.db.execute('INSERT INTO native_capstone_return_binding VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(b.run,*b.values()))
            return True

    def _packet(self,raw,mac):
        if (not isinstance(raw,bytes) or len(raw)>2048 or not isinstance(mac,str)
                or not re.fullmatch('[a-f0-9]{64}',mac) or not hmac.compare_digest(hmac.digest(self.key,raw,'sha256').hex(),mac)):
            return None
        try:
            header,dep,run,world,site,battle,guardian,faction,egg,ticket,group,owner,role,victory,seal,expiry,marks,epoch,last=raw.decode('ascii').split('\n')
        except (ValueError,UnicodeError):return None
        tokens=(ticket,group,role,victory,seal,expiry,epoch,*marks.split(','))
        if (header!=FORMAT or world!=WORLD or site not in PADS or last!=FINAL[site]
                or not re.fullmatch('[a-f0-9]{32}',run) or not re.fullmatch('[a-z0-9_:-]{1,96}',egg)
                or not all(uuid_value(u) for u in (dep,battle,guardian,faction,owner))
                or battle==guardian or any(not re.fullmatch('0|[1-9][0-9]{0,18}',n) for n in tokens)):
            return None
        t,g,r,v,s,e,ep,*m=map(int,tokens)
        if (not positive_score(t) or not positive_score(g) or r not in (1,2)
                or not all(tick(n) for n in (v,s,e,ep)) or not v<=s<e or e-s>12000
                or not valid_marks(site,m,s,e)):return None
        return Packet(dep,run,site,battle,guardian,faction,egg,t,g,owner,r,v,s,e,tuple(m),ep)

    def ingest(self,raw,mac,now):
        p=self._packet(raw,mac)
        if p is None or not tick(now) or now<p.epoch:return 'rejected'
        event='origins-capstone-return:'+hashlib.sha256(raw).hexdigest()
        proof=Proof(event,p.run,p.owner,'return','server-spatial',p.epoch)
        with self.db:
            self.s._begin()
            row=self.db.execute('SELECT * FROM native_capstone_return_binding WHERE run=?',(p.run,)).fetchone()
            if not row:return 'rejected'
            b=Binding(*row[:7],tuple(row[7].split(',')),row[8],tuple(row[9].split(',')),*row[10:])
            if ((b.deployment,b.site,b.faction,b.egg,b.ticket,b.group)!=(p.deployment,p.site,p.faction,p.egg,p.ticket,p.group)
                    or (b.victory_tick,b.seal_tick,b.expiry_tick)!=(p.victory_tick,p.seal_tick,p.expiry_tick)
                    or b.owners[p.role-1]!=p.owner or p.epoch<b.egg_epoch):
                return 'rejected'
            g=self._lineage(b)
            if not g or g[0][2]!=p.guardian or g[0][4]!='cobblemon:'+p.battle or p.epoch>=g[2]:return 'rejected'
            prior=self.db.execute('SELECT role,event,payload,mac FROM native_capstone_return_applied WHERE run=? AND owner=?',
                                  (p.run,p.owner)).fetchone()
            if prior:
                if prior!=(p.role,event,raw,mac):return 'conflict'
                wit=self.db.execute('SELECT p.digest,w.observed FROM proofs p JOIN return_witness w '
                                    'ON w.run=p.run AND w.event=p.id WHERE p.run=? AND p.id=? AND w.player=?',
                                    (p.run,event,p.owner)).fetchone()
                return 'repeat' if wit==(hashlib.sha256(repr(proof).encode()).hexdigest(),p.epoch) else 'conflict'
            if g[1]!='running' or now>=g[2]:return 'rejected'
            result=self.s._record_locked(proof,WORLD,now)
            if result not in ('return-witnessed','complete'):return 'rejected'
            self.db.execute('INSERT INTO native_capstone_return_applied VALUES(?,?,?,?,?,?)',
                            (p.run,p.owner,p.role,event,raw,mac))
            return result
