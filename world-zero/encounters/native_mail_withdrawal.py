"""Closed symbolic mailbox -> independent saved-record acknowledgement fixture.

No item mapping, native writer, account authentication or real withdrawal
is provided. A future host must prove capacity and write exact approved
items + marker in one saved player record before the separate save reader
can issue an acknowledgement.
"""
from dataclasses import dataclass,asdict
import hashlib
import hmac
import json
import re
import uuid

if __package__:
    from .reward_mailbox import Mailbox
else:
    from reward_mailbox import Mailbox
SCHEMA="""
CREATE TABLE IF NOT EXISTS fixture_mail_save_owner(
 owner TEXT NOT NULL,world TEXT NOT NULL,deployment TEXT NOT NULL,generation INTEGER NOT NULL,digest TEXT NOT NULL,
 PRIMARY KEY(owner,world),UNIQUE(owner,deployment)
);
CREATE TABLE IF NOT EXISTS fixture_mail_withdrawal(
 receipt TEXT PRIMARY KEY,intent TEXT NOT NULL UNIQUE,owner TEXT NOT NULL,world TEXT NOT NULL,
 deployment TEXT NOT NULL,payload_digest TEXT NOT NULL,before_generation INTEGER NOT NULL,
 before_digest TEXT NOT NULL,capacity_digest TEXT NOT NULL,
 acknowledged INTEGER NOT NULL DEFAULT 0,save_digest TEXT,ack_payload BLOB,ack_mac TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS fixture_mail_single_pending_owner ON fixture_mail_withdrawal(owner,deployment)
 WHERE acknowledged=0;
"""
FORMAT='ORIGINS-DUNGEON-MAIL-SAVE-1'

def valid_uuid(s):
    try:return isinstance(s,str) and str(uuid.UUID(s))==s and uuid.UUID(s).int!=0
    except ValueError:return False

