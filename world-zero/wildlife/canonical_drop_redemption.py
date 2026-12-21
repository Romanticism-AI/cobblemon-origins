"""Private mailbox redemption intent/recovery. This module never inserts native items."""
from __future__ import annotations

from collections import Counter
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


@dataclass(frozen=True)
class VaultPage:
    """Exact owner-scoped page, not a balance or transfer credential."""
    claims: tuple[PendingDrop, ...]
    available_items: tuple[tuple[str, int], ...]
    pending_items: tuple[tuple[str, int], ...]
    quarantined_items: tuple[tuple[str, int], ...]
    next_after: str | None


def open_owner_vault(path: Path, world: UUID):
    """No authenticated bank host or actual native inventory deposit/withdrawal exists."""
    raise PermissionError('owner drop vault is not active')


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
                self.db.execute('''
                    CREATE TABLE IF NOT EXISTS drop_vault_claims(
                      claim TEXT PRIMARY KEY REFERENCES drop_receipts(claim),
                      owner TEXT NOT NULL,world TEXT NOT NULL,entitlement_digest TEXT NOT NULL,
                      withdrawal_started INTEGER NOT NULL DEFAULT 0 CHECK(withdrawal_started IN (0,1))
                    )
                ''')
                self.db.execute('CREATE INDEX IF NOT EXISTS drop_vault_by_owner ON drop_vault_claims(owner,claim)')
                # Guard even a stale ordinary writer using the same DB. A vault
                # withdrawal changes its hold and creates the original intent
                # together in one transaction; there is never a second grant.
                self.db.execute('''
                    CREATE TRIGGER IF NOT EXISTS drop_vault_hold_before_redemption
                    BEFORE INSERT ON drop_redemptions
                    WHEN EXISTS(SELECT 1 FROM drop_vault_claims
                                WHERE claim=NEW.claim AND withdrawal_started=0)
                    BEGIN SELECT RAISE(ABORT,'claim held in owner vault'); END
                ''')
                self.db.execute('''
                    CREATE TRIGGER IF NOT EXISTS drop_vault_no_existing_redemption
                    BEFORE INSERT ON drop_vault_claims
                    WHEN EXISTS(SELECT 1 FROM drop_redemptions WHERE claim=NEW.claim)
                      OR NOT EXISTS(SELECT 1 FROM drop_receipts
                                    WHERE claim=NEW.claim AND recipient=NEW.owner AND digest=NEW.entitlement_digest)
                      OR NOT EXISTS(SELECT 1 FROM redemption_world WHERE singleton=1 AND world=NEW.world)
                      OR NEW.withdrawal_started<>0
                    BEGIN SELECT RAISE(ABORT,'invalid owner vault deposit'); END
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

    def _vault_state(self, exact: Intent):
        row=self.db.execute('SELECT owner,world,entitlement_digest,withdrawal_started FROM drop_vault_claims WHERE claim=?',
                            (exact.claim,)).fetchone()
        if row is not None and (row[:3]!=(exact.owner.hex,exact.world.hex,exact.entitlement_digest)
                                or row[3] not in (0,1)):
            raise Conflict('owner vault differs from exact entitlement')
        return None if row is None else row[3]

    def _require_mode(self, exact: Intent, vault: bool):
        state=self._vault_state(exact)
        if vault and state!=1:
            raise Conflict('exact vault withdrawal not initiated')
        if not vault and state is not None:
            raise Conflict('claim held by owner vault; ordinary redemption refused')

    def _items(self, exact: Intent):
        return tuple(self.db.execute('SELECT item_id,units FROM drop_entitlements WHERE claim=? ORDER BY item_id',
                                    (exact.claim,)))

    def vault_deposit(self, claims: tuple[str,...], owner: UUID) -> int:
        """Move exact unpaid mailbox claims into private logical storage, never physical items.
        Entire explicit batch is atomic; repeat stored claims are no-ops.
        """
        if (type(claims) is not tuple or not 1<=len(claims)<=50
                or any(type(c) is not str or not HEX.fullmatch(c) for c in claims)
                or len(set(claims))!=len(claims)):
            raise ValueError('explicit unique 1–50 claim selection required')
        changed=0
        with self._transaction(write=True):
            for claim in claims:
                exact=self._expected(claim,owner)
                bank=self._vault_state(exact)
                state=self._state(exact)
                if state is not None or bank==1:
                    raise Conflict('already prepared, withdrawn or inconsistent claim cannot be deposited')
                if bank is None:
                    self.db.execute('INSERT INTO drop_vault_claims VALUES(?,?,?,?,0)',
                                    (claim,exact.owner.hex,exact.world.hex,exact.entitlement_digest))
                    changed+=1
        return changed

    def vault_page(self, owner: UUID, *, after: str | None=None, limit: int=20, item_id: str | None=None) -> VaultPage:
        """Nonmutating bounded owner page with exact item-ID aggregation.
        Counts are for this page only, not a claim-independent grant or total balance.
        """
        if type(owner) is not UUID or owner.int==0:raise ValueError('an explicit nonzero recipient is required')
        if type(limit) is not int or not 1<=limit<=50:raise ValueError('page limit must be from 1 to 50')
        if after is not None and (not isinstance(after,str) or not HEX.fullmatch(after)):raise ValueError('invalid page cursor')
        if item_id is not None and (type(item_id) is not str or not re.fullmatch(r'origins:[a-z][a-z0-9_]{0,63}',item_id)):
            raise ValueError('exact item identity filter required')
        with self._transaction():
            if self.db.execute('SELECT world FROM redemption_world WHERE singleton=1').fetchone()!=(self.world.hex,):
                raise Conflict('mailbox redemption world identity changed')
            rows=[]
            aggregates={status:Counter() for status in ('available','pending','quarantined')}
            query=('SELECT v.claim,d.intent,d.owner,d.entitlement_digest,d.save_commit_digest,d.blocked '
                   'FROM drop_vault_claims v LEFT JOIN drop_redemptions d ON d.claim=v.claim '
                   'WHERE v.owner=? AND v.claim>? AND (d.save_commit_digest IS NULL OR d.blocked=1)')
            params=[owner.hex,after or '']
            if item_id is not None:
                query+=' AND EXISTS(SELECT 1 FROM drop_entitlements e WHERE e.claim=v.claim AND e.item_id=?)'
                params.append(item_id)
            query+=' ORDER BY v.claim LIMIT ?'
            params.append(limit)
            for claim,intent,recorded_owner,digest,save,blocked in self.db.execute(query,params):
                exact=self._expected(claim,owner)
                bank=self._vault_state(exact)
                if bank is None or (bank==1)!=(intent is not None):
                    raise Conflict('inconsistent vault withdrawal reservation')
                if intent is not None and ((intent,recorded_owner,digest)!=(exact.key,exact.owner.hex,exact.entitlement_digest)
                        or blocked not in (0,1) or (save is not None and (type(save) is not str or not HEX.fullmatch(save)))
                        or (blocked and save is None)):
                    raise Conflict('inconsistent vault native marker')
                items=self._items(exact)
                status='quarantined' if blocked else 'pending' if intent is not None else 'available'
                rows.append(PendingDrop(claim,items,status))
                # Preserve exact whole-claim items even under an item filter.
                # No shared-name merge across native item IDs or grades.
                aggregates[status].update(dict(items))
            return VaultPage(tuple(rows),*(tuple(sorted(aggregates[k].items())) for k in
                         ('available','pending','quarantined')), rows[-1].claim if len(rows)==limit else None)

    def vault_prepare(self, claim: str, owner: UUID) -> PreparedDrop | None:
        """Prepare only one exact complete stored claim, with the existing stable intent.
        A full inventory can leave it pending; only actual native save reconciliation can pay.
        """
        with self._transaction(write=True):
            exact=self._expected(claim,owner)
            bank=self._vault_state(exact)
            row=self._state(exact)
            if bank is None or (bank==1)!=(row is not None):
                raise Conflict('missing or inconsistent owner vault reservation')
            if bank==0:
                changed=self.db.execute('UPDATE drop_vault_claims SET withdrawal_started=1 WHERE claim=? AND withdrawal_started=0',
                                        (claim,)).rowcount
                if changed!=1:raise Conflict('vault withdrawal reservation changed')
                self.db.execute('INSERT INTO drop_redemptions(claim,intent,owner,entitlement_digest) VALUES(?,?,?,?)',
                                (exact.claim,exact.key,exact.owner.hex,exact.entitlement_digest))
            elif row[3] is not None:
                return None
            return PreparedDrop(exact,self._items(exact))

    def vault_reconcile(self, claim: str, owner: UUID, provider: NativeWitness) -> NativeCommit | None:
        return self._reconcile(claim,owner,provider,vault=True)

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
                'AND NOT EXISTS(SELECT 1 FROM drop_vault_claims v WHERE v.claim=r.claim) '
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
            self._require_mode(exact,False)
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
            self._require_mode(exact,False)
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
        return self._reconcile(claim,owner,provider,vault=False)

    def _reconcile(self, claim: str, owner: UUID, provider: NativeWitness, *, vault: bool) -> NativeCommit | None:
        """Confirm only known durable native commit; otherwise keep the same intent pending.

        The provider call is outside SQLite. There is no native insert, claim
        reallocation, expiry, or regrant path even if an acknowledgement is lost.
        """
        with self._transaction():
            exact = self._expected(claim, owner)
            self._require_mode(exact,vault)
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
            self._require_mode(now,vault)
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
