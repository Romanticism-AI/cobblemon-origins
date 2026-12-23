"""OFF actual signed native DROP control/owner profile/freeze worker.
Uses the existing selected ordinary terminal ingress + immutable drop roll;
never manufactures a defeat, a native profile, an item or a STARTED permit.
Single corrected owner journal. No game-thread I/O."""
import hmac,json,os,stat,tempfile
from pathlib import Path
from uuid import UUID,uuid4
from corrected_owner_fence import Plan,canonical,need,uid,tick,sh,DOMAIN
from corrected_drop_journal import CorrectedDropJournal,parse_plan
from corrected_drop_transport import CorrectedDropTransport,auth,read_native_spool,consume_projection,consume_receipt,QUOTE
from corrected_drop_book import h
from corrected_progression_worker import CorrectedProgressionWorker
CONTROL='origins/corrected-drop-control/1'
INGRESS='origins/corrected-drop-native-ingress/1'
REVIEW='origins/corrected-drop-native-source-review/1'

def _wire(x,maxlen=16384):
    need(type(x)is dict and set(x)=={'raw','tag'} and type(x['raw'])is str and type(x['tag'])is str,'exact DROP wire')
    try:b=bytes.fromhex(x['raw']);t=bytes.fromhex(x['tag'])
    except ValueError as e:raise ValueError('invalid DROP wire') from e
    need(b.hex()==x['raw'] and t.hex()==x['tag'] and 1<=len(b)<=maxlen and len(t)==32,'canonical DROP wire bytes')
    return b,t

def _envelope(raw,tag):return dict(raw=raw.hex(),tag=tag.hex())

def _private_dir(path):
    need(isinstance(path,Path) and path.is_absolute() and path==path.resolve(strict=True),'exact private DROP directory')
    s=path.stat();need(stat.S_ISDIR(s.st_mode) and stat.S_IMODE(s.st_mode)==0o700 and s.st_uid==os.getuid(),'private DROP directory custody');return (s.st_dev,s.st_ino,s.st_uid)

