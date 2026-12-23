"""Concrete private source reader for corrected capture stock transactions.
No native game, no stage signer, no player inventory mutation; all authority
comes from actual signed current profile/snapshot, native event/receipt files
and exact previously retained SQLite rows. Explicitly instantiated only.
"""
import json,hmac,os,stat,re
from pathlib import Path
from uuid import UUID,uuid5
from corrected_capture_population import *
from corrected_capture_snapshot_source import Spool as Snapshots
from corrected_capture_actor_gate import ORIGIN,EARNED,DOMAIN as GATE,canonical_realm
from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact,STAGE
from corrected_capture_worker import DOMAIN as EVENT_FILE
from corrected_capture_request_journal import REQUEST
from corrected_capture_return_offer import DROP
import corrected_capture_stock as stock
from corrected_capture_miss_return import project as return_project,intent as return_intent,SAVE as RETURN_SAVE
from corrected_owner_fence import DOMAIN as COMMON,Plan,Settlement
PROFILE_FILE='ORIGINS-STAGE33-CORRECTED-CAPTURE-PROFILE-FILE-V1'
STOCK_FILE='ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-PROOF-FILE-V1'
STAGE_FILE='ORIGINS-STAGE33-CORRECTED-CAPTURE-STAGE-FILE-V1'
EXPIRY='ORIGINS-STAGE33-CORRECTED-CAPTURE-RETURN-NO-DISPATCH-V1'
EXPIRY_FILE='ORIGINS-STAGE33-CORRECTED-CAPTURE-RETURN-NO-DISPATCH-FILE-V1'

class PrivateRoot:
    def __init__(self,path):
        need(type(path)is type(Path()) and path.is_absolute() and path.resolve(strict=True)==path,'actual canonical private path')
        self.path=path;st=path.stat()
        need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.geteuid(),'actual private transport root')
        self.pin=(st.st_dev,st.st_ino)
    def current(self):
        s=self.path.stat()
        need(self.path.resolve(strict=True)==self.path and (s.st_dev,s.st_ino)==self.pin and stat.S_ISDIR(s.st_mode) and stat.S_IMODE(s.st_mode)==0o700 and s.st_uid==os.geteuid(),'changed private source root')
    def file(self,name,max_bytes):
        need(type(name)is str and re.fullmatch(r'[0-9a-z.-]+',name) and name not in ('.','..') and type(max_bytes)is int and 1<=max_bytes<=66000,'bounded exact native filename')
        self.current();path=self.path/name;fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_uid==os.geteuid() and stat.S_IMODE(before.st_mode)==0o600 and 1<=before.st_size<=max_bytes,'wrong private native source file')
            with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(max_bytes+1)
            after=os.fstat(fd);visible=path.stat(follow_symlinks=False)
            ident=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink,s.st_uid)
            need(len(raw)==before.st_size and ident(before)==ident(after)==ident(visible),'changing actual source file')
        finally:os.close(fd)
        self.current();return raw
    def wire(self,name,domain,fields,limit):
        raw=self.file(name,limit);a=json.loads(raw)
        need(type(a)is list and len(a)==2 and a[0]==domain and type(a[1])is dict and set(a[1])==fields and canonical(a)==raw,'wrong exact private source envelope')
        v=a[1];body=bytes.fromhex(v['raw']);tag=bytes.fromhex(v['tag'])
        need(0<len(body)<=32768 and len(tag)==32 and body.hex()==v['raw'] and tag.hex()==v['tag'],'wrong exact native wire hex')
        return v,body,tag

