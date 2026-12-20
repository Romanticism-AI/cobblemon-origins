"""Durable enrollment for the two-seat dungeon Lab. No live adapter exists."""
from dataclasses import dataclass,asdict
import hashlib
import json

INT_MAX=2_147_483_647
SITES={'moraine':('articuno',1),'reedglass':('zapdos',2),'cinderline':('moltres',3)}
SCHEMA="""
CREATE TABLE IF NOT EXISTS duo_world_clock(world TEXT PRIMARY KEY, epoch TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS duo_groups(
 id INTEGER PRIMARY KEY AUTOINCREMENT, world TEXT NOT NULL, upstream TEXT NOT NULL,
 realm TEXT NOT NULL, version INTEGER NOT NULL, membership TEXT NOT NULL, UNIQUE(world,upstream)
);
CREATE TABLE IF NOT EXISTS duo_enrollments(
 ticket INTEGER PRIMARY KEY AUTOINCREMENT, request TEXT NOT NULL UNIQUE,
 digest TEXT NOT NULL, run TEXT NOT NULL UNIQUE, group_id INTEGER NOT NULL,
 revision INTEGER NOT NULL, epoch TEXT NOT NULL, site TEXT NOT NULL,
 issued INTEGER NOT NULL, expiry INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS duo_seats(
 ticket INTEGER NOT NULL, seat INTEGER NOT NULL, player TEXT NOT NULL,
 PRIMARY KEY(ticket,seat), UNIQUE(ticket,player)
);
"""

@dataclass(frozen=True)
class Request:
    event: str
    world: str
    clock_epoch: str
    source_group: str
    membership_revision: int
    realm: str
    site: str
    players: tuple
    expires: int
    provenance: str='fixture-membership'

@dataclass(frozen=True)
class Grant:
    player: str
    group: int
    ticket: int
    role: int
    site: int
    expires: int

    def scores(self):
        return {'ogp_group':self.group,'ogp_run':self.ticket,
                'ogp_role':self.role,'ogp_site':self.site,'ogp_expires':self.expires}

@dataclass(frozen=True)
class Enrollment:
    run: str
    ticket: int
    members: tuple
    realm: str
    site_name: str
    epoch: str
    revision: int

