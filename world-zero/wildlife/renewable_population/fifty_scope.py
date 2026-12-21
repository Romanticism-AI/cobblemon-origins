"""New exact 50-site staged scope. OFF; no old-ledger migration or signer."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
from uuid import UUID
import json,hmac,re
from cadence import RenewablePopulation,NativeAuthority,Slot,Receipt,require,_uuid,_digest,_tick
ARCHIVE='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
POLICY='1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296'
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
PACKSET='8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873'
NAME='renewable-fifty-cadence.v1.sqlite'
DOMAIN='ORIGINS-FIFTY-NATIVE-RECEIPT-V1'
MILESTONE='ORIGINS-FIFTY-REGIONAL-ADMISSION-V1'
GATED=frozenset(('SAFE_NATIVE_SPAWN_PREPARE','FIRST_NATIVE_ENGAGEMENT'))
KINDS=GATED|frozenset(('FRESH_NAMESPACE','REATTACH_NAMESPACE','EXACT_NATIVE_ADD_AND_LOAD','EXPIRED_NATIVE_ADD_UNCERTAINTY','RETAINED_SERVER_RESTART','ACTUAL_NATIVE_BATTLE_ACCEPTED','NATIVE_ORIGINAL_STILL_ALIVE_IDLE','EXACT_NATIVE_TERMINAL','NATIVE_TERMINAL_SAVE_ABSENCE'))
@dataclass(frozen=True)
class FiftyScope:
    deployment:UUID;world:UUID;archive:str=ARCHIVE;policy_sha:str=POLICY;stage:str=STAGE;packset:str=PACKSET
    def fields(self):
        d,w=_uuid(self.deployment),_uuid(self.world)
        require(d!=w and (self.archive,self.policy_sha,self.stage,self.packset)==(ARCHIVE,POLICY,STAGE,PACKSET),'wrong exact independently staged fifty scope')
        return dict(deployment=d,world=w,archive=self.archive,policy=self.policy_sha,stage=self.stage,packset=self.packset)

def read_policy(path):
    raw=Path(path).read_bytes();require(sha256(raw).hexdigest()==POLICY,'wrong exact fifty proposal')
    o=json.loads(raw);require(o['archive']==ARCHIVE and o['geometryOnly'] is True and o['ratesApproved'] is False and o['nativeHostApproved'] is False and o['migration'] is False,'wrong held policy')
    slots={};gates={}
    for r in o['slots']:
        s=Slot(r['slot'],r['site'],r['family'],r['species'],r['realm'],r['level'],r['region'],r['witness'],r['cooldownMinTicks'],r['cooldownMaxTicks'],r['dayWindow'])
        require(s.slot not in slots and s.slot==s.site+'/bed-01' and 1<=s.level<=9 and 0<s.cooldown_min<=s.cooldown_max and r['regionalProgressionProofRequired'] is True and r['previewOnlyUntilProved'] is True and r['proposalOnly'] is True,'wrong held slot')
        gate=r['requiredRegionalMilestoneLevel'];require(gate==(6 if s.level>=7 else 3 if s.level>=4 else 0),'wrong regional progression threshold')
        slots[s.slot]=s;gates[s.slot]=gate
    require(len(slots)==50 and {realm:sum(s.realm==realm for s in slots.values()) for realm in ('Articuno','Zapdos','Moltres')}=={'Articuno':18,'Zapdos':16,'Moltres':16},'wrong exact fifty roster')
    return MappingProxyType(slots),MappingProxyType(gates)
def candidate_policy(path):return read_policy(path)[0]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
def validhex(v,size):return type(v) is str and bool(re.fullmatch(f'[a-f0-9]{{{size}}}',v)) and v!='0'*size
@dataclass(frozen=True)
class NativeEnvelope:
    native_tag:bytes
    regional_gate:bytes|None=None
    regional_tag:bytes|None=None
class FiftyAuthority(NativeAuthority):
    """Independent native and regional milestone issuers, no signer in repository.
    Absence/reward channels remain separate; native save absence needs its
    actual artifact verifier, so this host does not authenticate that kind."""
    def __init__(self,policy_path,native_key,regional_key,*,saved_absence=None):
        require(all(type(k) is bytes and len(k)==32 for k in (native_key,regional_key)) and native_key!=regional_key,'independent host keys required')
        self.slots,self.gates=read_policy(policy_path);self._native=native_key;self._regional=regional_key
        if saved_absence is not None:
            from fifty_saved_absence import FiftySavedAbsenceAuthority
            require(type(saved_absence) is FiftySavedAbsenceAuthority and saved_absence.independent_of(native_key,regional_key),'independent exact fifty save authorities required')
        self._saved_absence=saved_absence
    def review(self,kind,scope,expected,opaque):
        try:
            if type(scope) is not FiftyScope or kind not in KINDS:return None
            if kind=='NATIVE_TERMINAL_SAVE_ABSENCE':
                return self._saved_absence.review(kind,scope,expected,opaque) if self._saved_absence is not None else None
            if type(opaque) is not NativeEnvelope:return None
            sc=scope.fields();e=dict(expected);gate=None
            if kind in GATED:
                if type(opaque.regional_gate) is not bytes or len(opaque.regional_gate)>4096 or type(opaque.regional_tag) is not bytes:return None
                if not hmac.compare_digest(hmac.digest(self._regional,opaque.regional_gate,'sha256'),opaque.regional_tag):return None
                g=json.loads(opaque.regional_gate)
                if set(g)!={'schema','scope','purpose','slot','generation','actor','session','realm','characterLevel','regionalMilestoneLevel','observed','expires','nativeRegionalProofSha'} or canonical(g)!=opaque.regional_gate:return None
                s=self.slots[e['slot']]
                if (g['schema'],g['scope'],g['purpose'],g['slot'],g['generation'],g['realm'])!=(MILESTONE,sc,kind,e['slot'],e['generation'],s.realm):return None
                if not all(validhex(g[k],32) for k in ('actor','session')) or g['actor']==g['session'] or not validhex(g['nativeRegionalProofSha'],64):return None
                if not type(g['characterLevel']) is int or not s.level<=g['characterLevel']<=10 or not type(g['regionalMilestoneLevel']) is int or not self.gates[s.slot]<=g['regionalMilestoneLevel']<=10:return None
                _tick(g['observed']);_tick(g['expires']);_tick(e['now'])
                if not g['observed']<=e['now']<=g['expires']<=g['observed']+40:return None
                if kind=='FIRST_NATIVE_ENGAGEMENT' and (g['actor'],g['session'])!=(e['actor'],e['session']):return None
                if g['actor'] in (e['entity'],e['pokemon']) or g['session'] in (e['entity'],e['pokemon']):return None
                gate=sha256(opaque.regional_gate).hexdigest()
            elif opaque.regional_gate is not None or opaque.regional_tag is not None:return None
            if kind in ('ACTUAL_NATIVE_BATTLE_ACCEPTED','EXACT_NATIVE_TERMINAL') and e['event_tick']!=e['now']:return None
            if kind=='EXACT_NATIVE_TERMINAL' and e['reason']!='NATIVE_PVW_DEFEAT':return None
            if kind=='NATIVE_ORIGINAL_STILL_ALIVE_IDLE' and e['reason'].startswith('NATIVE_BATTLE_') and not 0<e['now']-e['event_tick']<=40:return None
            if type(opaque.native_tag) is not bytes or not hmac.compare_digest(hmac.digest(self._native,canonical([DOMAIN,kind,sc,e,gate]),'sha256'),opaque.native_tag):return None
            ctx=_digest([kind,sc,e]);serial=_digest([DOMAIN,kind,sc,e,gate])
            return Receipt(serial,ctx)
        except (ValueError,TypeError,KeyError,RuntimeError,UnicodeError,OverflowError):return None
class FiftyPopulation(RenewablePopulation):
    _scope_type=FiftyScope
    _policy_reader=staticmethod(candidate_policy)
    _policy_digest=POLICY
    _namespace=NAME
    _schema_version='renewable-fifty-v1'
    def __init__(self,directory,scope,policy_path,authority,*,fresh=False,review=None):
        require(type(authority) is FiftyAuthority,'explicit exact fifty native and regional authority required')
        super().__init__(directory,scope,policy_path,authority,fresh=fresh,review=review)

    def engagement_witness(self,expected,opaque,serial,*,native_battle=None):
        """Read-only exact previously committed first-engagement proof. Initial
        native start must see RESERVED with same original observation; once
        accepted, retain exact typed native seat and same actual battle UUID.
        No claim, recovery or operation is issued by this method."""
        try:
            e=dict(expected)
            if set(e)!={'slot','generation','entity','pokemon','now','family','species','realm','level','region','witness','actor','session'}:return None
            ack=self.authority.review('FIRST_NATIVE_ENGAGEMENT',self.scope,e,opaque)
            if ack is None or ack.serial!=serial:return None
            with self._lock:
                self._stable()
                # A consistent SQLite snapshot; no clock progress or write.
                self.db.execute('BEGIN')
                try:
                    r=self._slot(self.db,e['slot']);self._exact(r,e['generation'],UUID(hex=e['entity']),UUID(hex=e['pokemon']))
                    if r['state']!='BOUND' or (r['actor'],r['session'])!=(e['actor'],e['session']):return None
                    if dict(e)!=self._context(r,e['now'],actor=e['actor'],session=e['session']):return None
                    if r['engage']=='RESERVED':
                        if r['engage_until']-60!=e['now'] or native_battle is not None:return None
                    elif r['engage']=='BATTLE':
                        if native_battle is None or r['battle']!=_uuid(native_battle):return None
                        begin=self.db.execute('SELECT started_tick FROM battles WHERE battle=? AND slot=? AND generation=? AND actor=?',(r['battle'],e['slot'],e['generation'],e['actor'])).fetchone()
                        if begin is None or not e['now']<=begin[0]<e['now']+60:return None
                    else:return None
                    prior=self.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
                    if prior is None or tuple(prior)!=('FIRST_NATIVE_ENGAGEMENT',ack.context):return None
                    return dict(slot=e['slot'],generation=e['generation'],actor=e['actor'],session=e['session'],engagementSerial=serial,observed=e['now'],state=r['engage'])
                finally:self.db.execute('ROLLBACK')
        except (ValueError,TypeError,KeyError,RuntimeError):return None

    def pending_spawn_witness(self,expected,opaque,serial,*,now):
        """Read-only durable P identity before a single native insertion.
        Cannot reserve, bind or retire. The native host must also revalidate
        loaded footprint, exact actor/session and actual current regional gate."""
        try:
            e=dict(expected);_tick(now)
            if set(e)!={'slot','generation','entity','pokemon','now','day','planned','species','realm','level','region','witness'}:return None
            if not e['now']<=now<=e['planned']:return None
            ack=self.authority.review('SAFE_NATIVE_SPAWN_PREPARE',self.scope,e,opaque)
            if ack is None or ack.serial!=serial:return None
            with self._lock:
                self._stable();self.db.execute('BEGIN')
                try:
                    r=self._slot(self.db,e['slot']);self._exact(r,e['generation'],UUID(hex=e['entity']),UUID(hex=e['pokemon']))
                    if r['state']!='PENDING' or r['spawn_tick']!=e['planned']:return None
                    p=self.policy[e['slot']]
                    if (p.species,p.realm,p.level,p.region,p.witness)!=(e['species'],e['realm'],e['level'],e['region'],e['witness']):return None
                    g=self.db.execute('SELECT entity,pokemon,planned_tick,phase FROM generations WHERE slot=? AND generation=?',(e['slot'],e['generation'])).fetchone()
                    if g is None or tuple(g)!=(e['entity'],e['pokemon'],e['planned'],'PENDING'):return None
                    aliases={r[0] for r in self.db.execute('SELECT alias FROM aliases WHERE slot=? AND generation=?',(e['slot'],e['generation']))}
                    if aliases!={e['entity'],e['pokemon']}:return None
                    prior=self.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
                    if prior is None or tuple(prior)!=('SAFE_NATIVE_SPAWN_PREPARE',ack.context):return None
                    return dict(slot=e['slot'],generation=e['generation'],entity=e['entity'],pokemon=e['pokemon'],planned=e['planned'],prepareSerial=serial)
                finally:self.db.execute('ROLLBACK')
        except (ValueError,TypeError,KeyError,RuntimeError):return None

    def confirm_saved_absence(self,slot,generation,entity,pokemon,now,saved_tick,opaque):
        # An authentic export proves saved_tick, not a caller-selected future
        # processing clock. Other already durable slot operations may advance
        # the global watermark; no arbitrary advance from an old export.
        _tick(now);_tick(saved_tick)
        with self._lock:
            self._stable();current=self.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0]
            require(now==max(current,saved_tick),'save ack processing must equal authenticated watermark')
            return super().confirm_saved_absence(slot,generation,entity,pokemon,now,saved_tick,opaque)

    def bound_original_witness(self,expected,opaque,serial):
        """Independent read-only actual durable B and exact currently BOUND row.
        Native receipt is authenticated and same insertion generation/aliases.
        A pending P or unrelated UUID cannot authorize battle."""
        try:
            e=dict(expected)
            if set(e)!={'slot','generation','entity','pokemon','now','family','species','realm','level','region','witness','event_tick'}:return None
            ack=self.authority.review('EXACT_NATIVE_ADD_AND_LOAD',self.scope,e,opaque)
            if ack is None or ack.serial!=serial:return None
            with self._lock:
                self._stable();self.db.execute('BEGIN')
                try:
                    r=self._slot(self.db,e['slot']);self._exact(r,e['generation'],UUID(hex=e['entity']),UUID(hex=e['pokemon']))
                    if r['state']!='BOUND' or r['spawn_tick']!=e['event_tick'] or dict(e)!=self._context(r,e['now'],event_tick=e['event_tick']):return None
                    g=self.db.execute('SELECT entity,pokemon,planned_tick,phase,insert_serial FROM generations WHERE slot=? AND generation=?',(e['slot'],e['generation'])).fetchone()
                    if g is None or tuple(g)!=(e['entity'],e['pokemon'],e['event_tick'],'BOUND',serial):return None
                    a={row[0] for row in self.db.execute('SELECT alias FROM aliases WHERE slot=? AND generation=?',(e['slot'],e['generation']))}
                    if a!={e['entity'],e['pokemon']}:return None
                    p=self.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
                    if p is None or tuple(p)!=('EXACT_NATIVE_ADD_AND_LOAD',ack.context):return None
                    return dict(slot=e['slot'],generation=e['generation'],entity=e['entity'],pokemon=e['pokemon'],boundSerial=serial)
                finally:self.db.execute('ROLLBACK')
        except (ValueError,TypeError,KeyError,RuntimeError):return None

    def retired_original_witness(self,slot,generation,entity,pokemon,bound_serial):
        """Read-only historical exact native B→PvW→actual saved absence.
        The retained native object may be forgotten only after this proof and
        independent actual loaded alias absence in the native host."""
        try:
            e,p=_uuid(entity),_uuid(pokemon)
            with self._lock:
                self._stable()
                r=self.db.execute('SELECT phase,entity,pokemon,insert_serial,terminal_kind,terminal_tick,terminal_serial,retire_serial,retire_saved_tick,retired_tick FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
                if r is None or tuple(r)[:5]!=('RETIRED',e,p,bound_serial,'NATIVE_PVW_DEFEAT') or not r[5]<r[8]<=r[9]:return None
                rows=dict(self.db.execute('SELECT serial,kind FROM proofs WHERE serial IN (?,?,?)',(bound_serial,r[6],r[7])))
                if rows!={bound_serial:'EXACT_NATIVE_ADD_AND_LOAD',r[6]:'EXACT_NATIVE_TERMINAL',r[7]:'NATIVE_TERMINAL_SAVE_ABSENCE'}:return None
                return dict(slot=slot,generation=generation,entity=e,pokemon=p,boundSerial=bound_serial,retireSerial=r[7],savedTick=r[8])
        except (ValueError,TypeError,KeyError,RuntimeError):return None
