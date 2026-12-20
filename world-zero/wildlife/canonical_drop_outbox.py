"""Private storage for a future authenticated drop host; no hooks, commands or inventory writes."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from uuid import UUID, uuid4

# Enabling this requires a reviewed deployment change and a real native host.
DELIVERY_ENABLED = False


@dataclass(frozen=True)
class Plan:
    claim: str          # battle + specimen identity from the reviewed deterministic planner
    recipient: UUID
    policy_digest: str  # approved exact catalog-to-item mapping and rates for that plan
    items: tuple[tuple[str, int], ...]

    def payload(self) -> bytes:
        if (not isinstance(self.claim, str) or not re.fullmatch(r'[0-9a-f]{64}', self.claim)
                or not isinstance(self.policy_digest, str) or not re.fullmatch(r'[0-9a-f]{64}', self.policy_digest)
                or not isinstance(self.recipient, UUID) or self.recipient.int == 0
                or not isinstance(self.items, tuple) or len(self.items) > 2):
            raise ValueError('invalid drop delivery plan')
        seen = set()
        for item in self.items:
            if not isinstance(item, tuple) or len(item) != 2:
                raise ValueError('invalid item row')
            ident, units = item
            if (not isinstance(ident, str) or not re.fullmatch(r'origins:[a-z][a-z0-9_]{0,63}', ident)
                    or ident in seen or type(units) is not int or units != 1):
                raise ValueError('invalid or duplicate exact item identity')
            seen.add(ident)
        return json.dumps(['origins/drop-outbox/v1', self.claim, self.recipient.hex, self.policy_digest,
                           sorted(self.items)], separators=(',', ':')).encode('ascii')


@dataclass(frozen=True)
class Lease:
    claim: str
    token: str
    expires: int
    payload: bytes
    digest: str


@dataclass(frozen=True)
class Receipt:
    claim: str
    digest: str
    recipient: UUID


class Conflict(ValueError):
    """Same native claim was rebound, receipt mismatched, or lease no longer belongs to worker."""


def open_delivery(path: Path):
    """The production entry point has no activation switch or CLI."""
    if not DELIVERY_ENABLED:
        raise PermissionError('canonical drop delivery has no reviewed native host')
    raise PermissionError('authenticated delivery provider is not implemented')


class _Outbox:
    """Storage-only contract exercised by offline tests; not a standalone reward authority."""
    def __init__(self, path: Path):
        self.db = sqlite3.connect(path, timeout=4, isolation_level=None)
        self.db.execute('PRAGMA synchronous=FULL')
        try:
            with self._txn():
                self.db.execute('''CREATE TABLE IF NOT EXISTS claims(
                    claim TEXT PRIMARY KEY, payload BLOB NOT NULL, digest TEXT NOT NULL,
                    recipient TEXT NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('pending','empty','done')),
                    lease_token TEXT, lease_until INTEGER, dispatch_order INTEGER,
                    CHECK ((lease_token IS NULL)=(lease_until IS NULL)),
                    CHECK (state='pending' OR lease_token IS NULL)
                )''')
                columns = {column[1] for column in self.db.execute('PRAGMA table_info(claims)')}
                if 'dispatch_order' not in columns:
                    self.db.execute('ALTER TABLE claims ADD COLUMN dispatch_order INTEGER')
                    self.db.execute(
                        "UPDATE claims SET dispatch_order=rowid WHERE state='pending'")
                self.db.execute(
                    'CREATE UNIQUE INDEX IF NOT EXISTS claim_dispatch_order ON claims(dispatch_order) '
                    'WHERE dispatch_order IS NOT NULL')
        except BaseException:
            self.close()
            raise

    def close(self):
        self.db.close()

    @contextmanager
    def _txn(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction:
                self.db.execute('ROLLBACK')
            raise

    def stage(self, plan: Plan) -> str:
        with self._txn():
            return self._stage_in_transaction(plan)

    def _stage_in_transaction(self, plan: Plan) -> str:
        if not self.db.in_transaction:
            raise RuntimeError('drop staging needs an active write transaction')
        body = plan.payload()
        digest = sha256(body).hexdigest()
        state = 'pending' if plan.items else 'empty'
        row = self.db.execute('SELECT payload,state FROM claims WHERE claim=?', (plan.claim,)).fetchone()
        if row:
            if row[0] != body:
                raise Conflict('native claim cannot be rebound or rerolled')
            return row[1]
        self.db.execute(
            '''INSERT INTO claims(claim,payload,digest,recipient,state,dispatch_order)
               VALUES(?,?,?,?,?,?)''',
            (plan.claim,body,digest,plan.recipient.hex,state,
             self._next_dispatch_in_transaction() if state == 'pending' else None))
        return state

    def _next_dispatch_in_transaction(self) -> int:
        tail, = self.db.execute(
            'SELECT max(dispatch_order) FROM claims WHERE dispatch_order IS NOT NULL').fetchone()
        if tail is not None and tail >= (1 << 63) - 1:
            raise Conflict('dispatch sequence exhausted')
        return 1 if tail is None else tail + 1

    def _pending_in_transaction(self, now: int):
        return self.db.execute(
            """SELECT claim,payload,digest FROM claims
               WHERE state='pending' AND dispatch_order IS NOT NULL
                 AND (lease_until IS NULL OR lease_until<=?)
               ORDER BY dispatch_order LIMIT 1""",(now,)).fetchone()

    def _allow_ack_in_transaction(self, receipt: Receipt) -> bool:
        return True

    def lease(self, now: int, ttl: int = 30) -> Lease | None:
        if type(now) is not int or not 0 <= now < (1 << 62) or type(ttl) is not int or not 1 <= ttl <= 300:
            raise ValueError('invalid recovery time or lease duration')
        with self._txn():
            row = self._pending_in_transaction(now)
            if not row:
                return None
            claim, payload, digest = row
            if sha256(payload).hexdigest() != digest:
                raise ValueError('stored delivery plan digest mismatch')
            token = uuid4().hex
            expires = now + ttl
            # Rotate the attempted claim at lease time, before contacting the sink.
            # The next poll can make progress even when this lease has already expired.
            self.db.execute(
                'UPDATE claims SET lease_token=?,lease_until=?,dispatch_order=? WHERE claim=?',
                (token,expires,self._next_dispatch_in_transaction(),claim))
        return Lease(claim, token, expires, payload, digest)

    def acknowledge(self, lease: Lease, receipt: Receipt) -> bool:
        """Host-supplied durable receipt only. Storage cannot verify that an item was granted."""
        if ((receipt.claim, receipt.digest) != (lease.claim, lease.digest)
                or not isinstance(receipt.recipient, UUID)):
            raise Conflict('receipt differs from leased plan')
        with self._txn():
            if not self._allow_ack_in_transaction(receipt):
                raise Conflict('receipt has no consumed reservation')
            row = self.db.execute('SELECT digest,recipient,state,lease_token FROM claims WHERE claim=?',
                                  (lease.claim,)).fetchone()
            if not row or row[:2] != (receipt.digest, receipt.recipient.hex):
                raise Conflict('receipt differs from reserved recipient or payload')
            _, _, state, token = row
            if state == 'done':
                return False
            if state != 'pending' or token != lease.token:
                raise Conflict('lease has been recovered by another worker')
            self.db.execute(
                "UPDATE claims SET state='done',lease_token=NULL,lease_until=NULL,dispatch_order=NULL "
                "WHERE claim=?", (lease.claim,))
        return True
