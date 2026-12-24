"""Typed optional Guardian successful-terminal-only retirement worker (off native thread).
Exact independent short unreturned review -> native sealed flush -> stable actual
saved entity export -> reviewed lane release. No generic callbacks, reward or
production mount by import. Ambiguous export/exit stays held.
"""
from dataclasses import dataclass
from pathlib import Path
import json,os,stat,uuid
from native_stage33_scheduler import canonical,digest,signed,need,hexid,ticks
from selected_ordinary_terminal_ingress import TerminalFileWorker
from selected_guardian_unreturned_review import GuardianUnreturnedReview,DOMAIN
from selected_guardian_failure_transport import GuardianFailureTransport
from selected_guardian_retirement import FLUSH
from selected_guardian_journal import ABANDON
from selected_guardian_online_retirement import STAGE
REVIEW_PREFIX='origins-guardian-unreturned-review/'
FLUSH_PREFIX='origins-guardian-unreturned-flush/'
NOTICE_PREFIX='origins-guardian-unreturned-notice/'
NOTICE='ORIGINS-CORRECTED-GUARDIAN-NATIVE-UNRETURNED-NOTICE-V1'
APPROVAL='ORIGINS-CORRECTED-GUARDIAN-UNRETURNED-TRANSPORT-V1'

@dataclass(frozen=True)
class Config:
    reviews:Path;flushes:Path;exports:Path;live:Path;boot:str;runtime:str

class PrivateRoot(TerminalFileWorker):
    def __init__(self,root):
        need(isinstance(root,Path) and root.is_absolute() and root==root.resolve(strict=True),'canonical private guardian retirement directory')
        s=root.stat();need(stat.S_ISDIR(s.st_mode) and stat.S_IMODE(s.st_mode)==0o700 and s.st_uid==os.geteuid(),'private guardian retirement file directory')
        self.root=root;self.identity=(s.st_dev,s.st_ino,s.st_uid)

