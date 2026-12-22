"""Fresh isolated mode-capable stage33 candidate. No old 14/50 migration.
Both ordinary and capture population occupy the SAME physical slot and aliases.
No capture payment, native spawning, catchability or capture terminal issuer."""
from dataclasses import dataclass
from hashlib import sha256
from uuid import UUID
import hmac,json,sqlite3
from cadence import RenewablePopulation,NativeAuthority,Receipt,Conflict,Refused,require,_uuid,_tick,_digest,_SCHEMA
from fifty_scope import ARCHIVE,POLICY,STAGE,PACKSET,FiftyScope,read_policy,candidate_policy,canonical,validhex
NAME='renewable-stage33-mode-capable.v2.sqlite'
DOMAIN='ORIGINS-STAGE33-MODE-CAPABLE-NATIVE-V1'
REGION='ORIGINS-STAGE33-MODE-CAPABLE-REGIONAL-V1'
BALL='ORIGINS-STAGE33-CAPTURE-PAID-BALL-RESERVATION-V1'
ORDINARY='ORDINARY_PVW';CAPTURE='CAPTURE_ONLY'
SCHEMA=_SCHEMA.replace('due INTEGER NOT NULL DEFAULT 0, entity TEXT,pokemon TEXT,spawn_tick INTEGER,','due INTEGER NOT NULL DEFAULT 0, entity TEXT,pokemon TEXT,spawn_tick INTEGER, mode TEXT CHECK(mode IN (\'ORDINARY_PVW\',\'CAPTURE_ONLY\')), capture_actor TEXT,capture_session TEXT,ball_reservation TEXT,').replace('planned_tick INTEGER NOT NULL,phase TEXT NOT NULL,','planned_tick INTEGER NOT NULL,mode TEXT NOT NULL CHECK(mode IN (\'ORDINARY_PVW\',\'CAPTURE_ONLY\')),capture_actor TEXT,capture_session TEXT,ball_reservation TEXT UNIQUE,phase TEXT NOT NULL,')
SCHEMA+="""
CREATE UNIQUE INDEX one_capture_actor ON slots(capture_actor) WHERE mode='CAPTURE_ONLY' AND state IN ('PENDING','BOUND','TERMINAL','FENCED');
CREATE UNIQUE INDEX one_capture_session ON slots(capture_session) WHERE mode='CAPTURE_ONLY' AND state IN ('PENDING','BOUND','TERMINAL','FENCED');
CREATE TRIGGER no_capture_and_ordinary_actor BEFORE UPDATE OF capture_actor ON slots
WHEN NEW.capture_actor IS NOT NULL AND EXISTS(SELECT 1 FROM slots q WHERE q.slot<>NEW.slot AND q.engage IS NOT NULL AND (q.actor=NEW.capture_actor OR q.session=NEW.capture_session))
BEGIN SELECT RAISE(ABORT,'capture actor already has ordinary engagement'); END;
CREATE TRIGGER no_ordinary_and_capture_actor BEFORE UPDATE OF actor ON slots
WHEN NEW.actor IS NOT NULL AND EXISTS(SELECT 1 FROM slots q WHERE q.slot<>NEW.slot AND q.mode='CAPTURE_ONLY' AND q.state IN ('PENDING','BOUND','TERMINAL','FENCED') AND (q.capture_actor=NEW.actor OR q.capture_session=NEW.session))
BEGIN SELECT RAISE(ABORT,'ordinary actor already has capture generation'); END;
CREATE TABLE capture_preparations(slot TEXT NOT NULL,generation INTEGER NOT NULL,serial TEXT UNIQUE NOT NULL,fields TEXT NOT NULL,region_payload BLOB NOT NULL,region_tag BLOB NOT NULL,ball_payload BLOB NOT NULL,ball_tag BLOB NOT NULL,native_tag BLOB NOT NULL,PRIMARY KEY(slot,generation),FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation));
CREATE TABLE capture_bound(slot TEXT NOT NULL,generation INTEGER NOT NULL,serial TEXT UNIQUE NOT NULL,context TEXT NOT NULL,fields TEXT NOT NULL,native_tag BLOB NOT NULL,PRIMARY KEY(slot,generation),FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation));
CREATE TABLE capture_terminal_stock(slot TEXT NOT NULL,generation INTEGER NOT NULL,terminal_serial TEXT UNIQUE NOT NULL,stock_receipt TEXT UNIQUE NOT NULL,native_file TEXT UNIQUE NOT NULL,projectile TEXT UNIQUE NOT NULL,paid_reservation TEXT UNIQUE NOT NULL,evidence BLOB NOT NULL,join_fields TEXT NOT NULL,PRIMARY KEY(slot,generation),FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation));
CREATE TRIGGER immutable_capture_terminal_stock_update BEFORE UPDATE ON capture_terminal_stock BEGIN SELECT RAISE(ABORT,'immutable paid stock capture join'); END;
CREATE TRIGGER immutable_capture_terminal_stock_delete BEFORE DELETE ON capture_terminal_stock BEGIN SELECT RAISE(ABORT,'immutable paid stock capture join'); END;
CREATE TABLE capture_retirements(slot TEXT NOT NULL,generation INTEGER NOT NULL,serial TEXT UNIQUE NOT NULL,context TEXT NOT NULL,fields TEXT NOT NULL,PRIMARY KEY(slot,generation),FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation));
CREATE TRIGGER immutable_capture_retirement_update BEFORE UPDATE ON capture_retirements BEGIN SELECT RAISE(ABORT,'immutable capture retirement evidence'); END;
CREATE TRIGGER immutable_capture_retirement_delete BEFORE DELETE ON capture_retirements BEGIN SELECT RAISE(ABORT,'immutable capture retirement evidence'); END;
CREATE TRIGGER immutable_generation_mode BEFORE UPDATE OF mode,capture_actor,capture_session,ball_reservation ON generations
BEGIN SELECT RAISE(ABORT,'immutable native population generation mode'); END;
"""
@dataclass(frozen=True)
class CaptureStageScope:
    deployment:UUID;world:UUID;archive:str=ARCHIVE;policy_sha:str=POLICY;stage:str=STAGE;packset:str=PACKSET
    def fields(self):
        return {**FiftyScope(self.deployment,self.world,self.archive,self.policy_sha,self.stage,self.packset).fields(),'modeSchema':'ordinary-and-capture-v2'}
@dataclass(frozen=True)
class ModeEnvelope:
    native_tag:bytes;regional:bytes|None=None;regional_tag:bytes|None=None;ball:bytes|None=None;ball_tag:bytes|None=None
