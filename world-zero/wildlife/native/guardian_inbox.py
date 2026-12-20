"""Stage or explicitly apply verified fixture handoffs; no live dungeon progression."""
import hashlib
import hmac
import re
import sqlite3
import uuid

SCHEMA = """
CREATE TABLE IF NOT EXISTS native_guardian_binding(
  run TEXT PRIMARY KEY, entity TEXT NOT NULL UNIQUE, pokemon TEXT NOT NULL UNIQUE,
  world TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native_guardian_binding_roster(
  run TEXT PRIMARY KEY, players TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native_guardian_inbox(
  run TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE, digest TEXT NOT NULL,
  payload BLOB NOT NULL, fixture INTEGER NOT NULL CHECK(fixture IN (0,1)));
CREATE TABLE IF NOT EXISTS native_guardian_binding_time(
  run TEXT PRIMARY KEY, observed INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS native_guardian_staged_mac(
  run TEXT PRIMARY KEY, mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native_guardian_superseded_partial(
  run TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE, digest TEXT NOT NULL,
  payload BLOB NOT NULL, mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native_guardian_fixture_applied(
  run TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE, applied_at INTEGER NOT NULL);
"""
FORMAT = 'ORIGINS-GUARDIAN-1'


def valid_uuid(value):
    try:
        return isinstance(value, str) and str(uuid.UUID(value)) == value
    except ValueError:
        return False


