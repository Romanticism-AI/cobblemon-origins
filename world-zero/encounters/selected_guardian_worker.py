"""Corrected guardian survey and durable future native dispatch broker (OFF).
Retains exact survey, permit/admission and one-use scheduling. No native mutation."""
import hmac
from selected_guardian_journal import SelectedJournal,PERMIT,ADMISSION,PARTS,TERMINAL,EGG,RETURN
from native_stage33_scheduler import canonical,digest,signed,need,ticks,hashid
from corrected_physical_mode_fence import CorrectedPhysicalModeFence
APPROVAL='ORIGINS-CORRECTED-GUARDIAN-WORKER-APPROVAL-V1'
DUE='ORIGINS-CORRECTED-GUARDIAN-FUTURE-NATIVE-DUE-V1'
class SelectedGuardianWorker:
    def __init__(self,journal,physical,approval,tag,approval_key,due_key,runtime_sha,now,*,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal and 'survey' in journal.keys and type(physical) is CorrectedPhysicalModeFence and physical.j is journal and hashid(runtime_sha),'exact strict selected guardian worker')
        keys=[approval_key,due_key,journal.deploy_key,*journal.keys.values(),physical._key]
        need(all(type(k) is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys),'independent worker scheduling approval and native keys')
        a=signed(approval,tag,approval_key,APPROVAL);need(a==dict(scope=journal.scope,physicalApproval=physical.approvalPin,dueKey=digest(due_key),runtimeSha=runtime_sha,issued=a['issued'],expires=a['expires'],review='explicit-corrected-guardian-worker-no-native-dispatch') and ticks(a['issued'])<=now<ticks(a['expires']),'wrong exact guard worker approval')
        self.j,self.physical,self.key,self.a,self.runtime=journal,physical,due_key,a,runtime_sha;self.approval=(approval,tag,digest(approval_key))
        self.j.db.executescript("""
CREATE TABLE IF NOT EXISTS corrected_guardian_worker_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_guardian_future_due(run TEXT NOT NULL,phase TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,PRIMARY KEY(run,phase));""")
        with self.j.txn():self.j.db.execute('INSERT OR IGNORE INTO corrected_guardian_worker_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
    def _gate(self,now):
        self.j._gate(now);need(self.j.db.in_transaction and self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_guardian_worker_policy WHERE id=1').fetchone()==self.approval,'inactive exact strict guardian broker');self.physical._gate(now)
    def _sign(self,domain,v,key):
        r=canonical([domain,v]);return r,hmac.digest(key,r,'sha256').hex()
    def accept_survey(self,raw,tag,now):
        survey_sha=self.j.register_survey(raw,tag,now);v=self.j._survey(raw,tag)
        with self.j.txn():
            self._gate(now)
            old=self.j.db.execute('SELECT permit,permit_mac,admission,admission_mac FROM selected_run WHERE run=?',(v['run'],)).fetchone()
            if old is not None:
                p,row=self.j._row(v['run'],now);need(row[:4]==old and self.j._admission(p,row[2],row[3])['surveyProofSha']==survey_sha,'changed exact guardian survey admission');return old[:2]
            need(v['observed']<=now<=v['observed']+40 and now<v['expires'],'stale survey cannot issue new selected run')
        common={k:v[k] for k in ('scope','run','site','mode','nonce')}
        permit=dict(**common,seats=[[r[k] for k in ('actor','session','lead')] for r in v['roster']],issued=now,expires=v['expires'])
        adm=dict(**common,roster=v['roster'],observed=now,surveyProofSha=survey_sha,nativeAuthProofSha=v['nativeAuthProofSha'],currentPuzzleProofSha=v['currentPuzzleProofSha'])
        p,pt=self._sign(PERMIT,permit,self.j.keys['permit']);a,at=self._sign(ADMISSION,adm,self.j.keys['admission'])
        self.j.admit(p,pt,a,at,now,physical=self.physical);return p,pt
    def accept_prepared(self,raw,tag,now):
        v=signed(raw,tag,self.j.keys['spawn'],PARTS['prepared'])
        if not self.j.durable_prepared(raw,tag,now):self.j.prepared(raw,tag,now,physical=self.physical)
        return v['run']
    def accept_bound(self,raw,tag,now):
        v=signed(raw,tag,self.j.keys['spawn'],PARTS['bound'])
        if not self.j.durable_bound(raw,tag,now):self.j.bound(raw,tag,now)
        return v['run']
    def due(self,phase,run,source_sha,now,due):
        need(phase in ('insertion','battle'),'exact supported native phase')
        with self.j.txn():
            self._gate(now);p,row=self.j._row(run,now)
            old=self.j.db.execute('SELECT raw,mac FROM corrected_guardian_future_due WHERE run=? AND phase=?',(run,phase)).fetchone()
            if old is not None:
                v=signed(old[0],old[1],self.key,DUE);need(v==dict(scope=self.j.scope,run=run,phase=phase,sourceSha=source_sha,permitSha=digest(row[0]),due=due) and row[9 if phase=='insertion' else 10]==due,'changed exact due replay');return old
        result=(self.j.schedule_insertion if phase=='insertion' else self.j.schedule_battle)(run,source_sha,now,due)
        with self.j.txn():
            self._gate(now);p,row=self.j._row(run,now);need(row[9 if phase=='insertion' else 10]==result==due,'changed exact native phase schedule')
            v=dict(scope=self.j.scope,run=run,phase=phase,sourceSha=hashid(source_sha),permitSha=digest(row[0]),due=due)
            raw,tag=self._sign(DUE,v,self.key);self.j.db.execute('INSERT OR IGNORE INTO corrected_guardian_future_due VALUES(?,?,?,?)',(run,phase,raw,tag));need(self.j.db.execute('SELECT raw,mac FROM corrected_guardian_future_due WHERE run=? AND phase=?',(run,phase)).fetchone()==(raw,tag),'changed durable native schedule wire');return raw,tag

FILE='ORIGINS-CORRECTED-GUARDIAN-LIFECYCLE-FILE-V1'
ACK='ORIGINS-CORRECTED-GUARDIAN-LIFECYCLE-ACK-V1'
SURVEY='ORIGINS-STAGE33-CORRECTED-GUARDIAN-SURVEY-V1'
DOMAINS={SURVEY:'survey',PARTS['prepared']:'spawn',PARTS['bound']:'spawn',TERMINAL:'terminal',EGG:'completion',RETURN:'completion'}
from selected_ordinary_terminal_ingress import TerminalFileWorker
class GuardianFileWorker(TerminalFileWorker):
    def __init__(self,worker,root,*,explicit=False):
        import os,stat
        from pathlib import Path
        need(explicit is True and type(worker) is SelectedGuardianWorker and isinstance(root,Path) and root==root.resolve(strict=True),'explicit guardian lifecycle private source')
        st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private guardian transport')
        self.worker,self.root=worker,root;self.identity=(st.st_dev,st.st_ino,st.st_uid)
    def _read(self,path):
        import os,stat
        self._current();need(path.parent==self.root,'exact guardian source path')
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==self.identity[2] and 0<a.st_size<=262400,'unsafe guardian source file')
            with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(262401)
            b=os.fstat(fd);c=path.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns) and len(raw)==a.st_size,'changing exact guardian source')
            self._current();return raw
        finally:os.close(fd)
    def process(self,path,now):
        import json
        from selected_guardian_journal import _signed_large
        data=self._read(path);lines=data.split(b'\n',5);need(len(lines)==6 and lines[0]==FILE.encode() and lines[1].decode()==self.worker.runtime,'wrong guardian source header/runtime')
        domain=lines[2].decode();tag=lines[3].decode();raw=lines[5];need(domain in DOMAINS and lines[4]==str(len(raw)).encode(),'wrong guardian source domain/length')
        source=digest(raw);need(path.name==digest(('origins-guardian-lifecycle/'+source).encode())+'.receipt','wrong immutable guardian source')
        v=_signed_large(raw,tag,self.worker.j.keys[DOMAINS[domain]],domain) if domain==TERMINAL else signed(raw,tag,self.worker.j.keys[DOMAINS[domain]],domain)
        payload=None;kind='accepted';w=self.worker
        if domain==SURVEY:
            p,pt=w.accept_survey(raw,tag,now);payload=dict(raw=p.hex(),tag=pt);kind='permit'
        elif domain in (PARTS['prepared'],PARTS['bound']):
            insertion=domain==PARTS['prepared'];phase='insertion' if insertion else 'battle';run=(w.accept_prepared if insertion else w.accept_bound)(raw,tag,now)
            with w.j.txn():
                w._gate(now);p,row=w.j._row(run,now);existing=row[9 if insertion else 10];due=now+6 if existing is None else existing
            r,t=w.due(phase,run,source,now,due);payload=dict(raw=r.hex(),tag=t);kind='due'
        elif domain==TERMINAL:w.j.terminal(raw,tag,now,physical=w.physical)
        elif domain==EGG:w.j.egg(raw,tag,now)
        else:w.j.return_seat(raw,tag,now)
        ack=w._sign(ACK,dict(scope=w.j.scope,run=v['run'],sourceSha=source,runtimeSha=w.runtime,domain=domain,kind=kind,payload=payload),w.key)
        dest=self.root/(digest(('origins-guardian-lifecycle-ack/'+source).encode())+'.receipt')
        self._write(dest,canonical(dict(raw=ack[0].hex(),tag=ack[1])));return source
