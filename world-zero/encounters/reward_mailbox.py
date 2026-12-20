"""Deposit approved symbolic dungeon rewards in a private fixture mailbox; no native grant."""
from dataclasses import dataclass
import json
import re

if __package__:
    from .scheduler import Scheduler
else:
    from scheduler import Scheduler

TOKEN=re.compile(r'fixture:[a-z0-9_.-]{1,48}\Z')
SCHEMA="""
CREATE TABLE IF NOT EXISTS fixture_dungeon_reward_policy(
  world TEXT NOT NULL,dungeon TEXT NOT NULL,policy TEXT NOT NULL,lines TEXT NOT NULL,
  PRIMARY KEY(world,dungeon,policy));
CREATE TABLE IF NOT EXISTS fixture_dungeon_mail(
  sequence INTEGER PRIMARY KEY,receipt TEXT NOT NULL UNIQUE,world TEXT NOT NULL,
  dungeon TEXT NOT NULL,owner TEXT NOT NULL,run TEXT NOT NULL,policy TEXT NOT NULL,
  lines TEXT NOT NULL,delivery TEXT NOT NULL UNIQUE,posted_at INTEGER NOT NULL,
  victory_event TEXT NOT NULL,return_event TEXT NOT NULL,UNIQUE(run,owner));
CREATE INDEX IF NOT EXISTS fixture_dungeon_mail_page ON fixture_dungeon_mail(world,owner,sequence);
"""


@dataclass(frozen=True)
class Mail:
    sequence:int
    receipt:str
    world:str
    dungeon:str
    owner:str
    run:str
    policy:str
    lines:tuple
    delivery:str
    posted_at:int
    victory_event:str
    return_event:str


def _mail(row):
    columns=list(row)
    columns[7]=tuple(tuple(line) for line in json.loads(columns[7]))
    return Mail(*columns)


def _world(value):
    return isinstance(value,str) and re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_./-]+',value) is not None


class Mailbox:
    def __init__(self,scheduler,approved,*,fixture=False):
        if fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True:
            raise PermissionError('dungeon mailbox is fixture-only')
        self.scheduler,self.db=scheduler,scheduler.db
        if self.db.in_transaction:raise RuntimeError('requires idle scheduler connection')
        # Only deliberately symbolic policy and item IDs can ever reach this sink.
        if len(approved)>64:raise ValueError('too many fixture policies')
        self.policies={}
        for (world,dungeon,policy),lines in approved.items():
            if (not _world(world) or dungeon not in scheduler.entries or not TOKEN.fullmatch(policy)
                    or not isinstance(lines,tuple) or not 1<=len(lines)<=16):
                raise ValueError('invalid symbolic reward plan')
            seen=set()
            for ident,count in lines:
                if not TOKEN.fullmatch(ident) or ident in seen or type(count) is not int or not 1<=count<=64:
                    raise ValueError('invalid symbolic reward line')
                seen.add(ident)
            self.policies[(world,dungeon,policy)]=json.dumps(lines,separators=(',',':'))
        self.db.executescript(SCHEMA)
        with self.db:
            scheduler._begin()
            for scope,lines in self.policies.items():
                known=self.db.execute('SELECT lines FROM fixture_dungeon_reward_policy '
                                     'WHERE world=? AND dungeon=? AND policy=?',scope).fetchone()
                if known and known!=(lines,):raise ValueError('fixture policy identifier is immutable')
                if not known:
                    self.db.execute('INSERT INTO fixture_dungeon_reward_policy VALUES(?,?,?,?)',(*scope,lines))

    def dispatch(self,now,*,batch=64):
        if type(now) is not int or now<0 or type(batch) is not int or not 1<=batch<=128:
            raise ValueError('invalid fixture dispatch horizon')
        if self.db.in_transaction:raise RuntimeError('requires idle scheduler connection')
        if not self.policies:return ()
        # Match approved scopes before limiting the batch, so other realms and
        # unapproved pending receipts cannot starve meaningful fixture mail.
        tuples=','.join('(?,?,?,?)' for _ in self.policies)
        allowed=[value for key in self.policies for value in (*key,int(self.scheduler.entries[key[1]]['egg']))]
        with self.db:
            self.scheduler._begin()
            rows=self.db.execute(
                f'WITH allowed(world,dungeon,policy,egg) AS (VALUES {tuples}) '
                'SELECT o.id,r.world,r.dungeon,o.player,r.id,o.policy,r.victory_event,w.event '
                'FROM outbox o JOIN runs r ON r.id=o.run AND r.policy=o.policy '
                'JOIN allowed a ON a.world=r.world AND a.dungeon=r.dungeon AND a.policy=o.policy '
                'JOIN proofs v ON v.id=r.victory_event AND v.run=r.id '
                'JOIN roster k ON k.run=r.id AND k.player=o.player AND k.qualified=1 '
                'JOIN return_witness w ON w.run=r.id AND w.player=o.player AND w.settled=1 '
                'JOIN proofs p ON p.id=w.event AND p.run=w.run '
                'LEFT JOIN egg_seals e ON e.run=r.id AND e.sealed=1 AND e.native_victory=r.victory_event '
                'LEFT JOIN egg_witness h ON h.run=e.run AND h.player=o.player '
                "WHERE r.status='complete' AND w.observed<=r.observed AND r.observed<=? "
                'AND o.delivery IS NULL AND o.dispatch_order IS NOT NULL AND coalesce(o.lease_until,0)<=? '
                'AND (a.egg=0 OR (h.player IS NOT NULL AND EXISTS(SELECT 1 FROM proofs q WHERE q.id=e.event AND q.run=r.id))) '
                'ORDER BY o.dispatch_order,o.id LIMIT ?',(*allowed,now,now,batch)
            ).fetchall()
            posted=[]
            for receipt,world,dungeon,owner,run,policy,victory,witness in rows:
                lines=self.policies[(world,dungeon,policy)]
                delivery='fixture:dungeon-mailbox:'+receipt
                cur=self.db.execute('INSERT INTO fixture_dungeon_mail '
                                    '(receipt,world,dungeon,owner,run,policy,lines,delivery,posted_at,victory_event,return_event) '
                                    'VALUES(?,?,?,?,?,?,?,?,?,?,?)',
                                    (receipt,world,dungeon,owner,run,policy,lines,delivery,now,victory,witness))
                update=self.db.execute('UPDATE outbox SET delivery=?,dispatch_order=NULL,lease_until=NULL '
                                       'WHERE id=? AND delivery IS NULL',(delivery,receipt))
                if update.rowcount!=1:raise RuntimeError('fixture mailbox/outbox commit must be atomic')
                posted.append(_mail((cur.lastrowid,receipt,world,dungeon,owner,run,policy,lines,
                                     delivery,now,victory,witness)))
            return tuple(posted)

    def mail(self,owner,world,*,after=0,limit=64):
        """Read by verified fixture identity, never a client-supplied production lookup."""
        if (not isinstance(owner,str) or not owner or not _world(world)
                or type(after) is not int or after<0 or type(limit) is not int or not 1<=limit<=128):
            raise ValueError('invalid fixture mailbox page')
        rows=self.db.execute('SELECT sequence,receipt,world,dungeon,owner,run,policy,lines,delivery,'
                             'posted_at,victory_event,return_event FROM fixture_dungeon_mail '
                             'WHERE world=? AND owner=? AND sequence>? ORDER BY sequence LIMIT ?',
                             (world,owner,after,limit))
        return tuple(_mail(row) for row in rows)
