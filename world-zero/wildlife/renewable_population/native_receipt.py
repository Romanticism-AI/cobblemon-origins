"""Narrow actual-native battle receipt authentication; other operations remain OFF
unless independently supplied by a distinct trusted native verifier. No signer,
native server, game actor, reward, or production key in Python.
"""
import hmac,re
from hashlib import sha256
from cadence import NativeAuthority,Receipt,_digest
DOMAIN='ORIGINS-RENEWABLE-NATIVE-BATTLE-V1'
KINDS=frozenset(('ACTUAL_NATIVE_BATTLE_ACCEPTED','EXACT_NATIVE_TERMINAL','NATIVE_ORIGINAL_STILL_ALIVE_IDLE'))
class RenewableBattleReceiptAuthority(NativeAuthority):
    def __init__(self,private_native_key,*,delegate=None):
        if type(private_native_key) is not bytes or len(private_native_key)!=32:raise ValueError('exact separate 32-byte native battle key required')
        if delegate is not None and not isinstance(delegate,NativeAuthority):raise ValueError('independent nonbattle native verifier required')
        self._key=private_native_key;self._delegate=delegate
    def review(self,kind,scope,expected,opaque):
        if kind not in KINDS or (kind=="NATIVE_ORIGINAL_STILL_ALIVE_IDLE" and expected.get("reason") in ("EXPIRED_IDLE","DISCONNECTED_IDLE")):
            return self._delegate.review(kind,scope,expected,opaque) if self._delegate is not None else None
        if (type(opaque) is not bytes or not 1<=len(opaque)<=500 or not opaque.endswith(b'\n') or opaque.count(b'\n')!=1
            or type(expected.get('event_tick')) is not int or type(expected.get('now')) is not int):return None
        if kind=='NATIVE_ORIGINAL_STILL_ALIVE_IDLE':
            if expected.get('reason') not in ('NATIVE_BATTLE_ABORT_SURVIVED','NATIVE_BATTLE_ENDED_SURVIVED') or not 0<expected['now']-expected['event_tick']<=40:return None
        elif expected['event_tick']!=expected['now']:return None
        if kind=='EXACT_NATIVE_TERMINAL' and expected.get('reason')!='NATIVE_PVW_DEFEAT':return None
        body,sep,tag=opaque[:-1].rpartition(b'\t')
        if not sep or not re.fullmatch(rb'[a-f0-9]{64}',tag) or not hmac.compare_digest(hmac.digest(self._key,body,'sha256').hex().encode(),tag):return None
        try:
            domain,k,serial,ctx,t=body.decode('ascii').split('\t')
            context=_digest([kind,scope.fields(),dict(expected)])
            exact_serial=sha256((DOMAIN+'\x00'+kind+'\x00'+context).encode()).hexdigest()
            if (domain,k,serial,ctx,t)!=(DOMAIN,kind,exact_serial,context,str(expected['now'])):return None
            return Receipt(serial,ctx)
        except (UnicodeError,ValueError,TypeError):return None