class GuardianUnreturnedTransport:
    def __init__(self,review,config,approval,tag,key,now,*,explicit=False,failure_transport=None):
        need(explicit is True and type(review) is GuardianUnreturnedReview and type(config) is Config and config.runtime==review.lane.worker.runtime and hexid(config.boot) not in (review.j.scope['world'],review.j.scope['deployment']),'exact independent Guardian unreturned transport')
        need(type(failure_transport)is GuardianFailureTransport and failure_transport.review is review.failure and failure_transport.j is review.j and failure_transport.config.boot==config.boot and failure_transport.config.runtime==config.runtime and failure_transport.config.live==config.live,'exact same guardian failure transport and independent terminal lane')
        a=review.lane.authority;w=review.lane.worker;j=review.j
        keys=[key,review.key,review.failure.key,w.key,j.deploy_key,*j.keys.values(),w.physical._key,a.flush_key,a.stage_key,a.export_key]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys) and all(digest(k) not in (review.pin[2],review.failure.pin[2],failure_transport.pin[2],review.lane.pin[2],w.approval[2]) for k in keys),'independent private retirement transport approval')
        self.reviews,self.flushes,self.exports=map(PrivateRoot,(config.reviews,config.flushes,config.exports))
        live=config.live;need(isinstance(live,Path) and live.is_absolute() and live==live.resolve(strict=True),'exact canonical actual live save root')
        s=live.stat();need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid(),'exact actual native save directory')
        all_paths=(config.reviews,config.flushes,config.exports,config.live,failure_transport.config.reviews,failure_transport.config.flushes,failure_transport.config.exports)
        need(len(set(all_paths))==7 and not any(x in y.parents for x in all_paths for y in all_paths if x!=y),'separate guardian worker roots')
        p=signed(approval,tag,key,APPROVAL)
        need(p==dict(scope=j.scope,runtimeSha=config.runtime,boot=config.boot,reviewApprovalSha=digest(review.pin[0]),failureTransportSha=digest(failure_transport.pin[0]),reviewsPathSha=digest(str(config.reviews).encode()),flushesPathSha=digest(str(config.flushes).encode()),exportsPathSha=digest(str(config.exports).encode()),livePathSha=digest(str(live).encode()),issued=p['issued'],expires=p['expires'],review='explicit-private-guardian-unreturned-transport-no-reward') and ticks(p['issued'])<=now<ticks(p['expires'])<=review.a['expires'],'wrong separately approved unreturned transport scope')
        self.review,self.config,self.j,self.a=review,config,j,p;self.failure=failure_transport;self.pin=(approval,tag,digest(key));self.liveIdentity=(s.st_dev,s.st_ino,s.st_uid)
        j.db.executescript("""
CREATE TABLE IF NOT EXISTS corrected_guardian_unreturned_transport_boot_policy(boot TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_guardian_unreturned_transport_notice(run TEXT PRIMARY KEY,sha TEXT UNIQUE NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_guardian_unreturned_transport_review(sha TEXT PRIMARY KEY,run TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_guardian_unreturned_transport_flush(sha TEXT PRIMARY KEY,review_sha TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,retire BLOB NOT NULL,retire_mac TEXT NOT NULL,export_sha TEXT NOT NULL,export_mac TEXT NOT NULL);
""")
        with j.txn():
            legacy=j.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='corrected_guardian_unreturned_transport_policy'").fetchone()
            if legacy:
                retained=j.db.execute('SELECT raw,mac,pin FROM corrected_guardian_unreturned_transport_policy WHERE id=1').fetchone()
                if retained:
                    need(retained[2]==digest(key),'legacy transport boot policy needs the exact original independent signer')
                    old=signed(retained[0],retained[1],key,APPROVAL);need(old['scope']==j.scope and hexid(old['boot']) not in (j.scope['world'],j.scope['deployment']),'damaged legacy guardian transport policy')
                    if old['boot']==config.boot:need(retained==self.pin,'cannot replace exact historical same-boot transport policy')
            j.db.execute('INSERT OR IGNORE INTO corrected_guardian_unreturned_transport_boot_policy VALUES(?,?,?,?)',(config.boot,*self.pin));self._gate(now)
    def _gate(self,now):
        self.review._gate(now)
        need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_guardian_unreturned_transport_boot_policy WHERE boot=?',(self.config.boot,)).fetchone()==self.pin,'inactive exact native unreturned transport')
    def _roots(self):
        for x in (self.reviews,self.flushes,self.exports):x._current()
        s=self.config.live.stat();need(self.config.live==self.config.live.resolve(strict=True) and (s.st_dev,s.st_ino,s.st_uid)==self.liveIdentity,'changed actual native save root')
    def publish_review(self,run,now,expires):
        self._roots()
        with self.j.txn():self._gate(now)
        raw,tag=self.review.issue(run,self.config.boot,now,expires);sha=digest(raw)
        with self.j.txn():
            self._gate(now);self.j.db.execute('INSERT OR IGNORE INTO corrected_guardian_unreturned_transport_review VALUES(?,?,?,?)',(sha,run,raw,tag));need(self.j.db.execute('SELECT run,raw,mac FROM corrected_guardian_unreturned_transport_review WHERE sha=?',(sha,)).fetchone()==(run,raw,tag),'different retained native unreturned review')
        p=self.reviews.root/(digest((REVIEW_PREFIX+sha).encode())+'.receipt');self.reviews._write(p,canonical(dict(raw=raw.hex(),tag=tag)));return p
    def _wire(self,path):
        self._roots();body=self.flushes._read(path);v=json.loads(body);need(type(v)is dict and set(v)=={'raw','tag'} and canonical(v)==body,'exact native unreturned transport envelope')
        raw=bytes.fromhex(v['raw']);return raw,v['tag']
    def accept_notice(self,path,now):
        raw,tag=self._wire(path);sha=digest(raw);need(path.name==digest((NOTICE_PREFIX+sha).encode())+'.receipt','wrong immutable native unreturned notice')
        f=signed(raw,tag,self.review.lane.authority.flush_key,NOTICE)
        need(set(f)=={'scope','boot','run','nonce','permitSha','reason','terminalSha','terminalTick','seats','specimens','observed'} and f['scope']==self.j.scope and f['boot']==self.config.boot and f['reason']=='return-window-expired' and ticks(f['terminalTick'])<=ticks(f['observed'])<=now,'wrong exact native unreturned notice')
        with self.j.txn():
            self._gate(now);p,row=self.j._row(f['run'],now)
            old=self.j.db.execute('SELECT sha,raw,mac FROM corrected_guardian_unreturned_transport_notice WHERE run=?',(f['run'],)).fetchone()
            if old is not None:need(old==(sha,raw,tag),'changed original native unreturned notice');return 'replay'
            need(row[4] in ('terminal','complete','abandoned-unreturned') and row[5] is not None and row[7] is not None and all(f[k]==p[k] for k in ('scope','run','nonce','seats')) and f['permitSha']==digest(row[0]) and f['terminalSha']==row[13]==digest(row[11]),'native terminal notice does not match exact original successful terminal')
            t=self.j._terminal(p,row,row[11],row[12],now);b=self.j._part(p,row[7],row[8],'bound',now)
            need(t['observed']==f['terminalTick'] and b['specimens']==f['specimens'] and self.j._burns(f['run'],b) and self.j.db.execute('SELECT run FROM selected_battle WHERE id=?',(t['battle'],)).fetchone()==(p['run'],),'changed retained native successful terminal or original specimen')
            active=set(self.j.db.execute('SELECT actor,session,lead FROM selected_active_seat WHERE run=?',(f['run'],)))
            need(active==({tuple(x) for x in p['seats']} if row[4]=='terminal' else set()),'changed terminal original seats')
            if row[4]=='terminal':self.j._unreturned_context(p,row,now)
            self.j.db.execute('INSERT INTO corrected_guardian_unreturned_transport_notice VALUES(?,?,?,?)',(f['run'],sha,raw,tag));return 'accepted' if row[4]=='terminal' else 'already-closed'
    def queue_reviews(self,now,limit=2):
        need(type(limit)is int and 1<=limit<=9,'bounded native unreturned reviews')
        work=[]
        with self.j.txn():
            self._gate(now);notices=self.j.db.execute("SELECT n.run,n.sha,n.raw,n.mac FROM corrected_guardian_unreturned_transport_notice n JOIN selected_run r ON r.run=n.run WHERE r.state IN ('terminal') ORDER BY n.run LIMIT 10").fetchall();need(len(notices)<=9,'active guardian site roster bound')
            for run,sha,raw,tag in notices:
                try:
                    need(digest(raw)==sha,'changed retained native unreturned notice');f=signed(raw,tag,self.review.lane.authority.flush_key,NOTICE);p,row=self.j._row(run,now)
                    if row[4]!='terminal':continue
                    if f['boot']!=self.config.boot:continue # held prior boot; no inferred recovery
                    need(f['run']==run and f['seats']==p['seats'] and f['permitSha']==digest(row[0]) and f['terminalSha']==row[13]==digest(row[11]),'changed retained native successful terminal notice')
                    t,deadline=self.j._unreturned_context(p,row,now);need(t['observed']==f['terminalTick'],'changed retained native terminal tick')
                    if now<deadline:continue
                    latest=[]
                    for rid,rr,rt in self.j.db.execute('SELECT sha,raw,mac FROM corrected_guardian_unreturned_transport_review WHERE run=?',(run,)):
                        need(digest(rr)==rid,'changed retained native unreturned review');v=signed(rr,rt,self.review.key,DOMAIN)
                        if v['boot']==self.config.boot and v['terminalSha']==f['terminalSha'] and v['deadline']==deadline:latest.append(v['expires'])
                    if latest and max(latest)>now:continue
                    work.append(run)
                    if len(work)>=limit:break
                except (ValueError,TypeError,KeyError):continue # one malformed original never frees or starves another
        out=[]
        for run in work:
            try:out.append(self.publish_review(run,now,min(now+100,self.a['expires'],self.review.a['expires'])))
            except (ValueError,TypeError,KeyError):continue # independently revalidated after concurrent durable closure
        return tuple(out)
    def _clock_now(self,clock,now):
        from corrected_capture_runtime_loop import ClockSource
        w=self.review.lane.worker
        need(type(clock)is ClockSource and clock.host.boot==self.config.boot and clock.host.pop.j is self.j and clock.host.pop.physical is w.physical,'exact native Guardian retirement saved clock')
        v=clock.read();fresh=ticks(v['tick']);need(not v['bootstrap'] and fresh>=now,'native Guardian retirement clock regressed/bootstrap');return fresh
    def process_flush(self,path,stage,stage_tag,now,*,clock=None):
        self._roots();body=self.flushes._read(path);v=json.loads(body);need(type(v)is dict and set(v)=={'raw','tag'} and canonical(v)==body,'exact native saved flush envelope')
        raw=bytes.fromhex(v['raw']);tag=v['tag'];sha=digest(raw);need(path.name==digest((FLUSH_PREFIX+sha).encode())+'.receipt','wrong immutable native flush filename')
        auth=self.review.lane.authority
        f=signed(raw,tag,auth.flush_key,FLUSH);need(f['boot']==self.config.boot and f['reason']=='return-window-expired','foreign native unreturned flush boot/domain')
        # Stable existing exact release replay does not re-export or mutate.
        with self.j.txn():
            self._gate(now);old=self.j.db.execute('SELECT review_sha,raw,mac,retire,retire_mac,export_sha,export_mac FROM corrected_guardian_unreturned_transport_flush WHERE sha=?',(sha,)).fetchone()
            if old:
                need(old[1:3]==(raw,tag),'changed native unreturned flush replay')
                proof=self.j.db.execute('SELECT raw,mac,sha FROM selected_abandoned_unreturned WHERE run=?',(f['run'],)).fetchone()
                if proof is not None:
                    need(proof==(old[3],old[4],digest(old[3])) and signed(old[3],old[4],self.j.keys['completion'],ABANDON)['run']==f['run'],'changed exact saved terminal abandonment')
                    return 'replay'
            candidates=[]
            for rid,rr,rt in self.j.db.execute('SELECT sha,raw,mac FROM corrected_guardian_unreturned_transport_review WHERE run=?',(f['run'],)):
                need(digest(rr)==rid,'changed retained native unreturned review')
                r=signed(rr,rt,self.review.key,DOMAIN)
                if all(r[k]==f[k] for k in ('scope','boot','run','nonce','permitSha','reason','terminalSha','terminalTick','deadline','seats','specimens')) and r['issued']<=f['removed']<=f['saved']<r['expires']:candidates.append((r['issued'],rid))
            need(candidates,'native saved flush lacks exact retained independent unreturned review')
            review_sha=max(candidates)[1]
        # Existing strict online export requires actual stable native clock,
        # complete private entity directory roster and independent stage signature.
        self._roots()
        snap=auth.export(self.config.live,self.exports.root/('guardian-'+sha+'-'+uuid.uuid4().hex),raw,tag,stage,stage_tag,now)
        if clock is not None:now=self._clock_now(clock,now)
        expected,et=auth.issue(snap,now)
        need(json.loads(expected)[0]==ABANDON,'unreturned transport cannot failure-retire a terminal')
        with self.j.txn():
            self._gate(now)
            if old:
                need(old[0]==review_sha and old[1:3]==(raw,tag),'changed pending native terminal retirement review')
                self.j.db.execute('UPDATE corrected_guardian_unreturned_transport_flush SET retire=?,retire_mac=?,export_sha=?,export_mac=? WHERE sha=?',(expected,et,digest(snap.manifest),snap.manifest_tag,sha))
            else:self.j.db.execute('INSERT INTO corrected_guardian_unreturned_transport_flush VALUES(?,?,?,?,?,?,?,?)',(sha,review_sha,raw,tag,expected,et,digest(snap.manifest),snap.manifest_tag))
        # The exact signed closure came only from the independently reviewed
        # complete NBT scan above. Re-read actual active clock immediately
        # before committing it; ordinary journal validation allows a bounded
        # 40-tick receipt window, not caller time or a second expensive scan.
        if clock is not None:now=self._clock_now(clock,now)
        auth._stage(stage,stage_tag,f,now)
        with self.j.txn():self._gate(now);self.review.lane._gate(now)
        result=self.j.abandon_unreturned(expected,et,now)
        with self.j.txn():
            self._gate(now);need(self.j.db.execute('SELECT raw,mac,sha FROM selected_abandoned_unreturned WHERE run=?',(f['run'],)).fetchone()==(expected,et,digest(expected)),'missing exact durable Guardian unreturned release')
        return result

