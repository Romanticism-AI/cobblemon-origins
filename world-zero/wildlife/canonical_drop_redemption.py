"""Private mailbox redemption intent/recovery. This module never inserts native items."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Protocol
from uuid import UUID

from canonical_drop_mailbox import _Mailbox
from canonical_drop_outbox import Conflict

HEX = re.compile(r'[0-9a-f]{64}')


def open_redemption(path: Path, world: UUID):
    """No production host exists for the atomic native-save boundary."""
    raise PermissionError('native mailbox redemption is not active')


@dataclass(frozen=True)
class Intent:
    key: str
    claim: str
    owner: UUID
    world: UUID
    entitlement_digest: str


@dataclass(frozen=True)
class PreparedDrop:
    """Snapshot of a durable intent and its exact canonical item IDs.

    Not a receipt, capability, or proof of native inventory delivery. A future
    host must already authenticate this owner and serialize idempotent writes.
    """
    intent: Intent
    items: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class NativeCommit:
    """Trusted future host read of the exact atomic player-save commit marker.

    save_commit_digest identifies that committed generation, not the current
    contents of the inventory after later ordinary play.
    """
    intent: Intent
    save_commit_digest: str


@dataclass(frozen=True)
class PendingDrop:
    claim: str
    items: tuple[tuple[str, int], ...]
    status: str   # available, pending, quarantined; never a transfer authority


class NativeWitness(Protocol):
    def lookup_committed(self, intent: Intent) -> NativeCommit | None:
        """Read authoritative atomic native marker, or None if absent.

        Timeout, unavailable player state, in-flight mutation and malformed
        native evidence must throw; none is evidence of a committed transfer.
        This method must never insert items or create a marker.
        """
        ...


class _Redemptions(_Mailbox):
    """SQLite-only persistence; owner/world authentication is a future host responsibility."""
    def __init__(self, path: Path, world: UUID):
        if type(world) is not UUID or world.int == 0:
            raise ValueError('an explicit nonzero world identity is required')
        self.world = world
        super().__init__(path)
        try:
            with self._transaction(write=True):
                self.db.execute('''
                    CREATE TABLE IF NOT EXISTS redemption_world(
                      singleton INTEGER PRIMARY KEY CHECK(singleton=1), world TEXT NOT NULL
                    )
                ''')
                self.db.execute('INSERT OR IGNORE INTO redemption_world VALUES(1,?)', (world.hex,))
                if self.db.execute('SELECT world FROM redemption_world WHERE singleton=1').fetchone() != (world.hex,):
                    raise Conflict('mailbox redemption belongs to a different world')
                self.db.execute('CREATE INDEX IF NOT EXISTS drop_receipts_by_recipient ON drop_receipts(recipient,claim)')
                self.db.execute('''
                    CREATE TABLE IF NOT EXISTS drop_redemptions(
                      claim TEXT PRIMARY KEY REFERENCES drop_receipts(claim),
                      intent TEXT UNIQUE NOT NULL, owner TEXT NOT NULL,
                      entitlement_digest TEXT NOT NULL, save_commit_digest TEXT,
                      blocked INTEGER NOT NULL DEFAULT 0 CHECK(blocked IN (0,1))
                    )
                ''')
        except BaseException:
            self.close()
            raise

    def _expected(self, claim: str, owner: UUID) -> Intent:
        if not isinstance(claim, str) or not HEX.fullmatch(claim):
            raise ValueError('invalid claim')
        if type(owner) is not UUID or owner.int == 0:
            raise ValueError('an explicit nonzero recipient is required')
        if self.db.execute('SELECT world FROM redemption_world WHERE singleton=1').fetchone() != (self.world.hex,):
            raise Conflict('mailbox redemption world identity changed')
        receipt = self._existing(claim)
        if receipt is None or receipt.recipient != owner:
            raise PermissionError('entitlement unavailable to this recipient')
        payload = json.dumps(['origins/native-redemption/v1', self.world.hex, claim,
                              owner.hex, receipt.digest], separators=(',', ':')).encode()
        return Intent(sha256(payload).hexdigest(), claim, owner, self.world, receipt.digest)

    def _state(self, exact: Intent):
        row = self.db.execute('SELECT intent,owner,entitlement_digest,save_commit_digest,blocked '
                              'FROM drop_redemptions WHERE claim=?', (exact.claim,)).fetchone()
        if row is not None:
            if row[4] != 0:
                raise Conflict('native save evidence disagreed; redemption is quarantined')
            if (row[:3] != (exact.key, exact.owner.hex, exact.entitlement_digest)
                    or (row[3] is not None and
                        (not isinstance(row[3], str) or not HEX.fullmatch(row[3])))):
                raise Conflict('stored redemption differs from exact immutable entitlement')
        return row

    def pending(self, owner: UUID, *, after: str | None = None, limit: int = 20) -> tuple[PendingDrop, ...]:
        """Read the eligible recipient's mailbox without issuing, renewing or consuming anything.

        Eventual callers must supply an already authenticated owner; this inactive
        adapter cannot authenticate an account. Use the last claim as the next cursor.
        """
        if type(owner) is not UUID or owner.int == 0:
            raise ValueError('an explicit nonzero recipient is required')
        if type(limit) is not int or not 1 <= limit <= 50:
            raise ValueError('page limit must be from 1 to 50')
        if after is not None and (not isinstance(after, str) or not HEX.fullmatch(after)):
            raise ValueError('invalid page cursor')
        with self._transaction():
            if self.db.execute('SELECT world FROM redemption_world WHERE singleton=1').fetchone() != (self.world.hex,):
                raise Conflict('mailbox redemption world identity changed')
            visible = []
            for claim, intent, recorded_owner, digest, save, blocked in self.db.execute(
                'SELECT r.claim,d.intent,d.owner,d.entitlement_digest,d.save_commit_digest,d.blocked '
                'FROM drop_receipts r LEFT JOIN drop_redemptions d ON d.claim=r.claim '
                'WHERE r.recipient=? AND r.claim>? AND (d.save_commit_digest IS NULL OR d.blocked=1) '
                'ORDER BY r.claim LIMIT ?', (owner.hex, after or '', limit)):
                exact = self._expected(claim, owner)
                if intent is not None and (intent, recorded_owner, digest) != (
                    exact.key, exact.owner.hex, exact.entitlement_digest
                ):
                    raise Conflict('stored redemption differs from exact immutable entitlement')
                if blocked == 1 and (not isinstance(save, str) or not HEX.fullmatch(save)):
                    raise Conflict('quarantined redemption has malformed save evidence')
                items = tuple(self.db.execute('SELECT item_id,units FROM drop_entitlements '
                                              'WHERE claim=? ORDER BY item_id', (claim,)))
                visible.append(PendingDrop(claim, items, 'quarantined' if blocked else
                                           'pending' if intent is not None else 'available'))
            return tuple(visible)

    def begin(self, claim: str, owner: UUID) -> Intent:
        """Publish one durable immutable intent, never a consumable grant or lease."""
        with self._transaction(write=True):
            exact = self._expected(claim, owner)
            if self._state(exact) is None:
                self.db.execute('INSERT INTO drop_redemptions(claim,intent,owner,entitlement_digest) VALUES(?,?,?,?)',
                                (exact.claim, exact.key, exact.owner.hex, exact.entitlement_digest))
            return exact

    def prepare(self, claim: str, owner: UUID) -> PreparedDrop | None:
        """Create/recover the exact pending delivery snapshot atomically.

        Unlike a mailbox listing it binds items to the persistent intent.
        The same pending claim always returns the same snapshot; a confirmed
        or quarantined claim cannot become a new prepared delivery. No item
        insertion or native authority is supplied by this method.
        """
        with self._transaction(write=True):
            exact = self._expected(claim, owner)
            row = self._state(exact)
            if row is None:
                self.db.execute(
                    'INSERT INTO drop_redemptions(claim,intent,owner,entitlement_digest) VALUES(?,?,?,?)',
                    (exact.claim, exact.key, exact.owner.hex, exact.entitlement_digest))
            elif row[3] is not None:
                return None
            # _expected has already reconstructed and verified these rows
            # with the immutable receipt digest within this same transaction.
            items = tuple(self.db.execute(
                'SELECT item_id,units FROM drop_entitlements WHERE claim=? ORDER BY item_id',
                (exact.claim,)))
            return PreparedDrop(exact, items)

    def reconcile(self, claim: str, owner: UUID, provider: NativeWitness) -> NativeCommit | None:
        """Confirm only known durable native commit; otherwise keep the same intent pending.

        The provider call is outside SQLite. There is no native insert, claim
        reallocation, expiry, or regrant path even if an acknowledgement is lost.
        """
        with self._transaction():
            exact = self._expected(claim, owner)
            row = self._state(exact)
            if row is None:
                raise Conflict('redemption was not initiated')
            if row[3] is not None:
                return NativeCommit(exact, row[3])
        receipt = provider.lookup_committed(exact)
        if receipt is not None and (
            type(receipt) is not NativeCommit or type(receipt.intent) is not Intent or receipt.intent != exact
            or not isinstance(receipt.save_commit_digest, str) or not HEX.fullmatch(receipt.save_commit_digest)
        ):
            raise Conflict('native proof does not match exact intent and committed save')
        disagrees = False
        with self._transaction(write=receipt is not None):
            now = self._expected(claim, owner)
            row = self._state(now)
            if now != exact or row is None:
                raise Conflict('exact pending redemption changed during reconciliation')
            if row[3] is not None:
                if receipt is not None and row[3] != receipt.save_commit_digest:
                    self.db.execute('UPDATE drop_redemptions SET blocked=1 WHERE claim=?', (exact.claim,))
                    disagrees = True
                else:
                    return NativeCommit(exact, row[3])
            elif receipt is not None:
                self.db.execute('UPDATE drop_redemptions SET save_commit_digest=? WHERE claim=?',
                                (receipt.save_commit_digest, exact.claim))
        if disagrees:
            raise Conflict('native replicas disagree; redemption is quarantined')
        return receipt
