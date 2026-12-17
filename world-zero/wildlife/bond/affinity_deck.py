"""Server-only deterministic affinity reference. Never exposes a roster or arms Bond."""
from dataclasses import dataclass,field
from hashlib import sha256
import hmac
import json
from pathlib import Path
import re
from uuid import UUID

ROSTER=tuple(f'F{n:03}' for n in range(1,91))
DOMAIN=b'ORIGINS/affinity/base-families/v1\x00'

def uniform(key,domain,n):
    if not 1<=n<=2**32:raise ValueError('invalid range')
    limit=(2**64//n)*n
    for i in range(1024):
        word=int.from_bytes(hmac.digest(key,domain+i.to_bytes(2,'big'),'sha256')[:8],'big')
        if word<limit:return word % n
    raise RuntimeError('cannot select a private affinity bucket')

@dataclass(frozen=True)
class AffinityDeck:
    key:bytes=field(repr=False)
    base_floor:int
    source_sha256:str
    family_ids:tuple=ROSTER

    def __post_init__(self):
        if type(self.key) is not bytes or len(self.key)!=32 or len(set(self.key))<16:
            raise ValueError('expected a private 32-byte deployment seed')
        if type(self.base_floor) is not int or not 1<=self.base_floor<=99:
            raise ValueError('set a reviewed non-perfect balance floor')
        if self.family_ids!=ROSTER or not re.fullmatch(r'[a-f0-9]{64}',self.source_sha256):
            raise ValueError('unexpected base family roster')

    @classmethod
    def from_catalog(cls,private_key,base_floor,path:Path):
        raw=path.read_bytes()
        families=[r['id'] for r in json.loads(raw)['registry']]
        return cls(private_key,base_floor,sha256(raw).hexdigest(),tuple(sorted(families)))

    def cap_for_verified_family(self,player:UUID,family_id:str):
        """Internal caller must independently validate native ownership; no player commands."""
        if type(player) is not UUID or player.int==0 or family_id not in self.family_ids:
            raise ValueError('expected actual player UUID and a supported base family ID')
        prefix=DOMAIN+player.bytes
        # Stable sequence uses pinned F001..F090 identities, not file formatting,
        # names, live-registration status, realm, or roster iteration order.
        perfect=self.family_ids[uniform(self.key,prefix+b'perfect',len(self.family_ids))]
        if family_id==perfect:return 100
        return self.base_floor+uniform(self.key,prefix+b'cap/'+family_id.encode('ascii'),100-self.base_floor)