class CaptureModeAuthority(NativeAuthority):
    """Separate exact signed native and regional/paid-ball eligibility domains.
    Native capture terminal/storage writer must be separately implemented;
    this authority deliberately refuses all capture terminal/retirement."""
    def __init__(self,policy_path,native_key,regional_key,ball_key):
        ks=(native_key,regional_key,ball_key);require(all(type(k) is bytes and len(k)==32 for k in ks) and len(set(ks))==3,'three independent mode authority keys')
        self._native,self._regional,self._ball=ks;self.slots,self.gates=read_policy(policy_path)
    def _signed(self,raw,tag,key):
        if type(raw) is not bytes or not 0<len(raw)<=4096 or type(tag) is not bytes or not hmac.compare_digest(hmac.digest(key,raw,'sha256'),tag):return None
        v=json.loads(raw);return v if canonical(v)==raw else None
    def review(self,kind,scope,expected,opaque):
        try:
            if type(scope) is not CaptureStageScope or type(opaque) is not ModeEnvelope:return None
            sc=scope.fields();e=dict(expected);g=ball=None
            if kind in ('SAFE_NATIVE_SPAWN_PREPARE','SAFE_NATIVE_CAPTURE_PREPARE','FIRST_NATIVE_ENGAGEMENT'):
                g=self._signed(opaque.regional,opaque.regional_tag,self._regional)
                if g is None or set(g)!={'schema','scope','purpose','slot','generation','actor','session','realm','characterLevel','regionalMilestoneLevel','observed','expires','nativeRegionalProofSha'}:return None
                s=self.slots[e['slot']]
                if (g['schema'],g['scope'],g['purpose'],g['slot'],g['generation'],g['realm'])!=(REGION,sc,kind,e['slot'],e['generation'],s.realm):return None
                if not validhex(g['actor'],32) or not validhex(g['session'],32) or g['actor']==g['session'] or not validhex(g['nativeRegionalProofSha'],64):return None
                if not type(g['characterLevel']) is int or not s.level<=g['characterLevel']<=10 or not type(g['regionalMilestoneLevel']) is int or not self.gates[s.slot]<=g['regionalMilestoneLevel']<=10:return None
                _tick(g['observed']);_tick(g['expires']);_tick(e['now'])
                if not g['observed']<=e['now']<=g['expires']<=g['observed']+40:return None
                if g['actor'] in (e['entity'],e['pokemon']) or g['session'] in (e['entity'],e['pokemon']):return None
                if kind=='SAFE_NATIVE_CAPTURE_PREPARE':
                    if e['mode']!=CAPTURE or (g['actor'],g['session'])!=(e['capture_actor'],e['capture_session']):return None
                    ball=self._signed(opaque.ball,opaque.ball_tag,self._ball)
                    if ball is None or set(ball)!={'schema','scope','slot','generation','actor','session','reservation','ballItem','paidBallProofSha','unitFingerprint','observed','expires'}:return None
                    if (ball['schema'],ball['scope'],ball['slot'],ball['generation'],ball['actor'],ball['session'],ball['reservation'])!=(BALL,sc,e['slot'],e['generation'],g['actor'],g['session'],e['ball_reservation']):return None
                    if not validhex(ball['reservation'],32) or not validhex(ball['paidBallProofSha'],64) or not validhex(ball['unitFingerprint'],64) or not isinstance(ball['ballItem'],str) or not ball['ballItem'].startswith('cobblemon:') or ball['ballItem'] not in ('cobblemon:poke_ball',):return None
                    _tick(ball['observed']);_tick(ball['expires'])
                    if not ball['observed']<=e['now']<=ball['expires']<=ball['observed']+40:return None
                elif e['mode']!=ORDINARY:return None
                if kind=='FIRST_NATIVE_ENGAGEMENT' and (g['actor'],g['session'])!=(e['actor'],e['session']):return None
            else:
                if opaque.regional is not None or opaque.regional_tag is not None:return None
                if kind=='EXACT_NATIVE_TERMINAL' or kind=='NATIVE_TERMINAL_SAVE_ABSENCE':return None # root's separate actual capture/PvW mode authority required
                if kind not in ('FRESH_NAMESPACE','REATTACH_NAMESPACE','EXACT_NATIVE_ADD_AND_LOAD','EXPIRED_NATIVE_ADD_UNCERTAINTY','RETAINED_SERVER_RESTART','ACTUAL_NATIVE_BATTLE_ACCEPTED','NATIVE_ORIGINAL_STILL_ALIVE_IDLE'):return None
                if kind in ('ACTUAL_NATIVE_BATTLE_ACCEPTED','NATIVE_ORIGINAL_STILL_ALIVE_IDLE') and e.get('mode')!=ORDINARY:return None
            if ball is None and (opaque.ball is not None or opaque.ball_tag is not None):return None
            gsha=sha256(opaque.regional).hexdigest() if g is not None else None;bsha=sha256(opaque.ball).hexdigest() if ball is not None else None
            raw=canonical([DOMAIN,kind,sc,e,gsha,bsha])
            if type(opaque.native_tag) is not bytes or not hmac.compare_digest(hmac.digest(self._native,raw,'sha256'),opaque.native_tag):return None
            return Receipt(sha256(raw).hexdigest(),_digest([kind,sc,e]))
        except (ValueError,TypeError,KeyError,RuntimeError,UnicodeError):return None
OUTCOME='ORIGINS-STAGE33-MODE-CAPABLE-OUTCOME-V2'
@dataclass(frozen=True)
class OutcomeEnvelope:
    native_tag:bytes
