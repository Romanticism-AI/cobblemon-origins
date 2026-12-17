"""Private SQLite drop mailbox: entitlement rows and receipt commit together."""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from uuid import UUID

from canonical_drop_outbox import Conflict, Plan, Receipt


def open_mailbox(path: Path):
    """No gameplay host or player-facing entry point is registered."""
    raise PermissionError('drop mailbox has no reviewed authenticated host')


class _Mailbox:
    """Coordinator sink, not a native evidence verifier or inventory writer."""
    def __init__(self, path: Path):
        self.db = sqlite3.connect(path, timeout=5, isolation_level=None)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('PRAGMA synchronous=FULL')
        # Claim rows and durable entitlements share the same local transaction.
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS drop_receipts(
              claim TEXT PRIMARY KEY, recipient TEXT NOT NULL,
              digest TEXT NOT NULL, payload BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS drop_entitlements(
              claim TEXT NOT NULL REFERENCES drop_receipts(claim),
              item_id TEXT NOT NULL, units INTEGER NOT NULL CHECK(units=1),
              PRIMARY KEY(claim,item_id)
            );
        """)

    def close(self):
        self.db.close()

    @contextmanager
    def _transaction(self, *, write=False):
        self.db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction:
                self.db.execute('ROLLBACK')
            raise

    def _existing(self, claim):
        row = self.db.execute(
            'SELECT recipient,digest,payload FROM drop_receipts WHERE claim=?',
            (claim,)).fetchone()
        if row is None:
            return None
        recipient, digest, payload = row
        rows = self.db.execute(
            'SELECT item_id,units FROM drop_entitlements WHERE claim=? ORDER BY item_id',
            (claim,)).fetchall()
        try:
            tag, recorded, inside_recipient, policy, _ = json.loads(payload)
            owner = UUID(hex=recipient)
            exact = Plan(claim, owner, policy, tuple(rows)).payload()
        except (ValueError, TypeError, AttributeError) as exc:
            raise Conflict('stored mailbox receipt is malformed') from exc
        if (tag != 'origins/drop-outbox/v1' or recorded != claim or inside_recipient != recipient
                or not rows or exact != payload or sha256(payload).hexdigest() != digest):
            raise Conflict('stored receipt and entitlement rows do not agree')
        return Receipt(claim, digest, owner)

    def lookup(self, claim: str) -> Receipt | None:
        if not isinstance(claim, str) or not re.fullmatch(r'[0-9a-f]{64}', claim):
            raise ValueError('invalid claim')
        with self._transaction():
            return self._existing(claim)

    def insert_once(self, plan: Plan, digest: str) -> Receipt:
        payload = plan.payload()
        if not plan.items or sha256(payload).hexdigest() != digest:
            raise Conflict('cannot insert an empty or changed delivery')
        expected = Receipt(plan.claim, digest, plan.recipient)
        with self._transaction(write=True):
            found = self._existing(plan.claim)
            if found is not None:
                if found != expected:
                    raise Conflict('claim already belongs to another exact entitlement')
                return found
            self.db.execute('INSERT INTO drop_receipts VALUES(?,?,?,?)',
                            (plan.claim, plan.recipient.hex, digest, payload))
            self.db.executemany('INSERT INTO drop_entitlements VALUES(?,?,?)',
                                [(plan.claim, item, units) for item, units in plan.items])
        return expected
