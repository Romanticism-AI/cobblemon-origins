"""Persist verified handoffs against the scheduler, without applying dungeon progression."""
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
            "SELECT native_entity,started,observed,dungeon FROM runs WHERE id=? AND world=? "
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
            if not row or row[0] != entity:
                return False
            recorded = self.db.execute(
                'SELECT entity,pokemon,world FROM native_guardian_binding WHERE run=?', (run,)).fetchone()
            if recorded:
                # Legacy fixture bindings have no original cohort, so cannot be repaired from
                # today's roster or authorize a terminal claim. A retry never updates a cohort.
                return recorded == (entity, pokemon, world) and self._frozen(run, row[3]) is not None
            if self.db.execute('SELECT 1 FROM native_guardian_binding_roster WHERE run=?', (run,)).fetchone():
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
            return True

    def ingest(self, payload: bytes, mac: str, now: int):
        if len(payload)>4096 or not re.fullmatch('[0-9a-f]{64}',mac):
            return 'rejected'
        if not hmac.compare_digest(hmac.digest(self.key,payload,'sha256').hex(),mac):
            return 'rejected'
        try:
            header,run,world,entity,pokemon,event,timestamp,actor,party=payload.decode('ascii').split('\n')
        except (UnicodeError,ValueError):
            return 'rejected'
        players=party.split(',')
        if not (header==FORMAT and re.fullmatch('[0-9a-f]{32}',run)
                and re.fullmatch('[a-z0-9_.-]+:[a-z0-9_./-]+',world)
                and re.fullmatch('[1-9][0-9]{0,10}',timestamp)
                and event.startswith('cobblemon:') and valid_uuid(event[10:])
                and valid_uuid(entity) and valid_uuid(pokemon) and actor in players
                and players==sorted(set(players)) and 1<=len(players)<=16
                and all(valid_uuid(p) for p in players)):
            return 'rejected'
        observed=int(timestamp)
        digest=hashlib.sha256(payload).hexdigest()
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            existing=self.db.execute('SELECT run,event,digest FROM native_guardian_inbox WHERE run=? OR event=?',
                                     (run,event)).fetchall()
            if existing:
                return 'repeat' if existing==[(run,event,digest)] else 'conflict'
            registered=self.db.execute(
                'SELECT 1 FROM native_guardian_binding WHERE run=? AND world=? AND entity=? AND pokemon=?',
                (run,world,entity,pokemon)).fetchone()
            stage=self._stage(run,world,now)
            if (not registered or not stage or stage[0]!=entity or not max(stage[1:3])<=observed<=now
                    or len(players)<self.minimum.get(stage[3],17)):
                return 'rejected'
            frozen=self._frozen(run, stage[3])
            if frozen is None or not set(players) <= (frozen & self._present(run)):
                return 'rejected'
            self.db.execute('INSERT INTO native_guardian_inbox VALUES(?,?,?,?,1)',(run,event,digest,payload))
            return 'fixture-staged'
