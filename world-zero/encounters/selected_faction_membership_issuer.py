"""OFF explicit authenticated player faction creation/join/leave issuer.
Canonical competing factions within each realm, not realm identity or parties.
All persistent membership/lease/result records share the exact selected SQLite
transaction. Native commands are signed observed inputs, never client IDs.
"""
import json,os,re,stat,tempfile
from pathlib import Path
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_faction_worker import SelectedFactionWorker,MEMBERSHIP,_sign
from native_stage33_rewards import REALMS
APPROVAL='ORIGINS-CORRECTED-FACTION-ISSUER-APPROVAL-V1'
REQUEST='ORIGINS-CORRECTED-FACTION-NATIVE-REQUEST-V1'
REPLY='ORIGINS-CORRECTED-FACTION-NATIVE-REPLY-V1'
GROUP='ORIGINS-CORRECTED-FACTION-PUBLIC-GROUP-V1'
ASSIGN='ORIGINS-CORRECTED-FACTION-ASSIGNMENT-V1'
SOURCE='ORIGINS-CORRECTED-FACTION-ISSUED-MEMBER-SOURCE-V1'
CONTROL='ORIGINS-CORRECTED-FACTION-ISSUER-CONTROL-V1'
SCHEMA="""
CREATE TABLE IF NOT EXISTS selected_faction_issuer_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_issuer_frame(boot TEXT PRIMARY KEY,sequence INTEGER NOT NULL,observed INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_issuer_actor_clock(actor TEXT PRIMARY KEY,session TEXT NOT NULL,observed INTEGER NOT NULL,requestSha TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_issuer_request(nonce TEXT PRIMARY KEY,sha TEXT NOT NULL UNIQUE,raw BLOB NOT NULL,mac TEXT NOT NULL,result BLOB NOT NULL,result_mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_public_group(faction TEXT PRIMARY KEY,realm TEXT NOT NULL,name_key TEXT NOT NULL,creator TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,UNIQUE(realm,name_key),UNIQUE(realm,creator));
CREATE TABLE IF NOT EXISTS selected_faction_assignment_history(actor TEXT NOT NULL,revision INTEGER NOT NULL,sha TEXT NOT NULL UNIQUE,raw BLOB NOT NULL,mac TEXT NOT NULL,PRIMARY KEY(actor,revision));
CREATE TABLE IF NOT EXISTS selected_faction_assignment_head(actor TEXT PRIMARY KEY,revision INTEGER NOT NULL,sha TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_issued_member(event TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);
"""
class MembershipIssuer:
    def __init__(self,worker,approval,tag,approval_key,native_key,ledger_key,now,*,explicit=False):
        need(explicit is True and type(worker) is SelectedFactionWorker and getattr(worker,'_issuer',None) is None,'explicit exact faction command issuer')
        keys=[approval_key,native_key,ledger_key,worker.provider,worker.frame_key,worker.r.effect_key,worker.j.deploy_key,*worker.j.keys.values(),*worker.r.keys.values(),*worker.r.shared.keys.values(),worker.r.shared._coordinator]+([] if worker.r.fresh_origin_key is None else [worker.r.fresh_origin_key])
        need(all(type(k) is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys),'independent native command/issuer/provider keys')
        a=signed(approval,tag,approval_key,APPROVAL)
        need(a==dict(scope=worker.j.scope,workerApprovalSha=digest(worker.approval[0]),runtimeSha=worker.runtime,nativeRequestKey=digest(native_key),ledgerKey=digest(ledger_key),providerKey=digest(worker.provider),issued=a['issued'],expires=a['expires'],review='explicit-authenticated-public-faction-create-join-leave-no-party-inference') and ticks(a['issued'])<=now<ticks(a['expires'])<=worker.a['expires'],'wrong independent membership issuer approval')
        self.w,self.j,self.a,self.native,self.ledger=worker,worker.j,a,native_key,ledger_key;self.approval=(approval,tag,digest(approval_key))
        self.j.db.executescript(SCHEMA)
        with self.j.txn():
            self.w._gate(now);db=self.j.db;p=db.execute('SELECT raw,mac,pin FROM selected_faction_issuer_policy').fetchone()
            if not p:
                need(not db.execute('SELECT 1 FROM selected_faction_member_history').fetchone(),'no implicit prior external provider adoption')
                db.execute('INSERT INTO selected_faction_issuer_policy VALUES(1,?,?,?)',self.approval)
            self._gate(now)
        worker._issuer=self
    def _gate(self,now):
        self.w._gate(now);need(self.j.db.execute('SELECT raw,mac,pin FROM selected_faction_issuer_policy').fetchone()==self.approval and self.a['issued']<=ticks(now)<self.a['expires'],'inactive exact native issuer')
    def _request(self,raw,tag):
        q=signed(raw,tag,self.native,REQUEST)
        need(set(q)=={'scope','boot','nonce','actor','session','realm','profileKind','phase','characterLevel','profileRevision','profileProofSha','playerFileSha','action','arg','observed'} and q['scope']==self.j.scope and q['realm'] in REALMS and q['action'] in ('create','join','leave','status','list','heartbeat'),'exact observed native faction request')
        need(len(set(map(hexid,[q['boot'],q['nonce'],q['actor'],q['session'],self.j.scope['world'],self.j.scope['deployment']])))==6,'native faction request identity alias')
        need(type(q['characterLevel']) is int and 3<=q['characterLevel']<=10 and type(q['profileRevision']) is int and q['profileRevision']>0 and ticks(q['observed'])>=self.a['issued'] and hashid(q['profileProofSha'])!=hashid(q['playerFileSha']),'actual persisted character evidence')
        need(q['profileKind']=='origin' and q['phase']=='PAID' and q['characterLevel']==3 and q['profileRevision']==5 or q['profileKind']=='earned' and q['phase'] in ('HUNT_XP','DUNGEON_REWARD','SCOPE_MIGRATION'),'actual current PAID/earned character only')
        if q['action']=='create':need(type(q['arg']) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 _-]{1,22}[A-Za-z0-9]',q['arg']) is not None and '  ' not in q['arg'],'bounded public faction name')
        elif q['action']=='join':hexid(q['arg'])
        else:need(q['arg']=='none','unexpected faction command argument')
        return q
    def _group(self,faction):
        db=self.j.db;r=db.execute('SELECT realm,name_key,creator,raw,mac FROM selected_faction_public_group WHERE faction=?',(faction,)).fetchone()
        if not r:return None
        v=signed(r[3],r[4],self.ledger,GROUP);need(v['scope']==self.j.scope and v['faction']==faction and (v['realm'],v['name'].lower(),v['creator'])==r[:3] and v['realm'] in REALMS,'damaged public faction group')
        return v
    def _assignment(self,actor):
        db=self.j.db;h=db.execute('SELECT revision,sha FROM selected_faction_assignment_head WHERE actor=?',(actor,)).fetchone()
        if h is None:
            need(not db.execute('SELECT 1 FROM selected_faction_assignment_history WHERE actor=?',(actor,)).fetchone(),'missing durable membership head')
            return None
        r=db.execute('SELECT raw,mac,sha FROM selected_faction_assignment_history WHERE actor=? AND revision=?',(actor,h[0])).fetchone()
        need(r and h[1]==r[2]==digest(r[0]) and db.execute('SELECT MAX(revision) FROM selected_faction_assignment_history WHERE actor=?',(actor,)).fetchone()==(h[0],),'changed explicit faction assignment')
        v=signed(r[0],r[1],self.ledger,ASSIGN);need(v['scope']==self.j.scope and v['actor']==actor and v['revision']==h[0],'wrong assignment actor/revision')
        if h[0]>1:
            p=db.execute('SELECT sha FROM selected_faction_assignment_history WHERE actor=? AND revision=?',(actor,h[0]-1)).fetchone();need(p==(v['previousSha'],),'missing earlier faction assignment')
        if v['faction']!='none':need(self._group(v['faction'])['realm']==v['realm'],'wrong retained group realm')
        return v,r[2]
    def _assign(self,q,old,faction,sha,now):
        rev=1 if old is None else old[0]['revision']+1;v=dict(scope=self.j.scope,actor=q['actor'],realm=q['realm'],faction=faction,revision=rev,previousSha='none' if old is None else old[1],requestSha=sha,observed=now)
        raw,tag=_sign(ASSIGN,v,self.ledger);d=digest(raw);db=self.j.db
        db.execute('INSERT INTO selected_faction_assignment_history VALUES(?,?,?,?,?)',(q['actor'],rev,d,raw,tag));db.execute('INSERT INTO selected_faction_assignment_head VALUES(?,?,?) ON CONFLICT(actor) DO UPDATE SET revision=excluded.revision,sha=excluded.sha',(q['actor'],rev,d));return v,d
    def _provider(self,q,assignment,sha,now,action):
        current=self.w._heads().get(q['actor']);prior,ps=(None,'none') if current is None else current
        if action=='revoke':
            if prior is None or prior['action']=='revoke':return
            session=prior['session'];realm=prior['realm'];faction=prior['faction']
        else:
            faction=assignment[0]['faction'];session=q['session'];realm=q['realm']
            if prior and prior['action']=='join' and prior['session']==session and prior['faction']==faction and prior['realm']==realm and now+120<prior['expires'] and self.current_boot_member(prior,q['boot']):return
        rev=1 if prior is None else prior['revision']+1;event=digest(canonical([SOURCE,self.j.scope,q['actor'],q['nonce'],rev,action]))[:32];hexid(event)
        v=dict(scope=self.j.scope,actor=q['actor'],session=session,realm=realm,faction=faction,event=event,revision=rev,previousSha=ps,action=action,issued=now,expires=min(now+240,self.a['expires'],self.w.a['expires']))
        raw,tag=_sign(MEMBERSHIP,v,self.w.provider);need(self.w._ingest_locked(raw,tag,now,self)==action,'independent provider membership issuance failed')
        s,st=_sign(SOURCE,dict(scope=self.j.scope,event=event,providerSha=digest(raw),requestSha=sha,assignmentSha=assignment[1]),self.ledger);self.j.db.execute('INSERT INTO selected_faction_issued_member VALUES(?,?,?)',(event,s,st))
    def current_boot_member(self,v,boot):
        """A retained explicit assignment survives restart; current lease does
        not claim a new native boot until actual fresh actor heartbeat/command."""
        db=self.j.db;row=db.execute('SELECT raw,mac FROM selected_faction_issued_member WHERE event=?',(v['event'],)).fetchone()
        if not row:return False
        source=signed(row[0],row[1],self.ledger,SOURCE);r=db.execute('SELECT raw,mac,sha FROM selected_faction_issuer_request WHERE sha=?',(source['requestSha'],)).fetchone()
        return bool(r and digest(r[0])==r[2]==source['requestSha'] and self._request(r[0],r[1])['boot']==boot)
    def verify_heads(self,heads):
        """Called under same worker transaction. Prevent unsigned provider event
        admission on explicit issuer mode, including after worker reopen."""
        db=self.j.db
        for actor,(v,sha) in heads.items():
            row=db.execute('SELECT raw,mac FROM selected_faction_issued_member WHERE event=?',(v['event'],)).fetchone();need(row,'missing exact native-issued provider lineage')
            s=signed(row[0],row[1],self.ledger,SOURCE);need(s['scope']==self.j.scope and s['event']==v['event'] and s['providerSha']==sha,'changed provider source')
            req=db.execute('SELECT raw,mac,sha FROM selected_faction_issuer_request WHERE sha=?',(s['requestSha'],)).fetchone();need(req and digest(req[0])==req[2]==s['requestSha'],'missing native membership input')
            q=self._request(req[0],req[1]);a=db.execute('SELECT raw,mac,sha FROM selected_faction_assignment_history WHERE sha=?',(s['assignmentSha'],)).fetchone()
            need(a and digest(a[0])==a[2]==s['assignmentSha'] and q['actor']==actor,'missing durable explicit membership')
            assign=signed(a[0],a[1],self.ledger,ASSIGN)
            need(assign['actor']==actor and ((v['action']=='join' and assign['faction']==v['faction'] and assign['realm']==v['realm'] and q['session']==v['session']) or (v['action']=='revoke' and assign['faction']=='none' and q['action']=='leave')),'changed explicit assignment/provider lineage')
    def control(self,now,boot):
        with self.j.txn():
            self._gate(now);hexid(boot);need(boot not in (self.j.scope['world'],self.j.scope['deployment']),'exact native issuer boot')
            self.w._heads() # independently retained provider membership source must still verify
            expires=min(now+12,self.a['expires'],self.w.a['expires'],self.j.a['expires']);need(now<expires,'expired faction issuer control')
            db=self.j.db;row=db.execute('SELECT sequence,observed FROM selected_faction_issuer_frame WHERE boot=?',(boot,)).fetchone();need(row is None or row[1]<=now,'rolled native issuer clock');seq=1 if row is None else row[0]+1
            db.execute('INSERT INTO selected_faction_issuer_frame VALUES(?,?,?) ON CONFLICT(boot) DO UPDATE SET sequence=excluded.sequence,observed=excluded.observed',(boot,seq,now))
            return _sign(CONTROL,dict(scope=self.j.scope,boot=boot,runtimeSha=self.w.runtime,nativeRequestKey=digest(self.native),ledgerKey=digest(self.ledger),sequence=seq,observed=now,expires=expires),self.ledger)
    def process(self,raw,tag,now,boot):
        with self.j.txn():
            self._gate(now);q=self._request(raw,tag);need(q['boot']==hexid(boot) and q['observed']<=now,'wrong current native faction boot/clock')
            sha=digest(raw);db=self.j.db;old=db.execute('SELECT sha,raw,mac,result,result_mac FROM selected_faction_issuer_request WHERE nonce=?',(q['nonce'],)).fetchone()
            if old:
                need(old[:3]==(sha,raw,tag),'changed native faction request replay');result=signed(old[3],old[4],self.ledger,REPLY);need(result['requestSha']==sha,'changed retained result');return old[3:]
            need(now-q['observed']<=40,'stale native membership command')
            clock=db.execute('SELECT session,observed,requestSha FROM selected_faction_issuer_actor_clock WHERE actor=?',(q['actor'],)).fetchone()
            if clock:
                prior=db.execute('SELECT raw,mac,sha FROM selected_faction_issuer_request WHERE sha=?',(clock[2],)).fetchone();need(prior and digest(prior[0])==prior[2]==clock[2],'missing exact native actor clock')
                oldq=self._request(prior[0],prior[1]);need((oldq['actor'],oldq['session'],oldq['observed'])==(q['actor'],clock[0],clock[1]) and (q['observed']>clock[1] or q['observed']==clock[1] and q['session']==clock[0]),'stale/replaced native actor session')
            current=self._assignment(q['actor']);active=current is not None and current[0]['faction']!='none';action=q['action'];code='unavailable';group=None;groups=[]
            if active:need(current[0]['realm']==q['realm'],'actual character realm changed while enrolled')
            if action=='create':
                if active:code='already_member';group=self._group(current[0]['faction'])
                elif db.execute('SELECT 1 FROM selected_faction_public_group WHERE realm=? AND (name_key=? OR creator=?)',(q['realm'],q['arg'].lower(),q['actor'])).fetchone():code='name_or_creator_exists'
                elif db.execute('SELECT COUNT(*) FROM selected_faction_public_group WHERE realm=?',(q['realm'],)).fetchone()[0]>=64:code='realm_capacity'
                else:
                    faction=digest(canonical([GROUP,self.j.scope,q['realm'],q['actor'],q['nonce']]))[:32];hexid(faction);need(faction not in (q['actor'],q['session'],q['nonce'],self.j.scope['world'],self.j.scope['deployment']),'group identity alias')
                    group=dict(scope=self.j.scope,faction=faction,realm=q['realm'],name=q['arg'],creator=q['actor'],created=now,requestSha=sha);g,gt=_sign(GROUP,group,self.ledger)
                    db.execute('INSERT INTO selected_faction_public_group VALUES(?,?,?,?,?,?)',(faction,q['realm'],q['arg'].lower(),q['actor'],g,gt));current=self._assign(q,current,faction,sha,now);self._provider(q,current,sha,now,'join');code='created'
            elif action=='join':
                if active:code='already_member';group=self._group(current[0]['faction'])
                else:
                    group=self._group(q['arg'])
                    if group is None or group['realm']!=q['realm']:code='unknown_group';group=None
                    else:current=self._assign(q,current,group['faction'],sha,now);self._provider(q,current,sha,now,'join');code='joined'
            elif action=='leave':
                if not active:code='not_member'
                else:current=self._assign(q,current,'none',sha,now);self._provider(q,current,sha,now,'revoke');code='left'
            elif action in ('status','heartbeat'):
                if active:
                    group=self._group(current[0]['faction']);self._provider(q,current,sha,now,'join');code='member'
                else:code='not_member'
            elif action=='list':
                for faction, in db.execute('SELECT faction FROM selected_faction_public_group WHERE realm=? ORDER BY name_key LIMIT 12',(q['realm'],)):
                    g=self._group(faction);groups.append(dict(faction=g['faction'],name=g['name']))
                code='list'
            v=dict(scope=self.j.scope,boot=boot,actor=q['actor'],session=q['session'],requestSha=sha,action=action,result=code,group=None if group is None else dict(faction=group['faction'],name=group['name']),groups=groups,observed=now)
            body,st=_sign(REPLY,v,self.ledger);db.execute('INSERT INTO selected_faction_issuer_request VALUES(?,?,?,?,?,?)',(q['nonce'],sha,raw,tag,body,st))
            db.execute('INSERT INTO selected_faction_issuer_actor_clock VALUES(?,?,?,?) ON CONFLICT(actor) DO UPDATE SET session=excluded.session,observed=excluded.observed,requestSha=excluded.requestSha',(q['actor'],q['session'],q['observed'],sha))
            return body,st
