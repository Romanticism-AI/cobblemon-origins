"""Private attested eligibility hold. No runtime host, drops, paid flags or delivery."""
from dataclasses import dataclass
from hashlib import sha256
import hmac
import os
from pathlib import Path
import re
import stat
from sqlite3 import IntegrityError
from uuid import UUID

from canonical_drop_outbox import Conflict
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import compile_tables

_DOMAIN = 'ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V1'
_SITE = 'split-ice-wash-f008'
_DOMAIN_V2 = 'ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V2'
_DOMAIN_V5 = 'ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V5'
_COMMERCIAL_MAP = ('31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9',
                   '5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c',
                   '2ce51ec736956fd445eb70b25d3e802ec47b2974c699eb812c9c5bf639258463')
_DOMAIN_V4 = 'ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V4'
_CURRENT_MAP = ('02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7',
                '70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9',
                '2ce51ec736956fd445eb70b25d3e802ec47b2974c699eb812c9c5bf639258463')
_LATE_MAP = ('bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c',
             '70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9',
             'd5c7d5dedf975e5bba51e9438ab026f1e474229db6ac5cf7962cde6d04a23bff')
_CONSUMED_NAME = 'origins-split-ice-wash-f008-defeat-consumed.v1'
_RECEIPT_NAME = 'origins-split-ice-wash-f008-entitlement-receipt.v1'
_CATALOG = '4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
HOLD = 'HELD_NO_APPROVED_BERGMITE_TABLE'


@dataclass(frozen=True)
class _Scope:
    # Server-side trust config only, never a request-supplied choice.
    deployment: UUID
    retained_world: UUID
    instance: str
    reviewed_fence_directory: Path
    independently_reviewed_later_map: bool = False
    independently_reviewed_current_map: bool = False
    independently_reviewed_commercial_map: bool = False


@dataclass(frozen=True)
class _VerifiedReceipt:
    deployment: UUID
    retained_world: UUID
    instance: str
    entity: UUID
    pokemon: UUID
    bound_tick: int
    encounter: UUID
    account: UUID
    battle: UUID
    consumed_serial: str
    receipt_serial: str
    later_map: bool = False
    current_map: bool = False
    commercial_map: bool = False


def _uuid(s: str) -> UUID:
    value = UUID(s)
    if not value.int or str(value) != s:
        raise ValueError('noncanonical native identity')
    return value


def _verified(raw: bytes, private_signer_key: bytes, scope: _Scope) -> _VerifiedReceipt:
    if (type(raw) is not bytes or not 1 <= len(raw) <= 1000 or type(private_signer_key) is not bytes
            or len(private_signer_key) != 32 or not raw.endswith(b'\n') or raw.count(b'\n') != 1):
        raise ValueError('malformed entitlement envelope')
    body, sep, tag = raw[:-1].rpartition(b'\t')
    if not sep or not re.fullmatch(rb'[a-f0-9]{64}', tag) or not hmac.compare_digest(
            hmac.digest(private_signer_key, body, 'sha256').hex().encode('ascii'), tag):
        raise ValueError('untrusted native entitlement envelope')
    fields = body.decode('ascii').split('\t')
    later_map = scope.independently_reviewed_later_map
    current_map = scope.independently_reviewed_current_map
    commercial_map = scope.independently_reviewed_commercial_map
    if type(later_map) is not bool or type(current_map) is not bool or type(commercial_map) is not bool or sum((later_map,current_map,commercial_map))>1:
        raise ValueError('noncanonical composed map review')
    expected_map = _COMMERCIAL_MAP if commercial_map else _CURRENT_MAP if current_map else _LATE_MAP if later_map else ()
    domain = _DOMAIN_V5 if commercial_map else _DOMAIN_V4 if current_map else _DOMAIN_V2 if later_map else _DOMAIN
    if (len(fields) != (20 if expected_map else 17) or fields[0] != domain
            or (expected_map and tuple(fields[17:]) != expected_map)
            or tuple(fields[4:9]) != (_SITE, 'F008', 'cobblemon:bergmite', 'Articuno', '6')
            or fields[16] != 'NATIVE_PVW_VICTORY'
            or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}', fields[3])
            or not re.fullmatch(r'[a-f0-9]{64}', fields[15])
            or not re.fullmatch(r'0|[1-9][0-9]{0,18}', fields[11])):
        raise ValueError('noncanonical native entitlement fields')
    deployment, world, entity, pokemon, encounter, account, battle = (
        _uuid(fields[i]) for i in (1, 2, 9, 10, 12, 13, 14))
    tick = int(fields[11])
    if ((deployment, world, fields[3]) != (scope.deployment, scope.retained_world, scope.instance)
            or deployment == world or len({pokemon, encounter, account, battle}) != 4
            or tick > (1 << 63)-65):
        raise ValueError('native entitlement is not for this retained deployment/instance')
    return _VerifiedReceipt(deployment, world, fields[3], entity, pokemon, tick, encounter, account,
                            battle, fields[15], sha256(raw).hexdigest(), later_map, current_map, commercial_map)


