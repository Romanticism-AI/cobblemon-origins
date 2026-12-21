"""Closed fixture two-contact Ashen ritual handoff. Never approves a live egg."""
from dataclasses import dataclass
import hashlib
import hmac
import re
from encounters.scheduler import Scheduler,Proof
from encounters.shared_faction_authority import SharedRealmAuthority,POLICY as SHARED_POLICY
from wildlife.native.guardian_inbox import Inbox
from wildlife.native.l6_return.return_inbox import uuid_value,positive_score,tick,WORLD

FORMAT='ORIGINS-ASHEN-EGG-CONTACT-1'
PADS=('201,161,2146','201,161,2148')
DAIS='204,162,2147'
POLICY='fixture:ashen-contact-pair'
SCHEMA="""
CREATE TABLE IF NOT EXISTS native_ashen_contact_binding(
 run TEXT PRIMARY KEY,deployment TEXT NOT NULL,faction TEXT NOT NULL,ticket INTEGER NOT NULL,
 party_group INTEGER NOT NULL,owners TEXT NOT NULL,guardian_epoch INTEGER NOT NULL,
 victory_tick INTEGER NOT NULL,expiry_tick INTEGER NOT NULL,policy TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS native_ashen_contact_receipt(
 run TEXT NOT NULL,owner TEXT NOT NULL,role INTEGER NOT NULL,payload BLOB NOT NULL,mac TEXT NOT NULL,
 PRIMARY KEY(run,owner),UNIQUE(run,role)
);
CREATE TABLE IF NOT EXISTS native_ashen_contact_settlement(
 run TEXT PRIMARY KEY,event TEXT NOT NULL UNIQUE,actor TEXT NOT NULL,epoch INTEGER NOT NULL,
 saved_seal INTEGER NOT NULL,first_digest TEXT NOT NULL,second_digest TEXT NOT NULL
);
"""
@dataclass(frozen=True)
class Binding:
    run:str
    deployment:str
    faction:str
    ticket:int
    group:int
    owners:tuple
    guardian_epoch:int
    victory_tick:int
    expiry_tick:int
    policy:str=POLICY

    def values(self):
        return (self.deployment,self.faction,self.ticket,self.group,','.join(self.owners),
                self.guardian_epoch,self.victory_tick,self.expiry_tick,self.policy)

@dataclass(frozen=True)
class Contact:
    deployment:str
    run:str
    battle:str
    guardian:str
    faction:str
    ticket:int
    group:int
    owner:str
    role:int
    victory_tick:int
    expiry_tick:int
    observed_tick:int
    epoch:int

@dataclass(frozen=True)
class Settlement:
    event:str
    actor:str
    epoch:int
    saved_seal:int
    first_digest:str
    second_digest:str

