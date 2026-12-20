"""OFF saved-world-clock journal for exact Guardian intents; no native effect publisher."""
from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sqlite3
from typing import Protocol
from uuid import UUID

from guardian_starter_policy import Actor, Intent, SKILLS, Target, decide

LIMIT=2**63-1
SCHEMA='origins/guardian/cast-journal/1'


class Refused(RuntimeError):
    pass


def _id(v):
    if type(v) is not UUID or not v.int:
        raise Refused('exact native UUID required')
    return v.hex


@dataclass(frozen=True,eq=False)
class Reservation:
    request: UUID
    slot: int
    actor: Actor
    target: Target | None
    intent: Intent


class Host(Protocol):
    def current_saved_tick(self, instance: object, world: UUID) -> int | None: ...
    def current_exact_actor(self, instance: object, actor: Actor) -> bool: ...
    def current_exact_target(self, instance: object, target: Target) -> bool: ...
    def verified_outcome(self, instance: object, reservation: Reservation, receipt: object) -> str | None: ...


def open_guardian_cast_journal(path: Path):
    raise PermissionError('no authorized native Guardian journal host is installed')


class _GuardianCastJournal:
    """Trusted server-only primitive. A reopened journal cannot issue an old pending token."""
    def __init__(self, path: Path, world: UUID, instance: object, host: Host, *, initialize_absent=False):
        if not isinstance(path,Path):
            raise Refused('expected dedicated database path')
        if path.is_symlink() or instance is None or host is None or type(initialize_absent) is not bool:
            raise Refused('expected dedicated private world and host')
        path=path.absolute()
        key=_id(world)
        if initialize_absent:
            flags=os.O_CREAT|os.O_EXCL|os.O_RDWR|getattr(os,'O_NOFOLLOW',0)
            with os.fdopen(os.open(path,flags,0o600),'wb'):
                pass
        elif not path.is_file():
            raise Refused('retained Guardian journal is missing')
        self._db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None)
        self._world=world
        self._instance=instance
        self._host=host
        self._current={}
        try:
            if self._db.execute('PRAGMA journal_mode').fetchone()!=('delete',):
                raise Refused('rollback journal unavailable')
            self._db.execute('PRAGMA synchronous=EXTRA')
            if self._db.execute('PRAGMA synchronous').fetchone()!=(3,):
                raise Refused('forced durable journal unavailable')
            with self._write():
                if initialize_absent:
                    self._db.execute('''CREATE TABLE guardian_identity(
                         one INTEGER PRIMARY KEY CHECK(one=1), format TEXT NOT NULL,
                         world TEXT NOT NULL, latest INTEGER NOT NULL CHECK(latest>=-1))''')
                    self._db.execute('INSERT INTO guardian_identity VALUES(1,?,?,-1)',(SCHEMA,key))
                    self._db.execute('''CREATE TABLE guardian_cast(
                        request TEXT PRIMARY KEY, owner TEXT NOT NULL, session TEXT NOT NULL,
                        slot INTEGER NOT NULL CHECK(slot BETWEEN 1 AND 5), target TEXT NOT NULL,
                        tick INTEGER NOT NULL CHECK(tick>=0), intent TEXT NOT NULL,
                        state TEXT NOT NULL CHECK(state IN ('P','A','N')),
                        skill_until INTEGER, shared_until INTEGER,
                        CHECK((state='A')=(skill_until IS NOT NULL AND shared_until IS NOT NULL)),
                        CHECK(state='A' OR (skill_until IS NULL AND shared_until IS NULL)),
                        CHECK(state!='A' OR (skill_until>tick AND shared_until>tick)))''')
                    self._db.execute("CREATE UNIQUE INDEX guardian_pending ON guardian_cast(owner) WHERE state='P'")
                    self._db.execute("CREATE INDEX guardian_fences ON guardian_cast(owner,slot,skill_until,shared_until) WHERE state='A'")
                got=self._db.execute('SELECT format,world,latest FROM guardian_identity WHERE one=1').fetchone()
                if got is None or got[:2]!=(SCHEMA,key) or type(got[2]) is not int or got[2]<-1:
                    raise Refused('wrong retained Guardian journal identity')
                names={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE name IN ('guardian_cast','guardian_pending','guardian_fences')")}
                indexes={r[1]:(r[2],r[4]) for r in self._db.execute("PRAGMA index_list('guardian_cast')")}
                spec=self._db.execute("SELECT sql FROM sqlite_master WHERE name='guardian_pending'").fetchone()
                if (names!={'guardian_cast','guardian_pending','guardian_fences'}
                        or indexes.get('guardian_pending')!=(1,1)
                        or spec!=("CREATE UNIQUE INDEX guardian_pending ON guardian_cast(owner) WHERE state='P'",)):
                    raise Refused('retained Guardian journal has missing tables or constraints')
                if self._db.execute('PRAGMA quick_check').fetchall()!=[('ok',)]:
                    raise Refused('retained Guardian journal failed integrity check')
            if initialize_absent:
                dirfd=os.open(path.parent,os.O_RDONLY|getattr(os,'O_DIRECTORY',0))
                try:os.fsync(dirfd)
                finally:os.close(dirfd)
        except BaseException:
            self._db.close()
            raise

    @contextmanager
    def _write(self):
        self._db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self._db.execute('COMMIT')
        except BaseException:
            if self._db.in_transaction:self._db.execute('ROLLBACK')
            raise

    def close(self):
        self._current.clear()
        self._db.close()

    def _native(self,actor,target):
        if not isinstance(actor,Actor) or actor.authority is not self._instance:
            return False
        tick=self._host.current_saved_tick(self._instance,self._world)
        if (type(tick) is not int or not 0<=tick<=LIMIT or tick!=actor.tick
                or self._host.current_exact_actor(self._instance,actor) is not True):
            return False
        return target is None or (isinstance(target,Target) and target.authority is self._instance
            and self._host.current_exact_target(self._instance,target) is True)

    def _clock(self):
        return self._db.execute('SELECT latest FROM guardian_identity WHERE one=1').fetchone()[0]

    def _fence(self,owner,slot):
        fences=self._db.execute('''SELECT COALESCE(MAX(CASE WHEN slot=? THEN skill_until END),0),
                                  COALESCE(MAX(shared_until),0) FROM guardian_cast
                                  WHERE owner=? AND state='A' ''',(slot,owner)).fetchone()
        return max(fences)

    @staticmethod
    def _intent(intent):
        return json.dumps([intent.name,intent.kind,intent.duration,intent.mitigation_pct,
                           intent.frontal_only,intent.cooldown],separators=(',',':'))

    @classmethod
    def _row(cls,token):
        return (_id(token.actor.account),_id(token.actor.session),token.slot,_id(token.intent.target),
                token.intent.tick,cls._intent(token.intent),'P')

    def reserve(self, armed, request: UUID, slot, actor, target):
        if armed is not True or type(slot) is not int or slot not in SKILLS or not self._native(actor,target):
            return None
        rid=_id(request)
        owner=_id(actor.account)
        with self._write():
            if (actor.tick<self._clock() or self._db.execute(
                "SELECT 1 FROM guardian_cast WHERE request=? OR (owner=? AND state='P')",(rid,owner)).fetchone()):
                return None
            intent=decide(armed,slot,actor,target,self._fence(owner,slot))
            if intent is None:
                return None
            token=Reservation(request,slot,actor,target,intent)
            self._db.execute('INSERT INTO guardian_cast VALUES(?,?,?,?,?,?,?,?,NULL,NULL)',(rid,*self._row(token)))
            self._db.execute('UPDATE guardian_identity SET latest=? WHERE one=1',(actor.tick,))
        # Only a committed durable pending row can yield a process-local token.
        self._current[rid]=token
        return token

    def _active(self,armed,token,actor,target):
        if (armed is not True or type(token) is not Reservation or self._current.get(_id(token.request)) is not token
                or token.actor!=actor or token.target!=target or not self._native(actor,target)
                or actor.tick<self._clock()):
            return False
        row=self._db.execute('SELECT owner,session,slot,target,tick,intent,state FROM guardian_cast WHERE request=?',
                             (_id(token.request),)).fetchone()
        return (row==self._row(token) and decide(True,token.slot,actor,target,
                self._fence(_id(actor.account),token.slot))==token.intent)

    def current(self,armed,token,actor,target):
        """Read only; the independent native host must recheck before one effect."""
        with self._write():
            return self._active(armed,token,actor,target)

    def settle(self,armed,token,actor,target,receipt):
        """Receipts have authority only when independently verified by the native host.
        Unknown, stale, wrong session/target/owner and close/reopen never release pending.
        """
        with self._write():
            if not self._active(armed,token,actor,target):
                return False
            outcome=self._host.verified_outcome(self._instance,token,receipt)
            if type(outcome) is not str or outcome not in ('APPLIED','NO_EFFECT') or not self._active(armed,token,actor,target):
                return False
            tick=token.intent.tick
            ends=(tick+token.intent.cooldown,tick+20) if outcome=='APPLIED' else (None,None)
            rid=_id(token.request)
            row=self._db.execute("UPDATE guardian_cast SET state=?,skill_until=?,shared_until=? WHERE request=? AND state='P'",
                                 ('A' if outcome=='APPLIED' else 'N',*ends,rid))
            if row.rowcount!=1:
                raise Refused('Guardian acknowledgement lost exact pending row')
        del self._current[rid]
        return True