def _crc32c(data: bytes) -> int:
    value = 0xffffffff
    for b in data:
        value ^= b
        for _ in range(8):
            value = (value >> 1) ^ (0x82f63b78 if value & 1 else 0)
    return value ^ 0xffffffff


def _sealed_row(v: _VerifiedReceipt) -> bytes:
    fields = ('ORIGINS-SIGNED-DEFEAT-CONSUMED-V5' if v.commercial_map else 'ORIGINS-SIGNED-DEFEAT-CONSUMED-V4' if v.current_map else 'ORIGINS-SIGNED-DEFEAT-CONSUMED-V2' if v.later_map else 'ORIGINS-SIGNED-DEFEAT-CONSUMED-V1',
              v.deployment, v.retained_world, _SITE, v.entity, v.pokemon, v.bound_tick, v.encounter, v.account, v.battle)
    row = ' '.join(map(str, fields + (_COMMERCIAL_MAP if v.commercial_map else _CURRENT_MAP if v.current_map else _LATE_MAP if v.later_map else ()))).encode('ascii')
    return row + b' ' + format(_crc32c(row), 'x').encode('ascii') + b'\n'


def _read_private_fixed(scope: _Scope, fixed_name: str) -> bytes:
    if fixed_name not in (_CONSUMED_NAME, _RECEIPT_NAME):
        raise ValueError('unknown retained proof name')
    base = scope.reviewed_fence_directory
    if not isinstance(base, Path) or not base.is_absolute() or base.resolve(strict=True) != base:
        raise ValueError('canonical private retained proof directory required')
    dmeta = base.stat()
    if not stat.S_ISDIR(dmeta.st_mode) or stat.S_IMODE(dmeta.st_mode) != 0o700 or dmeta.st_uid != os.geteuid():
        raise ValueError('unsafe retained proof directory')
    parent = os.open(base, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        dactual = os.fstat(parent)
        if (dactual.st_dev,dactual.st_ino) != (dmeta.st_dev,dmeta.st_ino):
            raise ValueError('retained proof directory replaced')
        fd = os.open(fixed_name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        try:
            meta = os.fstat(fd)
            if not stat.S_ISREG(meta.st_mode) or stat.S_IMODE(meta.st_mode) != 0o600 or meta.st_uid != dmeta.st_uid:
                raise ValueError('unsafe external retained proof')
            with os.fdopen(os.dup(fd), 'rb') as handle:
                data = handle.read(1001)
            # The reader can race the producer just after no-clobber publication.
            # Force the exact opened file and parent before accepting its durable name.
            os.fsync(fd)
            os.fsync(parent)
            last = os.stat(fixed_name, dir_fd=parent, follow_symlinks=False)
            if (last.st_dev,last.st_ino,last.st_size,last.st_mtime_ns,last.st_ctime_ns,last.st_mode,last.st_uid) != (
                    meta.st_dev,meta.st_ino,meta.st_size,meta.st_mtime_ns,meta.st_ctime_ns,meta.st_mode,meta.st_uid):
                raise ValueError('external retained proof replaced or changed')
            current_base = base.stat()
            if base.resolve(strict=True) != base or (current_base.st_dev,current_base.st_ino,current_base.st_mode,current_base.st_uid) != (
                    dmeta.st_dev,dmeta.st_ino,dmeta.st_mode,dmeta.st_uid):
                raise ValueError('retained proof directory replaced')
        finally:
            os.close(fd)
    finally:
        os.close(parent)
    if not 1 <= len(data) <= 1000 or len(data) != meta.st_size:
        raise ValueError('invalid retained proof byte length')
    return data


def _external_consumption(v: _VerifiedReceipt, scope: _Scope) -> None:
    data = _read_private_fixed(scope, _CONSUMED_NAME)
    if data != _sealed_row(v) or not hmac.compare_digest(sha256(data).hexdigest(), v.consumed_serial):
        raise ValueError('external consumed proof does not bind exact signed original/account/battle')


def _record_held_recipient(ledger: _SpawnLedger, raw: bytes, scope: _Scope,
                           private_signer_key: bytes, catalog_bytes: bytes) -> str:
    """Server-only proof sink; no item, normal reward claim, mailbox or delivery state."""
    if not isinstance(ledger, _SpawnLedger) or type(scope) is not _Scope:
        raise PermissionError('closed signed entitlement authority')
    proof = _verified(raw, private_signer_key, scope)
    _external_consumption(proof, scope)
    if type(catalog_bytes) is not bytes or sha256(catalog_bytes).hexdigest() != _CATALOG:
        raise ValueError('wrong exact pinned entitlement catalog')
    p = compile_tables(catalog_bytes)['cobblemon:bergmite']
    if p.family != 'F008' or p.design_approval != 'user_approved' or 'Articuno' not in p.realms or p.drops:
        raise ValueError('changed Bergmite policy requires an independently reviewed drop table')
    with ledger._txn():
        b, battle, account, staged = ledger._read(proof.pokemon)
        if (b.encounter != proof.encounter or b.world != proof.instance or b.realm != 'Articuno'
                or b.family != 'F008' or b.species != 'cobblemon:bergmite' or b.base_form is not True
                or b.specimen != proof.pokemon or battle != proof.battle.hex or account != proof.account.hex
                or staged is not None):
            raise Conflict('held entitlement does not match the exact current native admission and reservation')
        row = (proof.pokemon.hex, proof.entity.hex, proof.encounter.hex, proof.battle.hex, proof.account.hex,
               proof.deployment.hex, proof.retained_world.hex, proof.instance, 'Articuno', proof.bound_tick,
               proof.consumed_serial, proof.receipt_serial, HOLD)
        existing = ledger.db.execute(
            'SELECT * FROM signed_bergmite_held_entitlements WHERE specimen=?', (proof.pokemon.hex,)).fetchone()
        if existing is not None:
            if existing != row:
                raise Conflict('signed held entitlement cannot be rebound or replayed with changed proof')
            return HOLD
        try:
            ledger.db.execute('INSERT INTO signed_bergmite_held_entitlements VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)', row)
        except IntegrityError as denied:
            raise Conflict('signed held entitlement serial, actor or battle conflict') from denied
    return HOLD


def _record_spooled_recipient(ledger: _SpawnLedger, scope: _Scope,
                             private_signer_key: bytes, catalog_bytes: bytes) -> str:
    """Recover the fixed durable receipt; never accept a temporary file or caller-selected path.

    This is only an inactive proof reader. Prior consumed marker, HMAC, exact
    reservation, pinned catalog and held-only constraints remain mandatory.
    """
    if not isinstance(ledger, _SpawnLedger) or type(scope) is not _Scope:
        raise PermissionError('closed signed entitlement authority')
    raw = _read_private_fixed(scope, _RECEIPT_NAME)
    return _record_held_recipient(ledger, raw, scope, private_signer_key, catalog_bytes)


def open_signed_bergmite_entitlement(*_args, **_kwargs):
    raise PermissionError('signed Bergmite entitlement has no independently authorized production host')
