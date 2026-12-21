"""Read-only current-member eligibility for one shared faction receipt.

The independent current membership/session provider is not installed.
This fixture accepts signed scoped expiring leases, never a client tag
or an item/effect grant.
"""
from dataclasses import dataclass
import hashlib
import hmac
import re
if __package__:
    from .shared_faction_authority import SharedRealmAuthority,valid_uuid,valid_world,valid_tick
    from .faction_blessing import CAPSTONES
else:
    from shared_faction_authority import SharedRealmAuthority,valid_uuid,valid_world,valid_tick
    from faction_blessing import CAPSTONES

FORMAT='ORIGINS-FACTION-MEMBER-LEASE-1'
SCHEMA="""
CREATE TABLE IF NOT EXISTS shared_faction_member_key(
 deployment TEXT PRIMARY KEY,key_pin TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS shared_faction_member_current(
 owner TEXT NOT NULL,deployment TEXT NOT NULL,world TEXT NOT NULL,realm TEXT NOT NULL,
 faction TEXT NOT NULL,session TEXT NOT NULL,revision INTEGER NOT NULL,event TEXT NOT NULL UNIQUE,
 action TEXT NOT NULL,issued INTEGER NOT NULL,expires INTEGER NOT NULL,payload BLOB NOT NULL,mac TEXT NOT NULL,
 PRIMARY KEY(owner,deployment)
);
CREATE TABLE IF NOT EXISTS shared_faction_member_event(
 event TEXT PRIMARY KEY,owner TEXT NOT NULL,deployment TEXT NOT NULL,revision INTEGER NOT NULL,digest TEXT NOT NULL,
 UNIQUE(owner,deployment,revision)
);
"""

@dataclass(frozen=True)
class Lease:
    deployment:str
    world:str
    realm:str
    faction:str
    owner:str
    session:str
    revision:int
    event:str
    action:str
    issued:int
    expires:int

