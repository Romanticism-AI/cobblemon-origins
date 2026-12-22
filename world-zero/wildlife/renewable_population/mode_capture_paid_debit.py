"""Read-only independently signed actual native one-unit debit source.
No stock mutation or release; can be consumed before same-file stock settlement.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import hmac,json,re,stat
from cadence import Refused,require
from fifty_scope import canonical,validhex
from fifty_spawn_worker import root_safe
from saved_absence import read,_finger
DOMAIN='ORIGINS-STAGE33-MODE-CAPTURE-PAID-NATIVE-DEBIT-V2'
KIND='EXACT_NATIVE_PAID_DEBIT'
SEAT={'scope','slot','generation','actor','session','entity','pokemon','ballReservation','paidBallProofSha','unitFingerprint','ballItem','witness'}
@dataclass(frozen=True)
class PaidDebitEvidence:
    fields:dict;proofSha:str;payload:bytes;seal:bytes

class PaidDebitAuthority:
    def __init__(self,root,key):
        root_safe(root);require(type(key) is bytes and len(key)==32 and any(key),'independent native paid debit key')
        self.root=root;self.key=key
    def read(self,proof,scope):
        try:return self._read(proof,scope)
        except (ValueError,TypeError,KeyError,OSError,RuntimeError):return None
    def _read(self,proof,scope):
        require(validhex(proof,64),'wrong native debit proof serial')
        parent=root_safe(self.root);path=self.root/(proof+'.receipt');before=path.lstat()
        require(stat.S_IMODE(before.st_mode)==0o600 and before.st_nlink==1,'private immutable paid debit source required')
        raw=read(self.root,path.name,8192)
        require(_finger(path.lstat())==_finger(before) and (parent.st_dev,parent.st_ino)==(self.root.stat().st_dev,self.root.stat().st_ino),'changed exact paid debit source')
        d=json.loads(raw);require(canonical(d)==raw and set(d)=={'kind','scope','fields','nativeTag','regionalPayload','regionalTag','ballPayload','ballTag'}
          and d['kind']==KIND and d['scope']==scope.fields() and all(d[k] is None for k in ('regionalPayload','regionalTag','ballPayload','ballTag')),'wrong native paid debit evidence envelope')
        f=d['fields'];require(type(f) is dict and set(f)==SEAT|{'projectile','throwTick','selected','beforeCount','afterCount'} and f['scope']==scope.fields(),'wrong actual paid debit field shape')
        require(all(validhex(f[k],32) for k in ('actor','session','entity','pokemon','ballReservation','projectile')) and len({f[k] for k in ('actor','session','entity','pokemon','ballReservation','projectile')})==6
          and all(validhex(f[k],64) for k in ('paidBallProofSha','unitFingerprint','witness')) and f['ballItem']=='cobblemon:poke_ball'
          and type(f['slot']) is str and type(f['generation']) is int and f['generation']>0 and type(f['throwTick']) is int and f['throwTick']>=0
          and type(f['selected']) is int and 0<=f['selected']<=8 and type(f['beforeCount']) is int and f['beforeCount']>=1
          and type(f['afterCount']) is int and f['afterCount']==f['beforeCount']-1,'not exact one-unit selected native debit')
        tag=d['nativeTag'];require(type(tag) is str and re.fullmatch('[a-f0-9]{64}',tag),'invalid native paid debit HMAC')
        payload=canonical([DOMAIN,f]);seal=bytes.fromhex(tag)
        require(sha256(payload).hexdigest()==proof and hmac.compare_digest(hmac.digest(self.key,payload,'sha256'),seal),'actual native paid debit proof HMAC/serial mismatch')
        return PaidDebitEvidence(f,proof,payload,seal)
    def match(self,proof,scope,expected):
        """Exact subset must include actor/session/original/paid reservation,
        projectile/tick/selected; no generic existence-only approval."""
        x=self.read(proof,scope)
        required=SEAT|{'projectile','throwTick','selected'}
        if x is None or type(expected) is not dict or set(expected)!=required:return None
        if any(type(x.fields[k]) is not type(expected[k]) or x.fields[k]!=expected[k] for k in required):return None
        return x
