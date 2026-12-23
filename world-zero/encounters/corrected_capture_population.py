"""Corrected Woodland capture-only durable mode lifecycle, default OFF.
Shares exact physical slot/generation and UUID burn with corrected ordinary.
Native stock debit, captured original/failed roll/miss, removal and actual
native flush/store proofs remain distinct; no automatic capture/refund/rearm.
"""
import json,hmac
from uuid import UUID
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_guardian_journal import SelectedJournal
from selected_ordinary_population import sites,POLICY_PIN
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,CAPTURE
APPROVAL='ORIGINS-STAGE33-CORRECTED-CAPTURE-POLICY-V1'
PREPARED='ORIGINS-STAGE33-CORRECTED-CAPTURE-PREPARED-V1'
GEN='ORIGINS-STAGE33-CORRECTED-CAPTURE-GENERATION-V1'
RESERVATION='ORIGINS-STAGE33-CORRECTED-CAPTURE-PAID-RESERVATION-V1'
WITNESS='ORIGINS-STAGE33-CORRECTED-CAPTURE-WITNESS-V1'
INSERTION='ORIGINS-STAGE33-CORRECTED-CAPTURE-INSERTION-PERMIT-V1'
BINDING='ORIGINS-STAGE33-CORRECTED-CAPTURE-SEAT-BINDING-V1'
DEBIT='ORIGINS-STAGE33-CORRECTED-CAPTURE-PAID-NATIVE-DEBIT-V1'
OUTCOME='ORIGINS-STAGE33-CORRECTED-CAPTURE-OUTCOME-V1'
CALLBACK='ORIGINS-STAGE33-CORRECTED-NATIVE-CAPTURE-CALLBACK-V1'
IDLE='ORIGINS-STAGE33-CORRECTED-NATIVE-RELEASED-IDLE-V1'
MISS='ORIGINS-STAGE33-CORRECTED-MISSED-NATIVE-RETURN-PICKUP-V1'
FREMOVE='ORIGINS-STAGE33-CORRECTED-CAPTURE-FAILED-REMOVAL-PERMIT-V1'
MREMOVE='ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-REMOVAL-PERMIT-V1'
FREMOVED='ORIGINS-STAGE33-CORRECTED-CAPTURE-RELEASED-ORIGINAL-REMOVAL-V1'
MREMOVED='ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-ORIGINAL-REMOVAL-V1'
FLUSH='ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SAVE-FLUSH-V1'
STORE='ORIGINS-STAGE33-CORRECTED-CAPTURE-ONLINE-STORE-SAVE-V1'
SAVED='ORIGINS-STAGE33-CORRECTED-CAPTURE-SAVED-RETIREMENT-V1'
PENDING_OWNED='ORIGINS-STAGE33-CORRECTED-CAPTURE-PENDING-OWNED-ROSTER-V1'
SEAT={'scope','slot','generation','actor','session','entity','pokemon','ballReservation','paidBallProofSha','unitFingerprint','ballItem','witness'}
SITE={'species','family','realm','level','region','witness','mode','retentionProofSha'}
BASE={'scope','slot','generation','entity','pokemon','ballReservation','paidBallProofSha','unitFingerprint','ballItem'}|SITE
TERM_EXTRA={'species','family','realm','level','region','populationWitness','projectile','paidDebitProofSha','throwTick','hitTick','eventTick','outcome','location'}
MISS_EXTRA={'species','family','realm','level','region','populationWitness','projectile','returnedItemEntity','paidDebitProofSha','throwTick','dropTick','pickupTick','selected','receivedSlot','beforeInventory','afterInventory','outcome'}
def macstr(t):return t.hex() if type(t)is bytes and len(t)==32 else t
def auth(raw,tag,key,domain):return signed(raw,macstr(tag),key,domain)
def raw_auth(raw,tag,key):
    need(type(raw)is bytes and 0<len(raw)<=32768 and isinstance(macstr(tag),str) and hmac.compare_digest(hmac.digest(key,raw,'sha256').hex(),macstr(tag)),'invalid actual native proof')
    x=json.loads(raw);need(canonical(x)==raw,'wrong canonical native bytes');return x
def wrap(domain,v,key):
    raw=canonical([domain,v]);return raw,hmac.digest(key,raw,'sha256').hex()
def stable(fn,*args):
    a=fn(*args);need(a==fn(*args),'changing independent native source');return a
