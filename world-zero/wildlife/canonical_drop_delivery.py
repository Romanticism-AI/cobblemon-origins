"""Private outbox/sink coordination. No Fabric registration, command or native evidence adapter."""
from __future__ import annotations

from enum import Enum
from hashlib import sha256
import json
from typing import Protocol
from uuid import UUID

from canonical_drop_outbox import Conflict, Lease, Plan, Receipt, _Outbox


class DurableSink(Protocol):
    """The eventual host's trusted idempotent inventory/mailbox boundary.

    Both calls must be authoritative, and delivery must be a durable atomic
    insert-or-return-existing for claim. A volatile inventory or an in-memory
    'seen' cache alone does not satisfy this contract.
    """

    def lookup(self, claim: str) -> Receipt | None:
        """Return a durable receipt if present, None only for a confirmed absence."""
        ...

    def insert_once(self, plan: Plan, digest: str) -> Receipt | None:
        """Commit items+receipt together, return existing receipt, or defer without mutation."""
        ...


class Result(Enum):
    IDLE = 'idle'
    DEFERRED = 'deferred'
    RECOVERED = 'recovered'
    INSERTED_OR_ALREADY_PRESENT = 'inserted_or_already_present'


def _unpack(lease: Lease) -> Plan:
    if not isinstance(lease.payload, bytes) or not 1 <= len(lease.payload) <= 1024:
        raise Conflict('invalid staged plan size')
    if sha256(lease.payload).hexdigest() != lease.digest:
        raise Conflict('staged plan digest mismatch')
    data = json.loads(lease.payload)
    if type(data) is not list or len(data) != 5:
        raise Conflict('unsupported staged plan')
    version, claim, recipient, policy, rows = data
    if version != 'origins/drop-outbox/v1' or claim != lease.claim or type(rows) is not list or not rows:
        raise Conflict('unsupported or empty staged delivery')
    if any(type(row) is not list or len(row) != 2 for row in rows):
        raise Conflict('incomplete staged item')
    try:
        plan = Plan(claim, UUID(hex=recipient), policy, tuple(tuple(row) for row in rows))
        serialized = plan.payload()
    except (TypeError, ValueError, AttributeError) as exc:
        raise Conflict('malformed staged delivery') from exc
    if serialized != lease.payload:
        raise Conflict('noncanonical staged delivery')
    return plan


def _step(outbox: _Outbox, sink: DurableSink, now: int, ttl: int = 30) -> Result:
    """Attempt at most one already-authorized claim; never manufacture a receipt.

    A transport error (including one after insertion) propagates untouched.
    Its lease expires naturally so a later worker can ask the sink again.
    """
    lease = outbox.lease(now, ttl)
    if lease is None:
        return Result.IDLE
    plan = _unpack(lease)
    receipt = sink.lookup(plan.claim)
    if receipt is not None:
        result = Result.RECOVERED
    else:
        receipt = sink.insert_once(plan, lease.digest)
        result = Result.INSERTED_OR_ALREADY_PRESENT
    if receipt is None:
        return Result.DEFERRED
    # A mismatch cannot trigger a second insertion or confirm a different recipient.
    if type(receipt) is not Receipt or receipt != Receipt(lease.claim, lease.digest, plan.recipient):
        raise Conflict('durable sink receipt differs from immutable delivery plan')
    outbox.acknowledge(lease, receipt)
    return result


def open_coordinator() -> None:
    """Fail closed until a separately reviewed host implements both trust boundaries."""
    raise PermissionError('native drop delivery coordinator is not active')
