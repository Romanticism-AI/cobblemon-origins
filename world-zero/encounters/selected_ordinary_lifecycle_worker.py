"""Bounded exact corrected native ordinary lifecycle worker (OFF).
Independent signed source observations receive ACK only after actual SQLite commit.
The insertion ACK additionally binds one future saved tick; no main-thread DB."""
import hmac
from native_stage33_scheduler import canonical,digest,signed,need,ticks,hashid
from selected_ordinary_population import SelectedOrdinaryPopulation,PREPARED,GEN,RESERVE,ENG,RELEASE
APPROVAL='ORIGINS-CORRECTED-ORDINARY-LIFECYCLE-WORKER-APPROVAL-V1'
ACK='ORIGINS-CORRECTED-ORDINARY-LIFECYCLE-ACK-V1'
DOMAINS={PREPARED:'prepared',GEN:'generation',RESERVE:'reservation',ENG:'engagement',RELEASE:'reservation'}
class SelectedOrdinaryLifecycleWorker:
    def __init__(self,pop,approval,tag,approval_key,worker_key,runtime_sha,now,*,explicit=False):
        need(explicit is True and type(pop) is SelectedOrdinaryPopulation and pop.physical is not None and hashid(runtime_sha),'exact global physical ordinary worker')
        independent=[approval_key,worker_key,pop.j.deploy_key,*pop.j.keys.values(),*pop.keys.values(),pop.physical._key]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent ordinary native worker keys')
        a=signed(approval,tag,approval_key,APPROVAL);need(a==dict(scope=pop.j.scope,physicalApproval=pop.physical.approvalPin,populationApproval=digest(pop.approval[0]),workerKey=digest(worker_key),runtimeSha=runtime_sha,issued=a['issued'],expires=a['expires'],review='explicit-corrected-ordinary-lifecycle-worker-no-native-dispatch') and ticks(a['issued'])<=now<ticks(a['expires']),'wrong exact ordinary worker authority')
        self.pop,self.j,self.key,self.a,self.runtime=pop,pop.j,worker_key,a,runtime_sha;self.approval=(approval,tag,digest(approval_key))
        self.j.db.executescript("""
CREATE TABLE IF NOT EXISTS corrected_ordinary_lifecycle_worker(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_ordinary_lifecycle_ack(source TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);""")
        with self.j.txn():self.j.db.execute('INSERT OR IGNORE INTO corrected_ordinary_lifecycle_worker VALUES(1,?,?,?)',self.approval);self._gate(now)
    def _gate(self,now):
        self.pop._gate(now);self.pop.physical._gate(now);need(self.j.db.in_transaction and self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_ordinary_lifecycle_worker WHERE id=1').fetchone()==self.approval,'inactive corrected ordinary lifecycle worker')
    def process(self,domain,raw,tag,now,*,due=None):
        need(domain in DOMAINS,'exact supported ordinary native input');v=signed(raw,tag,self.pop.keys[DOMAINS[domain]],domain);source=digest(raw)
        with self.j.txn():
            self._gate(now);old=self.j.db.execute('SELECT raw,mac FROM corrected_ordinary_lifecycle_ack WHERE source=?',(source,)).fetchone()
            if old is not None:
                a=signed(old[0],old[1],self.key,ACK)
                need(a==dict(scope=self.j.scope,slot=v['slot'],generation=v['generation'],domain=domain,sourceSha=source,due=due),'changed exact native lifecycle ACK replay')
                r=self.pop._row(v['slot'],v['generation'])
                if domain==PREPARED:need(r[3:5]==(raw,tag) and r[5]==due,'changed durable prepared lifecycle')
                elif domain==GEN:need(r[6:8]==(raw,tag),'changed durable generation')
                elif domain==RESERVE:need(self.j.db.execute('SELECT raw,mac FROM corrected_population_attempt WHERE reservation=?',(source,)).fetchone()==(raw,tag),'changed retained native challenge')
                elif domain==ENG:need(r[10:12]==(raw,tag),'changed retained native battle')
                elif domain==RELEASE:need(self.j.db.execute('SELECT release,release_mac FROM corrected_population_attempt WHERE reservation=?',(v['reservationSha'],)).fetchone()==(raw,tag),'changed retained native idle release')
                return old
        if domain==PREPARED:
            need(type(due)is int and now+2<=due<=now+20,'exact future native insertion due')
            need(self.pop.prepare(raw,tag,now)==source and self.pop.schedule_insertion(v['slot'],v['generation'],source,now,due)==due,'exact native preparation scheduled')
        else:
            need(due is None,'only native insertion has future due')
            if domain==GEN:need(self.pop.bound(raw,tag,now)==source,'native generation commit failed')
            elif domain==RESERVE:need(self.pop.reserve(raw,tag,now)==source,'native reservation commit failed')
            elif domain==ENG:need(self.pop.engage(raw,tag,now)==source,'native engagement commit failed')
            else:self.pop.release(raw,tag,now)
        ack=canonical([ACK,dict(scope=self.j.scope,slot=v['slot'],generation=v['generation'],domain=domain,sourceSha=source,due=due)]);mac=hmac.digest(self.key,ack,'sha256').hex()
        with self.j.txn():
            self._gate(now);self.j.db.execute('INSERT OR IGNORE INTO corrected_ordinary_lifecycle_ack VALUES(?,?,?)',(source,ack,mac));need(self.j.db.execute('SELECT raw,mac FROM corrected_ordinary_lifecycle_ack WHERE source=?',(source,)).fetchone()==(ack,mac),'changed exact durable lifecycle worker ACK')
            return ack,mac

FILE='ORIGINS-CORRECTED-ORDINARY-LIFECYCLE-FILE-V1'
from selected_ordinary_terminal_ingress import TerminalFileWorker
class LifecycleFileWorker(TerminalFileWorker):
    def __init__(self,lifecycle,root,*,explicit=False):
        import os,stat
        from pathlib import Path
        need(explicit is True and type(lifecycle) is SelectedOrdinaryLifecycleWorker and isinstance(root,Path) and root==root.resolve(strict=True),'explicit exact lifecycle file worker')
        st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private lifecycle file directory')
        self.lifecycle,self.root=lifecycle,root;self.identity=(st.st_dev,st.st_ino,st.st_uid)
    def process(self,path,now):
        import json
        data=self._read(path);v=json.loads(data);need(type(v) is list and len(v)==2 and v[0]==FILE and type(v[1]) is dict and set(v[1])=={'raw','tag','runtimeSha','domain'} and canonical(v)==data,'exact native lifecycle file')
        b=v[1];need(b['runtimeSha']==self.lifecycle.runtime and b['domain'] in DOMAINS,'foreign lifecycle native runtime or domain')
        raw=bytes.fromhex(b['raw']);tag=b['tag'];source=digest(raw)
        need(path.name==digest(('origins-ordinary-lifecycle/'+source).encode())+'.receipt','wrong native lifecycle source filename')
        due=None
        if b['domain']==PREPARED:
            with self.lifecycle.j.txn():
                self.lifecycle._gate(now);old=self.lifecycle.j.db.execute('SELECT raw,mac FROM corrected_ordinary_lifecycle_ack WHERE source=?',(source,)).fetchone()
                if old is not None:due=signed(old[0],old[1],self.lifecycle.key,ACK)['due']
                else:due=now+6
        ack,tag=self.lifecycle.process(b['domain'],raw,tag,now,due=due)
        dest=self.root/(digest(('origins-ordinary-lifecycle-ack/'+source).encode())+'.receipt')
        self._write(dest,canonical(dict(raw=ack.hex(),tag=tag)));return source
