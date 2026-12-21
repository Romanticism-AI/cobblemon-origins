"""Closed signed paired admission fixture for the canonical ocs_* controller.

Separate from old ogp_* duo lab and existing sealed solo issuer. It
reserves exact original seats in the actual scheduler and exposes the
two canonical score payloads only as one fixture plan. A reviewed real
native issuer must still preflight both grounded players and atomically
bind/cancel the pair; this module writes no Minecraft scores.
"""
from dataclasses import dataclass
import hashlib
import hmac
import json
import re
import uuid
if __package__:
    from .scheduler import Scheduler,Participant
    from .shared_faction_authority import SharedRealmAuthority,POLICY as GROUP_POLICY
else:
    from scheduler import Scheduler,Participant
    from shared_faction_authority import SharedRealmAuthority,POLICY as GROUP_POLICY

FORMAT='ORIGINS-CANONICAL-PAIR-1'
MAX_SCORE=2**31-1
SITES={
    'moraine':(1,'articuno',3),'reedglass':(2,'zapdos',3),'cinderline':(3,'moltres',3),
    'iceglass':(4,'articuno',6),'fulgar':(5,'zapdos',6),'blackglass':(6,'moltres',6),
    'whiteout':(7,'articuno',10),'thunderhead':(8,'zapdos',10),'ashencrown':(9,'moltres',10),
}
SCHEMA="""
CREATE TABLE IF NOT EXISTS canonical_pair_scope(
 world TEXT PRIMARY KEY,deployment TEXT NOT NULL,low INTEGER NOT NULL,high INTEGER NOT NULL,
 key_pin TEXT NOT NULL,group_policy INTEGER NOT NULL,next_nonce INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS canonical_pair_group(
 world TEXT NOT NULL,upstream TEXT NOT NULL,realm TEXT NOT NULL,revision INTEGER NOT NULL,roster_digest TEXT NOT NULL,
 PRIMARY KEY(world,upstream)
);
CREATE TABLE IF NOT EXISTS canonical_pair_ticket(
 world TEXT NOT NULL,nonce INTEGER NOT NULL,run TEXT NOT NULL UNIQUE,request TEXT NOT NULL UNIQUE,
 upstream TEXT NOT NULL,revision INTEGER NOT NULL,issued_epoch INTEGER NOT NULL,expires_epoch INTEGER NOT NULL,
 issued_tick INTEGER NOT NULL,expires_tick INTEGER NOT NULL,
 site TEXT NOT NULL,faction TEXT NOT NULL,policy TEXT NOT NULL,payload BLOB NOT NULL,mac TEXT NOT NULL,
 PRIMARY KEY(world,nonce)
);
CREATE TABLE IF NOT EXISTS canonical_pair_seat(
 run TEXT NOT NULL,role INTEGER NOT NULL,player TEXT NOT NULL,level INTEGER NOT NULL,
 PRIMARY KEY(run,role),UNIQUE(run,player)
);
"""

def u(s):
    try:return isinstance(s,str) and str(uuid.UUID(s))==s and uuid.UUID(s).int!=0
    except ValueError:return False
