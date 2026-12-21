"""Private fixture bridge from signed spatial observer output to durable room returns.

No Fabric registration, authentication source, guardian selection or live grant.
The separate return authority key and original role binding must be provided
by a future reviewed host; a stored UUID alone cannot generate evidence.
"""
from dataclasses import dataclass
import hashlib
import hmac
import re

from encounters.scheduler import Proof, Scheduler
from wildlife.native.guardian_inbox import Inbox, valid_uuid

FORMAT='ORIGINS-DUNGEON-RETURN-1'
WORLD='minecraft:overworld'
SITES={
    'moraine':'-1785,81,-1110,andesite',
    'reedglass':'1503,69,681,polished_tuff',
    'cinderline':'-1788,99,1269,tuff',
    'iceglass':'-1445,122,-1919,cyan_terracotta',
    'fulgar':'2425,113,238,tuff_bricks',
    'blackglass':'-1175,101,2071,tuff',
}
SCHEMA="""
CREATE TABLE IF NOT EXISTS native_l6_return_binding(
 run TEXT PRIMARY KEY, deployment TEXT NOT NULL, site TEXT NOT NULL,
 ticket INTEGER NOT NULL, party_group INTEGER NOT NULL, owners TEXT NOT NULL,
 guardian_observed INTEGER NOT NULL, verified INTEGER NOT NULL, expires INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS native_l6_return_applied(
 run TEXT NOT NULL, owner TEXT NOT NULL, role INTEGER NOT NULL,
 event TEXT NOT NULL UNIQUE, payload BLOB NOT NULL, mac TEXT NOT NULL,
 PRIMARY KEY(run,owner), UNIQUE(run,role)
);
"""

@dataclass(frozen=True)
class Binding:
    run:str
    deployment:str
    site:str
    ticket:int
    group:int
    owners:tuple
    guardian_observed:int  # guardian receipt epoch seconds, not saved game time
    verified:int  # observer saved world tick
    expires:int

@dataclass(frozen=True)
class Packet:
    deployment:str
    run:str
    world:str
    site:str
    battle:str
    guardian:str
    pokemon:str
    ticket:int
    group:int
    owner:str
    role:int
    verified:int
    expires:int
    observed:int  # signed saved world tick
    observed_epoch:int  # separate signed scheduler epoch-second clock
    point:str


def uuid_value(v):
    return valid_uuid(v) and v!='00000000-0000-0000-0000-000000000000'

def tick(v):
    return type(v) is int and 0<=v<2**63

def positive_score(v):
    return type(v) is int and 1<=v<=2**31-1