class ModeOutcomeAuthority:
    """Three independent externally supplied event keys. No signer, host or
    actual native player is created by this consumer."""
    def __init__(self,ordinary,capture,retirement,*,ordinary_saved=None,capture_saved=None,capture_stock=None,capture_online=None,ordinary_online=None):
        keys=(ordinary,capture,retirement);require(all(type(k) is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==3,'three distinct outcome keys');self.keys=keys
        if ordinary_saved is not None:
            from mode_ordinary_saved_absence import ModeOrdinarySavedAbsenceAuthority
            require(type(ordinary_saved) is ModeOrdinarySavedAbsenceAuthority and len(set(ordinary_saved.keys+keys))==5,
                    'independent V2 ordinary flush, snapshot and outcome authorities')
        if capture_saved is not None:
            from mode_capture_saved_absence import ModeCaptureSavedAbsenceAuthority
            require(type(capture_saved) is ModeCaptureSavedAbsenceAuthority,'exact capture saved authority required')
            allkeys=keys+capture_saved.keys+(() if ordinary_saved is None else ordinary_saved.keys)
            require(len(set(allkeys))==len(allkeys),'independent capture saved, restart, removal and outcome authorities')
        if capture_stock is not None:
            from mode_capture_stock_join import CaptureStockTerminalVerifier
            require(type(capture_stock) is CaptureStockTerminalVerifier,'actual exact durable capture stock join required')
            allkeys=keys+capture_stock.keys+(() if ordinary_saved is None else ordinary_saved.keys)+(() if capture_saved is None else capture_saved.keys)
            require(len(set(allkeys))==len(allkeys),'independent capture stock, native outcome and saved evidence keys')
        if capture_online is not None:
            from mode_capture_online_saved import ModeCaptureOnlineSavedAuthority
            require(type(capture_online) is ModeCaptureOnlineSavedAuthority and capture_online.stopped is capture_saved and capture_stock is not None,'exact stock plus stopped authority for distinct online evidence')
            allkeys=keys+capture_online.independent_keys+capture_saved.keys+capture_stock.keys+(() if ordinary_saved is None else ordinary_saved.keys)
            require(len(set(allkeys))==len(allkeys),'independent online capture keys')
        if ordinary_online is not None:
            from mode_ordinary_online_saved import ModeOrdinaryOnlineSavedAuthority
            require(type(ordinary_online) is ModeOrdinaryOnlineSavedAuthority and ordinary_online.stopped is ordinary_saved,'separate exact online ordinary authority')
            allkeys=keys+ordinary_saved.keys+ordinary_online.independent_keys+(() if capture_saved is None else capture_saved.keys)+(() if capture_stock is None else capture_stock.keys)+(() if capture_online is None else capture_online.independent_keys)
            require(len(set(allkeys))==len(allkeys),'independent online ordinary keys')
        self.ordinary_saved=ordinary_saved;self.capture_saved=capture_saved;self.capture_stock=capture_stock;self.capture_online=capture_online;self.ordinary_online=ordinary_online
    def review(self,kind,scope,e,opaque):
        if type(scope) is not CaptureStageScope:return None
        if kind=='EXACT_NATIVE_CAPTURE_MISSED_RETURN':
            from mode_capture_missed_return import receipt
            return receipt(self.capture_stock,scope,e,opaque) if self.capture_stock is not None else None
        saved=None;stock_evidence=None
        if kind in ('EXACT_NATIVE_CAPTURE_TERMINAL','EXACT_NATIVE_CAPTURE_FAILED') and self.capture_stock is not None:
            from mode_capture_stock_join import CaptureStockOutcome
            if type(opaque) is not CaptureStockOutcome or type(opaque.evidence) is not dict:return None
            stock_evidence=opaque.evidence;opaque=opaque.outcome
        if kind=='NATIVE_TERMINAL_SAVE_ABSENCE':
            from mode_ordinary_saved_absence import OrdinaryRetirement
            if self.ordinary_saved is None or type(opaque) is not OrdinaryRetirement:return None
            saved=self.ordinary_saved.review(kind,scope,e,opaque.snapshot)
            if type(saved) is not Receipt:return None
            opaque=opaque.outcome
        if kind in ('NATIVE_CAPTURE_SAVE_ABSENCE','NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE','NATIVE_CAPTURE_MISSED_RETURN_SAVE_ABSENCE'):
            from mode_capture_saved_absence import CaptureRetirement
            if self.capture_saved is None or type(opaque) is not CaptureRetirement:return None
            saved=self.capture_saved.review(kind,scope,e,opaque.snapshot)
            if type(saved) is not Receipt:return None
            opaque=opaque.outcome
        from mode_ordinary_online_saved import KIND as ORDINARY_ONLINE,OnlineRetirement as OrdinaryOnlineRetirement
        if kind==ORDINARY_ONLINE:
            if self.ordinary_online is None or type(opaque) is not OrdinaryOnlineRetirement:return None
            saved=self.ordinary_online.review(kind,scope,e,opaque.snapshot)
            if type(saved) is not Receipt:return None
            opaque=opaque.outcome
        from mode_capture_online_saved import KINDS,OnlineRetirement
        if kind in KINDS:
            if self.capture_online is None or type(opaque) is not OnlineRetirement:return None
            saved=self.capture_online.review(kind,scope,e,opaque.snapshot)
            if type(saved) is not Receipt:return None
            opaque=opaque.outcome
        if type(opaque) is not OutcomeEnvelope or type(opaque.native_tag) is not bytes:return None
        try:
            if kind=='EXACT_NATIVE_TERMINAL' and e.get('mode')==ORDINARY and e.get('reason')=='NATIVE_PVW_DEFEAT':key=self.keys[0]
            elif kind=='EXACT_NATIVE_CAPTURE_TERMINAL' and e.get('mode')==CAPTURE and e.get('reason')=='NATIVE_CAPTURE' and all(validhex(e[k],64) for k in ('paidBallProofSha','captureCallbackProofSha')):key=self.keys[1]
            elif kind=='EXACT_NATIVE_CAPTURE_FAILED' and e.get('mode')==CAPTURE and e.get('reason')=='NATIVE_CAPTURE_FAILED' and all(validhex(e[k],64) for k in ('paidBallProofSha','actualFailureProofSha','releasedOriginalIdleProof')):key=self.keys[1]
            elif kind=='NATIVE_TERMINAL_SAVE_ABSENCE' and e.get('mode')==ORDINARY and e.get('reason')=='NATIVE_PVW_DEFEAT':key=self.keys[2]
            elif kind=='NATIVE_CAPTURE_SAVE_ABSENCE' and e.get('mode')==CAPTURE and e.get('reason')=='NATIVE_CAPTURE' and all(validhex(e[k],64) for k in ('ownedStorageProof','nativeRestartProof','savedAbsenceProof')):key=self.keys[2]
            elif kind=='NATIVE_CAPTURE_MISSED_RETURN_SAVE_ABSENCE' and e.get('mode')==CAPTURE and e.get('reason')=='NATIVE_CAPTURE_MISSED_RETURN' and all(validhex(e[k],64) for k in ('noOwnedStorageProof','actualNativeRemovalProof','savedAbsenceProof')):key=self.keys[2]
            elif kind=='NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE' and e.get('mode')==CAPTURE and e.get('reason')=='NATIVE_CAPTURE_FAILED' and all(validhex(e[k],64) for k in ('noOwnedStorageProof','actualNativeRemovalProof','savedAbsenceProof')):key=self.keys[2]
            elif (kind in KINDS or kind==ORDINARY_ONLINE) and saved is not None:key=self.keys[2]
            else:return None
            raw=canonical([OUTCOME,kind,scope.fields(),e]);context=_digest([kind,scope.fields(),e])
            if not hmac.compare_digest(hmac.digest(key,raw,'sha256'),opaque.native_tag):return None
            serial=sha256(raw).hexdigest()
            if stock_evidence is not None and self.capture_stock.review(kind,scope,e,stock_evidence) is None:return None
            if saved is not None:
                if saved.context!=context:return None
                serial=_digest(['mode-v2-ordinary-actual-retirement' if kind in ('NATIVE_TERMINAL_SAVE_ABSENCE',ORDINARY_ONLINE) else 'mode-v2-capture-actual-retirement',serial,saved.serial])
            return Receipt(serial,context)
        except (ValueError,TypeError,KeyError,UnicodeError):return None
class ModePopulation(RenewablePopulation):
    _scope_type=CaptureStageScope;_policy_reader=staticmethod(candidate_policy);_policy_digest=POLICY;_namespace=NAME;_schema_version='renewable-mode-capable-v2';_schema_sql=SCHEMA
    def __init__(self,directory,scope,policy_path,authority,*,fresh=False,review=None,outcomes=None):
        require(type(authority) is CaptureModeAuthority,'exact separate mode-capable native authority required')
        self.outcomes=outcomes
        require(outcomes is None or type(outcomes) is ModeOutcomeAuthority and len(set(outcomes.keys+(authority._native,authority._regional,authority._ball)))==6,'independent outcome and original spawn keys required')
        if outcomes is not None and outcomes.ordinary_saved is not None:
            require(len(set(outcomes.keys+outcomes.ordinary_saved.keys+(authority._native,authority._regional,authority._ball)))==8,
                    'ordinary actual saved authority must also be independent of spawn, regional and Ball keys')
        if outcomes is not None and outcomes.capture_saved is not None:
            keys=outcomes.keys+outcomes.capture_saved.keys+(authority._native,authority._regional,authority._ball)+(() if outcomes.ordinary_saved is None else outcomes.ordinary_saved.keys)
            require(len(set(keys))==len(keys),'capture saved authority must also be independent of spawn, regional and Ball keys')
        if outcomes is not None and outcomes.capture_stock is not None:
            keys=outcomes.keys+outcomes.capture_stock.keys+(authority._native,authority._regional,authority._ball)+(() if outcomes.ordinary_saved is None else outcomes.ordinary_saved.keys)+(() if outcomes.capture_saved is None else outcomes.capture_saved.keys)
            require(len(set(keys))==len(keys),'capture stock authority must also be independent of native spawn, regional and Ball keys')
        require(type(authority) is CaptureModeAuthority,'exact separate mode-capable native authority required')
        if outcomes is not None and outcomes.capture_online is not None:
            keys=outcomes.keys+outcomes.capture_stock.keys+outcomes.capture_saved.keys+outcomes.capture_online.independent_keys+(authority._native,authority._regional,authority._ball)+(() if outcomes.ordinary_saved is None else outcomes.ordinary_saved.keys)
            require(len(set(keys))==len(keys),'online capture keys independent of native spawn')
        if outcomes is not None and outcomes.ordinary_online is not None:
            keys=outcomes.keys+outcomes.ordinary_saved.keys+outcomes.ordinary_online.independent_keys+(authority._native,authority._regional,authority._ball)+(() if outcomes.capture_saved is None else outcomes.capture_saved.keys)+(() if outcomes.capture_stock is None else outcomes.capture_stock.keys)+(() if outcomes.capture_online is None else outcomes.capture_online.independent_keys)
            require(len(set(keys))==len(keys),'independent exact ordinary online authority')
        super().__init__(directory,scope,policy_path,authority,fresh=fresh,review=review)
    def _receipt(self,kind,fields,opaque):
        from mode_capture_online_saved import KINDS
        from mode_ordinary_online_saved import KIND as ORDINARY_ONLINE
        if kind!=ORDINARY_ONLINE and kind not in KINDS and kind not in ('EXACT_NATIVE_TERMINAL','NATIVE_TERMINAL_SAVE_ABSENCE','EXACT_NATIVE_CAPTURE_TERMINAL','NATIVE_CAPTURE_SAVE_ABSENCE','EXACT_NATIVE_CAPTURE_FAILED','NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE','EXACT_NATIVE_CAPTURE_MISSED_RETURN','NATIVE_CAPTURE_MISSED_RETURN_SAVE_ABSENCE'):return super()._receipt(kind,fields,opaque)
        require(self.outcomes is not None,'separate outcome authority unavailable')
        r=self.outcomes.review(kind,self.scope,fields,opaque);require(type(r) is Receipt and r.context==_digest([kind,self.scope_fields,dict(fields)]),'independent exact outcome refused');return r
    def _persist_stock_join(self,tx,kind,fields,opaque,ack):
        if self.outcomes.capture_stock is None:return # historical synthetic shape authority; OFF source worker refuses it
        from mode_capture_stock_join import CaptureStockOutcome,StockJoin
        require(type(opaque) is CaptureStockOutcome,'actual paid stock native outcome required')
        joined=self.outcomes.capture_stock.review(kind,self.scope,fields,opaque.evidence)
        require(type(joined) is StockJoin and joined.evidence==canonical(opaque.evidence),'actual exact paid stock settlement disappeared')
        self._exact_callback_custody(tx,fields,opaque.evidence)
        try:
            tx.execute('INSERT INTO capture_terminal_stock VALUES(?,?,?,?,?,?,?,?,?)',(fields['slot'],fields['generation'],ack.serial,joined.receipt,joined.native_file,joined.projectile,joined.paid_reservation,joined.evidence,canonical(joined.fields()).decode()))
        except sqlite3.IntegrityError as ex:raise Conflict('paid stock throw/projectile/file already settled in population terminal') from ex
    def _exact_callback_custody(self,tx,fields,actual):
        p=tx.execute('SELECT serial,ball_payload FROM capture_preparations WHERE slot=? AND generation=?',(fields['slot'],fields['generation'])).fetchone()
        b=tx.execute('SELECT serial FROM capture_bound WHERE slot=? AND generation=?',(fields['slot'],fields['generation'])).fetchone()
        require(p is not None and b is not None and actual.get('witness')==_digest([self.scope_fields,p['serial'],b['serial'],json.loads(p['ball_payload'])['paidBallProofSha']]),'actual opaque callback lacks exact durable P/B custody witness')
    def _require_retained_stock(self,tx,g):
        if self.outcomes.capture_stock is None:return
        row=tx.execute('SELECT * FROM capture_terminal_stock WHERE slot=? AND generation=?',(g['slot'],g['generation'])).fetchone()
        require(row is not None and row['terminal_serial']==g['terminal_serial'],'capture terminal durable stock join missing')
        from mode_capture_stock_join import StockJoin
        fields=json.loads(g['terminal_context']);actual=json.loads(row['evidence']);self._exact_callback_custody(tx,fields,actual)
        if g['terminal_kind']=='NATIVE_CAPTURE_MISSED_RETURN':
            from mode_capture_missed_return import review,MissOutcome,MissJoin
            q=json.loads(row['join_fields']);joined=review(self.outcomes.capture_stock,self.scope,MissOutcome(actual,bytes.fromhex(q['missTag'])))
            expected_type=MissJoin
        else:
            kind='EXACT_NATIVE_CAPTURE_TERMINAL' if g['terminal_kind']=='NATIVE_CAPTURE' else 'EXACT_NATIVE_CAPTURE_FAILED'
            joined=self.outcomes.capture_stock.review(kind,self.scope,fields,actual);expected_type=StockJoin
        require(type(joined) is expected_type and joined.evidence==row['evidence'] and joined.receipt==row['stock_receipt'] and joined.native_file==row['native_file'] and joined.projectile==row['projectile'] and joined.paid_reservation==row['paid_reservation'] and canonical(joined.fields()).decode()==row['join_fields'],'retained actual durable paid stock join changed')
    def _context(self,r,now,**extra):
        return super()._context(r,now,mode=r['mode'],capture_actor=r['capture_actor'],capture_session=r['capture_session'],ball_reservation=r['ball_reservation'],**extra)
    def reserve_spawn(self,slot,entity,pokemon,now,day,planned,opaque,*,processing_now=None):
        return self._reserve_mode(ORDINARY,slot,entity,pokemon,now,day,planned,opaque,None,None,None,processing_now)
    def reserve_capture(self,slot,entity,pokemon,actor,session,ball_reservation,now,day,planned,opaque,*,processing_now=None):
        return self._reserve_mode(CAPTURE,slot,entity,pokemon,now,day,planned,opaque,_uuid(actor),_uuid(session),_uuid(ball_reservation),processing_now)
    def _reserve_mode(self,mode,slot,entity,pokemon,now,day,planned,opaque,actor,session,ball,processing_now):
        e,p=_uuid(entity),_uuid(pokemon);_tick(now);_tick(planned)
        require(6<=planned-now<=24,'exact native add preparation window')
        process=self._receipt_processing(now,processing_now,eligible=True);require(process<planned,'late mode prepare')
        with self._tx() as tx:
            self._receipt_clock(tx,now,process,processing_now is not None);r=self._slot(tx,slot);spec=self.policy[slot]
            require(r['state'] in ('EMPTY','COOLDOWN') and now>=r['due'] and spec.allowed(day),'same physical slot occupied/cooling')
            generation=r['generation']+1
            require(generation<1<<62 and (mode==ORDINARY or len({e,p,actor,session,ball})==5),'wrong exact mode identity')
            fields=dict(slot=slot,generation=generation,entity=e,pokemon=p,now=now,day=day,planned=planned,species=spec.species,realm=spec.realm,level=spec.level,region=spec.region,witness=spec.witness,mode=mode,capture_actor=actor,capture_session=session,ball_reservation=ball)
            k='SAFE_NATIVE_CAPTURE_PREPARE' if mode==CAPTURE else 'SAFE_NATIVE_SPAWN_PREPARE'
            ack=self._receipt(k,fields,opaque);self._spend(tx,ack,k)
            try:
                if actor is not None:require(tx.execute('SELECT 1 FROM aliases WHERE alias IN (?,?,?)',(actor,session,ball)).fetchone() is None,'capture owner/ball aliases another native specimen')
                require(tx.execute("SELECT 1 FROM slots WHERE state IN ('PENDING','BOUND','TERMINAL','FENCED') AND (capture_actor IN (?,?) OR capture_session IN (?,?) OR actor IN (?,?) OR session IN (?,?))",(e,p,e,p,e,p,e,p)).fetchone() is None,'native specimen aliases current player/session')
                tx.execute("""INSERT INTO generations(slot,generation,entity,pokemon,planned_tick,mode,capture_actor,capture_session,ball_reservation,phase)
                  VALUES(?,?,?,?,?,?,?,?,?,'PENDING')""",(slot,generation,e,p,planned,mode,actor,session,ball))
                tx.executemany('INSERT INTO aliases VALUES(?,?,?)',[(alias,slot,generation) for alias in sorted({e,p})])
                # Same immutable mode ledger, retain the actual signed envelope in
                # existing P/B tables for both modes. Their historical names
                # stay unchanged. Empty blob, not a fabricated paid Ball, is
                # the exact ordinary no-Ball representation.
                tx.execute('INSERT INTO capture_preparations VALUES(?,?,?,?,?,?,?,?,?)',(slot,generation,ack.serial,canonical(fields).decode(),opaque.regional,opaque.regional_tag,opaque.ball if mode==CAPTURE else b'',opaque.ball_tag if mode==CAPTURE else b'',opaque.native_tag))
                tx.execute("""UPDATE slots SET generation=?,state='PENDING',entity=?,pokemon=?,spawn_tick=?,mode=?,capture_actor=?,capture_session=?,ball_reservation=? WHERE slot=?""",(generation,e,p,planned,mode,actor,session,ball,slot))
            except sqlite3.IntegrityError as ex:raise Conflict('duplicate native UUID/paid ball/capture actor/session') from ex
            return generation
    def _ordinary(self,slot,generation):
        with self._lock:
            self._stable();r=self._slot(self.db,slot)
            require(r['generation']==generation and r['mode']==ORDINARY,'capture-only original cannot enter ordinary PvW')
    def claim_engagement(self,slot,generation,*args,**kw):self._ordinary(slot,generation);return super().claim_engagement(slot,generation,*args,**kw)
    def begin_battle(self,slot,generation,*args,**kw):self._ordinary(slot,generation);return super().begin_battle(slot,generation,*args,**kw)
    def release_engagement(self,slot,generation,*args,**kw):self._ordinary(slot,generation);return super().release_engagement(slot,generation,*args,**kw)
    def bind_spawn(self,slot,generation,entity,pokemon,now,native_tick,opaque,*,processing_now=None):
        _tick(native_tick)
        processing=self._receipt_processing(now,processing_now,eligible=now==native_tick)
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='PENDING' and r['mode'] in (CAPTURE,ORDINARY) and r['spawn_tick']==native_tick and native_tick<=now,'wrong exact mode B')
            fields=self._context(r,now,event_tick=native_tick);ack=self._receipt('EXACT_NATIVE_ADD_AND_LOAD',fields,opaque);self._spend(tx,ack,'EXACT_NATIVE_ADD_AND_LOAD')
            tx.execute("UPDATE generations SET phase='BOUND',insert_serial=? WHERE slot=? AND generation=?",(ack.serial,slot,generation));tx.execute("UPDATE slots SET state='BOUND' WHERE slot=?",(slot,));tx.execute('INSERT INTO capture_bound VALUES(?,?,?,?,?,?)',(slot,generation,ack.serial,ack.context,canonical(fields).decode(),opaque.native_tag))
    def capture_mode_witness(self,slot,generation):
        with self._tx() as tx:
            g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone();r=self._slot(tx,slot)
            require(g is not None and g['mode']==CAPTURE and g['phase'] in ('BOUND','TERMINAL') and r['generation']==generation,'no actual exact capture-only B')
            p=tx.execute('SELECT * FROM capture_preparations WHERE slot=? AND generation=?',(slot,generation)).fetchone();b=tx.execute('SELECT * FROM capture_bound WHERE slot=? AND generation=?',(slot,generation)).fetchone();require(p is not None and b is not None and b['serial']==g['insert_serial'],'missing actual durable P/B')
            pv=json.loads(p['fields']);bv=json.loads(b['fields']);ball=json.loads(p['ball_payload']);o=ModeEnvelope(p['native_tag'],p['region_payload'],p['region_tag'],p['ball_payload'],p['ball_tag']);pr=self.authority.review('SAFE_NATIVE_CAPTURE_PREPARE',self.scope,pv,o);br=self.authority.review('EXACT_NATIVE_ADD_AND_LOAD',self.scope,bv,ModeEnvelope(b['native_tag']))
            require(pr is not None and br is not None and pr.serial==p['serial'] and br.serial==b['serial'] and br.context==b['context'],'retained native P/B signature changed')
            for serial,kind,ctx in ((pr.serial,'SAFE_NATIVE_CAPTURE_PREPARE',pr.context),(br.serial,'EXACT_NATIVE_ADD_AND_LOAD',br.context)):
                stored=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone();require(stored is not None and tuple(stored)==(kind,ctx),'actual P/B proof row missing')
            require(all(pv[k]==g[k] for k in ('entity','pokemon','mode','capture_actor','capture_session','ball_reservation')) and all(bv[k]==pv[k] for k in ('entity','pokemon','mode','capture_actor','capture_session','ball_reservation')),'mode identity drift')
            return {'scope':self.scope_fields,'slot':slot,'generation':generation,'actor':g['capture_actor'],'session':g['capture_session'],'entity':g['entity'],'pokemon':g['pokemon'],'ballReservation':g['ball_reservation'],'paidBallProofSha':ball['paidBallProofSha'],'unitFingerprint':ball['unitFingerprint'],'ballItem':ball['ballItem'],'witness':_digest([self.scope_fields,pr.serial,br.serial,ball['paidBallProofSha']])}
    def record_terminal(self,slot=None,generation=None,*args,**kw):
        require(type(slot) is str and type(generation) is int,'exact ordinary mode generation required');self._ordinary(slot,generation);return super().record_terminal(slot,generation,*args,**kw)
    def confirm_saved_absence(self,slot=None,generation=None,*args,**kw):
        require(type(slot) is str and type(generation) is int,'exact ordinary mode generation required');self._ordinary(slot,generation);return super().confirm_saved_absence(slot,generation,*args,**kw)
    def capture_terminal(self,slot,generation,entity,pokemon,actor,session,ball_reservation,event_tick,now,callback,opaque,*,processing_now=None):
        witness=self.capture_mode_witness(slot,generation);require(validhex(callback,64),'exact genuine paid native capture callback digest')
        require(tuple(witness[k] for k in ('entity','pokemon','actor','session','ballReservation'))==tuple(_uuid(v) for v in (entity,pokemon,actor,session,ball_reservation)),'wrong original exact capture callback')
        processing=self._receipt_processing(now,processing_now,eligible=event_tick==now)
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='BOUND' and r['mode']==CAPTURE and r['spawn_tick']<=event_tick<=now,'not actual bound capture generation')
            fields=self._context(r,now,event_tick=event_tick,reason='NATIVE_CAPTURE',actor=_uuid(actor),session=_uuid(session),paidBallProofSha=witness['paidBallProofSha'],captureCallbackProofSha=callback)
            ack=self._receipt('EXACT_NATIVE_CAPTURE_TERMINAL',fields,opaque);self._spend(tx,ack,'EXACT_NATIVE_CAPTURE_TERMINAL');self._persist_stock_join(tx,'EXACT_NATIVE_CAPTURE_TERMINAL',fields,opaque,ack)
            q=tx.execute("UPDATE generations SET phase='TERMINAL',terminal_serial=?,terminal_kind='NATIVE_CAPTURE',terminal_tick=?,terminal_actor=?,terminal_session=?,terminal_context=? WHERE slot=? AND generation=? AND phase='BOUND' AND terminal_serial IS NULL",(ack.serial,event_tick,_uuid(actor),_uuid(session),canonical(fields).decode(),slot,generation));require(q.rowcount==1,'capture terminal already consumed')
            tx.execute("UPDATE slots SET state='TERMINAL',terminal_kind='NATIVE_CAPTURE',terminal_tick=?,terminal_serial=? WHERE slot=?",(event_tick,ack.serial,slot));return ack.serial
    def confirm_capture_absence(self,slot,generation,entity,pokemon,now,saved_tick,owned_storage,restart,saved_absence,opaque):
        self.capture_mode_witness(slot,generation);require(all(validhex(v,64) for v in (owned_storage,restart,saved_absence)),'distinct owned storage, restart and world absence proofs required')
        with self._tx() as tx:
            self._clock(tx,now);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon);require(r['state']=='TERMINAL' and r['mode']==CAPTURE and r['terminal_kind']=='NATIVE_CAPTURE' and r['terminal_tick']<saved_tick<=now,'not retained actual capture terminal')
            self._require_retained_stock(tx,tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone())
            fields=self._context(r,now,saved_tick=saved_tick,reason='NATIVE_CAPTURE',terminal_serial=r['terminal_serial'],ownedStorageProof=owned_storage,nativeRestartProof=restart,savedAbsenceProof=saved_absence)
            ack=self._receipt('NATIVE_CAPTURE_SAVE_ABSENCE',fields,opaque);self._spend(tx,ack,'NATIVE_CAPTURE_SAVE_ABSENCE');tx.execute('INSERT INTO capture_retirements VALUES(?,?,?,?,?)',(slot,generation,ack.serial,ack.context,canonical(fields).decode()));due=now+self.policy[slot].delay(self.scope,generation);_tick(due)
            tx.execute("UPDATE generations SET phase='RETIRED',retire_serial=?,retire_saved_tick=?,retired_tick=? WHERE slot=? AND generation=?",(ack.serial,saved_tick,now,slot,generation));tx.execute("UPDATE slots SET state='COOLDOWN',due=?,entity=NULL,pokemon=NULL,spawn_tick=NULL,engage=NULL,actor=NULL,session=NULL,battle=NULL,engage_until=NULL,terminal_kind=NULL,terminal_tick=NULL,terminal_serial=NULL WHERE slot=?",(due,slot));return due

    def capture_failed(self,slot,generation,entity,pokemon,actor,session,ball_reservation,event_tick,now,failure,idle,opaque,*,processing_now=None):
        witness=self.capture_mode_witness(slot,generation);require(validhex(failure,64) and validhex(idle,64),'genuine failed native roll and same live released original required')
        require(tuple(witness[k] for k in ('entity','pokemon','actor','session','ballReservation'))==tuple(_uuid(v) for v in (entity,pokemon,actor,session,ball_reservation)),'wrong original failed capture')
        processing=self._receipt_processing(now,processing_now,eligible=event_tick==now)
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='BOUND' and r['mode']==CAPTURE and r['spawn_tick']<=event_tick<=now,'not actual bound failed capture')
            fields=self._context(r,now,event_tick=event_tick,reason='NATIVE_CAPTURE_FAILED',actor=_uuid(actor),session=_uuid(session),paidBallProofSha=witness['paidBallProofSha'],actualFailureProofSha=failure,releasedOriginalIdleProof=idle)
            ack=self._receipt('EXACT_NATIVE_CAPTURE_FAILED',fields,opaque);self._spend(tx,ack,'EXACT_NATIVE_CAPTURE_FAILED');self._persist_stock_join(tx,'EXACT_NATIVE_CAPTURE_FAILED',fields,opaque,ack)
            q=tx.execute("UPDATE generations SET phase='TERMINAL',terminal_serial=?,terminal_kind='NATIVE_CAPTURE_FAILED',terminal_tick=?,terminal_actor=?,terminal_session=?,terminal_context=? WHERE slot=? AND generation=? AND phase='BOUND' AND terminal_serial IS NULL",(ack.serial,event_tick,_uuid(actor),_uuid(session),canonical(fields).decode(),slot,generation));require(q.rowcount==1,'failed capture terminal already consumed')
            tx.execute("UPDATE slots SET state='TERMINAL',terminal_kind='NATIVE_CAPTURE_FAILED',terminal_tick=?,terminal_serial=? WHERE slot=?",(event_tick,ack.serial,slot));return ack.serial
    def capture_missed_return(self,slot,generation,entity,pokemon,actor,session,ball_reservation,event_tick,opaque):
        from mode_capture_missed_return import review,MissJoin,TERMINAL,REASON
        witness=self.capture_mode_witness(slot,generation)
        require(self.outcomes is not None and self.outcomes.capture_stock is not None and tuple(witness[k] for k in ('entity','pokemon','actor','session','ballReservation'))==tuple(_uuid(v) for v in (entity,pokemon,actor,session,ball_reservation)),'wrong original actual missed capture')
        joined=review(self.outcomes.capture_stock,self.scope,opaque);require(type(joined) is MissJoin and opaque.evidence.get('witness')==witness['witness'],'actual independently SETTLED physical missed return and durable P/B custody required')
        with self._tx() as tx:
            processing=max(event_tick,tx.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0])
            self._receipt_clock(tx,event_tick,processing,True);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='BOUND' and r['mode']==CAPTURE and r['spawn_tick']<=event_tick,'not actual bound missed native original')
            fields=self._context(r,event_tick,event_tick=event_tick,reason=REASON,actor=_uuid(actor),session=_uuid(session),paidBallProofSha=witness['paidBallProofSha'],**joined.terminal_fields())
            ack=self._receipt(TERMINAL,fields,opaque);self._spend(tx,ack,TERMINAL)
            tx.execute('INSERT INTO capture_terminal_stock VALUES(?,?,?,?,?,?,?,?,?)',(slot,generation,ack.serial,joined.receipt,joined.native_file,joined.projectile,joined.paid_reservation,joined.evidence,canonical(joined.fields()).decode()))
            q=tx.execute("UPDATE generations SET phase='TERMINAL',terminal_serial=?,terminal_kind=?,terminal_tick=?,terminal_actor=?,terminal_session=?,terminal_context=? WHERE slot=? AND generation=? AND phase='BOUND' AND terminal_serial IS NULL",(ack.serial,REASON,event_tick,_uuid(actor),_uuid(session),canonical(fields).decode(),slot,generation));require(q.rowcount==1,'missed terminal already consumed')
            tx.execute("UPDATE slots SET state='TERMINAL',terminal_kind=?,terminal_tick=?,terminal_serial=? WHERE slot=?",(REASON,event_tick,ack.serial,slot));return ack.serial
    def confirm_missed_capture_absence(self,slot,generation,entity,pokemon,now,saved_tick,no_owned,actual_removal,saved_absence,opaque):
        self.capture_mode_witness(slot,generation);require(all(validhex(v,64) for v in (no_owned,actual_removal,saved_absence)),'actual no owned record, native missed original removal and persisted absence required')
        with self._tx() as tx:
            self._clock(tx,now);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon);require(r['state']=='TERMINAL' and r['mode']==CAPTURE and r['terminal_kind']=='NATIVE_CAPTURE_MISSED_RETURN' and r['terminal_tick']<saved_tick<=now,'not retained actual missed return terminal')
            self._require_retained_stock(tx,tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone())
            fields=self._context(r,now,saved_tick=saved_tick,reason='NATIVE_CAPTURE_MISSED_RETURN',terminal_serial=r['terminal_serial'],noOwnedStorageProof=no_owned,actualNativeRemovalProof=actual_removal,savedAbsenceProof=saved_absence)
            ack=self._receipt('NATIVE_CAPTURE_MISSED_RETURN_SAVE_ABSENCE',fields,opaque);self._spend(tx,ack,'NATIVE_CAPTURE_MISSED_RETURN_SAVE_ABSENCE');tx.execute('INSERT INTO capture_retirements VALUES(?,?,?,?,?)',(slot,generation,ack.serial,ack.context,canonical(fields).decode()));due=now+self.policy[slot].delay(self.scope,generation);_tick(due)
            tx.execute("UPDATE generations SET phase='RETIRED',retire_serial=?,retire_saved_tick=?,retired_tick=? WHERE slot=? AND generation=?",(ack.serial,saved_tick,now,slot,generation));tx.execute("UPDATE slots SET state='COOLDOWN',due=?,entity=NULL,pokemon=NULL,spawn_tick=NULL,engage=NULL,actor=NULL,session=NULL,battle=NULL,engage_until=NULL,terminal_kind=NULL,terminal_tick=NULL,terminal_serial=NULL WHERE slot=?",(due,slot));return due
    def confirm_failed_capture_absence(self,slot,generation,entity,pokemon,now,saved_tick,no_owned,actual_removal,saved_absence,opaque):
        self.capture_mode_witness(slot,generation);require(all(validhex(v,64) for v in (no_owned,actual_removal,saved_absence)),'actual no owned record, native removal and persisted absence required')
        with self._tx() as tx:
            self._clock(tx,now);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon);require(r['state']=='TERMINAL' and r['mode']==CAPTURE and r['terminal_kind']=='NATIVE_CAPTURE_FAILED' and r['terminal_tick']<saved_tick<=now,'not retained actual failed capture terminal')
            self._require_retained_stock(tx,tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone())
            fields=self._context(r,now,saved_tick=saved_tick,reason='NATIVE_CAPTURE_FAILED',terminal_serial=r['terminal_serial'],noOwnedStorageProof=no_owned,actualNativeRemovalProof=actual_removal,savedAbsenceProof=saved_absence)
            ack=self._receipt('NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE',fields,opaque);self._spend(tx,ack,'NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE');tx.execute('INSERT INTO capture_retirements VALUES(?,?,?,?,?)',(slot,generation,ack.serial,ack.context,canonical(fields).decode()));due=now+self.policy[slot].delay(self.scope,generation);_tick(due)
            tx.execute("UPDATE generations SET phase='RETIRED',retire_serial=?,retire_saved_tick=?,retired_tick=? WHERE slot=? AND generation=?",(ack.serial,saved_tick,now,slot,generation));tx.execute("UPDATE slots SET state='COOLDOWN',due=?,entity=NULL,pokemon=NULL,spawn_tick=NULL,engage=NULL,actor=NULL,session=NULL,battle=NULL,engage_until=NULL,terminal_kind=NULL,terminal_tick=NULL,terminal_serial=NULL WHERE slot=?",(due,slot));return due

    def confirm_online_capture_absence(self,slot,generation,entity,pokemon,now,saved_tick,storage,proof,absence,opaque):
        from mode_capture_online_saved import REASONS
        self.capture_mode_witness(slot,generation)
        require(self.outcomes is not None and self.outcomes.capture_online is not None and all(validhex(v,64) for v in (storage,proof,absence)),'exact online capture retirement authority')
        with self._tx() as tx:
            self._clock(tx,now);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='TERMINAL' and r['mode']==CAPTURE and r['terminal_kind'] in REASONS and r['terminal_tick']<saved_tick<=now,'no exact current online terminal')
            self._require_retained_stock(tx,tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone())
            reason=r['terminal_kind'];kind=REASONS[reason];success=reason=='NATIVE_CAPTURE'
            fields=self._context(r,now,saved_tick=saved_tick,reason=reason,terminal_serial=r['terminal_serial'],settlement='ONLINE',savedAbsenceProof=absence,**({'ownedStorageProof':storage,'onlineStoreProof':proof} if success else {'noOwnedStorageProof':storage,'actualNativeRemovalProof':proof}))
            ack=self._receipt(kind,fields,opaque);self._spend(tx,ack,kind);tx.execute('INSERT INTO capture_retirements VALUES(?,?,?,?,?)',(slot,generation,ack.serial,ack.context,canonical(fields).decode()));due=now+self.policy[slot].delay(self.scope,generation);_tick(due)
            tx.execute("UPDATE generations SET phase='RETIRED',retire_serial=?,retire_saved_tick=?,retired_tick=? WHERE slot=? AND generation=?",(ack.serial,saved_tick,now,slot,generation));tx.execute("UPDATE slots SET state='COOLDOWN',due=?,entity=NULL,pokemon=NULL,spawn_tick=NULL,engage=NULL,actor=NULL,session=NULL,battle=NULL,engage_until=NULL,terminal_kind=NULL,terminal_tick=NULL,terminal_serial=NULL WHERE slot=?",(due,slot));return due

    def confirm_online_ordinary_absence(self,slot,generation,entity,pokemon,now,saved_tick,opaque):
        from mode_ordinary_online_saved import KIND
        require(self.outcomes is not None and self.outcomes.ordinary_online is not None,'exact online ordinary authority required');self._ordinary(slot,generation);_tick(saved_tick)
        with self._tx() as tx:
            self._clock(tx,now);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='TERMINAL' and r['mode']==ORDINARY and r['terminal_kind']=='NATIVE_PVW_DEFEAT' and r['terminal_tick']<saved_tick<=now,'only exact ordinary native defeated original')
            fields=self._context(r,now,saved_tick=saved_tick,reason=r['terminal_kind'],terminal_serial=r['terminal_serial'])
            ack=self._receipt(KIND,fields,opaque);self._spend(tx,ack,KIND);due=now+self.policy[slot].delay(self.scope,generation);_tick(due)
            tx.execute("UPDATE generations SET phase='RETIRED',retire_serial=?,retire_saved_tick=?,retired_tick=? WHERE slot=? AND generation=?",(ack.serial,saved_tick,now,slot,generation))
            tx.execute("UPDATE slots SET state='COOLDOWN',due=?,entity=NULL,pokemon=NULL,spawn_tick=NULL,engage=NULL,actor=NULL,session=NULL,battle=NULL,engage_until=NULL,terminal_kind=NULL,terminal_tick=NULL,terminal_serial=NULL WHERE slot=?",(due,slot));return due
