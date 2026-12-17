"""Proposed private Whiteout composition only; no runtime issuer, ledger, or award."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import hmac
import json
import re
from uuid import UUID

ROLE_SCHEMA = 'origins/whiteout-exact-role-draft/1'
FIGHT_SCHEMA = 'origins/whiteout-native-four-slots-draft/1'
ROLES = ('wall_reader','vault_reader')
SLOTS = ('p1','p3','p2','p4')  # ordered player alliance, then opponent alliance


def require(ok):
    if not ok:
        raise ValueError('private composition evidence refused')


def digest(body):
    return sha256(body).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',',':'), allow_nan=False).encode('ascii')


def uid(value):
    return isinstance(value,str) and UUID(value).int != 0 and str(UUID(value)) == value


def sha(value):
    return isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value) and int(value,16)!=0


def stamp(value):
    return type(value) is int and 0 < value < 4102444800


@dataclass(frozen=True)
class Seat:
    player: str
    pokemon: str
    session: str  # exact authenticated connection epoch, not a player-supplied ID


@dataclass(frozen=True)
class Opponent:
    entity: str
    pokemon: str


@dataclass(frozen=True)
class Binding:
    # Constructed only by a future trusted, exact instance/roster authority.
    run: str
    world_instance: str
    epoch: str
    room_proof: str
    wild_roster_proof: str
    opened: int
    expires: int
    wall_reader: Seat
    vault_reader: Seat
    guardian: Opponent
    escort: Opponent
    realm: str = 'articuno'
    site: str = 'whiteout_roost'
    dimension: str = 'minecraft:overworld'

    def validate(self, now):
        require((self.realm,self.site,self.dimension)==('articuno','whiteout_roost','minecraft:overworld'))
        require(stamp(self.opened) and stamp(now) and stamp(self.expires)
                and self.opened <= now < self.expires <= self.opened+3600)
        require(sha(self.room_proof) and sha(self.wild_roster_proof))
        ids=(self.run,self.world_instance,self.epoch,*asdict(self.wall_reader).values(),
             *asdict(self.vault_reader).values(),*asdict(self.guardian).values(),*asdict(self.escort).values())
        require(all(uid(i) for i in ids) and len(set(ids))==len(ids))

    def identity(self):
        return digest(canonical(asdict(self)))

    def slots(self):
        return dict(zip(SLOTS,map(asdict,(self.wall_reader,self.vault_reader,self.guardian,self.escort))))


@dataclass(frozen=True)
class Envelope:
    body: bytes
    mac: str


@dataclass(frozen=True)
class ReviewCandidate:
    """Canonical references only. NOT a victory/reward/claim acceptance."""
    binding_digest: str
    role_digests: tuple[str,str]
    battle_digest: str
    replay_claims: frozenset[tuple[str,str]]
    expires: int


def authentic(envelope, key, schema, fields):
    body=envelope.body
    require(type(body) is bytes and 0 < len(body) <= 4096 and sha(envelope.mac))
    require(hmac.compare_digest(hmac.digest(key,body,'sha256').hex(),envelope.mac))
    row=json.loads(body.decode('ascii'))
    require(type(row) is dict and row.keys()==(fields | {'schema','binding'})
            and row['schema']==schema and body==canonical(row))
    return row


def compose(binding, physical, native, *, world_role_key, native_battle_key, now, seen):
    """Read-only contract. Caller must supply trusted current binding and durable replay view.
    It cannot reserve any claim; a future transaction must recheck this view and reserve
    all claims atomically before reporting any candidate as consumed.
    """
    try:
        require(type(world_role_key) is bytes and type(native_battle_key) is bytes
                and len(world_role_key)==len(native_battle_key)==32
                and not hmac.compare_digest(world_role_key,native_battle_key))
        require(type(physical) is tuple and len(physical)==2 and type(seen) is frozenset)
        binding.validate(now)
        scope=binding.identity()
        role_fields={'role','seat','event','observed','room_proof','comparison'}
        roles=[authentic(e,world_role_key,ROLE_SCHEMA,role_fields) for e in physical]
        for row, role, seat in zip(roles,ROLES,(binding.wall_reader,binding.vault_reader),strict=True):
            require(row['binding']==scope and row['role']==role and row['seat']==asdict(seat)
                and row['room_proof']==binding.room_proof and uid(row['event'])
                and stamp(row['observed']) and uid(row['comparison']))
        r1,r2=roles
        require(r1['event']!=r2['event'] and r1['comparison']==r2['comparison']
                and abs(r1['observed']-r2['observed'])<=5)
        native_fields={'battle','start','end','format','slots','registration','victors','wild_roster_proof'}
        fight=authentic(native,native_battle_key,FIGHT_SCHEMA,native_fields)
        require(fight['binding']==scope and uid(fight['battle']) and fight['format']=='gen9multi'
                and fight['slots']==binding.slots() and fight['victors']==['p1','p3']
                and fight['wild_roster_proof']==binding.wild_roster_proof and uid(fight['registration']))
        require(stamp(fight['start']) and stamp(fight['end'])
                and binding.opened <= min(r['observed'] for r in roles)
                <= max(r['observed'] for r in roles) < fight['start'] < fight['end'] <= now < binding.expires)
        exclusive=(('run',binding.run),('guardian-entity',binding.guardian.entity),
                   ('escort-entity',binding.escort.entity),('battle',fight['battle']),
                   ('battle-registration',fight['registration']),('comparison',r1['comparison']),
                   ('role-event',r1['event']),('role-event',r2['event']))
        ids=[v for _,v in exclusive]
        bound={binding.world_instance,binding.epoch,*asdict(binding.wall_reader).values(),
               *asdict(binding.vault_reader).values(),binding.guardian.pokemon,binding.escort.pokemon}
        require(len(set(ids))==len(ids) and not set(ids)&bound)
        claims=frozenset(exclusive)
        require(not claims&seen)
        return ReviewCandidate(scope,tuple(digest(e.body) for e in physical),
                               digest(native.body),claims,binding.expires)
    except (AttributeError,KeyError,TypeError,ValueError):
        return None