class MemberEligibility:
    def __init__(self,authority,key,*,fixture=False):
        if fixture is not True or not isinstance(authority,SharedRealmAuthority) or authority.s.fixture is not True:
            raise PermissionError('closed shared faction fixture only')
        if not isinstance(key,bytes) or len(key)<32 or key==authority.key:
            raise ValueError('separate current membership authority key')
        self.a,self.db,self.key=authority,authority.db,key
        if self.db.in_transaction:raise RuntimeError('requires idle connection')
        self.db.executescript(SCHEMA)

    def register_scope(self,world,realm,deployment):
        if not valid_uuid(deployment):return False
        with self.db:
            self.a.s._begin()
            if self.a._scope(world,realm)!=deployment:return False
            pin=hashlib.sha256(self.key).hexdigest()
            old=self.db.execute('SELECT key_pin FROM shared_faction_member_key WHERE deployment=?',(deployment,)).fetchone()
            if old:return old==(pin,)
            self.db.execute('INSERT INTO shared_faction_member_key VALUES(?,?)',(deployment,pin))
            return True

    def _scope(self,world,realm,deployment):
        return (self.a._scope(world,realm)==deployment and self.db.execute(
            'SELECT key_pin FROM shared_faction_member_key WHERE deployment=?',(deployment,)).fetchone()==
            (hashlib.sha256(self.key).hexdigest(),))

    def _packet(self,raw,mac):
        if (not isinstance(raw,bytes) or len(raw)>2048 or not isinstance(mac,str)
                or not re.fullmatch('[a-f0-9]{64}',mac) or not hmac.compare_digest(hmac.digest(self.key,raw,'sha256').hex(),mac)):
            return None
        try:header,dep,world,realm,faction,owner,session,rev,event,action,issued,expires=raw.decode('ascii').split('\n')
        except (ValueError,UnicodeError):return None
        if (header!=FORMAT or not valid_world(world) or realm not in CAPSTONES or action not in ('join','revoke')
                or not all(valid_uuid(x) for x in (dep,faction,owner,session,event))
                or not re.fullmatch('[1-9][0-9]{0,18}',rev)
                or any(not re.fullmatch('0|[1-9][0-9]{0,18}',t) for t in (issued,expires))):return None
        revision,i,e=map(int,(rev,issued,expires))
        if not all(valid_tick(x) for x in (revision,i,e)) or not 1<=e-i<=300:return None
        return Lease(dep,world,realm,faction,owner,session,revision,event,action,i,e)

    def _current(self,owner,deployment):
        row=self.db.execute('SELECT world,realm,faction,session,revision,event,action,issued,expires,payload,mac '
                            'FROM shared_faction_member_current WHERE owner=? AND deployment=?',(owner,deployment)).fetchone()
        if row is None:return None,None
        l=self._packet(row[9],row[10])
        if (l is None or (l.owner,l.deployment)!=(owner,deployment) or
                (l.world,l.realm,l.faction,l.session,l.revision,l.event,l.action,l.issued,l.expires)!=row[:9]):
            return row,None
        event=self.db.execute('SELECT owner,deployment,revision,digest FROM shared_faction_member_event WHERE event=?',
                              (l.event,)).fetchone()
        if event!=(owner,deployment,l.revision,hashlib.sha256(row[9]).hexdigest()):return row,None
        return row,l

    def ingest(self,raw,mac,now):
        l=self._packet(raw,mac)
        if l is None or not valid_tick(now) or not l.issued<=now<l.expires:return 'rejected'
        with self.db:
            self.a.s._begin()
            if not self._scope(l.world,l.realm,l.deployment):return 'rejected'
            raw_previous,previous=self._current(l.owner,l.deployment)
            if raw_previous is not None and previous is None:return 'conflict'
            if previous:
                if l.revision<previous.revision:return 'stale'
                if l.revision==previous.revision:
                    return 'repeat' if raw_previous[9:]==(raw,mac) else 'conflict'
                if l.issued<previous.issued:return 'stale'
                if l.action=='revoke' and (previous.action!='join' or
                        (l.session,l.world,l.realm,l.faction)!=(previous.session,previous.world,previous.realm,previous.faction)):
                    return 'stale'
            elif l.action=='revoke':return 'rejected'
            if self.db.execute('SELECT 1 FROM shared_faction_member_event WHERE event=?',(l.event,)).fetchone():
                return 'conflict'
            self.db.execute('INSERT INTO shared_faction_member_event VALUES(?,?,?,?,?)',
                            (l.event,l.owner,l.deployment,l.revision,hashlib.sha256(raw).hexdigest()))
            self.db.execute('INSERT INTO shared_faction_member_current VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?) '
                            'ON CONFLICT(owner,deployment) DO UPDATE SET world=excluded.world,realm=excluded.realm,'
                            'faction=excluded.faction,session=excluded.session,revision=excluded.revision,event=excluded.event,'
                            'action=excluded.action,issued=excluded.issued,expires=excluded.expires,payload=excluded.payload,mac=excluded.mac',
                            (l.owner,l.deployment,l.world,l.realm,l.faction,l.session,l.revision,l.event,l.action,l.issued,l.expires,raw,mac))
            return 'fixture-current' if l.action=='join' else 'fixture-revoked'

    def eligible(self,owner,world,realm,deployment,session,now):
        """Return the existing shared group receipt only; no per-member reward."""
        if (not valid_uuid(owner) or not valid_uuid(deployment) or not valid_uuid(session)
                or not valid_world(world) or realm not in CAPSTONES or not valid_tick(now)):return None
        with self.db:
            self.a.s._begin()
            if not self._scope(world,realm,deployment):return None
            _,l=self._current(owner,deployment)
            if (l is None or l.action!='join' or (l.world,l.realm,l.session)!=(world,realm,session)
                    or not l.issued<=now<l.expires):return None
            _,ent=self.a._old(world,realm,now)
            return ent if ent is not None and ent.faction==l.faction else None