class GuardianUnreturnedSupervisor:
    """One separate process-local worker. No caller tick. Native clock is the
    same actual ClockSource as this connection's selected physical ledger.
    Full saved-world export/scan runs only here, never in core control."""
    def __init__(self,transport,clock,stage_file,*,explicit=False):
        from corrected_capture_runtime_loop import ClockSource
        need(explicit is True and type(transport)is GuardianUnreturnedTransport and type(clock)is ClockSource and clock.host.boot==transport.config.boot and clock.host.pop.j is transport.j and clock.host.pop.physical is transport.review.lane.worker.physical,'exact same actual selected journal/native clock')
        roots=(transport.config.reviews,transport.config.flushes,transport.config.exports,transport.config.live,transport.failure.config.reviews,transport.failure.config.flushes,transport.failure.config.exports)
        need(isinstance(stage_file,Path) and stage_file.is_absolute() and stage_file.name=='current.stage' and stage_file.parent==stage_file.parent.resolve(strict=True) and all(stage_file.parent!=r and stage_file.parent not in r.parents and r not in stage_file.parent.parents for r in roots),'separate independently signed native live stage file')
        self.transport,self.clock,self.stage_file=transport,clock,stage_file;self.stage_root=PrivateRoot(stage_file.parent);self.frontier=-1;self.callback=-1;self.active=False;self.seen=set();self.flush_attempts={}
    def _stage_wire(self,path,now):
        raw=self.stage_root._read(path);v=json.loads(raw);need(type(v)is dict and set(v)=={'raw','tag'} and canonical(v)==raw,'exact independent guardian stage wrapper')
        body=bytes.fromhex(v['raw']);stage=signed(body,v['tag'],self.transport.review.lane.authority.stage_key,STAGE)
        need(set(stage)=={'scope','boot','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and stage['scope']==self.transport.j.scope and stage['boot']==self.transport.config.boot and ticks(stage['issuedTick'])<=now<=ticks(stage['expiresTick'])<=stage['issuedTick']+1200,'stale or foreign independent native live stage')
        return body,v['tag'],stage
    def _stage(self,now,flush_path):
        # Current native stage must still be alive. An immutable earlier
        # observation may cover the exact saved tick, but only on this same
        # independently authenticated boot, installed scope and actual root.
        body,tag,current=self._stage_wire(self.stage_file,now)
        raw,flush_tag=self.transport._wire(flush_path);f=signed(raw,flush_tag,self.transport.review.lane.authority.flush_key,FLUSH)
        saved=ticks(f['saved']);need(f['scope']==current['scope'] and f['boot']==current['boot'] and saved<=now,'foreign native flush stage')
        if current['issuedTick']<=saved:return body,tag
        paths=sorted(self.stage_root.root.glob('stage-*.lease'));need(len(paths)<=128,'bounded native guardian stage lease history')
        candidates=[]
        for p in paths:
            try:
                b,t,prior=self._stage_wire(p,now);issued=prior['issuedTick']
                need(p.name==f'stage-{issued}.lease' and issued<=saved<current['issuedTick'] and all(prior[k]==current[k] for k in ('scope','boot','rootPathSha','rootDevice','rootInode','nativeInstallationProofSha')),'wrong native Guardian predecessor lease')
                candidates.append((issued,b,t))
            except (ValueError,TypeError,KeyError,OSError):continue
        need(candidates,'no retained independently signed stage covers native save tick')
        _,body,tag=max(candidates);return body,tag
    def step(self):
        v=self.clock.read();now,cb,bootstrap=v['tick'],v['callbackTick'],v['bootstrap'];need(now>=self.frontier and cb>=self.callback and (not self.active or not bootstrap),'native Guardian retirement clock regressed/bootstrap reentry')
        if now==self.frontier:return None
        self.frontier,self.callback=now,cb
        if bootstrap:return dict(bootstrap=True,notices=(),reviews=(),flush=None)
        self.active=True;t=self.transport;notices=[];flushes=[];t._roots()
        files=sorted(t.flushes.root.glob('*.receipt'));need(len(files)<=4096,'bounded native terminal retirement transport roster')
        for path in files:
            if path.name in self.seen:continue
            try:
                raw,tag=t._wire(path);domain=json.loads(raw)[0]
                if domain==NOTICE:
                    result=t.accept_notice(path,now);notices.append((path.name,result));self.seen.add(path.name)
                elif domain==FLUSH:flushes.append(path)
            except (ValueError,TypeError,KeyError,OSError):continue
        reviews=t.queue_reviews(now)
        result=None
        for path in sorted(flushes,key=lambda p:(self.flush_attempts.get(p.name,0),p.name))[:1]:
            self.flush_attempts[path.name]=self.flush_attempts.get(path.name,0)+1
            try:
                stage,tag=self._stage(now,path);result=t.process_flush(path,stage,tag,now,clock=self.clock);self.seen.add(path.name)
            except (ValueError,TypeError,KeyError,OSError):result='held'
        return dict(bootstrap=False,notices=tuple(notices),reviews=tuple(map(str,reviews)),flush=result)