class CorrectedCapturePopulation:
    def __init__(self,journal,physical,stock,policy_raw,approval,tag,approval_key,keys,now,*,returns=None,explicit=False):
        from corrected_capture_stock import Journal as Stock
        need(explicit is True and type(journal)is SelectedJournal and type(physical)is CorrectedPhysicalModeFence and physical.j is journal and type(stock)is Stock and stock.scope==dict(journal.scope,modeSchema='corrected-woodland-ordinary-and-capture-v1',populationPolicy=POLICY_PIN),'exact corrected capture/physical/stock scope')
        need(set(keys)=={'prepared','generation','witness','debit','outcome','miss','removal','flush','store','saved','permit'} and keys['debit']==stock.keys['debit'],'exact actual native stock/capture debit key')
        independent=[approval_key,journal.deploy_key,*journal.keys.values(),physical._key,*stock.shared.keys.values(),stock.shared._coordinator,*stock.keys.values(),*(v for k,v in keys.items() if k!='debit')]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent corrected capture authorities')
        if returns is not None:
            from corrected_capture_miss_return import Journal as ReturnJournal
            need(type(returns)is ReturnJournal and returns.stock is stock and returns.shared is stock.shared and returns.miss_key==keys['miss'],'exact independently durable corrected return authority')
        self.j,self.physical,self.stock,self.keys=journal,physical,stock,dict(keys);self.scope=stock.scope;self.returns=returns;self.custody=None
        a=auth(approval,tag,approval_key,APPROVAL);self.policy,self.sites=sites(policy_raw,a['policySha'],journal.scope)
        need(set(a)=={'scope','policySha','physicalApproval','stockSource','review','keys','nativeHostSha','issued','expires'} and a['scope']==self.scope and a['physicalApproval']==physical.approvalPin and a['stockSource']==stock.book.identity and a['review']=='explicit-corrected-native-capture-only-no-activation' and a['keys']=={k:digest(v) for k,v in keys.items()} and ticks(a['issued'])<=now<ticks(a['expires']) and hashid(a['nativeHostSha'])!=a['policySha'],'wrong corrected capture approval')
        self.approval=(approval,macstr(tag),digest(approval_key));self.a=a
        journal.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_capture_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_capture_generation(slot TEXT NOT NULL,generation INTEGER NOT NULL,state TEXT NOT NULL,stock_plan BLOB NOT NULL,prepared BLOB NOT NULL,prepared_mac TEXT NOT NULL,insertion INTEGER,bound BLOB,bound_mac TEXT,seat BLOB,seat_mac TEXT,debit BLOB,debit_mac TEXT,terminal BLOB,terminal_mac TEXT,terminal_serial TEXT UNIQUE,terminal_tick INTEGER,reason TEXT,miss BLOB,miss_mac TEXT,removed BLOB,removed_mac TEXT,flush BLOB,flush_mac TEXT,retirement BLOB,retirement_mac TEXT,PRIMARY KEY(slot,generation));