class CorrectedDropNativeWorker:
    def __init__(self,progression,root,proof_root,playerdata,boot,ingress,control,review_raw,review_tag,review_key,book,*,explicit=False):
        need(explicit is True and type(progression)is CorrectedProgressionWorker and uid(boot) and boot==progression.boot,'exact actual selected progression worker')
        self.progression=progression;self.common=progression.shared;self.ingress,self.control=ingress,control
        keys={self.common._coordinator,*self.common.keys.values(),progression.key,*progression.rewards.keys.values(),*progression.xp.keys.values(),progression.rewards.fresh_origin_key,progression.xp.j.deploy_key,*progression.xp.j.keys.values(),*progression.xp.population.keys.values()}
        need(all(type(k)is bytes and len(k)==32 and any(k) and k not in keys for k in (ingress,control,review_key)) and len({ingress,control,review_key})==3,'independent DROP native/control/review keys')
        need(type(review_raw)is bytes and type(review_tag)is bytes and hmac.compare_digest(auth(REVIEW,review_key,review_raw),review_tag),'independent exact DROP native review')
        r=json.loads(review_raw);scope=dict(world=self.common.world,deployment=self.common.deployment,stage=self.common.stage,geometry=self.common.geometry,packset=self.common.packset,runtime=r.get('scope',{}).get('runtime'))
        need(canonical(r)==review_raw and r==dict(schema=REVIEW,scope=scope,boot=boot,bookSha=book.sha,policy=book.policy,ingressKeySha=h(ingress),controlKeySha=h(control),progressionKeySha=h(progression.key),issued=r.get('issued'),expires=r.get('expires'),review='explicit-native-drop-no-fabricated-defeat-or-roll') and sh(scope['runtime']) and tick(r['issued']) and tick(r['expires']) and r['issued']<r['expires'],'exact DROP review scope')
        self.scope,self.boot,self.review,self.book=scope,boot,r,book;self.review_pin=h(review_raw);self.review_key_pin=h(review_key)
        self.root,self.proof_root,self.playerdata=root,proof_root,playerdata
        self.root_id=_private_dir(root);self.proof_id=_private_dir(proof_root)
        need(root!=proof_root and isinstance(playerdata,Path) and playerdata.is_absolute() and playerdata==playerdata.resolve(strict=True) and playerdata.is_dir() and root!=playerdata and proof_root!=playerdata,'distinct actual primary playerdata directory')
        ps=playerdata.stat();self.player_id=(ps.st_dev,ps.st_ino,ps.st_uid)
        self.drop=self.transport=None;self.frames={};self.freeze={};self.expiry={};self.seq=0;self.now=-1;self.cursor=0
    def bind(self,drop,transport):
        need(self.drop is None and type(drop)is CorrectedDropJournal and type(transport)is CorrectedDropTransport and drop.host is self and transport.host is self and transport.drop is drop and drop.common is self.common and drop.terminal.xp is self.progression.xp and drop.scope==self.scope and drop.book.sha==self.book.sha,'exact DROP worker journals')
        forbidden={drop.key,drop.roll_key,transport.qkey,transport.pkey}
        need(self.ingress not in forbidden and self.control not in forbidden and self.review_key_pin not in {h(k) for k in forbidden} and drop.terminal.approval[2] not in {h(self.ingress),h(self.control),self.review_key_pin},'DROP ingress/control/review independent from quote/projection/roll/receipt/terminal approval')
        self.drop,self.transport=drop,transport
        with drop.txn():
            drop.db.execute('CREATE TABLE IF NOT EXISTS corrected_drop_native_source_meta(id INTEGER PRIMARY KEY CHECK(id=1),review TEXT NOT NULL,boot TEXT NOT NULL)')
            drop.db.execute('CREATE TABLE IF NOT EXISTS corrected_drop_native_epoch(boot TEXT PRIMARY KEY,review TEXT NOT NULL,issued INTEGER NOT NULL,expires INTEGER NOT NULL,ingress TEXT NOT NULL,control TEXT NOT NULL,review_key TEXT NOT NULL)')
            old=drop.db.execute('SELECT review,boot FROM corrected_drop_native_source_meta WHERE id=1').fetchone()
            expected=(self.boot,self.review_pin,self.review['issued'],self.review['expires'],h(self.ingress),h(self.control),self.review_key_pin)
            if old is None:
                drop.db.execute('INSERT INTO corrected_drop_native_epoch VALUES(?,?,?,?,?,?,?)',expected)
                drop.db.execute('INSERT INTO corrected_drop_native_source_meta VALUES(1,?,?)',(self.review_pin,self.boot))
            elif old[1]==self.boot:
                need(old[0]==self.review_pin and drop.db.execute('SELECT * FROM corrected_drop_native_epoch WHERE boot=?',(self.boot,)).fetchone()==expected,'changed same-boot DROP review')
            else:
                prior=drop.db.execute('SELECT * FROM corrected_drop_native_epoch WHERE boot=?',(old[1],)).fetchone()
                need(prior is not None and prior[1]==old[0] and prior[2]<=self.review['issued'] and prior[4:]==expected[4:] and drop.db.execute('SELECT 1 FROM corrected_drop_native_epoch WHERE boot=?',(self.boot,)).fetchone() is None,'unreviewed/replayed DROP boot epoch')
                drop.db.execute('INSERT INTO corrected_drop_native_epoch VALUES(?,?,?,?,?,?,?)',expected)
                drop.db.execute('UPDATE corrected_drop_native_source_meta SET review=?,boot=? WHERE id=1',(self.review_pin,self.boot))
            drop.db.execute("""CREATE TABLE IF NOT EXISTS corrected_drop_native_control(nonce TEXT PRIMARY KEY,profile TEXT NOT NULL,previous TEXT,quote_sha TEXT NOT NULL,boot TEXT NOT NULL,freeze_raw BLOB,freeze_tag BLOB,expiry_raw BLOB,expiry_tag BLOB)""")
            drop.db.execute('CREATE TABLE IF NOT EXISTS corrected_drop_native_control_seq(id INTEGER PRIMARY KEY CHECK(id=1),seq INTEGER NOT NULL)')
            q=drop.db.execute('SELECT seq FROM corrected_drop_native_control_seq WHERE id=1').fetchone()
            if q is None:drop.db.execute('INSERT INTO corrected_drop_native_control_seq VALUES(1,0)')
            else:self.seq=q[0]
            drop.db.execute('CREATE TABLE IF NOT EXISTS corrected_drop_native_discovery(id INTEGER PRIMARY KEY CHECK(id=1),cursor INTEGER NOT NULL)')
            drop.db.execute('CREATE TABLE IF NOT EXISTS corrected_drop_native_discovery_hold(terminal TEXT PRIMARY KEY)')
            drop.db.execute('CREATE TABLE IF NOT EXISTS corrected_drop_native_release_ack(nonce TEXT PRIMARY KEY,raw BLOB NOT NULL,tag BLOB NOT NULL)')
            drop.db.execute('CREATE TABLE IF NOT EXISTS corrected_drop_native_event_done(event TEXT PRIMARY KEY)')
            q=drop.db.execute('SELECT cursor FROM corrected_drop_native_discovery WHERE id=1').fetchone()
            if q is None:drop.db.execute('INSERT INTO corrected_drop_native_discovery VALUES(1,0)')
            else:self.cursor=q[0]
    def live_epoch(self):return self.drop is not None and self.drop.db.execute('SELECT review,boot FROM corrected_drop_native_source_meta WHERE id=1').fetchone()==(self.review_pin,self.boot)
    def gate(self,now):
        need(self.live_epoch() and tick(now) and self.review['issued']<=now<self.review['expires'] and now>=self.now and _private_dir(self.root)==self.root_id and _private_dir(self.proof_root)==self.proof_id,'inactive exact DROP native review');self.now=now
    def independently_reviewed_drop_book(self,scope,policy,book):return self.live_epoch() and scope==self.scope and policy==self.book.policy and book==self.book.sha and self.review['issued']<=self.now<self.review['expires']
    def _read(self,path,directory,identity,maxlen=65536,private=True):
        need(path.parent==directory and path==path.resolve(strict=True),'exact DROP file location')
        if private:need(_private_dir(directory)==identity,'changed DROP directory')
        else:
            d=directory.stat();need((d.st_dev,d.st_ino,d.st_uid)==identity,'changed primary playerdata directory')
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_uid==identity[2] and 0<a.st_size<=maxlen and (not private or stat.S_IMODE(a.st_mode)==0o600),'unsafe DROP file')
            with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(maxlen+1)
            b=os.fstat(fd);c=path.lstat();key=lambda q:(q.st_dev,q.st_ino,q.st_uid,q.st_size,q.st_mtime_ns,q.st_mode,q.st_nlink)
            need(key(a)==key(b)==key(c) and len(raw)==a.st_size,'changed DROP file during exact read');return raw
        finally:os.close(fd)
    def _write(self,path,raw):
        need(path.parent==self.root and _private_dir(self.root)==self.root_id,'exact private DROP control directory')
        fd,tmp=tempfile.mkstemp(prefix='.drop-control-',dir=self.root)
        try:
            with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
            need(_private_dir(self.root)==self.root_id,'changed DROP control directory');os.replace(tmp,path)
            fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:os.fsync(fd)
            finally:os.close(fd)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    def _profile(self,owner,session,now,sha=None):
        x=self.frames.get(owner)
        return x is not None and x['session']==session and x['observed']<=now<=x['observed']+15 and (sha is None or x['profileSha']==sha)
    def ingest(self,path,now):
        self.gate(now);raw,tag=_wire(json.loads(self._read(path,self.root,self.root_id)),32768)
        need(hmac.compare_digest(auth(INGRESS,self.ingress,raw),tag),'unverified native DROP ingress');x=json.loads(raw)
        need(canonical(x)==raw and set(x)=={'schema','scope','boot','kind','observed','detail'} and x['schema']==INGRESS and x['scope']==self.scope and x['boot']==self.boot and tick(x['observed']) and x['observed']<=now<=x['observed']+15,'stale/foreign native DROP ingress')
        d=x['detail'];t=x['observed']
        if x['kind']=='PROFILE':
            need(type(d)is dict and set(d)=={'owner','session','profileSha','profileRevision','talentRevision','progression'} and uid(d['owner']) and uid(d['session']) and sh(d['profileSha']) and type(d['profileRevision'])is int and d['profileRevision']>=0 and type(d['talentRevision'])is int and d['talentRevision']>=0 and path.name==d['owner']+'.drop-profile','exact native DROP profile')
            a,b=_wire(d['progression']);owner=self.progression.ingest_frame(a,b.hex(),now);v=self.progression.frames[owner][0]
            p=json.loads(bytes.fromhex(v['reward']['raw']))[1]
            need(owner==d['owner'] and v['session']==d['session'] and v['observed']==t and p['nativeProfileSha']==d['profileSha'] and (p['originRevision'] if v['freshOrigin'] is not None else p['revision'])==d['profileRevision'],'actual selected DROP/XP profile discrepancy')
            old=self.frames.get(owner);value=dict(d,observed=t)
            need(old is None or t>old['observed'] or old==value,'regressed native DROP source');self.frames[owner]=value;return owner
        need(x['kind'] in ('FROZEN','UNSTARTED','UNSTARTED_NO_INSTALL','UNCERTAIN','RELEASED') and type(d)is dict and set(d)=={'owner','nonce','intent','permit'} and uid(d['owner']) and uid(d['nonce']) and sh(d['intent']) and path.name==h(raw)+'.drop-in','exact native DROP owner event')
        pr,pt=_wire(d['permit']);need(hmac.compare_digest(pt,hmac.digest(self.common._coordinator,DOMAIN+b'PERMIT\0'+pr,'sha256')),'foreign exact common DROP permit')
        pdoc=json.loads(pr);p=Plan(**{k:v for k,v in pdoc['plan'].items() if k!='schema'})
        need(canonical(pdoc)==pr and p.valid() and p.lane=='DROP' and p.body()==pdoc['plan'] and (p.owner,p.nonce,p.intent)==(d['owner'],d['nonce'],d['intent']),'native DROP event owner plan mismatch')
        r,q=self.transport._row(p.nonce);need(r[4] is not None and parse_plan(r[4]).owner_plan==p,'native DROP event has no original projected plan')
        if x['kind']=='FROZEN':
            need(pdoc['phase']=='RESERVED' and p.observed<=pdoc['tick']<=t<=now<=p.expires and now-t<=5,'wrong original native DROP freeze')
            with self.drop.txn():self.drop.db.execute('UPDATE corrected_drop_native_control SET freeze_raw=?,freeze_tag=? WHERE nonce=?',(raw,tag,p.nonce))
            self.freeze[p.nonce]=(p,t)
            current=self.common.outstanding(p.owner)
            if current==(p,'reserved',None):return self.transport.start(p.nonce,now)
            return self.common.recovery_permit(p) if current is not None and current[0]==p and current[1] in ('started','quarantined') else self.common.release_permit(p)
        if x['kind'] in ('UNSTARTED','UNSTARTED_NO_INSTALL'):
            need(pdoc['phase']=='RESERVED' and t>p.expires and now-t<=5,'wrong original unstarted DROP expiry')
            with self.drop.txn():self.drop.db.execute('UPDATE corrected_drop_native_control SET expiry_raw=?,expiry_tag=? WHERE nonce=?',(raw,tag,p.nonce))
            self.expiry[p.nonce]=(p,t);self.transport.expire(p.nonce,now);return self.common.release_permit(p)
        if x['kind']=='RELEASED':
            release=self.common.release_permit(p);need(release is not None and release.payload==pr and release.tag==pt and pdoc['phase'] in ('SETTLED','EXPIRED'),'wrong actual native release acknowledgement')
            with self.drop.txn():
                old=self.drop.db.execute('SELECT raw,tag FROM corrected_drop_native_release_ack WHERE nonce=?',(p.nonce,)).fetchone()
                if old is None:self.drop.db.execute('INSERT INTO corrected_drop_native_release_ack VALUES(?,?,?)',(p.nonce,raw,tag))
                else:need(old==(raw,tag),'changed native DROP release acknowledgement')
            return release
        current=self.common.outstanding(p.owner)
        if current is not None and current[0]==p and current[1] in ('started','quarantined'):self.common.quarantine(p)
        return None
    def independently_current_drop_quote(self,scope,c):
        return all(scope[k]==v for k,v in self.scope.items()) and scope['owner']==c.owner and self._profile(c.owner,scope['session'],self.now)
    def _control(self,nonce):
        return self.drop.db.execute('SELECT profile,previous,quote_sha,boot FROM corrected_drop_native_control WHERE nonce=?',(nonce,)).fetchone()
    def independently_native_drop_projection(self,g,q):
        try:r=read_native_spool(self.proof_root,'projection',g.owner_plan.nonce);return r.raw==g.raw and hmac.compare_digest(r.tag,auth('origins/corrected-drop-native-projection/1',self.transport.pkey,r.raw)) and self._control(g.owner_plan.nonce)[3]==self.boot and self._profile(g.owner_plan.owner,g.owner_plan.session,self.now,self._control(g.owner_plan.nonce)[0])
        except (ValueError,TypeError,IndexError,OSError):return False
    def independently_authorized_drop_plan(self,g,claim):
        try:r,q=self.transport._row(g.owner_plan.nonce);return r[4]==g.raw and q['claim']==claim.id and self.independently_native_drop_projection(g,q)
        except (ValueError,TypeError,IndexError):return False
    def independently_durable_drop_receipt(self,r,tag):
        try:
            x=read_native_spool(self.proof_root,'receipt',r.plan.owner_plan.nonce)
            if x.raw!=r.raw or x.tag!=tag:return False
            p=self.playerdata/(r.plan.owner_plan.owner+'.dat')
            return h(self._read(p,self.playerdata,self.player_id,16*1024*1024,False))==r.native_file
        except (ValueError,OSError):return False
    def current_authenticated(self,p,now):
        if p.lane!='DROP' or not self.live_epoch():return False
        try:r,q=self.transport._row(p.nonce);c=self._control(p.nonce);return r[4] is not None and parse_plan(r[4]).owner_plan==p and c is not None and c[2]==h(r[2]) and c[3]==self.boot and p.observed<=now<=p.expires and (self._profile(p.owner,p.session,now,c[0]) or self.exclusive_native_freeze(p,now))
        except (ValueError,TypeError,IndexError):return False
    def exclusive_native_freeze(self,p,now):
        x=self.freeze.get(p.nonce);return self.live_epoch() and p.lane=='DROP' and x is not None and x[0]==p and p.observed<=x[1]<=now<=p.expires and now-x[1]<=5
    def no_native_dispatch(self,p):
        x=self.expiry.get(p.nonce);return self.live_epoch() and p.lane=='DROP' and x is not None and x[0]==p and x[1]>p.expires
    def independently_durable_lane_commit(self,s):
        if s.plan.lane!='DROP' or not self.live_epoch():return False
        try:r=self.drop.local_receipt(s.plan.nonce);return r is not None and (r.plan.owner_plan,r.receipt_sha,r.native_file,r.committed_tick)==(s.plan,s.receipt,s.native_file,s.settled_tick)
        except (ValueError,TypeError):return False
    def prior(self,owner):
        row=self.common.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='DROP' AND state='settled' ORDER BY revision DESC LIMIT 1",(owner,)).fetchone()
        if row is None:return None
        r=self.drop.settled_receipt(row[0]);need(r is not None and r.plan.owner_plan.owner==owner,'missing prior exact native DROP settlement');return r.plan.owner_plan.intent
    def release_pending(self,owner):
        for (nonce,) in self.drop.db.execute("SELECT t.nonce FROM corrected_drop_transport t LEFT JOIN corrected_drop_native_release_ack a ON a.nonce=t.nonce WHERE t.owner=? AND t.state IN ('committed','expired') AND t.projection IS NOT NULL AND a.nonce IS NULL",(owner,)):
            r,_=self.transport._row(nonce);p=parse_plan(r[4]).owner_plan
            if self.common.release_permit(p) is not None:return True
        return False
    def discover(self,now):
        """Advance the actual terminal ingress cursor, never rescan old empty/settled rows.
        A changed/held terminal is recorded separately and retried; it cannot starve later owners."""
        for (terminal,) in self.drop.db.execute('SELECT terminal FROM corrected_drop_native_discovery_hold ORDER BY terminal LIMIT 8').fetchall():
            try:self.drop.stage(terminal,now)
            except (ValueError,TypeError,KeyError):continue
            with self.drop.txn():self.drop.db.execute('DELETE FROM corrected_drop_native_discovery_hold WHERE terminal=?',(terminal,))
        for rowid,terminal in self.drop.terminal.j.db.execute("SELECT t.rowid,x.terminal FROM corrected_ordinary_terminal_ingress x JOIN corrected_hunt_terminal t ON t.terminal=x.terminal WHERE t.rowid>? ORDER BY t.rowid LIMIT 128",(self.cursor,)).fetchall():
            held=False
            try:self.drop.stage(terminal,now)
            except (ValueError,TypeError,KeyError):held=True
            with self.drop.txn():
                if held:self.drop.db.execute('INSERT OR IGNORE INTO corrected_drop_native_discovery_hold VALUES(?)',(terminal,))
                self.drop.db.execute('UPDATE corrected_drop_native_discovery SET cursor=? WHERE id=1',(rowid,))
            self.cursor=rowid
    def propose(self,now):
        self.gate(now);self.discover(now);self.frames={k:v for k,v in self.frames.items() if now<=v['observed']+40 or self.common.outstanding(k) is not None}
        if self.drop.db.execute("SELECT COUNT(*) FROM corrected_drop_transport WHERE state NOT IN ('committed','expired')").fetchone()[0]>=32:return None
        ready=[k for k,v in self.frames.items() if self._profile(k,v['session'],now) and self.common.outstanding(k) is None and not self.release_pending(k)]
        if not ready:return None
        for terminal,owner in self.drop.db.execute("SELECT terminal,owner FROM corrected_drop_claim_v1 WHERE state='held' AND owner IN ("+','.join('?' for _ in ready)+") ORDER BY rowid LIMIT 256",ready).fetchall():
            f=self.frames[owner]
            if self.drop.db.execute("SELECT 1 FROM corrected_drop_transport WHERE owner=? AND state NOT IN ('committed','expired')",(owner,)).fetchone():continue
            c=self.drop.stage(terminal,now);_,state=self.drop.claim(c.id)
            if state!='held' or not c.items:continue
            nonce=str(uuid4());q=self.transport.quote(terminal,f['session'],nonce,now,min(now+40,f['observed']+40))
            previous=self.prior(owner)
            with self.drop.txn():self.drop.db.execute('INSERT INTO corrected_drop_native_control(nonce,profile,previous,quote_sha,boot) VALUES(?,?,?,?,?)',(nonce,f['profileSha'],previous,h(q.raw),self.boot))
            return nonce
        return None
    def proof(self,nonce,now):
        self.gate(now);r,q=self.transport._row(nonce)
        if r[6] in ('quoted','projected') and now<=q['scope']['expires']:
            p=consume_projection(self.transport,self.proof_root,nonce,now);return self.transport.reserve(p.nonce,now)
        if r[6] in ('started','committed'):return consume_receipt(self.transport,self.proof_root,nonce)
        return None
    def publish(self,now):
        self.gate(now);self.discover(now);rows=[];owners=set();demand=set()
        waiting=[r[0] for r in self.drop.db.execute("SELECT DISTINCT owner FROM corrected_drop_claim_v1 WHERE state='held' ORDER BY owner")]
        if waiting:
            offset=(self.seq*50)%len(waiting);demand.update((waiting+waiting)[offset:offset+min(50,len(waiting))])
        # Active original owner quote has priority over unacknowledged recent releases.
        active=self.drop.db.execute("SELECT nonce FROM corrected_drop_transport WHERE state NOT IN ('committed','expired') ORDER BY rowid").fetchall()
        releases=self.drop.db.execute("SELECT t.nonce FROM corrected_drop_transport t LEFT JOIN corrected_drop_native_release_ack a ON a.nonce=t.nonce WHERE t.state IN ('committed','expired') AND a.nonce IS NULL ORDER BY t.rowid DESC LIMIT 32").fetchall()
        for (nonce,) in active+releases:
            if len(rows)>=32:break
            r,q=self.transport._row(nonce);c=self._control(nonce);owner=q['scope']['owner']
            if c is None or c[2]!=h(r[2]) or c[3]!=self.boot or owner in owners:continue
            p=None if r[4] is None else parse_plan(r[4]).owner_plan
            state=r[6].upper();permit=None
            if state in ('RESERVED','STARTED'):
                need(p is not None,'DROP owner control missing plan');common=self.common.outstanding(owner)
                if common is None or common[0]!=p:continue
                if common[1]=='quarantined':state='QUARANTINED'
                permit=self.common.recovery_permit(p)
            elif state in ('COMMITTED','EXPIRED') and p is not None:permit=self.common.release_permit(p)
            if state in ('RESERVED','STARTED','QUARANTINED','COMMITTED') and permit is None:continue
            owners.add(owner);rows.append(dict(owner=owner,session=q['scope']['session'],nonce=nonce,profileSha=c[0],previousPlan=c[1],state=state,quote=_envelope(r[2],r[3]),permit=None if permit is None else _envelope(permit.payload,permit.tag)))
        with self.drop.txn():
            self.seq+=1;self.drop.db.execute('UPDATE corrected_drop_native_control_seq SET seq=? WHERE id=1',(self.seq,))
        raw=canonical(dict(schema=CONTROL,scope=self.scope,boot=self.boot,sequence=self.seq,issued=now,expires=now+10,demand=sorted(demand),rows=rows))
        self._write(self.root/'current.drop-control',canonical(_envelope(raw,auth(CONTROL,self.control,raw))));return len(rows)
    def step(self,now):
        """Bounded worker poll. Unknown/expired malformed external files do not start anything.
        Exact receipt or unstarted expiry remains mandatory for durable owner release."""
        self.gate(now)
        for f in sorted(self.root.glob('*.drop-profile'))[:64]:
            try:self.ingest(f,now)
            except (ValueError,TypeError,KeyError,OSError):pass
        scanned=0
        for f in sorted(self.root.glob('*.drop-in')):
            if scanned>=128:break
            ident=f.name.removesuffix('.drop-in')
            if not sh(ident) or self.drop.db.execute('SELECT 1 FROM corrected_drop_native_event_done WHERE event=?',(ident,)).fetchone():continue
            scanned+=1
            try:self.ingest(f,now)
            except (ValueError,TypeError,KeyError,OSError):
                # Authentic old events cannot remain a queue head forever; retain
                # mismatched files for audit, never infer an action from their name.
                try:raw,tag=_wire(json.loads(self._read(f,self.root,self.root_id)),32768);event=json.loads(raw)
                except (ValueError,TypeError,KeyError,OSError):continue
                if not(hmac.compare_digest(auth(INGRESS,self.ingress,raw),tag) and h(raw)==ident and tick(event.get('observed')) and now>event['observed']+15):continue
            with self.drop.txn():self.drop.db.execute('INSERT OR IGNORE INTO corrected_drop_native_event_done VALUES(?)',(ident,))
        for (nonce,) in self.drop.db.execute("SELECT nonce FROM corrected_drop_transport WHERE state NOT IN ('committed','expired') ORDER BY rowid LIMIT 32").fetchall():
            r,q=self.transport._row(nonce);state=r[6]
            if state in ('quoted','projected') and now>q['scope']['expires']:
                # Only worker never-reserved quotes/projections may expire by clock.
                if self.common.outstanding(q['scope']['owner']) is None:self.transport.expire(nonce,now)
                continue
            if state in ('quoted','projected','started'):
                try:self.proof(nonce,now)
                except (ValueError,TypeError,KeyError,OSError):pass
            if state=='started' and now>q['scope']['expires'] and r[4] is not None:
                p=parse_plan(r[4]).owner_plan;c=self.common.outstanding(p.owner)
                if c is not None and c[0]==p and c[1]=='started':self.common.quarantine(p)
        for _ in range(2):
            if self.propose(now) is None:break
        return self.publish(now)

