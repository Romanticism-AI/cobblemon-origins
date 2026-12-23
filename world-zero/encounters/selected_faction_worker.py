"""OFF exact selected faction membership transport.
Only independent membership provider events, actual admitted original duo, and
signed first winning capstone completion can produce a health lease. No
scoreboard/team/party fallback, generated membership, or native mutation.
"""
import hmac,json,os,re,stat,tempfile
from pathlib import Path
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from native_stage33_rewards import BIND,FACTION_EFFECT,REALMS
from selected_guardian_journal import SITES
from selected_guardian_rewards import SelectedRewards
APPROVAL='ORIGINS-CORRECTED-FACTION-WORKER-APPROVAL-V1'
MEMBERSHIP='ORIGINS-CORRECTED-INDEPENDENT-FACTION-MEMBERSHIP-V1'
FRAME='ORIGINS-CORRECTED-FACTION-NATIVE-CONTROL-V1'
DECISION='ORIGINS-CORRECTED-FACTION-ADMISSION-DECISION-V1'
SCHEMA="""
CREATE TABLE IF NOT EXISTS selected_faction_worker_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_member_history(event TEXT PRIMARY KEY,actor TEXT NOT NULL,revision INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,sha TEXT NOT NULL UNIQUE,UNIQUE(actor,revision));
CREATE TABLE IF NOT EXISTS selected_faction_member_head(actor TEXT PRIMARY KEY,event TEXT NOT NULL UNIQUE,revision INTEGER NOT NULL,sha TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_admission_decision(run TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_binding_source(run TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_faction_frame_head(boot TEXT PRIMARY KEY,sequence INTEGER NOT NULL,observed INTEGER NOT NULL);
"""
def _sign(domain,v,k):
    r=canonical([domain,v]);return r,hmac.digest(k,r,'sha256').hex()