CREATE TABLE IF NOT EXISTS corrected_capture_storage(slot TEXT NOT NULL,generation INTEGER NOT NULL,store TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,PRIMARY KEY(slot,generation,store));
CREATE TABLE IF NOT EXISTS corrected_capture_insertion(slot TEXT NOT NULL,generation INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,PRIMARY KEY(slot,generation));
CREATE TABLE IF NOT EXISTS corrected_capture_return(slot TEXT NOT NULL,generation INTEGER NOT NULL,return_plan BLOB NOT NULL,proof BLOB NOT NULL,PRIMARY KEY(slot,generation));""")
        with journal.txn():
            journal.db.execute('INSERT OR IGNORE INTO corrected_capture_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
    def _gate(self,now):
        self.j._gate(now);need(self.j.db.in_transaction and self.j.db.execute('SELECT raw,mac,pin FROM corrected_capture_policy WHERE id=1').fetchone()==self.approval and self.a['issued']<=ticks(now)<self.a['expires'],'inactive corrected capture source')
    def _row(self,slot,generation):
        row=self.j.db.execute('SELECT state,stock_plan,prepared,prepared_mac,insertion,bound,bound_mac,seat,seat_mac,debit,debit_mac,terminal,terminal_mac,terminal_serial,terminal_tick,reason,miss,miss_mac,removed,removed_mac,flush,flush_mac,retirement,retirement_mac FROM corrected_capture_generation WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        need(row is not None,'unknown corrected capture physical generation')
        p=auth(row[2],row[3],self.keys['prepared'],PREPARED);self._base(p);need((p['slot'],p['generation'])==(slot,generation),'changed corrected prepared identity')
        v=self.physical.assert_locked(CAPTURE,slot,generation,p['entity'],p['pokemon']);need(v['preparedSha']==digest(row[2]),'wrong shared physical capture proof')
        if row[0]!='retired':self.physical.assert_seat_locked(CAPTURE,slot,generation,p['actor'],p['session'])
        if row[5] is not None:
            b=auth(row[5],row[6],self.keys['generation'],GEN);need(b['preparedSha']==digest(row[2]) and v['boundSha']==digest(row[5]),'changed exact capture bound proof')
        return row,p
    def _base(self,v):
        need(v['scope']==self.scope and v['mode']==CAPTURE and v['slot'] in self.sites and type(v['generation'])is int and v['generation']>0 and all(hexid(v[k]) for k in ('entity','pokemon','ballReservation')) and len({v[k] for k in ('entity','pokemon','ballReservation')})==3 and hashid(v['paidBallProofSha']) and hashid(v['unitFingerprint']) and v['ballItem']=='cobblemon:poke_ball','wrong exact corrected capture identity')
        s=self.sites[v['slot']];need(all(v[k]==s[k] for k in ('species','family','realm','level','region','witness')) and v['retentionProofSha']==s['nativeGuardProof'],'wrong exact corrected native physical witness')
        return s
    def _stock_plan(self,row,p):
        from corrected_owner_fence import Plan
        b=json.loads(row[1]);b.pop('schema');plan=Plan(**b);need(plan.valid() and canonical(plan.body())==row[1] and UUID(plan.owner).hex==p['actor'] and UUID(plan.session).hex==p['session'] and UUID(plan.nonce).hex==p['ballReservation'] and plan.intent==p['paidBallProofSha'] and plan.lane=='CAPTURE_STOCK','changed exact paid stock plan');return plan
    def _seat(self,row,p):
        need(row[7] is not None and row[5] is not None,'no exact durable capture seat')
        s=auth(row[7],row[8],self.keys['witness'],WITNESS);need(set(s)==SEAT and all(s[k]==p[k] for k in SEAT-{'witness'}) and s['witness']==self.seat_witness(p,digest(row[2]),digest(row[5])),'wrong exact paid capture seat');return s
    @staticmethod
    def seat_witness(p,prepared,bound):return digest(canonical([BINDING,prepared,bound,p['entity'],p['pokemon'],p['actor'],p['session'],p['ballReservation']]))
    def prepare(self,raw,tag,stock_plan,host,now):
        v=auth(raw,tag,self.keys['prepared'],PREPARED);s=self._base(v)
        need(set(v)==BASE|{'observed','dayTime','actor','session','characterLevel','regionalMilestoneLevel','profileProofSha','authProofSha','regionalProofSha'} and ticks(v['observed'])<=now<=v['observed']+40 and type(v['dayTime'])is int and 0<=v['dayTime']<24000 and s['level']<=v['characterLevel']<=10 and v['regionalMilestoneLevel'] in (0,3,6,10) and v['regionalMilestoneLevel']>=s['regionalMilestoneFloor'] and ((s['dayWindow']=='any')or(s['dayWindow']=='night' and 13000<=v['dayTime']<23000)or(s['dayWindow']=='dusk-night' and 12000<=v['dayTime']<23000)),'wrong actual corrected native actor/site admission')
        need(len({hexid(v[k]) for k in ('entity','pokemon','actor','session','ballReservation')})==5 and all(hashid(v[k]) for k in ('profileProofSha','authProofSha','regionalProofSha')) and stable(host.exact_native_capture_prepare,v,now) is True,'independent actual native admission required')
        rr,rt=self.stock.reservation_wire(stock_plan);paid=auth(rr,rt,self.stock.keys['ball'],RESERVATION)
        need(all(v[k]==paid[k] for k in ('scope','slot','generation','actor','session','ballReservation','paidBallProofSha','unitFingerprint','ballItem')) and paid['observed']<=v['observed']<=now<=paid['expires'],'wrong actual paid stock reservation')
        with self.j.txn():
            self._gate(now)
            if self.custody is not None:
                pending=self.custody.pending_locked(now);need(len(pending)+self.j.db.execute("SELECT COUNT(*) FROM corrected_capture_generation WHERE state<>'retired'").fetchone()[0]<100 and all(x['actor']!=v['actor'] and x['pokemon']!=v['pokemon'] for x in pending),'prior actual captive custody clear still pending')
            for old,old_tag in self.j.db.execute("SELECT prepared,prepared_mac FROM corrected_capture_generation WHERE state<>'retired'"):
                q=auth(old,old_tag,self.keys['prepared'],PREPARED)
                need({v[k] for k in ('actor','session','entity','pokemon','ballReservation')}.isdisjoint({q[k] for k in ('actor','session','entity','pokemon','ballReservation')}),'another unresolved corrected capture seat or native identity alias')
            self.physical.reference_locked((v['actor'],v['session'],v['ballReservation']))
            self.physical.reserve_locked(CAPTURE,v['slot'],v['generation'],v['entity'],v['pokemon'],digest(raw),now)
            self.physical.claim_seat_locked(CAPTURE,v['slot'],v['generation'],v['actor'],v['session'])
            self.j.db.execute("INSERT INTO corrected_capture_generation(slot,generation,state,stock_plan,prepared,prepared_mac) VALUES(?,?,'prepared',?,?,?)",(v['slot'],v['generation'],canonical(stock_plan.body()),raw,macstr(tag)))
        return digest(raw)
    def pending_owned_roster(self,now):
        """Independent durable unresolved target UUID snapshot for native
        owner release/trade/battle fail-closed across host reconnect/restart."""
        with self.j.txn():
            self._gate(now);rows=[]
            for slot,gen in self.j.db.execute("SELECT slot,generation FROM corrected_capture_generation WHERE state<>'retired' ORDER BY slot,generation"):
                r,p=self._row(slot,gen);rows.append(dict(slot=slot,generation=gen,actor=p['actor'],pokemon=p['pokemon'],state=r[0],preparedSha=digest(r[2]),boundSha=None if r[5] is None else digest(r[5])))
            if self.custody is not None:rows.extend(self.custody.pending_locked(now))
            rows.sort(key=lambda r:(r['slot'],r['generation']));need(len(rows)<=100 and len({r['pokemon'] for r in rows})==len(rows) and len({(r['slot'],r['generation']) for r in rows})==len(rows),'ambiguous corrected capture pending custody')
            return wrap(PENDING_OWNED,dict(scope=self.scope,observed=now,expires=now+20,rows=rows),self.keys['witness'])
    def pending_owned(self,pokemon,now):
        hexid(pokemon);raw,tag=self.pending_owned_roster(now);v=auth(raw,tag,self.keys['witness'],PENDING_OWNED)
        return any(r['pokemon']==pokemon for r in v['rows'])
    def prepared_exact(self,slot,generation,prepared_sha,now):
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation)
            if digest(r[2])!=prepared_sha or not p['observed']<=now<=p['observed']+40:return False
            if r[0]=='prepared':return True
            if r[0]!='inserting':return False
            permit=self.j.db.execute('SELECT raw,mac FROM corrected_capture_insertion WHERE slot=? AND generation=?',(slot,generation)).fetchone()
            if permit is None:return False
            v=auth(permit[0],permit[1],self.keys['witness'],INSERTION);return v['preparedSha']==prepared_sha and v['insertTick']==r[4] and v['issuedTick']<=now<=v['insertTick']
    def bound_exact(self,slot,generation,bound_sha,now):
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation)
            return r[0] not in ('prepared','inserting','retired') and r[5] is not None and digest(r[5])==bound_sha
    def seat_wire(self,slot,generation,now):
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation);need(r[0] not in ('prepared','inserting','bound','retired'),'no exact retained native capture seat')
            self._seat(r,p);return r[7],r[8]
    def pending_native_terminals(self,now):
        with self.j.txn():
            self._gate(now);out=[]
            for slot,gen in self.j.db.execute("SELECT slot,generation FROM corrected_capture_generation WHERE state IN ('terminal','removed') ORDER BY slot,generation"):
                r,p=self._row(slot,gen)
                if not (r[0]=='terminal' and r[15]=='NATIVE_CAPTURE' or r[0]=='removed' and r[15] in ('NATIVE_CAPTURE_FAILED','NATIVE_CAPTURE_MISSED_RETURN')):continue
                self._seat(r,p);out.append(dict(slot=slot,generation=gen,entity=p['entity'],pokemon=p['pokemon'],actor=p['actor'],session=p['session'],reservation=p['ballReservation'],terminalSerial=r[13],terminalTick=r[14],reason=r[15]))
            return tuple(out)
    def retired_exact(self,slot,generation,entity,pokemon,now):
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation)
            if r[0]!='retired' or r[22] is None or (p['entity'],p['pokemon'])!=(entity,pokemon):return False
            v=auth(r[22],r[23],self.keys['saved'],SAVED);physical=self.physical.assert_locked(CAPTURE,slot,generation,entity,pokemon)
            return physical['state']=='retired' and physical['retirementSha']==digest(r[22]) and v['terminalSerial']==r[13] and v['readyAt']==physical['readyAt']
    def insertion_permit(self,slot,generation,prepared_sha,planned_tick,host,now):
        """Durably plan an exact future game-thread insertion. No synchronous
        SQLite calls from native game thread, no automatic missed-tick retry."""
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation);plan=self._stock_plan(r,p)
            need(digest(r[2])==prepared_sha and p['observed']<=now<=p['observed']+40,'wrong actual prepared capture')
            old=self.j.db.execute('SELECT raw,mac FROM corrected_capture_insertion WHERE slot=? AND generation=?',(slot,generation)).fetchone()
            if old is not None:
                v=auth(old[0],old[1],self.keys['witness'],INSERTION);need(r[0]=='inserting' and r[4]==v['insertTick']==planned_tick and now<=planned_tick and v['preparedSha']==prepared_sha,'cannot rearm uncertain actual insertion');return old
            need(r[0]=='prepared' and now<ticks(planned_tick)<=min(now+20,p['observed']+40,plan.expires) and stable(host.exact_native_capture_insertion,p,now) is True,'wrong actual future capture insertion')
            v={k:p[k] for k in ('scope','slot','generation','entity','pokemon','actor','session','ballReservation')};v.update(preparedSha=prepared_sha,issuedTick=now,insertTick=planned_tick)
            raw,tag=wrap(INSERTION,v,self.keys['witness']);self.j.db.execute('INSERT INTO corrected_capture_insertion VALUES(?,?,?,?)',(slot,generation,raw,tag));self.j.db.execute("UPDATE corrected_capture_generation SET state='inserting',insertion=? WHERE slot=? AND generation=?",(planned_tick,slot,generation));return raw,tag
    def bound(self,raw,tag,host,now):
        v=auth(raw,tag,self.keys['generation'],GEN);self._base(v)
        need(set(v)==BASE|{'observed','preparedSha','insertedTick','insertionProofSha'} and ticks(v['insertedTick'])<ticks(v['observed'])<=now<=v['observed']+40,'wrong native actual capture bound clock')
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);need(r[0]=='inserting' and r[4]==v['insertedTick'] and digest(r[2])==v['preparedSha'] and all(v[k]==p[k] for k in BASE),'different actual prepared target')
            permit=self.j.db.execute('SELECT raw,mac FROM corrected_capture_insertion WHERE slot=? AND generation=?',(v['slot'],v['generation'])).fetchone();need(permit is not None,'no durable future actual insertion permit')
            ip=auth(permit[0],permit[1],self.keys['witness'],INSERTION);need(ip['preparedSha']==v['preparedSha'] and ip['insertTick']==v['insertedTick'] and all(ip[k]==p[k] for k in ('scope','slot','generation','entity','pokemon','actor','session','ballReservation')),'wrong durable exact future insertion permit')
            expected=digest(canonical(['ORIGINS-CORRECTED-ACTUAL-ENTITY-LOAD-LATER-STOCK-TICK-V1',v['preparedSha'],v['insertedTick'],v['observed'],v['entity'],v['pokemon']]))
            need(v['insertionProofSha']==expected and stable(host.exact_native_capture_bound,p,v,now) is True,'missing actual same native ENTITY_LOAD and later stock association')
            self.physical.activate_locked(CAPTURE,v['slot'],v['generation'],v['entity'],v['pokemon'],v['preparedSha'],digest(raw),now)
            self.j.db.execute("UPDATE corrected_capture_generation SET state='bound',bound=?,bound_mac=? WHERE slot=? AND generation=?",(raw,macstr(tag),v['slot'],v['generation']))
        return digest(raw)
    def bind_seat(self,slot,generation,host,now):
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation);need(r[0]=='bound' and r[5] is not None,'no actual durable bound generation')
            b=auth(r[5],r[6],self.keys['generation'],GEN);plan=self._stock_plan(r,p);w=self.seat_witness(p,digest(r[2]),digest(r[5]))
            need(stable(host.exact_native_capture_bound,p,b,now) is True,'actual retained original missing')
        population=self
        class Binding:
            def exact_corrected_capture_seat(self,sp,binding):
                need(sp==plan and all(binding[k]==p[k] for k in SEAT-{'witness'}) and stable(host.exact_native_capture_bound,p,b,now) is True,'wrong native retained binding')
                return w
        try:seat=self.stock.bind_original(Binding(),plan,p['entity'],p['pokemon'])
        except ValueError:
            stockrow,_=self.stock._row(plan);need(stockrow[5] is not None,'no recoverable exact stock binding');seat=json.loads(stockrow[5])
        need(set(seat)==SEAT and all(seat[k]==p[k] for k in SEAT-{'witness'}) and seat['witness']==w,'wrong actual stock-bound capture seat')
        raw,tag=wrap(WITNESS,seat,self.keys['witness'])
        with self.j.txn():
            self._gate(now);r2,p2=self._row(slot,generation);need(r2==r and p2==p,'changed native bound capture');self.j.db.execute("UPDATE corrected_capture_generation SET state='seated',seat=?,seat_mac=? WHERE slot=? AND generation=?",(raw,tag,slot,generation))
        return raw,tag
    def paid_debit(self,raw,tag,now):
        v=auth(raw,tag,self.keys['debit'],DEBIT)
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);seat=self._seat(r,p)
            if r[9] is not None:need((r[9],r[10])==(raw,macstr(tag)),'different repeated native paid debit');return digest(raw)
            need(r[0]=='seated' and set(v)==SEAT|{'projectile','throwTick','selected','beforeCount','afterCount'} and all(v[k]==seat[k] for k in SEAT) and hexid(v['projectile']) not in {v[k] for k in ('actor','session','entity','pokemon','ballReservation')} and ticks(v['throwTick'])<=now and type(v['selected'])is int and 0<=v['selected']<=8 and type(v['beforeCount'])is int and v['beforeCount']>=1 and v['afterCount']==v['beforeCount']-1,'wrong actual selected native paid debit')
            self.physical.burn_locked(CAPTURE,v['slot'],v['generation'],v['projectile'],'ball')
            self.j.db.execute("UPDATE corrected_capture_generation SET state='debited',debit=?,debit_mac=? WHERE slot=? AND generation=?",(raw,macstr(tag),v['slot'],v['generation']))
        return digest(raw)
    def _paid(self,r,p):
        plan=self._stock_plan(r,p);seat=self._seat(r,p);v=auth(r[9],r[10],self.keys['debit'],DEBIT);paid=self.stock.paid_use(plan)
        need(paid['seat']==seat and paid['paidDebitProofSha']==digest(r[9]) and paid['projectile']==v['projectile'] and paid['throwTick']==v['throwTick'] and hashid(paid['stockReceiptSha']) and hashid(paid['nativeFileSha']),'native stock debit not independently durable/released')
        return v,paid
    def _site_terminal(self,v,p):
        need(all(v[k]==p[k] for k in ('species','family','realm','level','region')) and v['populationWitness']==p['witness'],'foreign native terminal species/site')
    def terminal(self,raw,tag,now):
        x=raw_auth(raw,tag,self.keys['outcome']);need(type(x)is list and len(x)==4 and x[0]==OUTCOME and x[2]==self.scope and x[1] in ('EXACT_NATIVE_CAPTURE_TERMINAL','EXACT_NATIVE_CAPTURE_FAILED'),'wrong native capture/failed terminal domain')
        v=x[3];need(type(v)is dict and set(v)==SEAT|TERM_EXTRA,'wrong actual capture terminal shape')
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);seat=self._seat(r,p);d,paid=self._paid(r,p);self._site_terminal(v,p)
            if r[11] is not None:need((r[11],r[12])==(raw,macstr(tag)),'different repeated native terminal');return digest(raw)
            success=x[1]=='EXACT_NATIVE_CAPTURE_TERMINAL'
            need(r[0]=='debited' and all(v[k]==seat[k] for k in SEAT) and v['projectile']==d['projectile'] and v['paidDebitProofSha']==digest(r[9]) and v['throwTick']==d['throwTick'] and ticks(v['throwTick'])<=ticks(v['hitTick'])<=ticks(v['eventTick'])<=now and ((success and v['outcome']=='CAPTURED' and v['location'] in ('PARTY','PC'))or(not success and v['outcome']=='FAILED_ROLL' and v['location']=='WILD_RELEASED')),'wrong actual callback / paid original')
            reason='NATIVE_CAPTURE' if success else 'NATIVE_CAPTURE_FAILED'
            self.j.db.execute("UPDATE corrected_capture_generation SET state='terminal',terminal=?,terminal_mac=?,terminal_serial=?,terminal_tick=?,reason=? WHERE slot=? AND generation=?",(raw,macstr(tag),digest(raw),v['eventTick'],reason,v['slot'],v['generation']))
        return digest(raw)
    def missed(self,raw,tag,now):
        v=auth(raw,tag,self.keys['miss'],MISS);need(set(v)==SEAT|MISS_EXTRA,'wrong actual missed return shape')
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);seat=self._seat(r,p);d,paid=self._paid(r,p);self._site_terminal(v,p)
            if r[16] is not None:need((r[16],r[17])==(raw,macstr(tag)),'different repeated actual missed return');return digest(raw)
            need(r[0]=='debited' and all(v[k]==seat[k] for k in SEAT) and v['projectile']==d['projectile'] and v['paidDebitProofSha']==digest(r[9]) and v['throwTick']==d['throwTick'] and ticks(v['throwTick'])<=ticks(v['dropTick'])<=ticks(v['pickupTick'])<=now and hexid(v['returnedItemEntity']) not in {v[k] for k in ('actor','session','entity','pokemon','ballReservation','projectile')} and type(v['selected'])is int and 0<=v['selected']<=8 and type(v['receivedSlot'])is int and 0<=v['receivedSlot']<=40 and hashid(v['beforeInventory'])!=hashid(v['afterInventory']) and v['outcome']=='MISSED_NATIVE_RETURN_PICKUP','wrong actual missed physical return')
            self.physical.burn_locked(CAPTURE,v['slot'],v['generation'],v['returnedItemEntity'],'ball')
            self.j.db.execute("UPDATE corrected_capture_generation SET state='missed',miss=?,miss_mac=? WHERE slot=? AND generation=?",(raw,macstr(tag),v['slot'],v['generation']))
        return digest(raw)
    def failure_permit(self,slot,generation,now):
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation);seat=self._seat(r,p);need(r[0]=='terminal' and r[15]=='NATIVE_CAPTURE_FAILED','not actual failed roll')
            x=raw_auth(r[11],r[12],self.keys['outcome']);e=x[3];callback=digest(canonical([CALLBACK,e]));idle=digest(canonical([IDLE,e,'OWNER_ABSENT','PARTY_PC_BACKUP_ABSENT','NATIVE_LOCK_RELEASED']))
            v={k:seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session')};v.update(terminalSerial=r[13],actualFailureProofSha=callback,releasedOriginalIdleProof=idle,observed=now,expires=now+20)
            return wrap(FREMOVE,v,self.keys['permit'])
    def _return_source(self,slot,generation,r,p,return_plan=None):
        need(self.returns is not None and r[16] is not None,'actual corrected return journal unavailable')
        from corrected_owner_fence import Plan
        stored=self.j.db.execute('SELECT return_plan,proof FROM corrected_capture_return WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        if stored is not None:
            b=json.loads(stored[0]);b.pop('schema');prior_return=Plan(**b);need(return_plan is None or return_plan==prior_return,'different actual corrected return plan');return_plan=prior_return
        need(type(return_plan)is Plan and return_plan.valid() and return_plan.lane=='CAPTURE_STOCK' and return_plan.owner==self._stock_plan(r,p).owner and return_plan.nonce!=self._stock_plan(r,p).nonce,'wrong exact actual return plan')
        e=auth(r[16],r[17],self.keys['miss'],MISS)
        ret=self.returns.durable_paid_return(self._stock_plan(r,p),return_plan,r[16],bytes.fromhex(r[17]))
        need(type(ret)is dict and set(ret)=={'missProofSha','returnedItemEntity','returnStockReceiptSha','returnNativeFileSha','returnReservation'} and ret['missProofSha']==digest(r[16]) and ret['returnedItemEntity']==e['returnedItemEntity'] and hashid(ret['returnStockReceiptSha'])!=hashid(ret['returnNativeFileSha']) and str(UUID(ret['returnReservation']))==ret['returnReservation'] and ret['returnReservation']==return_plan.nonce,'no independent actual returned stock credit')
        if stored is not None:need(stored==(canonical(return_plan.body()),canonical(ret)),'changed actual durable return provenance')
        return return_plan,ret,e
    def miss_permit(self,slot,generation,return_plan,now):
        with self.j.txn():
            self._gate(now);r,p=self._row(slot,generation);seat=self._seat(r,p);need(r[0]=='missed' or r[0]=='terminal' and r[15]=='NATIVE_CAPTURE_MISSED_RETURN','not actual native missed return')
        return_plan,ret,e=self._return_source(slot,generation,r,p,return_plan)
        full=dict(e,missProofSha=ret['missProofSha'],returnStockReceiptSha=ret['returnStockReceiptSha'],returnNativeFileSha=ret['returnNativeFileSha'],returnReservation=ret['returnReservation'])
        terminal=canonical([OUTCOME,'EXACT_NATIVE_CAPTURE_MISSED_RETURN',self.scope,full]);serial=digest(terminal)
        with self.j.txn():
            self._gate(now);r2,p2=self._row(slot,generation);need(r2==r and p2==p,'changed actual native missed generation')
            if r[0]=='terminal':need(r[11]==terminal and r[13]==serial and hmac.compare_digest(r[12],hmac.digest(self.keys['permit'],terminal,'sha256').hex()),'changed exact independently verified miss terminal')
            else:
                self.j.db.execute("INSERT INTO corrected_capture_return VALUES(?,?,?,?)",(slot,generation,canonical(return_plan.body()),canonical(ret)))
                self.j.db.execute("UPDATE corrected_capture_generation SET state='terminal',terminal=?,terminal_mac=?,terminal_serial=?,terminal_tick=?,reason='NATIVE_CAPTURE_MISSED_RETURN' WHERE slot=? AND generation=?",(terminal,hmac.digest(self.keys['permit'],terminal,'sha256').hex(),serial,e['pickupTick'],slot,generation))
            v={k:seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session')};v.update(ret,terminalSerial=serial,observed=now,expires=now+20)
            return wrap(MREMOVE,v,self.keys['permit'])
    def removed(self,raw,tag,now):
        v=raw_auth(raw,tag,self.keys['removal']);need(type(v)is dict and set(v)=={'schema','scope','slot','generation','entity','pokemon','actor','session','terminalSerial','observedTick','removed','noOwnedReadbackSha'} and v['schema'] in (FREMOVED,MREMOVED),'wrong actual native original removal')
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);seat=self._seat(r,p)
            if r[18] is not None:need((r[18],r[19])==(raw,macstr(tag)),'different repeated native original removal');return digest(raw)
            need(r[0]=='terminal' and r[15] in ('NATIVE_CAPTURE_FAILED','NATIVE_CAPTURE_MISSED_RETURN') and (v['schema']==FREMOVED)==(r[15]=='NATIVE_CAPTURE_FAILED') and all(v[k]==seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session')) and v['terminalSerial']==r[13] and r[14]<=ticks(v['observedTick'])<=now and v['removed']=='ORIGINAL_DISCARDED' and hashid(v['noOwnedReadbackSha']),'wrong released native original')
            domain="ORIGINS-STAGE33-CORRECTED-CAPTURE-REMOVAL-NATIVE-READBACK-V1" if v["schema"]==FREMOVED else "ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-REMOVAL-NATIVE-READBACK-V1"
            need(v["noOwnedReadbackSha"]==digest(canonical([domain,seat,v["terminalSerial"],v["observedTick"],"PARTY_PC_BACKUP_ABSENT","ORIGINAL_DISCARDED","LOADED_ALIAS_ABSENT"])),"wrong actual native removed/owned absence digest")
            self.j.db.execute("UPDATE corrected_capture_generation SET state='removed',removed=?,removed_mac=? WHERE slot=? AND generation=?",(raw,macstr(tag),v['slot'],v['generation']))
        return digest(raw)
    def storage(self,raw,tag,now):
        v=raw_auth(raw,tag,self.keys['store']);need(type(v)is dict and set(v)=={'schema','scope','slot','generation','entity','pokemon','actor','session','terminalSerial','terminalTick','queuedTick','location','store','presence','serializedPrimarySha'} and v['schema']==STORE,'wrong actual native storage proof')
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);seat=self._seat(r,p);e=raw_auth(r[11],r[12],self.keys['outcome'])[3]
            need(r[0]=='terminal' and r[15]=='NATIVE_CAPTURE' and all(v[k]==seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session')) and v['terminalSerial']==r[13] and v['terminalTick']==r[14] and r[14]<=ticks(v['queuedTick'])<=now and v['location']==e['location'] and v['store'] in ('PARTY','PC') and v['presence']==('PRESENT' if v['store']==v['location'] else 'ABSENT') and hashid(v['serializedPrimarySha']),'wrong actual Party/PC completion')
            self.j.db.execute("INSERT INTO corrected_capture_storage VALUES(?,?,?,?,?) ON CONFLICT(slot,generation,store) DO UPDATE SET raw=excluded.raw,mac=excluded.mac",(v['slot'],v['generation'],v['store'],raw,macstr(tag)))
        return digest(raw)
    def flush(self,raw,tag,now,previous_sha=None):
        v=auth(raw,tag,self.keys['flush'],FLUSH);need(set(v)=={'scope','slot','generation','entity','pokemon','actor','session','ballReservation','terminalSerial','terminalTick','reason','flushTick','boot'},'wrong actual capture flush shape')
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);seat=self._seat(r,p)
            need((r[0]=='terminal' and r[15]=='NATIVE_CAPTURE')or(r[0]=='removed' and r[15] in ('NATIVE_CAPTURE_FAILED','NATIVE_CAPTURE_MISSED_RETURN')),'no native terminal removal')
            need(all(v[k]==seat[k] for k in ('scope','slot','generation','entity','pokemon','actor','session','ballReservation')) and (v['terminalSerial'],v['terminalTick'],v['reason'])==(r[13],r[14],r[15]) and r[14]<ticks(v['flushTick'])<=now and hexid(v['boot']) not in (v['entity'],v['pokemon'],v['actor'],v['session']),'wrong exact actual native flush')
            if r[20] is not None:
                if (r[20],r[21])==(raw,macstr(tag)):return digest(raw)
                previous=auth(r[20],r[21],self.keys['flush'],FLUSH);need(previous_sha==digest(r[20]) and previous['flushTick']<v['flushTick'] and r[22] is None,'actual prior flush replacement requires exact unresolved previous digest')
            self.j.db.execute("UPDATE corrected_capture_generation SET flush=?,flush_mac=? WHERE slot=? AND generation=?",(raw,macstr(tag),v['slot'],v['generation']))
        return digest(raw)
    def retire(self,raw,tag,host,now):
        v=auth(raw,tag,self.keys['saved'],SAVED)
        need(set(v)=={'scope','slot','generation','entity','pokemon','terminalSerial','reason','flushSha','worldExportSha','ownedStorageSha','observed','readyAt','outcome'} and v['scope']==self.scope and ticks(v['observed'])==now and hashid(v['worldExportSha'])!=hashid(v['ownedStorageSha']) and v['outcome']=='EXACT_NATIVE_SAVED_ABSENCE_AND_OWNED_CUSTODY','wrong native saved retirement')
        with self.j.txn():
            self._gate(now);r,p=self._row(v['slot'],v['generation']);need(r[20] is not None and (v['entity'],v['pokemon'],v['terminalSerial'],v['reason'],v['flushSha'])==(p['entity'],p['pokemon'],r[13],r[15],digest(r[20])),'wrong retained native flush/terminal')
            f=auth(r[20],r[21],self.keys['flush'],FLUSH);need(f['flushTick']<=now,'wrong actual native flush tick')
        if r[15]=='NATIVE_CAPTURE_MISSED_RETURN':
            _,ret,e=self._return_source(v['slot'],v['generation'],r,p)
            full=dict(e,missProofSha=ret['missProofSha'],returnStockReceiptSha=ret['returnStockReceiptSha'],returnNativeFileSha=ret['returnNativeFileSha'],returnReservation=ret['returnReservation'])
            expected=canonical([OUTCOME,'EXACT_NATIVE_CAPTURE_MISSED_RETURN',self.scope,full])
            need(r[11]==expected and r[13]==digest(expected) and hmac.compare_digest(r[12],hmac.digest(self.keys['permit'],expected,'sha256').hex()),'changed exact durable returned stock terminal')
        # Actual immutable disk scan is worker-only and never nests SQLite transactions.
        need(stable(host.exact_verified_capture_saved_artifact,v,f,now) is True,'actual Anvil and owner storage immutable readback required')
        with self.j.txn():
            self._gate(now);r2,p2=self._row(v['slot'],v['generation']);need(r2==r and p2==p,'changed retained capture during saved artifact review')
            if r[15]=='NATIVE_CAPTURE':
                stores=self.j.db.execute('SELECT store,raw,mac FROM corrected_capture_storage WHERE slot=? AND generation=?',(v['slot'],v['generation'])).fetchall();need({s[0] for s in stores}=={'PARTY','PC'} and all(raw_auth(s[1],s[2],self.keys['store'])['terminalSerial']==r[13] for s in stores),'missing actual native complete Party/PC storage save')
            else:need(r[18] is not None,'missing actual failed/missed original removal')
            self.physical.retire_locked(CAPTURE,v['slot'],v['generation'],v['entity'],v['pokemon'],digest(raw),v['readyAt'],now)
            self.physical.release_seat_locked(CAPTURE,v['slot'],v['generation'],p['actor'],p['session'])
            self.j.db.execute("UPDATE corrected_capture_generation SET state='retired',retirement=?,retirement_mac=? WHERE slot=? AND generation=?",(raw,macstr(tag),v['slot'],v['generation']))
            if r[15]=='NATIVE_CAPTURE' and self.custody is not None:self.custody.register_locked(v['slot'],v['generation'],raw,now)
        return digest(raw)