class CorrectedDropNativeWorkerClock:
    """Production-candidate poll accepts the existing independently signed
    native saved-world clock; never wall time or a caller's claimed tick."""
    def __init__(self,worker,clock_root,clock_key,*,explicit=False):
        from corrected_ordinary_worker import Private
        need(explicit is True and type(worker)is CorrectedDropNativeWorker and worker.drop is not None and clock_root not in (worker.root,worker.proof_root,worker.playerdata),'exact distinct native DROP clock spool')
        forbidden={worker.ingress,worker.control,worker.progression.key,worker.common._coordinator,*worker.common.keys.values(),worker.drop.key,worker.drop.roll_key,worker.transport.qkey,worker.transport.pkey}
        need(type(clock_key)is bytes and len(clock_key)==32 and any(clock_key) and clock_key not in forbidden and h(clock_key)!=worker.review_key_pin,'independent actual saved clock key')
        self.worker=worker;self.clock=Private(clock_root);self.key=clock_key;self.last=-1
    def step(self):
        from corrected_ordinary_worker import CLOCK,CLOCK_FILE
        from native_stage33_scheduler import signed
        v=self.clock.wire(self.clock.root/'current.clock',CLOCK_FILE);p=signed(bytes.fromhex(v['raw']),v['tag'],self.key,CLOCK)
        need(set(p)=={'scope','boot','tick','callbackTick'} and p['scope']==self.worker.progression.scope and p['boot']==UUID(self.worker.boot).hex and tick(p['tick']) and type(p['callbackTick'])is int and p['callbackTick']>=0 and p['tick']>=self.last,'wrong actual native DROP clock')
        if p['tick']==self.last:return None
        result=self.worker.step(p['tick']);self.last=p['tick'];return result
