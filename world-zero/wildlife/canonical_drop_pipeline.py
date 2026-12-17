"""Private orchestration from managed native evidence shape to durable mailbox, not inventory."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from canonical_drop_delivery import _step, Result
from canonical_drop_evidence_gate import Start, End, inspect_pair
from canonical_drop_mailbox import _Mailbox
from canonical_drop_outbox import Plan
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import Species, Victory, _plan, compile_tables


@dataclass(frozen=True)
class _Policy:
    profile: Species
    source_digest: str
    items: tuple[tuple[str, str], ...]

    def exact_mapping(self) -> tuple[dict[str, str], str]:
        names = {item.name for item in self.profile.drops}
        mapping = dict(self.items)
        if (not names or set(mapping) != names or len(mapping) != len(self.items)
                or len(set(mapping.values())) != len(mapping)):
            raise ValueError('explicit separate native item identities required for every table row')
        # Validate exact item identities before any roll, including on an empty outcome.
        import re
        if any(not isinstance(item,str) or not re.fullmatch(r'origins:[a-z][a-z0-9_]{0,63}',item)
               for item in mapping.values()):
            raise ValueError('invalid reviewed native item identity')
        rows = sorted((x.name,x.category,x.chance_percent,x.units,mapping[x.name]) for x in self.profile.drops)
        body = ['origins/drop-policy/v1',self.source_digest,self.profile.family,self.profile.native_id,
                sorted(self.profile.realms),rows]
        return mapping,sha256(json.dumps(body,separators=(',',':')).encode()).hexdigest()


def _policy_from_catalog(raw: bytes, native_species: str, item_identity: tuple[tuple[str, str],...]) -> _Policy:
    """Pin exact table bytes and map them; this does not approve catalog proposals for activation."""
    table = compile_tables(raw).get(native_species)
    if table is None:
        raise ValueError('not an exact reviewed base species')
    policy = _Policy(table,sha256(raw).hexdigest(),item_identity)
    policy.exact_mapping()
    return policy


def _stage_bound_result(ledger: _SpawnLedger, start: Start, end: End, policy: _Policy,
                        salt: bytes, *, won_in_current_instance: bool) -> str:
    """Pure roll + atomic consume/staging. Trusted callback/authorization is external and absent."""
    mapping,digest = policy.exact_mapping()
    # Early shape failure before preparing a plan; the ledger independently rechecks the
    # current durable reservation and exact input inside the writer transaction.
    binding = inspect_pair(start,end,start.binding,policy.profile,won_in_current_instance)
    claim,rows = _plan(Victory(start.battle,binding.specimen,start.participant,binding.species,
                                binding.realm,binding.family,'native_victory',True,1,True),
                        policy.profile,salt)
    plan = Plan(claim,start.participant,digest,tuple((mapping[d.name],d.units) for d in rows))
    return ledger.consume(start,end,policy.profile,plan,won_in_current_instance=won_in_current_instance)


def _drain_one(ledger: _SpawnLedger, mailbox: _Mailbox, now: int, ttl: int = 30) -> Result:
    """Process at most one pending staged receipt through the concrete private SQLite sink."""
    if not isinstance(ledger,_SpawnLedger):
        raise TypeError('managed delivery requires its encounter ledger, not a generic outbox')
    return _step(ledger,mailbox,now,ttl)


def open_pipeline(ledger: Path, mailbox: Path):
    raise PermissionError('wild-drop pipeline has no reviewed authenticated native host')
