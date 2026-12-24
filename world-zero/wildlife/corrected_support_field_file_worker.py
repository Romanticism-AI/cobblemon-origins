"""OFF bounded exact native field mailbox, same durable Journal. All I/O outside game thread.
Actual saved world time is supplied by the independently admitted runtime clock.
No field activation, no automatic stock mode conversion or reward.
"""
from pathlib import Path
import fcntl,hmac,json,os,shutil,stat,tempfile,uuid
from native_stage33_scheduler import canonical,digest,signed,need,hashid,hexid,ticks
from corrected_support_field_journal import Journal,PREPARED,BOUND,HIT,EXPIRED,FLUSH,UNSTARTED_FLUSH,INSERT,TICKET,MODE,BASE_CURVE,wire
from corrected_support_field_saved_absence import FieldSavedAbsence
FILE='ORIGINS-CORRECTED-SUPPORT-BOND-FIELD-NATIVE-FILE-V1'
OUT='ORIGINS-CORRECTED-SUPPORT-BOND-FIELD-WORKER-PERMIT-FILE-V1'
STATUS='ORIGINS-CORRECTED-SUPPORT-BOND-FIELD-WORKER-STATUS-V1'
APPROVAL='ORIGINS-CORRECTED-SUPPORT-BOND-FIELD-FILE-WORKER-APPROVAL-V1'
def name(prefix,serial):return digest((prefix+serial).encode('ascii'))
class FileWorker:
    def __init__(self,journal,root,runtime,approval,mac,approval_key,status_key,now,*,boot,absence=None,stage_provider=None,live_root=None,export_root=None,explicit=False):
        need(explicit is True and type(journal)is Journal and isinstance(root,Path) and root.is_absolute() and root.resolve(strict=True)==root and hashid(runtime),'exact separate private field worker')
        independent=[approval_key,status_key,journal.key,*journal.keys.values(),journal.p._key,journal.j.deploy_key,*journal.j.keys.values()]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent) and digest(approval_key) not in (journal.approval[2],journal.p.approval[2]) and digest(status_key) not in (journal.approval[2],journal.p.approval[2]),'independent mailbox status approval keys')
        a=signed(approval,mac,approval_key,APPROVAL)
        need(a==dict(scope=journal.j.scope,fieldPolicy=journal.policySha,approvalSha=digest(journal.approval[0]),runtimeSha=runtime,boot=boot,statusKey=digest(status_key),issued=a['issued'],expires=a['expires'],review='explicit-support-bond-field-native-file-worker-no-reward') and hexid(boot) not in (journal.j.scope['world'],journal.j.scope['deployment']) and ticks(a['issued'])<=now<ticks(a['expires']),'foreign field runtime worker approval')
        st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.geteuid(),'private field worker directory')
        self.field,self.root,self.runtime,self.status_key,self.a=journal,root,runtime,status_key,a;self.identity=(st.st_dev,st.st_ino,st.st_uid);self.cursor=None;self.laneCursor={False:None,True:None};self.boot=boot;self.workerPins=dict(workerApproval=digest(approval_key),workerStatus=digest(status_key))
        with journal.j.txn():journal._gate(now);journal.reserve_site_keys_locked(dict(workerApproval=approval_key,workerStatus=status_key))
        self.absence,self.stage_provider,self.live_root,self.export_root=absence,stage_provider,live_root,export_root
        if absence is not None:need(type(absence)is FieldSavedAbsence and absence.field is journal and callable(stage_provider) and isinstance(live_root,Path) and isinstance(export_root,Path) and export_root.resolve(strict=True)==export_root,'explicit separate actual field saved-absence worker')
    def _current(self):
        st=self.root.stat();need(self.root.resolve(strict=True)==self.root and (st.st_dev,st.st_ino,st.st_uid)==self.identity and stat.S_IMODE(st.st_mode)==0o700,'changed private field mailbox')
    def _gate(self,now):
        self._current();need(self.a['issued']<=ticks(now)<self.a['expires'],'expired field mailbox')
        with self.field.j.txn():self.field._gate(now);self.field.verify_site_key_pins_locked(self.workerPins)
    def _read(self,path):
        self._current();need(path.parent==self.root,'foreign field mailbox file');fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_uid==self.identity[2] and a.st_nlink==1 and 0<a.st_size<=8192,'unsafe field mailbox file')
            with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(8193)
            b=os.fstat(fd);c=path.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns) and len(raw)==a.st_size,'changing field file');self._current();return raw
        finally:os.close(fd)
    def _write(self,path,raw,*,replace=False):
        self._current();fd,temp=tempfile.mkstemp(prefix='.field-worker-',dir=self.root)
        try:
            with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
            self._current()
            if replace:os.replace(temp,path)
            else:
                try:os.link(temp,path)
                except FileExistsError:pass
        finally:
            if os.path.exists(temp):os.unlink(temp)
        self._current();need(self._read(path)==raw,'changed published field worker output');fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)
    def _out(self,domain,raw,mac,serial,*,replace=False):
        payload=canonical([OUT,dict(domain=domain,raw=raw.hex(),tag=mac,runtimeSha=self.runtime)])
        self._write(self.root/(serial+'.permit'),payload,replace=replace)
    def _input(self,path):
        raw=self._read(path);x=json.loads(raw);need(type(x)is list and len(x)==2 and x[0]==FILE and canonical(x)==raw,'foreign field native file')
        b=x[1];need(type(b)is dict and set(b)=={'domain','raw','tag','runtimeSha'} and b['runtimeSha']==self.runtime and b['domain'] in (PREPARED,BOUND,HIT,EXPIRED,FLUSH,UNSTARTED_FLUSH),'wrong field native runtime/domain')
        body=bytes.fromhex(b['raw']);mac=b['tag'];k={PREPARED:'prepared',BOUND:'bound',HIT:'hit',EXPIRED:'hit',FLUSH:'flush',UNSTARTED_FLUSH:'flush'}[b['domain']]
        v=signed(body,mac,self.field.keys[k],b['domain']);need(path.name==name('field-in/'+b['domain']+'/',digest(body))+'.receipt','wrong native field filename')
        return b['domain'],body,mac,v
    def _create_ticket(self,now):
        with self.field.j.txn():
            self.field._gate(now);v=self.field._latest()
        if not v or v['phase'] not in ('ACTIVE','ACTION_ISSUED'):return
        if v['phase']=='ACTIVE':
            if v['ticketCount']>=self.field.policy['maxActionTickets']:return # exact bounded retirement, not an endless failed replay
            raw,mac=self.field.ticket(v['generation'],uuid.uuid4().hex,now,now+self.field.policy['ticketLifetimeTicks'])
            ordinal=v['ticketCount']+1
        else:
            with self.field.j.txn():
                self.field._gate(now);v=self.field._latest();a=self.field._execute('SELECT ticket,ticketMac FROM corrected_support_field_action WHERE id=?',(v['activeAction'],)).fetchone();need(a is not None,'exact current field ticket');raw,mac=a;ordinal=v['ticketCount']
        self._out(TICKET,raw,mac,name('field-ticket/',f'{v["generation"]}/{ordinal}'))
    def process(self,path,now,*,artifact_clock=None):
        self._gate(now);domain,raw,mac,a=self._input(path);g=a['generation'];need(a.get('encounterBoot')==self.boot,'foreign native field encounter boot')
        with self.field.j.txn():
            self.field._gate(now);row=self.field._row(g);latest=self.field._latest()
        if domain==PREPARED:
            if row is None:row=self.field.prepare(raw,mac,now)
            else:need(row['preparedSha']==digest(raw),'changed exact field prepared replay')
            if row['phase']=='PREPARED':
                permit,tag=self.field.schedule(g,now,now+8);self._out(INSERT,permit,tag,name('field-insert/',str(g)))
            elif row['phase']=='INSERTING':
                permit,tag=wire(INSERT,dict(**self.field._doc(row),preparedSha=row['preparedSha'],due=row['due']),self.field.key);self._out(INSERT,permit,tag,name('field-insert/',str(g)))
        elif domain==BOUND:
            if row and row['boundSha'] is None:self.field.bound(raw,mac,now)
            else:need(row and row['boundSha']==digest(raw),'changed exact field bound replay')
            self._create_ticket(now)
        elif domain in (HIT,EXPIRED):
            with self.field.j.txn():
                self.field._gate(now);r=self.field._execute('SELECT status,hit,hitMac FROM corrected_support_field_action WHERE id=? AND generation=?',(a['action'],g)).fetchone()
            if r and r[0]==('HIT' if domain==HIT else 'EXPIRED_UNUSED'):need((r[1],r[2])==(raw,mac),'changed exact field hit replay')
            elif domain==HIT:self.field.hit(raw,mac,now)
            else:self.field.expire_unused(raw,mac,now)
            self._create_ticket(now)
        elif domain in (FLUSH,UNSTARTED_FLUSH):
            if row and row['phase']=='RETIRED':return True
            if self.absence is None:return False
            stage,stage_tag=self.stage_provider(a,now)
            # Native explicit flush may be superseded before file export; never
            # invent absence. A later actual flush produces a new receipt.
            output=self.export_root/('field-'+str(g)+'-'+digest(raw)[:20]+'-'+uuid.uuid4().hex)
            need(not output.exists(),'fresh field snapshot path')
            try:
                snap=self.absence.export(self.live_root,output,raw,mac,stage,stage_tag,now)
                if artifact_clock is not None:now=self._artifact_now(artifact_clock,now)
                ar,at=self.absence.issue(snap,now)
                if artifact_clock is not None:
                    now=self._artifact_now(artifact_clock,now);self.absence._stage(stage,stage_tag,a,now)
            except (OSError,ValueError):
                # Only remove this worker's newly allocated failed private
                # snapshot; preserve the original native receipt for retry.
                try:
                    st=output.lstat()
                    if stat.S_ISDIR(st.st_mode) and st.st_uid==os.geteuid() and stat.S_IMODE(st.st_mode)==0o700:shutil.rmtree(output)
                except OSError:pass
                return False
            (self.field.retire if domain==FLUSH else self.field.retire_unstarted)(raw,mac,ar,at,now)
        return True
    def status(self,now):
        self._gate(now)
        with self.field.j.txn():
            self.field._gate(now);v=self.field._latest();physical=self.field.p.latest_locked(self.field.slot)
            available=v is None or v['phase']=='RETIRED'
            available=available and (physical is None or physical['state']=='retired' and physical['readyAt']<=now)
            data=dict(scope=self.field.j.scope,mode=self.field.mode,policy=self.field.policySha,slot=self.field.slot,runtimeSha=self.runtime,boot=self.boot,observed=now,available=available,nextGeneration=(1 if physical is None else physical['generation']+1) if available else None,generation=v['generation'] if v else None,phase=v['phase'] if v else None,boundSha=v['boundSha'] if v else None,lastHitSha=v['lastHitSha'] if v else None,terminal=v['terminal'] if v else None)
        raw,mac=wire(STATUS,data,self.status_key);self._out(STATUS,raw,mac,name('field-status/','latest'),replace=True)
    def pump(self,now,limit=32):
        # Standalone fixture/maintenance compatibility; integrated supervisors
        # invoke only their dedicated lanes in independent processes.
        self.pump_control(now,limit)
        if self.absence is not None:self.pump_artifact(now)
    def _lane(self,now,limit,artifact,artifact_clock=None):
        self._gate(now);need(type(limit)is int and 1<=limit<=64,'bounded independent field mailbox lane')
        # Original signed receipts are immutable. A control process must never
        # follow a terminal FLUSH into a full live save export.
        paths=sorted(self.root.glob('*.receipt'));cursor=self.laneCursor[artifact]
        if cursor is not None:paths=[p for p in paths if p.name>cursor]+[p for p in paths if p.name<=cursor]
        count=0
        for path in paths[:max(16,4*limit)]:
            self.laneCursor[artifact]=path.name
            try:
                domain,_,_,_=self._input(path)
                if (domain in (FLUSH,UNSTARTED_FLUSH))!=artifact:continue
                count+=1
                if self.process(path,now,artifact_clock=artifact_clock):
                    os.unlink(path);fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
                    try:os.fsync(fd)
                    finally:os.close(fd)
            except (ValueError,OSError,KeyError,TypeError):pass
            if count>=limit:break
        return count
    def pump_control(self,now,limit=8):
        self._lane(now,limit,False);self.status(now)
    def _artifact_now(self,clock,now):
        from corrected_capture_runtime_loop import ClockSource
        need(type(clock)is ClockSource and clock.host.boot==self.boot and clock.host.pop.j is self.field.j and clock.host.pop.physical is self.field.p,'exact artifact native saved clock')
        v=clock.read();fresh=ticks(v['tick']);need(not v['bootstrap'] and fresh>=now,'artifact native clock regressed or bootstrap');return fresh
    def pump_artifact(self,now,limit=1,*,clock=None):
        # A separately constructed process-local journal and a single exact
        # artifact worker. Nonblocking per-site lock across cooperative processes.
        self._gate(now);need(self.absence is not None and limit==1,'explicit independent saved absence lane')
        lock=self.root/'.field-artifact-lock';fd=os.open(lock,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
        try:
            st=os.fstat(fd);other=lock.lstat()
            need(stat.S_ISREG(st.st_mode) and stat.S_IMODE(st.st_mode)==0o600 and st.st_uid==self.identity[2] and st.st_nlink==1 and (st.st_dev,st.st_ino)==(other.st_dev,other.st_ino),'invalid field artifact lock')
            try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:return 0
            self._current();other=lock.lstat();need((st.st_dev,st.st_ino)==(other.st_dev,other.st_ino),'changed field artifact lock')
            return self._lane(self._artifact_now(clock,now) if clock is not None else now,1,True,clock)
        finally:os.close(fd)