class DuoEnrollment:
    def __init__(self,scheduler,*,fixture=False):
        # Do not infer identity or permissions from scoreboard keys, compiled
        # geometry, Minecraft operator status, or possession of a ticket.
        if not fixture or not scheduler.fixture:
            raise PermissionError('verified membership authority and game bridge not installed')
        self.s=scheduler
        self.db=scheduler.db
        self.db.executescript(SCHEMA)
        with self.db:
            self.s._begin()
            # Older disposable ledgers already persisted the exact duo seat
            # count implicitly. Keep old tickets, but close half-live runs
            # once instead of restoring their occupied seats until timeout.
            self.db.execute('INSERT OR IGNORE INTO strict_party_attempts(run,expected_size) '
                            'SELECT e.run,2 FROM duo_enrollments e JOIN runs r ON r.id=e.run')
            broken=self.db.execute(
                "SELECT r.id FROM duo_enrollments e JOIN runs r ON r.id=e.run WHERE r.status='running' "
                'AND ((SELECT count(*) FROM roster k WHERE k.run=r.id AND k.present=1)<>2 '
                'OR (SELECT count(*) FROM duo_seats d JOIN roster k ON k.player=d.player '
                'AND k.run=r.id AND k.present=1 WHERE d.ticket=e.ticket)<>2)').fetchall()
            for (run,) in broken:self.s._end(run,'abandoned')

    @staticmethod
    def _clock(n):
        if type(n)!=int or not 0<=n<=INT_MAX:raise ValueError('unsupported game tick')

    def _expire(self,world,epoch,now):
        for (run,) in self.db.execute("SELECT r.id FROM runs r JOIN duo_enrollments e ON e.run=r.id "
                "WHERE r.world=? AND e.epoch=? AND r.status=\u0027running\u0027 AND e.expiry<=?",(world,epoch,now)).fetchall():
            self.s._end(run,"expired")

    def _payload(self,ticket):
        row=self.db.execute(
            'SELECT e.run,e.group_id,e.site,e.epoch,e.revision,e.expiry,g.realm '
            'FROM duo_enrollments e JOIN duo_groups g ON g.id=e.group_id WHERE e.ticket=?',
            (ticket,)).fetchone()
        if not row:return None
        run,group,site,epoch,revision,expiry,realm=row
        players=self.db.execute('SELECT seat,player FROM duo_seats WHERE ticket=? ORDER BY seat',(ticket,)).fetchall()
        return Enrollment(run,ticket,tuple(Grant(player,group,ticket,role,SITES[site][1],expiry)
                                            for role,player in players),realm,site,epoch,revision)

    def _current(self,ticket,now,epoch):
        row=self.db.execute('SELECT e.issued,e.expiry,e.epoch,r.status,e.revision,g.version '
            'FROM duo_enrollments e JOIN runs r ON r.id=e.run JOIN duo_groups g ON g.id=e.group_id '
            'WHERE e.ticket=?',(ticket,)).fetchone()
        if (not row or not row[0]<=now<row[1] or row[2]!=epoch or row[3]!='running' or row[4]!=row[5]):return False
        # Duo is stricter than a general Lv3 run: once either reserved seat
        # leaves, no single survivor can continue with the old ticket.
        live=self.db.execute('SELECT player FROM roster WHERE run=(SELECT run FROM duo_enrollments '
            'WHERE ticket=?) AND present=1',(ticket,)).fetchall()
        sworn=self.db.execute('SELECT player FROM duo_seats WHERE ticket=?',(ticket,)).fetchall()
        return len(live)==2 and set(live)==set(sworn)

    def admit(self,req,now):
        self._clock(now);self._clock(req.expires)
        if req.provenance!='fixture-membership':
            raise PermissionError('unsupported membership evidence provenance')
        if not all((req.event,req.world,req.clock_epoch,req.source_group,req.site,req.realm)):
            raise ValueError('incomplete authority envelope')
        if (req.site not in SITES or SITES[req.site][0]!=req.realm
                or len(req.players)!=2 or len({p.player for p in req.players})!=2
                or any(not p.player or p.realm!=req.realm for p in req.players)
                or type(req.membership_revision)!=int or req.membership_revision<1):
            raise PermissionError('requires exact same-realm pair and supported site')
        digest=hashlib.sha256(json.dumps(asdict(req),sort_keys=True,separators=(',',':')).encode()).hexdigest()
        members=hashlib.sha256(json.dumps(sorted(p.player for p in req.players),separators=(',',':')).encode()).hexdigest()
        with self.db:
            self.s._begin()
            clock=self.db.execute('SELECT epoch FROM duo_world_clock WHERE world=?',(req.world,)).fetchone()
            if clock and clock!=(req.clock_epoch,):return 'conflict',None
            self._expire(req.world,req.clock_epoch,now)
            prior=self.db.execute('SELECT ticket,digest FROM duo_enrollments WHERE request=?',(req.event,)).fetchone()
            if prior:
                t,h=prior
                if h!=digest:return 'conflict',None
                return ('repeat',self._payload(t)) if self._current(t,now,req.clock_epoch) else ('stale',None)
            if req.expires<=now:return 'stale',None
            if self.db.execute('SELECT 1 FROM roster WHERE present=1 AND player IN (?,?)',
                               tuple(p.player for p in req.players)).fetchone():
                return 'occupied',None
            row=self.db.execute('SELECT id,realm,version,membership FROM duo_groups WHERE world=? AND upstream=?',
                                (req.world,req.source_group)).fetchone()
            if row:
                group,realm,revision,roster_digest=row
                if (realm!=req.realm or req.membership_revision<revision
                        or (req.membership_revision==revision and members!=roster_digest)):
                    return 'conflict',None
                # New enrollment may not replace a still-active party.
                active=self.db.execute("SELECT 1 FROM duo_enrollments e JOIN runs r ON r.id=e.run "
                                       "WHERE e.group_id=? AND r.status='running'",(group,)).fetchone()
                if active:return 'occupied',None
                self.db.execute('UPDATE duo_groups SET version=?,membership=? WHERE id=?',(req.membership_revision,members,group))
            else:
                group=self.db.execute('INSERT INTO duo_groups(world,upstream,realm,version,membership) VALUES(?,?,?,?,?)',
                    (req.world,req.source_group,req.realm,req.membership_revision,members)).lastrowid
            # Single transaction for seat locks, issued ticket and frozen
            # scheduler party. Roll back all three if another run owns a seat.
            self.db.execute('INSERT OR IGNORE INTO duo_world_clock VALUES(?,?)',(req.world,req.clock_epoch))
            run=self.s._open_locked(req.site,req.world,req.players,now,req.expires)
            self.db.execute('INSERT INTO strict_party_attempts VALUES(?,2)',(run,))
            ticket=self.db.execute('INSERT INTO duo_enrollments(request,digest,run,group_id,revision,epoch,site,issued,expiry) '
                'VALUES(?,?,?,?,?,?,?,?,?)',(req.event,digest,run,group,req.membership_revision,req.clock_epoch,req.site,now,req.expires)).lastrowid
            if group>INT_MAX or ticket>INT_MAX:raise OverflowError('scoreboard ticket space exhausted')
            self.db.executemany('INSERT INTO duo_seats VALUES(?,?,?)',
                                ((ticket,i,p.player) for i,p in enumerate(req.players,1)))
            return 'created',self._payload(ticket)

    def resolve(self,*,ticket,world,realm,epoch,revision,player,now):
        self._clock(now)
        with self.db:
            self.s._begin();self._expire(world,epoch,now)
            if not self._current(ticket,now,epoch):return None
            payload=self._payload(ticket)
            row=self.db.execute('SELECT world FROM runs WHERE id=?',(payload.run,)).fetchone()
            if (row!=(world,) or payload.realm!=realm or payload.revision!=revision
                    or not any(seat.player==player for seat in payload.members)):
                return None
            return payload

    def revoke(self,*,ticket,world,source_group,epoch,revision,now):
        """Trusted membership invalidation only; never grant or reseat."""
        self._clock(now)
        with self.db:
            self.s._begin();self._expire(world,epoch,now)
            row=self.db.execute('SELECT e.run,e.revision,r.status FROM duo_enrollments e '
                'JOIN runs r ON r.id=e.run JOIN duo_groups g ON g.id=e.group_id '
                'WHERE e.ticket=? AND g.world=? AND g.upstream=? AND e.epoch=?',
                (ticket,world,source_group,epoch)).fetchone()
            if not row or row[1]!=revision:return False
            if row[2]=='running':self.s._end(row[0],'abandoned')
            return row[2] in ('running','abandoned')