class ReturnInbox:
    def __init__(self,scheduler,guardian,key,*,fixture=False):
        if (fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True
                or not isinstance(guardian,Inbox) or guardian.db is not scheduler.db):
            raise PermissionError('exact private fixture guardian/scheduler required')
        if not isinstance(key,bytes) or len(key)<32 or key==guardian.key:
            raise ValueError('separate private return fixture key required')
        self.s,self.g,self.db,self.key=scheduler,guardian,scheduler.db,key
        if self.db.in_transaction:raise RuntimeError('requires idle scheduler connection')
        self.db.executescript(SCHEMA)

    def _guardian(self,run):
        # Revalidate signed native guardian bytes, binding, applied receipt,
        # and exact scheduler proof. Do not adopt an orphan victory flag.
        row=self.db.execute(
            'SELECT i.event,i.digest,i.payload,m.mac,r.dungeon,r.expires,r.return_opened_at,'
            'r.stage,r.status,r.observed,p.digest,b.pokemon,b.entity,b.world,t.observed,a.applied_at '
            'FROM native_guardian_inbox i JOIN native_guardian_staged_mac m USING(run) '
            'JOIN native_guardian_fixture_applied a ON a.run=i.run AND a.event=i.event '
            'JOIN runs r ON r.id=i.run AND r.victory_event=i.event '
            'JOIN proofs p ON p.id=i.event AND p.run=i.run '
            'JOIN native_guardian_binding b ON b.run=i.run '
            'JOIN native_guardian_binding_time t ON t.run=i.run '
            'WHERE i.run=? AND i.fixture=1 AND r.world=? AND r.native_entity=b.entity '
            'AND r.native_bound_at BETWEEN r.started AND t.observed '
            'AND a.applied_at>=t.observed AND a.applied_at<r.expires',
            (run,WORLD)).fetchone()
        if not row:return None
        event,digest,payload,mac,site,expires,opened,stage,status,now,witness,mon,entity,world,bound,applied=row
        packet=self.g._verified(payload,mac)
        if (packet is None or hashlib.sha256(payload).hexdigest()!=digest or
                packet[:5]!=(run,WORLD,entity,mon,event) or world!=WORLD or
                not bound<=packet[5]==opened<=now or not packet[5]<=applied<expires or stage!=4 or site not in SITES):
            return None
        proof=Proof(event,run,packet[6],'guardian','native-victory',packet[5],entity,packet[7])
        if hashlib.sha256(repr(proof).encode()).hexdigest()!=witness:return None
        qualified={p for p, in self.db.execute('SELECT player FROM roster WHERE run=? AND qualified=1',(run,))}
        frozen=self.g._frozen(run,site)
        if qualified!=set(packet[7]) or frozen is None or not qualified<=frozen:return None
        return packet,site,expires,status

    def bind_fixture(self,b,now):
        if (not isinstance(b,Binding) or not isinstance(b.run,str) or not re.fullmatch('[0-9a-f]{32}',b.run)
                or not uuid_value(b.deployment) or b.site not in SITES or not positive_score(b.ticket)
                or not positive_score(b.group) or not isinstance(b.owners,tuple) or not 1<=len(b.owners)<=2
                or (b.site=='reedglass' and len(b.owners)!=1)
                or len(set(b.owners))!=len(b.owners) or not all(uuid_value(p) for p in b.owners)
                or not all(tick(t) for t in (b.guardian_observed,b.verified,b.expires,now))
                or not b.guardian_observed<=now or not 1<=b.expires-b.verified<=12000):
            return False
        with self.db:
            self.s._begin()
            g=self._guardian(b.run)
            if (not g or g[1]!=b.site or g[3]!='running' or now>=g[2]
                    or b.guardian_observed!=g[0][5] or set(b.owners)!=set(g[0][7])):
                return False
            # Binding must be made at the live observer's original victory
            # window, never reconstructed from old return observations.
            if now-b.guardian_observed>1:return False
            present={p for p, in self.db.execute('SELECT player FROM roster WHERE run=? AND present=1',(b.run,))}
            if not set(b.owners)<=present:return False
            values=(b.deployment,b.site,b.ticket,b.group,','.join(b.owners),b.guardian_observed,b.verified,b.expires)
            old=self.db.execute('SELECT deployment,site,ticket,party_group,owners,guardian_observed,verified,expires '
                                'FROM native_l6_return_binding WHERE run=?',(b.run,)).fetchone()
            if old:return old==values
            self.db.execute('INSERT INTO native_l6_return_binding VALUES(?,?,?,?,?,?,?,?,?)',(b.run,*values))
            return True

    def _packet(self,payload,mac):
        if (not isinstance(payload,bytes) or len(payload)>2048 or not isinstance(mac,str)
                or not re.fullmatch('[0-9a-f]{64}',mac)
                or not hmac.compare_digest(hmac.digest(self.key,payload,'sha256').hex(),mac)):
            return None
        try:
            header,deployment,run,world,site,battle,guardian,pokemon,ticket,group,owner,role,verified,expires,observed,observed_epoch,point=payload.decode('ascii').split('\n')
        except (UnicodeError,ValueError):return None
        numbers=(ticket,group,role,verified,expires,observed,observed_epoch)
        if (header!=FORMAT or world!=WORLD or site not in SITES or point!=SITES[site]
                or not re.fullmatch('[0-9a-f]{32}',run)
                or not all(uuid_value(u) for u in (deployment,battle,guardian,pokemon,owner))
                or len({battle,guardian,pokemon})!=3
                or any(not re.fullmatch('0|[1-9][0-9]{0,18}',n) for n in numbers)):
            return None
        t,g,r,v,e,o,epoch=map(int,numbers)
        if (not positive_score(t) or not positive_score(g) or r not in (1,2)
                or not all(tick(n) for n in (v,e,o,epoch)) or not v<o<e or not 1<=e-v<=12000):return None
        return Packet(deployment,run,world,site,battle,guardian,pokemon,t,g,owner,r,v,e,o,epoch,point)

    def ingest(self,payload,mac,now):
        p=self._packet(payload,mac)
        if p is None or not tick(now) or p.observed_epoch>now:return 'rejected'
        event='origins-return:'+hashlib.sha256(payload).hexdigest()
        proof=Proof(event,p.run,p.owner,'return','server-spatial',p.observed_epoch)
        with self.db:
            self.s._begin()
            g=self._guardian(p.run)
            if (not g or g[1]!=p.site or not g[0][5]<=p.observed_epoch<g[2] or
                    g[0][2:5]!=(p.guardian,p.pokemon,'cobblemon:'+p.battle)):
                return 'rejected'
            bind=self.db.execute('SELECT deployment,site,ticket,party_group,owners,guardian_observed,verified,expires '
                                 'FROM native_l6_return_binding WHERE run=?',(p.run,)).fetchone()
            if (bind is None or bind[:4]!=(p.deployment,p.site,p.ticket,p.group)
                    or bind[5:]!=(g[0][5],p.verified,p.expires)):
                return 'rejected'
            owners=bind[4].split(',')
            if ((p.site=='reedglass' and len(owners)!=1) or p.role>len(owners)
                    or owners[p.role-1]!=p.owner or set(owners)!=set(g[0][7])):
                return 'rejected'
            prior=self.db.execute('SELECT role,event,payload,mac FROM native_l6_return_applied WHERE run=? AND owner=?',
                                  (p.run,p.owner)).fetchone()
            if prior:
                # A durable retry acknowledges only an intact, same-proof
                # receipt; it never emits a second return or payout.
                if prior!=(p.role,event,payload,mac):return 'conflict'
                old=self.db.execute('SELECT p.digest,w.observed FROM proofs p JOIN return_witness w '
                                    'ON w.run=p.run AND w.event=p.id WHERE p.run=? AND p.id=? AND w.player=?',
                                    (p.run,event,p.owner)).fetchone()
                return 'repeat' if old==(hashlib.sha256(repr(proof).encode()).hexdigest(),p.observed_epoch) else 'conflict'
            if now>=g[2] or g[3]!='running':return 'rejected'
            result=self.s._record_locked(proof,p.world,now)
            if result not in ('return-witnessed','complete'):return 'rejected'
            self.db.execute('INSERT INTO native_l6_return_applied VALUES(?,?,?,?,?,?)',
                            (p.run,p.owner,p.role,event,payload,mac))
            return result