class EggInbox:
    def __init__(self,scheduler,guardian,key,approved,*,fixture=False,faction_authority=None):
        if (fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True
                or not isinstance(guardian,Inbox) or guardian.db is not scheduler.db):
            raise PermissionError('exact private fixture guardian/scheduler required')
        if not isinstance(key,bytes) or len(key)<32 or key==guardian.key:
            raise ValueError('separate contact observation key required')
        self.approved=frozenset(approved)
        if any(not isinstance(p,tuple) or len(p)!=3 or not uuid_value(p[0]) or not uuid_value(p[1])
               or p[2]!=POLICY for p in self.approved):raise ValueError('explicit symbolic fixture policy required')
        self.s,self.g,self.db,self.key=scheduler,guardian,scheduler.db,key
        if faction_authority is not None and (not isinstance(faction_authority,SharedRealmAuthority)
                or faction_authority.db is not self.db):
            raise PermissionError('exact same shared faction authority connection required')
        self.faction=faction_authority
        if self.db.in_transaction:raise RuntimeError('requires idle connection')
        self.db.executescript(SCHEMA)

    def _guardian(self,b):
        row=self.db.execute(
            'SELECT i.event,i.digest,i.payload,m.mac,p.digest,r.stage,r.status,r.expires,r.observed,'
            'a.applied_at,n.entity,n.pokemon,t.observed,r.policy '
            'FROM native_guardian_inbox i JOIN native_guardian_staged_mac m USING(run) '
            'JOIN native_guardian_fixture_applied a ON a.run=i.run AND a.event=i.event '
            'JOIN runs r ON r.id=i.run AND r.victory_event=i.event '
            'JOIN proofs p ON p.run=r.id AND p.id=i.event '
            'JOIN native_guardian_binding n ON n.run=r.id AND n.world=r.world AND n.entity=r.native_entity '
            'JOIN native_guardian_binding_time t ON t.run=r.id '
            'WHERE r.id=? AND i.fixture=1 AND r.world=? AND r.dungeon=\'ashencrown\' '
            'AND r.native_bound_at BETWEEN r.started AND t.observed',(b.run,WORLD)).fetchone()
        if row is None:return None
        event,digest,raw,mac,p_digest,stage,status,expiry,observed,applied,ent,mon,bound,policy=row
        g=self.g._verified(raw,mac)
        if (g is None or hashlib.sha256(raw).hexdigest()!=digest or g[:5]!=(b.run,WORLD,ent,mon,event)
                or g[5]!=b.guardian_epoch or not bound<=g[5]<=applied<=observed<expiry
                or (stage,status) not in ((4,'running'),(5,'running'),(5,'complete'))):
            return None
        proof=Proof(event,b.run,g[6],'guardian','native-victory',g[5],ent,g[7])
        if hashlib.sha256(repr(proof).encode()).hexdigest()!=p_digest:return None
        qualified={x for x, in self.db.execute('SELECT player FROM roster WHERE run=? AND qualified=1',(b.run,))}
        frozen=self.g._frozen(b.run,'ashencrown')
        if frozen is None or qualified!=set(b.owners) or qualified!=set(g[7]) or not qualified<=frozen:return None
        if policy==SHARED_POLICY and (self.faction is None or not self.faction.original_matches(
                b.run,WORLD,'moltres',b.deployment,b.faction,b.owners,observed)):
            return None
        return g,stage,status,expiry

    def _approved(self,b):
        return (b.deployment,b.faction,b.policy) in self.approved

    def bind_fixture(self,b,now):
        if (not isinstance(b,Binding) or not isinstance(b.run,str) or not re.fullmatch('[a-f0-9]{32}',b.run)
                or not uuid_value(b.deployment) or not uuid_value(b.faction) or not self._approved(b)
                or not positive_score(b.ticket) or not positive_score(b.group)
                or not isinstance(b.owners,tuple) or len(b.owners)!=2 or len(set(b.owners))!=2
                or not all(uuid_value(p) for p in b.owners)
                or not all(tick(t) for t in (b.guardian_epoch,b.victory_tick,b.expiry_tick,now))
                or not b.guardian_epoch<=now<=b.guardian_epoch+1
                or not 1<=b.expiry_tick-b.victory_tick<=1200):return False
        with self.db:
            self.s._begin()
            g=self._guardian(b)
            if not g or g[1:3]!=(4,'running') or now>=g[3]:return False
            present={x for x, in self.db.execute('SELECT player FROM roster WHERE run=? AND present=1',(b.run,))}
            if not set(b.owners)<=present:return False
            old=self.db.execute('SELECT * FROM native_ashen_contact_binding WHERE run=?',(b.run,)).fetchone()
            if old:return old==(b.run,*b.values())
            self.db.execute('INSERT INTO native_ashen_contact_binding VALUES(?,?,?,?,?,?,?,?,?,?)',(b.run,*b.values()))
            return True

    def _binding(self,run):
        row=self.db.execute('SELECT * FROM native_ashen_contact_binding WHERE run=?',(run,)).fetchone()
        if not row:return None
        b=Binding(*row[:5],tuple(row[5].split(',')),*row[6:])
        return b if self._approved(b) else None

    def _packet(self,raw,mac):
        if (not isinstance(raw,bytes) or len(raw)>2048 or not isinstance(mac,str)
                or not re.fullmatch('[a-f0-9]{64}',mac) or not hmac.compare_digest(hmac.digest(self.key,raw,'sha256').hex(),mac)):
            return None
        try:
            header,dep,run,world,site,battle,guardian,faction,ticket,group,owner,role,victory,expiry,observed,epoch,pad,dais=raw.decode('ascii').split('\n')
        except (ValueError,UnicodeError):return None
        fields=(ticket,group,role,victory,expiry,observed,epoch)
        if (header!=FORMAT or world!=WORLD or site!='ashencrown' or not re.fullmatch('[a-f0-9]{32}',run)
                or not all(uuid_value(x) for x in (dep,battle,guardian,faction,owner)) or battle==guardian
                or any(not re.fullmatch('0|[1-9][0-9]{0,18}',n) for n in fields)):return None
        t,g,r,v,e,o,ep=map(int,fields)
        if (not positive_score(t) or not positive_score(g) or r not in (1,2) or pad!=PADS[r-1] or dais!=DAIS
                or not all(tick(x) for x in (v,e,o,ep)) or not v<=o<e or not 1<=e-v<=1200):return None
        return Contact(dep,run,battle,guardian,faction,t,g,owner,r,v,e,o,ep)

    def _matches(self,p,b,g):
        return (p is not None and (p.deployment,p.faction,p.ticket,p.group,p.victory_tick,p.expiry_tick)==
                    (b.deployment,b.faction,b.ticket,b.group,b.victory_tick,b.expiry_tick)
                and len(b.owners)==2 and b.owners[p.role-1]==p.owner
                and b.guardian_epoch<=p.epoch<g[3]
                and (p.guardian,'cobblemon:'+p.battle)==(g[0][2],g[0][4]))

    def _samples(self,b,g):
        rows=self.db.execute('SELECT owner,role,payload,mac FROM native_ashen_contact_receipt WHERE run=? ORDER BY role',(b.run,)).fetchall()
        out=[]
        for owner,role,raw,mac in rows:
            p=self._packet(raw,mac)
            if not self._matches(p,b,g) or (p.owner,p.role,p.run)!=(owner,role,b.run):return None
            out.append((p,hashlib.sha256(raw).hexdigest()))
        return out

    @staticmethod
    def _result(samples,b):
        first,second=sorted(samples,key=lambda v:v[0].role)
        a,ad=first;c,cd=second
        if a.role!=1 or c.role!=2 or a.owner==c.owner:return None
        # Signed epoch seconds are independent of saved game ticks,
        # but cannot reverse the two contact observations' chronology.
        if ((a.observed_tick<c.observed_tick and a.epoch>c.epoch)
                or (c.observed_tick<a.observed_tick and c.epoch>a.epoch)):return None
        latest=max((a,c),key=lambda p:(p.observed_tick,p.epoch,p.role))
        event='origins-ashen-egg:'+hashlib.sha256(f'{b.run}:{ad}:{cd}'.encode()).hexdigest()
        return Settlement(event,latest.owner,max(a.epoch,c.epoch),max(a.observed_tick,c.observed_tick),ad,cd)

    def _settled(self,b,g):
        row=self.db.execute('SELECT event,actor,epoch,saved_seal,first_digest,second_digest '
                            'FROM native_ashen_contact_settlement WHERE run=?',(b.run,)).fetchone()
        if row is None or g[1]!=5:return None
        samples=self._samples(b,g)
        if samples is None or len(samples)!=2:return None
        seal=self._result(samples,b)
        if seal is None or row!=(seal.event,seal.actor,seal.epoch,seal.saved_seal,seal.first_digest,seal.second_digest):return None
        ritual=Proof(seal.event,b.run,seal.actor,'egg','server-ritual',seal.epoch,participants=b.owners)
        proof=self.db.execute(
            'SELECT p.digest,r.return_opened_at,e.sealed FROM proofs p JOIN runs r ON r.id=p.run '
            'JOIN egg_seals e ON e.run=r.id AND e.event=p.id AND e.native_victory=r.victory_event '
            'WHERE p.id=? AND p.run=?',(seal.event,b.run)).fetchone()
        seats={x for x, in self.db.execute('SELECT player FROM egg_witness WHERE run=?',(b.run,))}
        return seal if (proof==(hashlib.sha256(repr(ritual).encode()).hexdigest(),seal.epoch,int(g[2]=='complete'))
                        and seats==set(b.owners)) else None

    def settled(self,run):
        with self.db:
            self.s._begin()
            b=self._binding(run)
            g=self._guardian(b) if b else None
            return self._settled(b,g) if g else None

    def ingest(self,raw,mac,now):
        p=self._packet(raw,mac)
        if p is None or not tick(now) or p.epoch>now:return 'rejected'
        with self.db:
            self.s._begin()
            b=self._binding(p.run)
            g=self._guardian(b) if b else None
            if not g or not self._matches(p,b,g):return 'rejected'
            prior=self.db.execute('SELECT payload,mac FROM native_ashen_contact_receipt WHERE run=? AND owner=?',(p.run,p.owner)).fetchone()
            samples=self._samples(b,g)
            if samples is None:return 'rejected'
            if prior:
                if prior!=(raw,mac):return 'conflict'
                if g[1]==5 and self._settled(b,g) is None:return 'conflict'
                return 'repeat'
            if g[1:3]!=(4,'running') or now>=g[3] or len(samples)>=2:return 'rejected'
            present={x for x, in self.db.execute('SELECT player FROM roster WHERE run=? AND present=1',(p.run,))}
            if not set(b.owners)<=present:return 'rejected'
            if not samples:
                self.db.execute('INSERT INTO native_ashen_contact_receipt VALUES(?,?,?,?,?)',(p.run,p.owner,p.role,raw,mac))
                return 'contact-recorded'
            seal=self._result(samples+[(p,hashlib.sha256(raw).hexdigest())],b)
            if seal is None:return 'rejected'
            ritual=Proof(seal.event,b.run,seal.actor,'egg','server-ritual',seal.epoch,participants=b.owners)
            if self.s._record_locked(ritual,WORLD,now)!='advanced':return 'rejected'
            self.db.execute('INSERT INTO native_ashen_contact_receipt VALUES(?,?,?,?,?)',(p.run,p.owner,p.role,raw,mac))
            self.db.execute('INSERT INTO native_ashen_contact_settlement VALUES(?,?,?,?,?,?,?)',
                            (p.run,seal.event,seal.actor,seal.epoch,seal.saved_seal,seal.first_digest,seal.second_digest))
            return 'fixture-egg-applied'