class Inbox:
    def __init__(self, db: sqlite3.Connection, key: bytes, catalog, *, fixture=False):
        # Live enablement must be introduced separately once server integration is proven.
        if fixture is not True:
            raise PermissionError('native guardian handoff disabled')
        if len(key) < 32:
            raise ValueError('test key must be at least 32 bytes')
        if db.in_transaction:
            raise RuntimeError('requires idle scheduler connection')
        self.db, self.key = db, key
        self.minimum={d["id"]:d["admission"]["partyMinimum"] for d in catalog["dungeons"]}
        db.executescript(SCHEMA)

    def _stage(self, run, world, now):
        return self.db.execute(
            "SELECT native_entity,started,observed,dungeon,native_bound_at,native_bound_size FROM runs WHERE id=? AND world=? "
            "AND stage=3 AND status='running' AND expires>?",
            (run, world, now),
        ).fetchone()

    def _present(self, run):
        return {p for p, in self.db.execute(
            'SELECT player FROM roster WHERE run=? AND present=1', (run,))}

    def _frozen(self, run, dungeon):
        row = self.db.execute(
            'SELECT players FROM native_guardian_binding_roster WHERE run=?', (run,)).fetchone()
        if not row or not isinstance(row[0], str):
            return None
        players = row[0].split(',')
        if (not self.minimum.get(dungeon, 17)<=len(players)<=16
                or not all(valid_uuid(p) for p in players)
                or players!=sorted(set(players))):
            return None
        return set(players)

    def bind(self, run, world, entity, pokemon, now):
        if not (re.fullmatch('[0-9a-f]{32}', run) and valid_uuid(entity) and valid_uuid(pokemon)):
            return False
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row = self._stage(run, world, now)
            if not row or row[0] != entity or row[4] is None or now < max(row[1],row[2],row[4]):
                return False
            recorded = self.db.execute(
                'SELECT entity,pokemon,world FROM native_guardian_binding WHERE run=?', (run,)).fetchone()
            if recorded:
                # Legacy fixture bindings have no original cohort, so cannot be repaired from
                # today's roster or authorize a terminal claim. A retry never updates a cohort.
                return (recorded == (entity, pokemon, world) and self._frozen(run, row[3]) is not None
                        and self._binding_tick(run) is not None)
            if (self._binding_tick(run) is not None or self.db.execute(
                    'SELECT 1 FROM native_guardian_binding_roster WHERE run=?', (run,)).fetchone()):
                return False  # orphaned state is never adopted
            present = self._present(run)
            if (not self.minimum.get(row[3], 17)<=len(present)<=16
                    or not all(valid_uuid(p) for p in present)):
                return False
            inserted = self.db.execute('INSERT OR IGNORE INTO native_guardian_binding VALUES(?,?,?,?)',
                                       (run, entity, pokemon, world)).rowcount
            if inserted!=1:
                return False
            self.db.execute('INSERT INTO native_guardian_binding_roster VALUES(?,?)',
                            (run, ','.join(sorted(present))))
            self.db.execute('INSERT INTO native_guardian_binding_time VALUES(?,?)',(run,now))
            return True

    def _binding_tick(self,run):
        row=self.db.execute('SELECT observed FROM native_guardian_binding_time WHERE run=?',(run,)).fetchone()
        return row[0] if row else None

    def _verified(self, payload: bytes, mac: str):
        if (not isinstance(payload,bytes) or len(payload)>4096
                or not isinstance(mac,str) or not re.fullmatch('[0-9a-f]{64}',mac)):
            return None
        if not hmac.compare_digest(hmac.digest(self.key,payload,'sha256').hex(),mac):
            return None
        try:
            header,run,world,entity,pokemon,event,timestamp,actor,party=payload.decode('ascii').split('\n')
        except (UnicodeError,ValueError):
            return None
        players=party.split(',')
        if not (header==FORMAT and re.fullmatch('[0-9a-f]{32}',run)
                and re.fullmatch('[a-z0-9_.-]+:[a-z0-9_./-]+',world)
                and re.fullmatch('[1-9][0-9]{0,10}',timestamp)
                and event.startswith('cobblemon:') and valid_uuid(event[10:])
                and valid_uuid(entity) and valid_uuid(pokemon) and actor in players
                and players==sorted(set(players)) and 1<=len(players)<=16
                and all(valid_uuid(p) for p in players)):
            return None
        observed=int(timestamp)
        return run,world,entity,pokemon,event,observed,actor,tuple(players)
    def _eligible(self, packet, now, *, legacy_partial=False):
        run,world,entity,pokemon,_,observed,_,players=packet
        registered=self.db.execute(
            'SELECT 1 FROM native_guardian_binding WHERE run=? AND world=? AND entity=? AND pokemon=?',
            (run,world,entity,pokemon)).fetchone()
        stage=self._stage(run,world,now)
        bound=self._binding_tick(run)
        if (not registered or not stage or stage[0]!=entity or stage[4] is None or bound is None
                or not max(stage[1],stage[2],stage[4],bound)<=observed<=now
                or len(players)<self.minimum.get(stage[3],17)):
            return False
        frozen=self._frozen(run,stage[3])
        present=self._present(run)
        if (frozen is None or not set(players)<=(frozen & present)
                or len(present)==1 and (stage[5]!=1 or len(frozen)!=1)):
            return False
        strict=self.db.execute('SELECT expected_size FROM strict_party_attempts WHERE run=?',(run,)).fetchone()
        if strict is None:return not legacy_partial
        size=strict[0]
        total,=self.db.execute('SELECT count(*) FROM roster WHERE run=?',(run,)).fetchone()
        if stage[5]!=size or total!=size or len(present)!=size or frozen!=present:
            return False
        return set(players)<present if legacy_partial else set(players)==present

    def _supersede_partial(self,run,world,entity,pokemon,event,observed,now):
        # Recover older fixture attempts that staged a partial strict victory
        # but never applied it. Keep original bytes/MAC, and replace only
        # when the newly verified complete packet is already eligible.
        row=self.db.execute(
            'SELECT i.event,i.digest,i.payload,g.mac FROM native_guardian_inbox i '
            'JOIN native_guardian_staged_mac g USING(run) '
            'WHERE i.run=? AND i.fixture=1 AND i.event<>? '
            'AND NOT EXISTS(SELECT 1 FROM native_guardian_fixture_applied a WHERE a.run=i.run) '
            'AND NOT EXISTS(SELECT 1 FROM native_guardian_superseded_partial s WHERE s.run=i.run)',(run,event)).fetchone()
        if row is None:return False
        prior=self._verified(row[2],row[3])
        if (prior is None or prior[:4]!=(run,world,entity,pokemon) or prior[4]!=row[0] or prior[5]>observed
                or hashlib.sha256(row[2]).hexdigest()!=row[1] or not self._eligible(prior,now,legacy_partial=True)):
            return False
        self.db.execute('INSERT INTO native_guardian_superseded_partial VALUES(?,?,?,?,?)',(run,*row))
        self.db.execute('DELETE FROM native_guardian_staged_mac WHERE run=?',(run,))
        self.db.execute('DELETE FROM native_guardian_inbox WHERE run=?',(run,))
        return True

    def ingest(self, payload: bytes, mac: str, now: int):
        packet=self._verified(payload,mac)
        if packet is None:return 'rejected'
        run,world,entity,pokemon,event,observed,_,_=packet
        digest=hashlib.sha256(payload).hexdigest()
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            existing=self.db.execute('SELECT run,event,digest FROM native_guardian_inbox WHERE run=? OR event=?',
                                     (run,event)).fetchall()
            if self.db.execute('SELECT 1 FROM native_guardian_superseded_partial WHERE event=?',(event,)).fetchone():
                return 'rejected'
            if existing==[(run,event,digest)]:
                return 'repeat'
            if existing:
                if (len(existing)!=1 or existing[0][0]!=run or existing[0][1]==event
                        or not self._eligible(packet,now)
                        or not self._supersede_partial(run,world,entity,pokemon,event,observed,now)):
                    return 'conflict'
            elif not self._eligible(packet,now):return 'rejected'
            self.db.execute('INSERT INTO native_guardian_inbox VALUES(?,?,?,?,1)',(run,event,digest,payload))
            self.db.execute('INSERT INTO native_guardian_staged_mac VALUES(?,?)',(run,mac))
            return 'fixture-staged'

    def apply_fixture(self,scheduler,run,world,now):
        """Replay one staged fixture against the same scheduler and write transaction.

        This is not a native callback or a source of auth/roster authority.
        An earned victory only unlocks the next encounter phase; the scheduler
        still requires independent return proof (and a separate egg ritual).
        """
        from encounters.scheduler import Proof, Scheduler
        if not isinstance(scheduler,Scheduler) or scheduler.db is not self.db or scheduler.fixture is not True:
            raise PermissionError('exact fixture scheduler connection required')
        if self.db.in_transaction:raise RuntimeError('requires idle scheduler connection')
        if not isinstance(run,str) or not re.fullmatch('[0-9a-f]{32}',run):return 'rejected'
        with self.db:
            scheduler._begin()
            receipt=self.db.execute(
                'SELECT g.event,g.digest,g.payload,m.mac FROM native_guardian_inbox g '
                'JOIN native_guardian_staged_mac m USING(run) WHERE g.run=? AND g.fixture=1',(run,)
            ).fetchone()
            if not receipt:return 'rejected'
            event,digest,payload,mac=receipt
            packet=self._verified(payload,mac)
            if (packet is None or packet[0]!=run or packet[1]!=world or packet[4]!=event
                    or hashlib.sha256(payload).hexdigest()!=digest or packet[5]>now):
                return 'rejected'
            previous=self.db.execute(
                'SELECT a.event,r.victory_event FROM native_guardian_fixture_applied a '
                'JOIN runs r ON r.id=a.run WHERE a.run=? AND r.world=?',(run,world)).fetchone()
            if previous:return 'repeat' if previous==(event,event) else 'conflict'
            if not self._eligible(packet,now):return 'rejected'
            _,_,entity,_,_,observed,actor,players=packet
            proof=Proof(event,run,actor,'guardian','native-victory',observed,entity,players)
            result=scheduler._record_locked(proof,world,now)
            if result!='advanced':
                # A scheduler receipt not applied by the bridge is not adopted.
                return 'conflict' if result in ('repeat','conflict') else 'rejected'
            self.db.execute('INSERT INTO native_guardian_fixture_applied VALUES(?,?,?)',(run,event,now))
            return 'fixture-applied'