class Host:
    def __init__(self,pop,snapshots,artifact,profiles,events,stock_proofs,stage,live,boot,*,explicit=False):
        need(explicit is True and type(pop)is CorrectedCapturePopulation and type(snapshots)is Snapshots and snapshots.authority.actor.pop is pop and type(artifact)is CorrectedCaptureSavedArtifact and artifact.pop is pop,'explicit private actual corrected capture worker source')
        need(type(live)is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and live.is_dir(),'actual installed native world root')
        self.pop,self.snapshots,self.artifact,self.live,self.boot=pop,snapshots,artifact,live,hexid(boot)
        self.profiles,self.events,self.proofs,self.stage=map(PrivateRoot,(profiles,events,stock_proofs,stage))
        paths=[x.path for x in (self.profiles,self.events,self.proofs,self.stage)]+[self.snapshots.root,live]
        need(len(set(paths))==len(paths) and all(not (a in b.parents or b in a.parents) for i,a in enumerate(paths) for b in paths[i+1:]),'independent native/profile/stage/save roots')
        self.live_pin=(live.stat().st_dev,live.stat().st_ino);self._now=None;self.expiry=None;self.expiry_key=None;self.clock_key=None;self.clock_root=None;self.procurement=None
    def stage_wire(self):
        _,raw,tag=self.stage.wire('current.stage',STAGE_FILE,{'raw','tag'},66000)
        return raw,tag
    def current_capture_worker_stage(self,v,now):
        raw,tag=self.stage_wire();a=auth(raw,tag,self.artifact.stage_key,STAGE)
        st=self.live.stat();need(self.live.resolve(strict=True)==self.live and (st.st_dev,st.st_ino)==self.live_pin and st.st_uid==os.geteuid(),'changed installed native world')
        need(a==v and a['scope']==self.pop.scope and a['boot']==self.boot and a['policySha']==self.pop.a['policySha'] and a['rootPathSha']==digest(str(self.live).encode()) and (a['rootDevice'],a['rootInode'])==(str(st.st_dev),str(st.st_ino)) and hashid(a['nativeInstallationProofSha'])!=a['rootPathSha'] and ticks(a['issuedTick'])<=ticks(now)<=ticks(a['expiresTick'])<=a['issuedTick']+1200 and (self._now is None or self._now<=now),'changed or expired independently signed native stage')
        self._now=now;return True
    def _tick(self):
        need(self._now is not None,'current independently signed stage required')
        raw,tag=self.stage_wire();self.current_capture_worker_stage(auth(raw,tag,self.artifact.stage_key,STAGE),self._now);return self._now
    def _profile(self,owner,now):
        need(str(UUID(owner))==owner,'canonical exact profile owner')
        v,raw,tag=self.profiles.wire(owner+'.profile',PROFILE_FILE,{'kind','raw','tag'},66000)
        kind=v['kind'];a=self.snapshots.authority.actor
        need(kind in ('origin','earned'),'actual native origin/earned profile kind')
        p=auth(raw,tag,a.origin_key if kind=='origin' else a.earned_key,ORIGIN if kind=='origin' else EARNED)
        need(p['scope']==self.pop.j.scope and p['actor']==UUID(owner).hex and canonical_realm(kind,p['realm']) is not None and ticks(p['observed'])<=now<=p['observed']+20,'foreign or stale authenticated native profile')
        return raw,tag,kind,p
    def current_native_profile_wires(self,now):
        need(self._tick()==now,'exact current stage tick');self.profiles.current()
        names=sorted(p.name for p in self.profiles.path.iterdir() if p.name.endswith('.profile'))
        need(len(names)<=4096,'unbounded actual native profile roster')
        out=[]
        for n in names:
            if not re.fullmatch('[0-9a-f-]{36}\\.profile',n):continue
            try:raw,tag,kind,p=self._profile(n[:-8],now);out.append((raw,tag,kind))
            except (ValueError,TypeError,KeyError,OSError):continue
            need(len(out)<=100,'too many live authenticated native profiles')
        return tuple(out)
    def _evidence(self,owner,now=None):
        if now is None:now=self._tick()
        else:need(now==self._tick(),'exact current worker tick')
        raw,tag,kind,p=self._profile(owner,now);e=self.snapshots.read(owner,now)
        need(e.session==str(UUID(hex=p['session'])) and e.profile_sha==p['nativeProfileSha'],'native snapshot and present session/profile diverged')
        return e
    def snapshot(self,owner):return self._evidence(owner).snapshot
    def _gate(self,v,now):
        e=self._evidence(str(UUID(hex=v['actor'])),now);g=auth(e.gate_raw,e.gate_tag,self.snapshots.authority.actor.gate_key,GATE)
        for k in ('actor','session','characterLevel','regionalMilestoneLevel','profileProofSha','authProofSha','regionalProofSha'):need(g[k]==v[k],'actual independent native regional admission changed')
        return g
    def _event(self,kind,domain,v,key):
        raw=canonical([domain,v]);serial=digest(raw)
        e,r,t=self.events.wire(serial+'.receipt',EVENT_FILE,{'kind','serial','raw','tag'},8192)
        need(e['kind']==kind and e['serial']==serial and r==raw and auth(r,t,key,domain)==v,'wrong immutable actual native callback')
        return r,t
    def current_capture_request(self,v,now):
        need(self._tick()==now,'wrong native request tick');self._event('REQUEST',REQUEST,v,self.pop.requests.key);g=self._gate(v,now)
        e=self._evidence(str(UUID(hex=v['actor'])),now);c=e.snapshot.cells[v['selected']]
        need(g['realm']==self.pop.sites[v['slot']]['realm']==e.snapshot.realm and e.phase=='UNLOCKED' and e.selected==v['selected'] and e.snapshot.level==v['characterLevel'] and c is not None and c.plain_stock and c.item==stock.BALL and c.digest==self.pop.stock.units[stock.BALL] and c.count==v['ballCount'],'actual current plain selected stock changed')
        return True
    def fresh_corrected_stock(self,s,source):
        e=self._evidence(s.owner)
        return source==self.pop.stock.book.identity and e.phase=='UNLOCKED' and e.snapshot==s and s.revision==0 and s.last_nonce is None and s.credits==(0,0,0,0)
    def exact_native_capture_prepare(self,v,now):
        self._event('PREPARED',PREPARED,v,self.pop.keys['prepared']);g=self._gate(v,now)
        e=self._evidence(str(UUID(hex=v['actor'])),now);p=e.plan
        return g['realm']==v['realm']==e.snapshot.realm and e.phase=='RESERVED' and p is not None and UUID(p.nonce).hex==v['ballReservation'] and p.intent==v['paidBallProofSha']
    def exact_native_capture_insertion(self,v,now):return self.exact_native_capture_prepare(v,now)
    def exact_native_capture_bound(self,p,v,now):
        self._event('BOUND',GEN,v,self.pop.keys['generation']);need(self.exact_native_capture_prepare(p,now),'native prepared capture gate lost')
        return all(v[k]==p[k] for k in BASE)
    def exact_corrected_stock_reserved(self,p,now):
        e=self._evidence(p.owner,now);return e.phase=='RESERVED' and e.plan==p
    def exact_corrected_stock_started(self,p,o):
        e=self._evidence(p.owner);return e.phase=='STARTED' and e.plan==p and e.snapshot==o.before and e.selected==o.selected
    def _request(self,p,o,raw=None):
        need(o.action=='ball_throw' and o.target is not None and stock.intent(self.pop.stock.book,o)==p.intent and p.owner==o.before.owner and p.nonce==o.after.last_nonce and p.observed==o.observed,'wrong actual capture stock plan')
        if raw is None:
            _,raw,tag=self.events.wire(o.source+'.receipt',EVENT_FILE,{'kind','serial','raw','tag'},8192)
        a=json.loads(raw);need(type(a)is list and len(a)==2 and a[0]==REQUEST and digest(raw)==o.source,'wrong signed capture source')
        v=a[1];r,t=self._event('REQUEST',REQUEST,v,self.pop.requests.key)
        need(r==raw and v['actor']==UUID(p.owner).hex and v['session']==UUID(p.session).hex and v['request']==UUID(p.nonce).hex and v['observed']==o.observed and v['selected']==o.selected and (o.target.slot,o.target.generation,o.target.unitFingerprint)==(v['slot'],v['generation'],v['unitFingerprint']) and self.current_capture_request(v,self._tick()) and self.snapshot(p.owner)==o.before and stock.order(self.pop.stock.book,o.before,p.nonce,'ball_throw',o.source,o.selected,o.observed,o.target,self.pop.stock.units)==o,'exact actual requested stock source changed')
    def exact_corrected_nursery_hit(self,hit,node,s):
        return self.procurement is not None and self.procurement.exact_hit(hit,node,s)
    def exact_corrected_stock_preflight(self,p,o,source):
        need(source==self.pop.stock.book.identity,'wrong exact stock book')
        if o.action!='ball_throw':return self.procurement is not None and self.procurement.preflight(p,o)
        self._request(p,o);return True
    def authorize_capture_stock_plan(self,p,o,raw):
        self.pop.stock.shared._scope(p);self._request(p,o,raw)
        return hmac.digest(self.pop.stock.shared.keys['CAPTURE_STOCK'],COMMON+b'PLAN\0'+canonical(p.body()),'sha256')
    def _save(self,p,returned):
        n=digest(('origins-corrected-stock-proof/'+p.nonce).encode('ascii'))
        w,raw,tag=self.proofs.wire(n+'.receipt',STOCK_FILE,{'returned','raw','tag'},8192)
        need(type(w['returned'])is bool and w['returned']==returned,'foreign native return/stock save kind')
        key=self.pop.returns.save_key if returned else self.pop.stock.keys['native'];v=auth(raw,tag,key,RETURN_SAVE if returned else stock.NATIVE)
        need(v['scope']==self.pop.scope and v['source']==self.pop.stock.book.identity and v['plan']==p.body() and hashid(v['nativeFileSha']),'wrong actual same-file stock receipt')
        return raw,tag,v
    def actual_corrected_stock_receipt(self,p,o):
        raw,tag,_=self._save(p,False);return raw,tag
    def _same_file(self,p,o,file,returned):
        raw,tag,v=self._save(p,returned);e=self._evidence(p.owner)
        return e.phase=='CLAIMED' and e.plan==p and e.snapshot==o.after and file==v['nativeFileSha'] and e.tick>=v['tick']
    def exact_corrected_stock_same_file(self,p,o,file):return self._same_file(p,o,file,False)
    def independently_durable_lane_commit(self,s):
        need(type(s)is Settlement and s.plan.lane=='CAPTURE_STOCK','only exact capture stock lane settlement')
        try:return self.pop.stock.durable(s.plan)==s
        except ValueError:
            return self.pop.returns is not None and self.pop.returns.durable(s.plan)==s
    def authorize_capture_stock_settlement(self,s):
        need(self.pop.stock.durable(s.plan)==s,'exact durable native stock save missing')
        return hmac.digest(self.pop.stock.shared.keys['CAPTURE_STOCK'],COMMON+b'SETTLE\0'+canonical(s.body()),'sha256')
    def current_native_return_drop(self,v,now):
        self._event('DROP_OFFER',DROP,v,self.pop.return_offers.key);e=self._evidence(str(UUID(hex=v['actor'])),now)
        need(e.session==str(UUID(hex=v['session'])) and e.phase=='UNLOCKED' and e.selected==v['selected'] and e.snapshot.realm==v['realm'],'actual native return drop owner state changed');return True
    def _return_source(self,p,o,raw=None,preflight=False):
        q=o.request
        if raw is None:
            row=self.pop.j.db.execute('SELECT raw,mac FROM corrected_capture_drop_offer WHERE slot=? AND generation=?',(o.seat['slot'],o.seat['generation'])).fetchall()
            matches=[]
            for r,t in row:
                v=auth(r,t,self.pop.return_offers.key,DROP)
                if v['observed']==q.observed and v['returnedItemEntity']==q.returnedItemEntity:matches.append(r)
            need(len(matches)==1,'exact native return drop source unavailable');raw=matches[0]
        v=json.loads(raw)[1];r,t=self._event('DROP_OFFER',DROP,v,self.pop.return_offers.key)
        need(raw==r and p.owner==o.before.owner and p.session==str(UUID(hex=v['session'])) and p.observed==q.observed and p.nonce==o.after.last_nonce and all(v[k]==o.seat[k] for k in SEAT) and (v['returnedItemEntity'],v['projectile'],v['dropTick'],v['observed'],v['selected'],v['receivedSlot'],v['modeBefore'],v['modeAfter'],v['populationWitness'],v['species'],v['family'],v['realm'],v['level'],v['region'])==(q.returnedItemEntity,q.projectile,q.dropTick,q.observed,q.selected,q.receivedSlot,q.modeBefore,q.modeAfter,q.populationWitness,q.species,q.family,q.realm,q.level,q.region) and return_intent(self.pop.stock,o)==p.intent,'wrong exact native returned item plan')
        prior_raw=self.pop.stock.db.execute('SELECT plan FROM orders WHERE nonce=?',(q.priorThrow,)).fetchone();need(prior_raw is not None,'exact durable original paid throw missing')
        from corrected_capture_miss_return import plan_doc
        prior=plan_doc(prior_raw[0]);paid=self.pop.stock.paid_use(prior);need(p.owner==prior.owner and p.session==prior.session and return_project(self.pop.stock,q,p,o.before,paid)==o,'changed independent native return projection')
        e=self._evidence(p.owner)
        need(e.snapshot==o.before and e.selected==q.selected and e.session==p.session and (e.phase=='UNLOCKED' if preflight else e.phase in ('UNLOCKED','STARTED')),'native return preflight changed')
        if preflight:need(self.current_native_return_drop(v,self._tick()),'actual native drop lost')
    def authorize_capture_return_plan(self,p,o,raw):
        self.pop.stock.shared._scope(p);self._return_source(p,o,raw,preflight=True)
        return hmac.digest(self.pop.stock.shared.keys['CAPTURE_STOCK'],COMMON+b'PLAN\0'+canonical(p.body()),'sha256')
    def exact_corrected_miss_projected(self,p,o):self._return_source(p,o);return True
    def exact_corrected_miss_pickup_started(self,p,o):
        e=self._evidence(p.owner);return e.phase=='STARTED' and e.plan==p and e.snapshot==o.before and e.selected==o.request.selected
    def actual_corrected_return_save(self,p,o):
        raw,tag,_=self._save(p,True);return raw,tag
    def exact_corrected_return_same_file(self,p,o,file):return self._same_file(p,o,file,True)
    def authorize_capture_return_settlement(self,s):
        need(self.pop.returns is not None and self.pop.returns.durable(s.plan)==s,'exact durable native return save missing')
        return hmac.digest(self.pop.stock.shared.keys['CAPTURE_STOCK'],COMMON+b'SETTLE\0'+canonical(s.body()),'sha256')
    # Common coordinator may delegate these exact capture lane functions to
    # this source. Other lanes remain independently supplied, not accepted.
    def current_authenticated(self,p,now):
        if p.lane!='CAPTURE_STOCK':return False
        e=self._evidence(p.owner,now);return e.session==p.session and (e.plan is None or e.plan==p)
    def exclusive_native_freeze(self,p,now):return p.lane=='CAPTURE_STOCK' and self.exact_corrected_stock_reserved(p,now)
    def bind_return_expiry(self,root,key,*,explicit=False):
        need(explicit is True and self.expiry is None and self.pop.returns is not None,'explicit actual native return expiry source')
        a=self.snapshots.authority;p=self.pop
        keys=[a.key,a.actor.origin_key,a.actor.earned_key,a.actor.gate_key,*p.keys.values(),*p.j.keys.values(),p.j.deploy_key,p.physical._key,*p.stock.keys.values(),*p.stock.shared.keys.values(),p.stock.shared._coordinator,self.artifact.stage_key,self.artifact.export_key,p.returns.pre_key,p.returns.save_key,self.clock_key]
        need(type(key)is bytes and len(key)==32 and any(key) and key not in keys,'dedicated actual native return no-dispatch key')
        x=PrivateRoot(root);paths=(self.live,self.profiles.path,self.events.path,self.proofs.path,self.stage.path,self.snapshots.root)+(() if self.clock_root is None else (self.clock_root,))
        need(all(x.path!=v and x.path not in v.parents and v not in x.path.parents for v in paths),'separate actual expiry root')
        self.expiry,self.expiry_key=x,key
    def exact_procurement_expiry(self,p,raw,tag):
        try:return self.procurement is not None and self.procurement.expiry_proof(p,self._tick())==(raw,tag)
        except (ValueError,KeyError,TypeError,OSError):return False
    def no_native_dispatch(self,p):
        if self.procurement is not None and self.procurement.no_native_dispatch(p):return True
        # Only an exact actual retained RESERVED return operation can expire.
        # Missing snapshot, disconnected actor or missing entity are not proof.
        try:
            if self.expiry is None or p.lane!='CAPTURE_STOCK' or self.pop.returns is None:return False
            now=self._tick();row,o,prior=self.pop.returns.row(p);held=self.pop.stock.shared.outstanding(p.owner)
            need(row[0]=='PREPARED' and all(v is None for v in row[6:]) and held is not None and held[:2]==(p,'reserved') and now>p.expires,'actual native return not an exact never-started reservation')
            serial=digest(('origins-corrected-return-expiry/'+p.nonce).encode('ascii'));_,raw,tag=self.expiry.wire(serial+'.receipt',EXPIRY_FILE,{'raw','tag'},8192);v=auth(raw,tag,self.expiry_key,EXPIRY)
            return set(v)=={'scope','boot','plan','observed','kind'} and v['scope']==self.pop.scope and v['boot']==self.boot and v['plan']==p.body() and p.expires<ticks(v['observed'])<=now and v['kind']=='EXACT_RETAINED_RESERVED_NEVER_DISPATCHED'
        except (ValueError,KeyError,TypeError,OSError):return False
    def current_native_custody_session(self,row,now):
        owner=str(UUID(hex=row['actor']));e=self._evidence(owner,now)
        if e.phase!='UNLOCKED':return None
        current=UUID(e.session).hex
        c=self.pop.j.db.execute('SELECT permit,permit_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?',(row['slot'],row['generation'])).fetchone()
        if c is None:return None
        from corrected_capture_custody_clear import CLEAR_PERMIT
        if c[0] is not None:
            old=auth(c[0],c[1],self.pop.custody.permit_key,CLEAR_PERMIT)
            if old['currentSession']==current and now<=old['expires']:return dict(session=current,nonce=old['nonce'])
            if now<=old['expires']+100:return None
        nonce=uuid5(UUID(hex=current),'origins-capture-clear/'+row['pokemon']+'/'+str(now//20)).hex
        return dict(session=current,nonce=nonce)
    def current_native_custody_clear_actor(self,seat,current_session,now):
        e=self._evidence(str(UUID(hex=seat['actor'])),now)
        return e.phase=='UNLOCKED' and UUID(e.session).hex==current_session