def tick(n):return type(n) is int and 0<=n<2**63
def score(n):return type(n) is int and 0<=n<=MAX_SCORE
def stable(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()

@dataclass(frozen=True)
class Scope:
    deployment:str
    low:int
    high:int
    allow_group_policy:bool=False

@dataclass(frozen=True)
class SignedRequest:
    deployment:str
    world:str
    realm:str
    site:str
    group:str
    revision:int
    request:str
    players:tuple
    issued_epoch:int
    expires_epoch:int
    issued_tick:int
    expires_tick:int
    policy:str
    faction:str

@dataclass(frozen=True)
class Seat:
    player:str
    role:int
    level:int
    nonce:int
    site:int
    expiry:int
    def scores(self):
        return {'ocs_nonce':self.nonce,'ocs_group':self.nonce,'ocs_role':self.role,
                'ocs_size':2,'ocs_site':self.site,'ocs_level':self.level,'ocs_exp':self.expiry}

@dataclass(frozen=True)
class Enrollment:
    run:str
    nonce:int
    site:str
    realm:str
    world:str
    deployment:str
    request:str
    seats:tuple

@dataclass(frozen=True)
class PendingFaction:
    run:str
    nonce:int
    site:str
    world:str
    deployment:str

class CanonicalPartyAdmission:
    def __init__(self,scheduler,key,scopes,*,fixture=False,faction_authority=None):
        if fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True:
            raise PermissionError('closed canonical pair fixture only')
        if not isinstance(key,bytes) or len(key)<32:raise ValueError('private membership/request key required')
        self.s,self.db,self.key=scheduler,scheduler.db,key
        self.pin=hashlib.sha256(key).hexdigest()
        self.scopes=dict(scopes)
        for world,scope in self.scopes.items():
            if (not isinstance(world,str) or not re.fullmatch('[a-z0-9_.-]+:[a-z0-9_./-]+',world)
                    or not isinstance(scope,Scope) or not u(scope.deployment) or not score(scope.low)
                    or not score(scope.high) or not 1<=scope.low<=scope.high or type(scope.allow_group_policy) is not bool):
                raise ValueError('explicit non-overlapping canonical nonce range required')
        if faction_authority is not None and (not isinstance(faction_authority,SharedRealmAuthority)
                or faction_authority.db is not self.db or key==faction_authority.key):
            raise PermissionError('same connection and independent faction authority key required')
        self.faction=faction_authority
        if self.db.in_transaction:raise RuntimeError('requires idle connection')
        self.db.executescript(SCHEMA)

    def register_scope(self,world):
        scope=self.scopes.get(world)
        if scope is None:return False
        with self.db:
            self.s._begin()
            old=self.db.execute('SELECT deployment,low,high,key_pin,group_policy FROM canonical_pair_scope WHERE world=?',(world,)).fetchone()
            if old:return old==(scope.deployment,scope.low,scope.high,self.pin,int(scope.allow_group_policy))
            self.db.execute('INSERT INTO canonical_pair_scope VALUES(?,?,?,?,?,?,?)',
                            (world,scope.deployment,scope.low,scope.high,self.pin,int(scope.allow_group_policy),scope.low))
            return True

    def _scope(self,world):
        s=self.scopes.get(world)
        if s is None:return None
        old=self.db.execute('SELECT deployment,low,high,key_pin,group_policy,next_nonce FROM canonical_pair_scope WHERE world=?',(world,)).fetchone()
        return old[5] if old and old[:5]==(s.deployment,s.low,s.high,self.pin,int(s.allow_group_policy)) else None

    def _packet(self,raw,mac):
        if (not isinstance(raw,bytes) or len(raw)>2048 or not isinstance(mac,str)
                or not re.fullmatch('[a-f0-9]{64}',mac) or not hmac.compare_digest(hmac.digest(self.key,raw,'sha256').hex(),mac)):
            return None
        try:header,dep,world,realm,site,group,rev,request,players,issued,expiry,it,et,policy,faction=raw.decode('ascii').split('\n')
        except (ValueError,UnicodeError):return None
        numbers=(rev,issued,expiry,it,et)
        if (header!=FORMAT or site not in SITES or site=='reedglass' # exact canonical native Reedglass remains solo
                or SITES[site][1]!=realm or world not in self.scopes or not all(u(x) for x in (dep,group,request))
                or any(not re.fullmatch('0|[1-9][0-9]{0,18}',n) for n in numbers)):
            return None
        members=[]
        for raw_player in players.split(','):
            try:owner,level=raw_player.split(':')
            except ValueError:return None
            if not u(owner) or not re.fullmatch('[1-9]|10',level):return None
            members.append((owner,int(level)))
        r,i,e,start,end=map(int,numbers)
        if (len(members)!=2 or members[0][0]==members[1][0] or
                any(l<SITES[site][2] for _,l in members) or not 1<=r<2**63
                or not tick(i) or not tick(e) or not score(start) or not score(end)
                or not 1<=e-i<=900 or not 1<=end-start<=12000):
            return None
        scope=self.scopes[world]
        if dep!=scope.deployment:return None
        if policy=='none':
            if faction!='none':return None
        elif (policy!=GROUP_POLICY or not scope.allow_group_policy or SITES[site][2]!=10
                or not u(faction) or self.faction is None):
            return None
        return SignedRequest(dep,world,realm,site,group,r,request,tuple(members),i,e,start,end,policy,faction)

    def _retire_expired(self,p,now_epoch,now_tick):
        # Only this exact deployment's own paired records may be expired.
        rows=self.db.execute('SELECT t.run FROM canonical_pair_ticket t JOIN runs r ON r.id=t.run '
            'WHERE t.world=? AND r.status=\'running\' AND (t.expires_epoch<=? OR t.expires_tick<=?)',
            (p.world,now_epoch,now_tick)).fetchall()
        for (run,) in rows:self.s._end(run,'expired')

    def _plan(self,run,p,nonce,now_epoch,now_tick):
        # Revalidate stored ticket's exact run, ordered seats, group and
        # membership revision. A stale or damaged envelope never yields scores.
        row=self.db.execute('SELECT nonce,request,upstream,revision,issued_epoch,expires_epoch,issued_tick,expires_tick,'
                            'site,faction,policy FROM canonical_pair_ticket WHERE run=?',(run,)).fetchone()
        if row!=(nonce,p.request,p.group,p.revision,p.issued_epoch,p.expires_epoch,p.issued_tick,p.expires_tick,
                 p.site,p.faction,p.policy):return None
        st=self.db.execute('SELECT dungeon,world,started,expires,status,stage,policy FROM runs WHERE id=?',(run,)).fetchone()
        if st!=(p.site,p.world,p.issued_epoch,p.expires_epoch,'running',0,None if p.policy=='none' else p.policy):return None
        if (not p.issued_epoch<=now_epoch<p.expires_epoch or not p.issued_tick<=now_tick<p.expires_tick
                or self.db.execute('SELECT expected_size FROM strict_party_attempts WHERE run=?',(run,)).fetchone()!=(2,)):
            return None
        group=self.db.execute('SELECT realm,revision,roster_digest FROM canonical_pair_group WHERE world=? AND upstream=?',
                              (p.world,p.group)).fetchone()
        digest=hashlib.sha256(stable([owner for owner,_ in p.players])).hexdigest()
        if group!=(p.realm,p.revision,digest):return None
        seats=self.db.execute('SELECT player,level,role FROM canonical_pair_seat WHERE run=? ORDER BY role',(run,)).fetchall()
        roster=self.db.execute('SELECT player,present,qualified FROM roster WHERE run=?',(run,)).fetchall()
        if (seats!=[(owner,level,i) for i,(owner,level) in enumerate(p.players,1)]
                or set(roster)!={(owner,1,0) for owner,_ in p.players}):return None
        if p.policy==GROUP_POLICY and not self.faction.original_matches(
                run,p.world,p.realm,p.deployment,p.faction,tuple(owner for owner,_ in p.players),now_epoch):
            return PendingFaction(run,nonce,p.site,p.world,p.deployment)
        return Enrollment(run,nonce,p.site,p.realm,p.world,p.deployment,p.request,
            tuple(Seat(owner,i,level,nonce,SITES[p.site][0],p.expires_tick) for i,(owner,level) in enumerate(p.players,1)))

    def admit(self,raw,mac,now_epoch,now_tick):
        p=self._packet(raw,mac)
        if (p is None or not tick(now_epoch) or not score(now_tick)
                or not p.issued_epoch<=now_epoch<=p.issued_epoch+1 or not p.issued_tick<=now_tick<=p.issued_tick+1):
            return 'rejected',None
        with self.db:
            self.s._begin()
            nonce=self._scope(p.world)
            if nonce is None:return 'rejected',None
            self._retire_expired(p,now_epoch,now_tick)
            previous=self.db.execute('SELECT run,nonce,payload,mac FROM canonical_pair_ticket WHERE request=?',(p.request,)).fetchone()
            if previous:
                if previous[2:]!=(raw,mac):return 'conflict',None
                plan=self._plan(previous[0],p,previous[1],now_epoch,now_tick)
                return ('repeat',plan) if plan is not None else ('stale',None)
            if nonce>self.scopes[p.world].high:return 'exhausted',None
            if now_epoch>=p.expires_epoch or now_tick>=p.expires_tick:return 'stale',None
            if p.policy==GROUP_POLICY and not self.faction._scope(p.world,p.realm):return 'rejected',None
            owners=tuple(owner for owner,_ in p.players)
            if self.db.execute('SELECT 1 FROM roster WHERE present=1 AND player IN (?,?)',owners).fetchone():
                return 'occupied',None
            group=self.db.execute('SELECT realm,revision,roster_digest FROM canonical_pair_group WHERE world=? AND upstream=?',
                                  (p.world,p.group)).fetchone()
            digest=hashlib.sha256(stable(list(owners))).hexdigest()
            if group and (group[0]!=p.realm or p.revision<group[1] or (p.revision==group[1] and group[2]!=digest)):
                return 'conflict',None
            if self.db.execute('SELECT 1 FROM canonical_pair_ticket t JOIN runs r ON r.id=t.run '
                               'WHERE t.world=? AND t.upstream=? AND r.status=\'running\'',
                               (p.world,p.group)).fetchone():return 'occupied',None
            # All original earned prerequisite checks precede ticket publication;
            # failure is rolled back with the nonce and membership revision.
            party=tuple(Participant(owner,level,p.realm) for owner,level in p.players)
            run=self.s._open_locked(p.site,p.world,party,p.issued_epoch,p.expires_epoch,None if p.policy=='none' else p.policy)
            self.db.execute('INSERT INTO strict_party_attempts VALUES(?,2)',(run,))
            self.db.execute('INSERT INTO canonical_pair_group VALUES(?,?,?,?,?) ON CONFLICT(world,upstream) DO UPDATE '
                            'SET revision=excluded.revision,roster_digest=excluded.roster_digest',
                            (p.world,p.group,p.realm,p.revision,digest))
            self.db.execute('INSERT INTO canonical_pair_ticket VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                            (p.world,nonce,run,p.request,p.group,p.revision,p.issued_epoch,p.expires_epoch,
                             p.issued_tick,p.expires_tick,p.site,p.faction,p.policy,raw,mac))
            self.db.executemany('INSERT INTO canonical_pair_seat VALUES(?,?,?,?)',
                                ((run,i,owner,level) for i,(owner,level) in enumerate(p.players,1)))
            self.db.execute('UPDATE canonical_pair_scope SET next_nonce=? WHERE world=?',(nonce+1,p.world))
            plan=self._plan(run,p,nonce,now_epoch,now_tick)
            if plan is None:raise RuntimeError('canonical pair reservation cannot expose invalid plan')
            return ('pending-faction' if isinstance(plan,PendingFaction) else 'fixture-pair'),plan

    def resolve(self,world,nonce,now_epoch,now_tick):
        if not score(nonce) or nonce<1 or not tick(now_epoch) or not score(now_tick):return None
        with self.db:
            self.s._begin()
            if self._scope(world) is None:return None
            row=self.db.execute('SELECT run,payload,mac FROM canonical_pair_ticket WHERE world=? AND nonce=?',(world,nonce)).fetchone()
            if row is None:return None
            p=self._packet(row[1],row[2])
            if p is None or p.world!=world:return None
            plan=self._plan(row[0],p,nonce,now_epoch,now_tick)
            return plan if isinstance(plan,Enrollment) else None