class SelectedFactionWorker:
    def __init__(self,rewards,approval,tag,approval_key,provider_key,frame_key,runtime,now,*,explicit=False,fixture=False):
        need(explicit is True and type(rewards) is SelectedRewards and rewards.effect_key is not None and ((fixture is True and 'survey' not in rewards.journal.keys) or (fixture is False and 'survey' in rewards.journal.keys and rewards.corrected)),'exact independently selected faction worker')
        keys=[approval_key,provider_key,frame_key,rewards.effect_key,rewards.journal.deploy_key,*rewards.journal.keys.values(),*rewards.keys.values(),*rewards.shared.keys.values(),rewards.shared._coordinator]
        if rewards.fresh_origin_key is not None:keys.append(rewards.fresh_origin_key)
        need(all(type(k) is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys),'independent membership/provider/lease/frame keys')
        hashid(runtime);a=signed(approval,tag,approval_key,APPROVAL)
        need(a==dict(scope=rewards.journal.scope,rewardPolicySha=digest(rewards.policy[0]),providerKey=digest(provider_key),frameKey=digest(frame_key),effectKey=digest(rewards.effect_key),runtimeSha=runtime,issued=a['issued'],expires=a['expires'],review='explicit-independent-current-faction-membership-provider-no-native-grant') and ticks(a['issued'])<=now<ticks(a['expires'])<=a['issued']+1440000,'exact independent faction deployment approval')
        self.r,self.j,self.a,self.provider,self.frame_key,self.runtime=rewards,rewards.journal,a,provider_key,frame_key,runtime
        self.approval=(approval,tag,digest(approval_key));self.j.db.executescript(SCHEMA)
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO selected_faction_worker_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
    def _gate(self,now):
        self.r._gate(now);need(self.j.db.in_transaction and self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM selected_faction_worker_policy').fetchone()==self.approval,'inactive exact faction worker')
    def _member(self,raw,tag):
        v=signed(raw,tag,self.provider,MEMBERSHIP)
        need(set(v)=={'scope','actor','session','realm','faction','event','revision','previousSha','action','issued','expires'} and v['scope']==self.j.scope and v['realm'] in REALMS and v['action'] in ('join','revoke'),'exact independent member event')
        ids=[v[k] for k in ('actor','session','faction','event')]+[self.j.scope['world'],self.j.scope['deployment']];need(len(set(map(hexid,ids)))==len(ids),'member alias')
        need(type(v['revision']) is int and 1<=v['revision']<=2**63-1 and self.a['issued']<=ticks(v['issued'])<ticks(v['expires'])<=v['issued']+300,'member revision/window')
        if v['revision']==1:need(v['previousSha']=='none' and v['action']=='join','initial join only')
        else:hashid(v['previousSha'])
        return v
    def _heads(self):
        db=self.j.db;all_actors={x[0] for x in db.execute('SELECT DISTINCT actor FROM selected_faction_member_history')};rows=db.execute('SELECT actor,event,revision,sha FROM selected_faction_member_head ORDER BY actor LIMIT 4097').fetchall()
        need(len(rows)<=4096 and all_actors=={x[0] for x in rows},'missing/extra membership head')
        result={}
        for actor,event,rev,sha in rows:
            h=db.execute('SELECT actor,revision,raw,mac,sha FROM selected_faction_member_history WHERE event=?',(event,)).fetchone()
            need(h and h[:2]==(actor,rev) and sha==h[4]==digest(h[2]) and db.execute('SELECT MAX(revision) FROM selected_faction_member_history WHERE actor=?',(actor,)).fetchone()==(rev,),'changed retained membership head')
            v=self._member(h[2],h[3]);need((v['actor'],v['event'],v['revision'])==(actor,event,rev),'membership head alias')
            if rev>1:
                prev=db.execute('SELECT raw,mac,sha FROM selected_faction_member_history WHERE actor=? AND revision=?',(actor,rev-1)).fetchone()
                need(prev and prev[2]==v['previousSha']==digest(prev[0]) and self._member(prev[0],prev[1])['actor']==actor,'missing membership predecessor')
            result[actor]=(v,sha)
        table=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='selected_faction_issuer_policy'").fetchone()
        if table and db.execute('SELECT 1 FROM selected_faction_issuer_policy').fetchone():
            issuer=getattr(self,'_issuer',None);need(issuer is not None,'independent native issuer not reopened');issuer.verify_heads(result)
        return result
    def ingest(self,raw,tag,now):
        with self.j.txn():return self._ingest_locked(raw,tag,now,None)
    def _ingest_locked(self,raw,tag,now,issuer):
        # Once explicitly bound, only the same-file independent command issuer
        # can mint membership. Existing external-only approval remains separate.
        table=self.j.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='selected_faction_issuer_policy'").fetchone()
        if table and self.j.db.execute('SELECT 1 FROM selected_faction_issuer_policy').fetchone():
            need(issuer is not None and getattr(self,'_issuer',None) is issuer,'independent command issuer required')
        self._gate(now);v=self._member(raw,tag);need(v['issued']<=now<v['expires'] and now-v['issued']<=40,'stale provider membership')
        old=self._heads().get(v['actor']);sha=digest(raw)
        if old and old[1]==sha:return 'replay'
        if old:
            prior,pr=old;need(v['revision']==prior['revision']+1 and v['previousSha']==pr and v['issued']>=prior['issued'],'stale or forked member event')
            if v['action']=='revoke':need(prior['action']=='join' and all(prior[k]==v[k] for k in ('actor','session','realm','faction')),'wrong revoked membership')
        else:need(v['revision']==1 and v['action']=='join','missing original member event')
        need(not any(a!=v['actor'] and q['action']=='join' and q['issued']<=now<q['expires'] and q['session']==v['session'] for a,(q,_) in self._heads().items()),'active session alias')
        db=self.j.db;need(not db.execute('SELECT 1 FROM selected_faction_member_history WHERE event=?',(v['event'],)).fetchone(),'member event replay alias')
        db.execute('INSERT INTO selected_faction_member_history VALUES(?,?,?,?,?,?)',(v['event'],v['actor'],v['revision'],raw,tag,sha))
        db.execute('INSERT INTO selected_faction_member_head VALUES(?,?,?,?) ON CONFLICT(actor) DO UPDATE SET event=excluded.event,revision=excluded.revision,sha=excluded.sha',(v['actor'],v['event'],v['revision'],sha))
        return v['action']
    def bind_admitted(self,run,now,boot=None):
        """Atomic original selected pair binding; missing/different membership
        durably declines this admission, never becomes eligible on late replay."""
        with self.j.txn():
            self._gate(now);p,row=self.j._row(run,now);a=self.j._admission(p,row[2],row[3]);realm,level=SITES[p['site']]
            if level!=10 or p['mode']!='pair':return None
            db=self.j.db;admission=digest(row[2]);issuer=getattr(self,'_issuer',None)
            if issuer is not None:hexid(boot)
            prior=db.execute('SELECT raw,mac FROM selected_faction_admission_decision WHERE run=?',(run,)).fetchone()
            if prior:
                d=signed(prior[0],prior[1],self.frame_key,DECISION)
                need(d['scope']==self.j.scope and d['run']==run and d['admissionSha']==admission and d['admitted']==a['observed'] and d['decided']<=now,'changed faction admission decision')
                if d['bindingSha'] is None:return None
                existing=db.execute('SELECT raw,mac FROM native33_reward_faction_binding WHERE run=?',(run,)).fetchone()
                need(existing and digest(existing[0])==d['bindingSha'],'missing original positive faction decision');return d['bindingSha']
            need(row[4]=='admitted','original selected admission only')
            def decide(binding):
                body=dict(scope=self.j.scope,run=run,admissionSha=admission,admitted=a['observed'],decided=now,bindingSha=binding)
                if issuer is not None:body['boot']=boot
                raw,tag=_sign(DECISION,body,self.frame_key)
                db.execute('INSERT INTO selected_faction_admission_decision VALUES(?,?,?)',(run,raw,tag));return binding
            # New binding must be evaluated in the native admission tick. A
            # crash/replay after that tick never retroactively joins the faction.
            if now!=a['observed']:return decide(None)
            heads=self._heads();members=[]
            for actor,session,_ in p['seats']:
                m=heads.get(actor)
                if m is None:return decide(None)
                v,sha=m
                if v['action']!='join' or v['session']!=session or v['realm']!=realm or not v['issued']<=now<v['expires'] or issuer is not None and not issuer.current_boot_member(v,boot):return decide(None)
                members.append((v,sha))
            if members[0][0]['faction']!=members[1][0]['faction']:return decide(None)
            faction=members[0][0]['faction'];proofs=[x[1] for x in members];need(len(set(proofs))==2,'distinct original memberships')
            body=dict(scope=self.j.scope,run=run,realm=realm,faction=faction,admissionSha=admission,roster=[x[:2] for x in p['seats']],observed=now,memberships=proofs)
            raw,tag=_sign(BIND,body,self.r.keys['binding']);src,st=_sign(BIND,body,self.frame_key)
            db.execute('INSERT OR IGNORE INTO native33_reward_faction_binding VALUES(?,?,?)',(run,raw,tag));need(db.execute('SELECT raw,mac FROM native33_reward_faction_binding WHERE run=?',(run,)).fetchone()==(raw,tag),'changed original faction binding')
            db.execute('INSERT OR IGNORE INTO selected_faction_binding_source VALUES(?,?,?)',(run,src,st));need(db.execute('SELECT raw,mac FROM selected_faction_binding_source WHERE run=?',(run,)).fetchone()==(src,st),'changed independent binding source')
            return decide(digest(raw))
    def _winners(self,now):
        db=self.j.db;bindings=db.execute('SELECT run,raw,mac FROM native33_reward_faction_binding ORDER BY run LIMIT 4097').fetchall()
        need(len(bindings)<=4096 and {r[0] for r in bindings}=={x[0] for x in db.execute('SELECT run FROM selected_faction_binding_source')},'missing independent capstone membership source')
        winning={}
        for run,raw,tag in bindings:
            b=self.r._envelope(raw,tag,'binding',BIND,now,False);s=db.execute('SELECT raw,mac FROM selected_faction_binding_source WHERE run=?',(run,)).fetchone()
            need(s and signed(s[0],s[1],self.frame_key,BIND)==b,'changed independently bound original duo')
            d=db.execute('SELECT raw,mac FROM selected_faction_admission_decision WHERE run=?',(run,)).fetchone();need(d,'missing same-tick positive faction decision')
            decision=signed(d[0],d[1],self.frame_key,DECISION);expected=dict(scope=self.j.scope,run=run,admissionSha=b['admissionSha'],admitted=b['observed'],decided=b['observed'],bindingSha=digest(raw));issuer=getattr(self,'_issuer',None)
            if issuer is not None:expected['boot']=hexid(decision['boot'])
            need(decision==expected,'changed same-tick positive faction decision')
            p,row=self.j._row(run,now);a=self.j._admission(p,row[2],row[3])
            need(b['scope']==self.j.scope and b['run']==run and p['mode']=='pair' and SITES[p['site']]==(b['realm'],10) and b['admissionSha']==digest(row[2]) and b['observed']==a['observed'] and b['roster']==[x[:2] for x in p['seats']] and len(b['memberships'])==2,'changed original capstone binding')
            for (actor,session),membership in zip(b['roster'],b['memberships']):
                h=db.execute('SELECT raw,mac,sha FROM selected_faction_member_history WHERE sha=?',(membership,)).fetchone()
                need(h and digest(h[0])==h[2]==membership,'missing original membership proof')
                m=self._member(h[0],h[1]);need(m['actor']==actor and m['session']==session and m['realm']==b['realm'] and m['faction']==b['faction'] and m['action']=='join' and m['issued']<=a['observed']<m['expires'] and (issuer is None or issuer.current_boot_member(m,decision['boot'])),'damaged original member lineage')
            if row[4]!='complete':continue
            proof=self.j._completion(run,now);candidate=(proof['completed'],run,b['faction'],canonical(proof));realm=b['realm']
            if realm not in winning or candidate<winning[realm]:winning[realm]=candidate
        for realm,(_,run,faction,lineage) in winning.items():
            db.execute('INSERT OR IGNORE INTO native33_reward_faction VALUES(?,?,?,?)',(realm,run,faction,lineage))
            need(db.execute('SELECT run,faction,lineage FROM native33_reward_faction WHERE realm=?',(realm,)).fetchone()==(run,faction,lineage),'changed first winning faction')
        need({x[0] for x in db.execute('SELECT realm FROM native33_reward_faction')}==set(winning),'missing retained first winning faction')
        return winning
    def frame(self,now,boot):
        with self.j.txn():
            self._gate(now);hexid(boot);need(boot not in (self.j.scope['world'],self.j.scope['deployment']),'exact boot')
            heads=self._heads();winners=self._winners(now);limit=min(now+12,self.a['expires'],self.j.a['expires']);need(now<limit,'expired faction control')
            rows=[]
            for actor,(m,sha) in heads.items():
                if m['action']!='join' or not m['issued']<=now<m['expires'] or m['realm'] not in winners:continue
                issuer=getattr(self,'_issuer',None)
                if issuer is not None and not issuer.current_boot_member(m,boot):continue
                _,run,faction,lineage=winners[m['realm']]
                if faction!=m['faction']:continue
                expires=min(limit,m['expires']);lease=dict(scope=self.j.scope,realm=m['realm'],faction=faction,actor=actor,session=m['session'],maxHealthBasisPoints=200,observed=now,expires=expires,credentialProofSha=digest(lineage))
                raw,tag=_sign(FACTION_EFFECT,lease,self.r.effect_key);rows.append(dict(raw=raw.hex(),tag=tag,membershipSha=sha))
            need(len(rows)<=50,'bounded active faction native roster')
            db=self.j.db;h=db.execute('SELECT sequence,observed FROM selected_faction_frame_head WHERE boot=?',(boot,)).fetchone();seq=1 if h is None else h[0]+1;need(h is None or h[1]<=now,'faction native frame clock rollback')
            db.execute('INSERT INTO selected_faction_frame_head VALUES(?,?,?) ON CONFLICT(boot) DO UPDATE SET sequence=excluded.sequence,observed=excluded.observed',(boot,seq,now))
            return _sign(FRAME,dict(scope=self.j.scope,runtimeSha=self.runtime,boot=boot,sequence=seq,observed=now,expires=limit,rows=rows),self.frame_key)
class FactionFileWorker:
    def __init__(self,worker,root,*,explicit=False):
        need(explicit is True and type(worker) is SelectedFactionWorker and isinstance(root,Path) and root==root.resolve(strict=True),'explicit private faction control')
        st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private faction root')
        self.w,self.root,self.identity=worker,root,(st.st_dev,st.st_ino,st.st_uid)
    def _current(self):
        st=self.root.stat();need(self.root==self.root.resolve(strict=True) and stat.S_IMODE(st.st_mode)==0o700 and (st.st_dev,st.st_ino,st.st_uid)==self.identity,'changed faction root')
    def _membership_file(self,path):
        self._current();need(path.parent==self.root and re.fullmatch(r'membership-[0-9a-f]{64}\.receipt',path.name),'exact immutable membership source')
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_uid==self.identity[2] and a.st_nlink==1 and 0<a.st_size<=16384,'unsafe independent membership source')
            with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(16385)
            b=os.fstat(fd);c=path.lstat();need(len(raw)==a.st_size and (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns),'changed membership source')
            self._current();v=json.loads(raw);need(type(v) is dict and set(v)=={'raw','tag'} and canonical(v)==raw,'membership file envelope')
            body=bytes.fromhex(v['raw']);tag=v['tag'];need(v['raw']==body.hex() and path.name=='membership-'+digest(body)+'.receipt','wrong membership source digest')
            return body,tag,self.w._member(body,tag)
        finally:os.close(fd)
    def poll(self,now,boot,*,limit=64):
        """Actual outer worker supplies authenticated saved clock and boot.
        Independent provider writes immutable signed membership sources only."""
        self._current();need(type(limit) is int and 1<=limit<=128,'bounded faction worker poll')
        paths=sorted(self.root.glob('membership-*.receipt'));need(len(paths)<=8192,'bounded provider source spool')
        pending=[]
        for path in paths:
            try:
                raw,tag,v=self._membership_file(path)
                old=self.w.j.db.execute('SELECT raw,mac,sha FROM selected_faction_member_history WHERE event=?',(v['event'],)).fetchone()
                if old is not None:
                    need(old==(raw,tag,digest(raw)),'changed retained membership event')
                    # Exact immutable raw remains retained in SQLite. Remove
                    # only obsolete accepted source files, never unaccepted or
                    # current provider records.
                    head=self.w.j.db.execute('SELECT event FROM selected_faction_member_head WHERE actor=?',(v['actor'],)).fetchone()
                    if v['expires']<=now and head and head!=(v['event'],):self._current();path.unlink()
                    continue
                pending.append((v['issued'],v['actor'],v['revision'],raw,tag))
            except (ValueError,TypeError,KeyError,OSError):continue
        accepted=[]
        for _,_,_,raw,tag in sorted(pending)[:limit]:
            try:accepted.append((digest(raw),self.w.ingest(raw,tag,now)))
            except (ValueError,TypeError,KeyError,OSError):continue
        return dict(accepted=tuple(accepted),frameSha=self.publish(now,boot))
    def publish(self,now,boot):
        self._current();raw,tag=self.w.frame(now,boot);body=canonical(dict(raw=raw.hex(),tag=tag));need(len(body)<=262144,'bounded faction control')
        path=self.root/'faction-control.receipt';fd,tmp=tempfile.mkstemp(prefix='.faction-control-',dir=self.root)
        try:
            with os.fdopen(fd,'wb') as f:f.write(body);f.flush();os.fsync(f.fileno())
            self._current();os.replace(tmp,path);pfd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:os.fsync(pfd)
            finally:os.close(pfd)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        self._current();return digest(body)
