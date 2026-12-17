"""Private pre-battle lease storage; no live opener, ingress, casts or rewards."""
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import UUID

from canonical_drop_spawn_ledger import _SpawnLedger
from rogue_target_preflight import NativeIdentity, _RogueTargetPreflight


class LeaseRefused(ValueError):
    pass


@dataclass(frozen=True)
class VerifiedClaim:
    """Only the future trusted host may construct this, from actual live server objects."""
    player: UUID
    session: UUID
    server_epoch: UUID
    tick: int
    world: str
    realm: str
    identity: NativeIdentity


@dataclass(frozen=True)
class Lease:
    specimen: UUID
    entity: UUID
    encounter: UUID
    player: UUID
    session: UUID
    server_epoch: UUID
    world: str
    realm: str
    started_tick: int
    expires_tick: int


class _Host(Protocol):
    def private_server_thread(self) -> bool: ...
    def resolve_live_rogue(self, native_handle: object) -> VerifiedClaim | None:
        """Must attest authorized, living Adventure Rogue + exact native entity + real play session."""
        ...
    def session_still_enrolled(self, incumbent: Lease) -> bool | None:
        """True present, False known revoked/disconnected, None unknown. Never a packet claim."""
        ...


def open_private_rogue_lease(_path: Path):
    raise PermissionError('authenticated pre-battle native host is not wired')


def _uuid(x):
    return isinstance(x,UUID) and x.int != 0


class _RogueEncounterLease:
    """Trusted-host primitive only; returned evidence is not damage permission."""

    def __init__(self, ledger: _SpawnLedger, catalog: bytes, host: _Host, *, ttl_ticks: int):
        if (not isinstance(ledger,_SpawnLedger) or host is None
                or host.private_server_thread() is not True
                or type(ttl_ticks) is not int or not 1 <= ttl_ticks <= 100):
            raise LeaseRefused('bounded private server host required')
        self._ledger, self._host, self._ttl = ledger,host,ttl_ticks
        self._preflight = _RogueTargetPreflight(ledger,catalog)
        with ledger._txn():
            ledger.db.execute('''CREATE TABLE IF NOT EXISTS rogue_prebattle_leases_v1(
                specimen TEXT PRIMARY KEY NOT NULL REFERENCES drop_spawns(specimen),
                entity TEXT NOT NULL, encounter TEXT NOT NULL, player TEXT NOT NULL,
                session TEXT NOT NULL, server_epoch TEXT NOT NULL, world TEXT NOT NULL,
                realm TEXT NOT NULL, started_tick INTEGER NOT NULL, expires_tick INTEGER NOT NULL,
                UNIQUE(server_epoch,entity), CHECK(started_tick>=0),
                CHECK(expires_tick>started_tick AND expires_tick-started_tick<=100))''')

    def _resolve(self, native_handle):
        if self._host.private_server_thread() is not True:
            raise LeaseRefused('private server thread required')
        facts = self._host.resolve_live_rogue(native_handle)
        if (not isinstance(facts,VerifiedClaim) or not isinstance(facts.identity,NativeIdentity)
                or not all(_uuid(x) for x in (facts.player,facts.session,facts.server_epoch))
                or len({facts.player,facts.session,facts.server_epoch}) != 3
                or facts.player in (facts.identity.entity,facts.identity.specimen)
                or type(facts.tick) is not int or not 0 <= facts.tick <= 2**63-1-self._ttl):
            raise LeaseRefused('no exact live authenticated Rogue request')
        status = self._preflight.inspect(facts.identity,active_world=facts.world,active_realm=facts.realm)
        if status != 'prebattle_encounter_owner_missing':
            raise LeaseRefused(status)
        binding = self._ledger.managed_target_snapshot(facts.identity.specimen).binding
        return facts,binding.encounter

    def _read(self, specimen):
        r = self._ledger.db.execute('''SELECT specimen,entity,encounter,player,session,server_epoch,
            world,realm,started_tick,expires_tick FROM rogue_prebattle_leases_v1 WHERE specimen=?''',
            (specimen.hex,)).fetchone()
        return None if r is None else Lease(*(UUID(hex=v) for v in r[:6]),*r[6:])

    @staticmethod
    def _same_target(saved, facts, encounter):
        return (saved.specimen,saved.entity,saved.encounter,saved.server_epoch,saved.world,saved.realm) == (
            facts.identity.specimen,facts.identity.entity,encounter,facts.server_epoch,facts.world,facts.realm)

    def _active(self, saved, facts, encounter):
        if saved.server_epoch == facts.server_epoch and facts.tick < saved.started_tick:
            raise LeaseRefused('server tick went backwards')
        if not self._same_target(saved,facts,encounter) or facts.tick >= saved.expires_tick:
            return False
        live = self._host.session_still_enrolled(saved)
        if type(live) is not bool:
            raise LeaseRefused('incumbent session state unavailable')
        return live

    def claim(self, native_handle: object) -> Lease:
        with self._ledger._txn():
            facts,encounter = self._resolve(native_handle)
            previous = self._read(facts.identity.specimen)
            if previous is not None and self._active(previous,facts,encounter):
                if (previous.player,previous.session) != (facts.player,facts.session):
                    raise LeaseRefused('encounter already leased to a different live session')
                return previous  # Exact retry: no extension.
            current = Lease(facts.identity.specimen,facts.identity.entity,encounter,facts.player,
                facts.session,facts.server_epoch,facts.world,facts.realm,facts.tick,facts.tick+self._ttl)
            if self._host.session_still_enrolled(current) is not True:
                raise LeaseRefused('requesting live session is no longer enrolled')
            collision = self._ledger.db.execute('''SELECT 1 FROM rogue_prebattle_leases_v1
                WHERE server_epoch=? AND entity=? AND specimen!=?''',
                (current.server_epoch.hex,current.entity.hex,current.specimen.hex)).fetchone()
            if collision is not None:
                raise LeaseRefused('live entity identity already belongs to a different specimen')
            self._ledger.db.execute('DELETE FROM rogue_prebattle_leases_v1 WHERE specimen=?',
                                    (current.specimen.hex,))
            self._ledger.db.execute('INSERT INTO rogue_prebattle_leases_v1 VALUES(?,?,?,?,?,?,?,?,?,?)',
                (*(x.hex for x in (current.specimen,current.entity,current.encounter,
                   current.player,current.session,current.server_epoch)),current.world,current.realm,
                   current.started_tick,current.expires_tick))
            return current

    def current(self, native_handle: object) -> Lease | None:
        """Revalidate both live target and exact authenticated session; never refresh or write."""
        try:
            with self._ledger._txn():
                facts,encounter = self._resolve(native_handle)
                saved = self._read(facts.identity.specimen)
                if (saved is not None and (saved.player,saved.session)==(facts.player,facts.session)
                        and self._active(saved,facts,encounter)):
                    return saved
        except LeaseRefused:
            return None
        return None
