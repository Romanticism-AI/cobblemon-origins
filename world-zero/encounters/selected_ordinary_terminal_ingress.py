"""One selected native defeat ingress for XP and DROP. No reward or runtime mount."""
import hmac
from native_stage33_scheduler import canonical,digest,need,signed,hashid,ticks
from selected_hunt_xp import SelectedHuntXP,TERM
from corrected_owner_fence import CorrectedOwnerFenceJournal

APPROVAL='ORIGINS-CORRECTED-ORDINARY-TERMINAL-INGRESS-APPROVAL-V1'
PROOF='ORIGINS-CORRECTED-ORDINARY-TERMINAL-INGRESS-PROOF-V1'
class SelectedOrdinaryTerminalIngress:
    def __init__(self,xp,runtime_sha,approval,tag,approval_key,now,*,explicit=False):
        need(explicit is True and type(xp) is SelectedHuntXP and type(xp.shared) is CorrectedOwnerFenceJournal and hashid(runtime_sha),'explicit exact corrected XP/terminal consumer')
        independent=[xp.j.deploy_key,*xp.j.keys.values(),*xp.keys.values(),*(xp.population.keys[k] for k in ('prepared','reservation','absence')),*xp.shared.keys.values(),xp.shared._coordinator]
        need(type(approval_key) is bytes and len(approval_key)==32 and any(approval_key) and approval_key not in independent,'independent ingress runtime approval')
        a=signed(approval,tag,approval_key,APPROVAL)
        need(a==dict(scope=xp.j.scope,runtimeSha=runtime_sha,xpPolicySha=digest(xp.approval[0]),terminalKeySha=digest(xp.keys['terminal']),issued=a['issued'],expires=a['expires'],review='explicit-corrected-ordinary-terminal-shared-xp-drop') and ticks(a['issued'])<=now<ticks(a['expires']),'wrong exact terminal ingress reviewed runtime')
        self.xp,self.j,self.runtime=xp,xp.j,runtime_sha;self.a=a;self.approval=(approval,tag,digest(approval_key));self.j.db.executescript("""
CREATE TABLE IF NOT EXISTS corrected_ordinary_terminal_ingress_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_ordinary_terminal_ingress(terminal TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,proof_sha TEXT UNIQUE NOT NULL);
""")
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO corrected_ordinary_terminal_ingress_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
        need(xp.terminal_ingress is None or xp.terminal_ingress.approval==self.approval,'changed exact XP terminal ingress');xp.terminal_ingress=self
    def _gate(self,now):
        self.xp._gate(now);need(self.j.db.in_transaction and self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_ordinary_terminal_ingress_policy WHERE id=1').fetchone()==self.approval,'inactive exact terminal ingress')
    def _proof(self,terminal,g,e,t):
        return digest(canonical([PROOF,self.j.scope,self.runtime,digest(self.approval[0]),terminal,g,e,t]))
    def accept(self,g,gt,e,et,t,tt,now):
        terminal=self.xp.terminal(g,gt,e,et,t,tt,now)
        with self.j.txn():
            self._gate(now);gen,eng,v=self.xp._terminal(terminal,now)
            proof=self._proof(terminal,v['generationSha'],v['engagementSha'],digest(t))
            row=self.j.db.execute('SELECT raw,mac,proof_sha FROM corrected_ordinary_terminal_ingress WHERE terminal=?',(terminal,)).fetchone();wanted=(t,tt,proof)
            if row is None:self.j.db.execute('INSERT INTO corrected_ordinary_terminal_ingress VALUES(?,?,?,?)',(terminal,*wanted))
            else:need(row==wanted,'changed exact terminal ingress replay')
            return terminal
    def accept_retained(self,t,tt,now):
        v=signed(t,tt,self.xp.keys['terminal'],TERM)
        with self.j.txn():
            self._gate(now);r=self.xp.population._row(v['slot'],v['generation'])
            need(r[0] in ('engaged','terminal','retired') and r[6] is not None and r[10] is not None and r[12]==v['battle'],'no committed native ordinary engagement')
            g,gt,e,et=r[6],r[7],r[10],r[11]
        return self.accept(g,gt,e,et,t,tt,now)
    def source_locked(self,terminal_sha,now):
        self._gate(now);terminal=hashid(terminal_sha);row=self.j.db.execute('SELECT raw,mac,proof_sha FROM corrected_ordinary_terminal_ingress WHERE terminal=?',(terminal,)).fetchone()
        need(row and digest(row[0])==terminal,'missing exact native terminal shared ingress')
        gen,eng,v=self.xp._terminal(terminal,now);need(signed(row[0],row[1],self.xp.keys['terminal'],TERM)==v and self._proof(terminal,v['generationSha'],v['engagementSha'],digest(row[0]))==row[2],'damaged shared terminal ingress')
        return dict(v,family=gen['family'],species=gen['species'],realm=gen['realm'].lower(),level=gen['level'],terminalSha=terminal,sourceRawSha=terminal,runtimeSha=self.runtime,ingressProofSha=row[2])

# Bounded native immutable file worker. No main-thread filesystem calls.
FILE='ORIGINS-CORRECTED-ORDINARY-TERMINAL-FILE-V1'
ACK='ORIGINS-CORRECTED-ORDINARY-TERMINAL-ACK-V1'
class TerminalFileWorker:
    def __init__(self,ingress,root,ack_key,*,explicit=False):
        import os,stat
        from pathlib import Path
        need(explicit is True and type(ingress) is SelectedOrdinaryTerminalIngress and isinstance(root,Path) and root==root.resolve(strict=True),'explicit private terminal file worker')
        keys=[ingress.j.deploy_key,*ingress.j.keys.values(),*ingress.xp.keys.values(),*ingress.xp.population.keys.values(),*ingress.xp.shared.keys.values(),ingress.xp.shared._coordinator]
        need(type(ack_key) is bytes and len(ack_key)==32 and any(ack_key) and ack_key not in keys and digest(ack_key)!=ingress.approval[2],'independent durable worker acknowledgement key')
        st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private terminal file worker directory')
        self.ingress,self.root,self.ack_key=ingress,root,ack_key;self.identity=(st.st_dev,st.st_ino,st.st_uid)
    def _current(self):
        import stat
        st=self.root.stat();need(self.root==self.root.resolve(strict=True) and (st.st_dev,st.st_ino,st.st_uid)==self.identity and stat.S_IMODE(st.st_mode)==0o700,'changed native terminal spool')
    def _read(self,path):
        import os,stat
        self._current();need(path.parent==self.root,'exact native terminal spool path')
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==self.identity[2] and 0<a.st_size<=8192,'unsafe native terminal receipt')
            with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(8193)
            b=os.fstat(fd);c=path.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns) and len(raw)==a.st_size,'changing native terminal source')
            self._current();return raw
        finally:os.close(fd)
    def _write(self,path,raw):
        import os,tempfile
        self._current();fd,tmp=tempfile.mkstemp(prefix='.ordinary-ack-',dir=self.root)
        try:
            with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
            self._current()
            try:os.link(tmp,path)
            except FileExistsError:pass
        finally:os.unlink(tmp)
        self._current();need(self._read(path)==raw,'different existing terminal ACK')
        pfd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(pfd)
        finally:os.close(pfd)
    def process(self,path,now):
        import json
        data=self._read(path);v=json.loads(data);need(type(v) is list and len(v)==2 and v[0]==FILE and type(v[1]) is dict and set(v[1])=={'raw','tag','runtimeSha'} and canonical(v)==data,'exact canonical native terminal file')
        body=v[1];need(body['runtimeSha']==self.ingress.runtime,'foreign native runtime')
        raw=bytes.fromhex(body['raw']);tag=body['tag'];terminal=digest(raw)
        need(path.name==digest(('origins-ordinary-terminal/'+terminal).encode())+'.receipt','wrong immutable native terminal file identity')
        self.ingress.accept_retained(raw,tag,now)
        with self.ingress.j.txn():source=self.ingress.source_locked(terminal,now)
        r=canonical([ACK,{k:source[k] for k in ('terminalSha','runtimeSha','ingressProofSha')}])
        ack=canonical(dict(raw=r.hex(),tag=hmac.digest(self.ack_key,r,'sha256').hex()))
        dest=self.root/(digest(('origins-ordinary-terminal-ack/'+terminal).encode())+'.receipt');self._write(dest,ack);return terminal