def hex64(s):return isinstance(s,str) and re.fullmatch('[a-f0-9]{64}',s) is not None
def integer(n):return type(n) is int and 0<=n<2**63-1
def stable(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()

@dataclass(frozen=True)
class Intent:
    receipt:str
    intent:str
    owner:str
    world:str
    deployment:str
    payload_digest:str
    before_generation:int
    before_digest:str
    capacity_digest:str

    @property
    def next_generation(self):return self.before_generation+1

class Withdrawals:
    def __init__(self,mailbox,save_key,approved_owners,*,fixture=False):
        if fixture is not True or not isinstance(mailbox,Mailbox) or mailbox.scheduler.fixture is not True:
            raise PermissionError('closed symbolic mailbox only')
        if not isinstance(save_key,bytes) or len(save_key)<32:raise ValueError('private fixture save verifier key required')
        self.mailbox,self.s,self.db,self.key=mailbox,mailbox.scheduler,mailbox.db,save_key
        self.approved=dict(approved_owners)
        if any(not isinstance(k,tuple) or len(k)!=2 or not valid_uuid(k[0]) or not isinstance(k[1],str)
               or not valid_uuid(v) for k,v in self.approved.items()):raise ValueError('exact owner/world/deployment required')
        if self.db.in_transaction:raise RuntimeError('requires idle connection')
        self.db.executescript(SCHEMA)

    def enroll_fixture(self,owner,world,generation,digest):
        deployment=self.approved.get((owner,world))
        if not deployment or not integer(generation) or not hex64(digest):return False
        with self.db:
            self.s._begin()
            old=self.db.execute('SELECT deployment,generation,digest FROM fixture_mail_save_owner WHERE owner=? AND world=?',
                                (owner,world)).fetchone()
            if old:return old==(deployment,generation,digest)
            self.db.execute('INSERT INTO fixture_mail_save_owner VALUES(?,?,?,?,?)',(owner,world,deployment,generation,digest))
            return True

    def _mail_digest(self,receipt,owner,world):
        # Verify posted mail against the actual delivered scheduler proof
        # chain and the explicitly immutable symbolic policy, not the
        # mailbox row alone. No client-supplied item IDs are accepted.
        row=self.db.execute('SELECT dungeon,owner,run,policy,lines,delivery,posted_at,victory_event,return_event '
                            'FROM fixture_dungeon_mail WHERE receipt=? AND owner=? AND world=?',(receipt,owner,world)).fetchone()
        if not row:return None
        dungeon,player,run,policy,lines,delivery,posted,victory,returned=row
        if self.mailbox.policies.get((world,dungeon,policy))!=lines or delivery!='fixture:dungeon-mailbox:'+receipt:
            return None
        witness=self.s._checked_reward('r.world,r.dungeon,o.player,r.id,o.policy,r.victory_event,w.event,r.observed',
                                       'o.id=? AND o.delivery=?',(receipt,delivery)).fetchone()
        if (not witness or witness[:7]!=(world,dungeon,player,run,policy,victory,returned) or posted<witness[7]):return None
        registered=self.db.execute('SELECT lines FROM fixture_dungeon_reward_policy WHERE world=? AND dungeon=? AND policy=?',
                                   (world,dungeon,policy)).fetchone()
        if registered!=(lines,):return None
        return hashlib.sha256(stable([receipt,world,dungeon,owner,run,policy,json.loads(lines),victory,returned])).hexdigest()

    def begin(self,receipt,owner,world,generation,digest,capacity):
        deployment=self.approved.get((owner,world))
        if not deployment or not all(hex64(x) for x in (receipt,digest,capacity)) or not integer(generation):
            return 'rejected',None
        with self.db:
            self.s._begin()
            payload=self._mail_digest(receipt,owner,world)
            if payload is None:return 'rejected',None
            fields=(receipt,owner,world,deployment,payload,generation,digest,capacity)
            ident=hashlib.sha256(stable(fields)).hexdigest()
            intent=Intent(receipt,ident,owner,world,deployment,payload,generation,digest,capacity)
            prior=self.db.execute('SELECT receipt,intent,owner,world,deployment,payload_digest,before_generation,before_digest,capacity_digest,acknowledged '
                                  'FROM fixture_mail_withdrawal WHERE receipt=?',(receipt,)).fetchone()
            if prior:
                if prior[:9]!=tuple(asdict(intent).values()):return 'conflict',None
                return ('acknowledged' if prior[9] else 'repeat'),intent
            current=self.db.execute('SELECT deployment,generation,digest FROM fixture_mail_save_owner WHERE owner=? AND world=?',
                                    (owner,world)).fetchone()
            if current!=(deployment,generation,digest):return 'stale',None
            if self.db.execute('SELECT 1 FROM fixture_mail_withdrawal WHERE owner=? AND deployment=? AND acknowledged=0',
                               (owner,deployment)).fetchone():return 'occupied',None
            self.db.execute('INSERT INTO fixture_mail_withdrawal(receipt,intent,owner,world,deployment,payload_digest,'
                            'before_generation,before_digest,capacity_digest) VALUES(?,?,?,?,?,?,?,?,?)',tuple(asdict(intent).values()))
            return 'fixture-intent',intent

    def acknowledge(self,raw,mac):
        if (not isinstance(raw,bytes) or len(raw)>1024 or not hex64(mac)
                or not hmac.compare_digest(hmac.digest(self.key,raw,'sha256').hex(),mac)):
            return 'rejected'
        try:header,owner,deployment,receipt,intent,payload,generation,digest=raw.decode('ascii').split('\n')
        except (ValueError,UnicodeError):return 'rejected'
        if (header!=FORMAT or not valid_uuid(owner) or not valid_uuid(deployment)
                or not all(hex64(x) for x in (receipt,intent,payload,digest))
                or not re.fullmatch('[1-9][0-9]{0,18}',generation)):return 'rejected'
        g=int(generation)
        if not 1<=g<2**63:return 'rejected'
        with self.db:
            self.s._begin()
            row=self.db.execute('SELECT owner,world,deployment,intent,payload_digest,before_generation,before_digest,'
                                'acknowledged,save_digest,ack_payload,ack_mac FROM fixture_mail_withdrawal WHERE receipt=?',
                                (receipt,)).fetchone()
            if row is None:return 'rejected'
            expect,world,dep,nonce,pay,old_gen,old_digest,acked,old_save,old_raw,old_mac=row
            if ((expect,dep,nonce,pay,old_gen+1)!=(owner,deployment,intent,payload,g)
                    or old_digest==digest or self.approved.get((owner,world))!=deployment
                    or self._mail_digest(receipt,owner,world)!=payload):return 'rejected'
            if acked:
                # Exact earlier acknowledgement is immutable even after a
                # later generation, but never accepts a different payload.
                return 'repeat' if (old_save,old_raw,old_mac)==(digest,raw,mac) else 'conflict'
            current=self.db.execute('SELECT deployment,generation,digest FROM fixture_mail_save_owner WHERE owner=? AND world=?',
                                    (owner,world)).fetchone()
            if current!=(deployment,old_gen,old_digest):return 'rejected'
            update=self.db.execute('UPDATE fixture_mail_save_owner SET generation=?,digest=? '
                                   'WHERE owner=? AND world=? AND generation=? AND digest=?',
                                   (g,digest,owner,world,old_gen,old_digest))
            if update.rowcount!=1:raise RuntimeError('save checkpoint race')
            self.db.execute('UPDATE fixture_mail_withdrawal SET acknowledged=1,save_digest=?,ack_payload=?,ack_mac=? WHERE receipt=?',
                            (digest,raw,mac,receipt))
            return 'fixture-save-acknowledged'