class MembershipFileWorker:
    def __init__(self,issuer,root,*,explicit=False):
        need(explicit is True and type(issuer) is MembershipIssuer and isinstance(root,Path) and root==root.resolve(strict=True),'explicit issuer spool')
        st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private native faction request root');self.i,self.root,self.id=issuer,root,(st.st_dev,st.st_ino,st.st_uid)
    def _current(self):
        s=self.root.stat();need(self.root==self.root.resolve(strict=True) and stat.S_IMODE(s.st_mode)==0o700 and (s.st_dev,s.st_ino,s.st_uid)==self.id,'changed native faction spool')
    def _read(self,path):
        self._current();need(path.parent==self.root,'exact faction file path');fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==self.id[2] and 0<a.st_size<=16384,'unsafe faction file')
            with os.fdopen(os.dup(fd),'rb') as f:r=f.read(16385)
            b=os.fstat(fd);c=path.lstat();need(len(r)==a.st_size and (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns),'changed native faction file')
            self._current();return r
        finally:os.close(fd)
    def _put(self,path,raw):
        self._current();fd,tmp=tempfile.mkstemp(prefix='.faction-reply-',dir=self.root)
        try:
            with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
            try:os.link(tmp,path)
            except FileExistsError:pass
        finally:os.unlink(tmp)
        need(self._read(path)==raw,'changed immutable faction response')
        fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)
    def poll(self,now,boot,*,limit=64):
        self._current();need(type(limit) is int and 1<=limit<=128,'bounded faction membership poll');files=sorted(self.root.glob('faction-request-*.receipt'));need(len(files)<=8192,'bounded faction request spool');pending=[]
        for path in files:
            try:
                data=self._read(path);v=json.loads(data);need(type(v)is dict and set(v)=={'raw','tag'} and canonical(v)==data,'exact faction source envelope')
                raw=bytes.fromhex(v['raw']);tag=v['tag'];sha=digest(raw);need(path.name=='faction-request-'+sha+'.receipt','wrong immutable faction source');q=self.i._request(raw,tag)
                dest=self.root/('faction-reply-'+sha+'.receipt')
                if dest.exists():
                    # Already durably accepted; remove only expired heartbeat
                    # wire pair after revalidating exact signed stored reply.
                    if q['action']=='heartbeat' and now>q['observed']+180:
                        r=self.i.j.db.execute('SELECT raw,mac,result,result_mac FROM selected_faction_issuer_request WHERE sha=?',(sha,)).fetchone()
                        if r and r[:2]==(raw,tag) and self._read(dest)==canonical(dict(raw=r[2].hex(),tag=r[3])):path.unlink();dest.unlink()
                    continue
                if q['boot']!=boot:continue
                pending.append((q['observed'],q['action']=='heartbeat',sha,path,raw,tag))
            except (ValueError,TypeError,KeyError,OSError):continue
        accepted=[]
        for _,_,sha,path,raw,tag in sorted(pending)[:limit]:
            try:r,rt=self.i.process(raw,tag,now,boot);self._put(self.root/('faction-reply-'+sha+'.receipt'),canonical(dict(raw=r.hex(),tag=rt)));accepted.append(sha)
            except (ValueError,TypeError,KeyError,OSError):continue
        self.publish(now,boot);return tuple(accepted)
    def publish(self,now,boot):
        """Read-only bootstrap control publication, no native requests executed."""
        self._current();raw,tag=self.i.control(now,boot);wire=canonical(dict(raw=raw.hex(),tag=tag));fd,tmp=tempfile.mkstemp(prefix='.faction-issuer-control-',dir=self.root)
        try:
            with os.fdopen(fd,'wb') as f:f.write(wire);f.flush();os.fsync(f.fileno())
            self._current();os.replace(tmp,self.root/'faction-issuer-control.receipt');d=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:os.fsync(d)
            finally:os.close(d)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        return digest(wire)
