"""Dormant exact ordinary selected-worker projection; no producer or activation.
The shared physical ledger serializes actual mode claims. Only explicitly reviewed
ordinary slots are offered, and all actor grants derive signed native profiles.
"""
import hmac
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_ordinary_population import SelectedOrdinaryPopulation,PREPARED,RESERVE,GEN,ENG,ABSENCE
from selected_hunt_xp import TERM
from corrected_capture_actor_gate import ORIGIN,EARNED,canonical_realm
APPROVAL='ORIGINS-CORRECTED-ORDINARY-CONTROL-APPROVAL-V1'
FRAME='ORIGINS-CORRECTED-ORDINARY-CONTROL-V1'
AUTH='ORIGINS-CORRECTED-ORDINARY-NATIVE-AUTH-V1'

class OrdinaryControl:
    def __init__(self,pop,approval,tag,approval_key,frame_key,origin_key,earned_key,terminal_key,boot,now,*,explicit=False):
        need(explicit is True and type(pop)is SelectedOrdinaryPopulation and pop.physical is not None,'exact selected shared physical ordinary control')
        keys=[approval_key,frame_key,origin_key,earned_key,terminal_key,pop.j.deploy_key,*pop.j.keys.values(),*pop.keys.values(),pop.physical._key]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys),'distinct actual ordinary control source keys')
        a=signed(approval,tag,approval_key,APPROVAL)
        need(set(a)=={'scope','boot','physicalApproval','populationApproval','frameKey','originKey','earnedKey','terminalKey','slots','issued','expires','review'} and a['scope']==pop.j.scope and a['boot']==hexid(boot) and a['physicalApproval']==pop.physical.approvalPin and a['populationApproval']==digest(pop.approval[0]) and a['frameKey']==digest(frame_key) and a['originKey']==digest(origin_key) and a['earnedKey']==digest(earned_key) and a['terminalKey']==digest(terminal_key) and type(a['slots'])is list and a['slots']==sorted(set(a['slots'])) and 0<len(a['slots'])<=40 and set(a['slots'])<=set(pop.sites) and ticks(a['issued'])<=now<ticks(a['expires']) and a['review']=='explicit-ordinary-control-no-activation','wrong exact ordinary control approval')
        self.pop,self.j,self.a,self.key,self.origin,self.earned=pop,pop.j,a,frame_key,origin_key,earned_key
        self.terminal=terminal_key;self.authority=(approval,tag,digest(approval_key))
        self.j.db.execute('CREATE TABLE IF NOT EXISTS corrected_ordinary_control_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL)')
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO corrected_ordinary_control_policy VALUES(1,?,?,?)',self.authority);self._gate(now)
    def _gate(self,now):
        self.pop._gate(now);self.pop.physical._gate(now)
        need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_ordinary_control_policy WHERE id=1').fetchone()==self.authority,'inactive current ordinary control')
    def _profile(self,raw,tag,kind,now):
        need(kind in ('origin','earned'),'exact signed ordinary profile kind')
        v=signed(raw,tag,self.origin if kind=='origin' else self.earned,ORIGIN if kind=='origin' else EARNED)
        realm=canonical_realm(kind,v['realm'])
        need(v['scope']==self.j.scope and realm is not None and hexid(v['actor'])!=hexid(v['session']) and type(v['role'])is int and 1<=v['role']<=6 and type(v['characterLevel'])is int and 1<=v['characterLevel']<=10 and type(v['profileRevision'])is int and v['profileRevision']>0 and hashid(v['nativeProfileSha']) and hashid(v['playerFileSha']) and ticks(v['observed'])<=now<=v['observed']+20,'exact current ordinary native profile')
        if kind=='origin':need(v['phase'] in ('CLASS','MOUTH','FIELD','PAID') and v['characterLevel']<=3,'no ordinary origin class')
        else:need(v['phase'] in ('DUNGEON_REWARD','HUNT_XP','SCOPE_MIGRATION') and v['characterLevel']>=3,'no exact earned ordinary class')
        need(self.pop.physical.identity_locked(v['actor']) is None and self.pop.physical.identity_locked(v['session']) is None,'native actor/session aliases global physical target')
        milestones=self.j._milestones(v['actor'],realm,now)
        return dict(actor=v['actor'],session=v['session'],realm=realm.title(),characterLevel=v['characterLevel'],regionalMilestoneLevel=(0,3,6,10)[len(milestones)],profileProofSha=v['nativeProfileSha'],authProofSha=digest(canonical([AUTH,self.j.scope,v['actor'],v['session']])),regionalProofSha=digest(canonical(milestones)),observed=v['observed'])
    def frame(self,profiles,now):
        need(type(profiles)is list and len(profiles)<=50,'bounded complete ordinary profile frame')
        with self.j.txn():
            self._gate(now);actors=[self._profile(*p,now) for p in profiles];need(len({a['actor'] for a in actors})==len({a['session'] for a in actors})==len(actors),'duplicate ordinary actor/session frame')
            available=[];rows=[]
            for slot in self.a['slots']:
                v=self.pop.physical.latest_locked(slot)
                if v is None or v['state']=='retired' and v['readyAt']<=now:
                    available.append(dict(slot=slot,generation=1 if v is None else v['generation']+1))
                r=self.j.db.execute('SELECT generation FROM corrected_population_generation WHERE slot=? ORDER BY generation DESC LIMIT 1',(slot,)).fetchone()
                if r is None:continue
                gen=r[0];r=self.pop._row(slot,gen)
                b=self.pop._generation(r[6],r[7],now) if r[6] is not None else None
                a=signed(r[8],r[9],self.pop.keys['reservation'],RESERVE) if r[8] is not None else None
                e=signed(r[10],r[11],self.pop.keys['engagement'],ENG) if r[10] is not None else None
                t=signed(r[13],r[14],self.terminal,TERM) if r[13] is not None else None
                if r[0]=='retired':need(self.pop._absence(r[15],r[16],r,now,False)==r[17],'changed ordinary retirement')
                rows.append(dict(slot=slot,generation=gen,state=r[0],entity=r[1],pokemon=r[2],boundSha=digest(r[6]) if b else None,reservationSha=digest(r[8]) if a else None,engagementSha=digest(r[10]) if e else None,actor=a['actor'] if a else None,session=a['session'] if a else None,lead=a['lead'] if a else None,battle=e['battle'] if e else None,engagementTick=e['observed'] if e else None,terminalSha=digest(r[13]) if t else None,terminalTick=t['observed'] if t else None,retirementSha=digest(r[15]) if r[15] is not None else None))
            raw=canonical([FRAME,dict(scope=self.j.scope,boot=self.a['boot'],observed=now,expires=now+20,available=available,actors=actors,rows=rows)])
            return raw,hmac.digest(self.key,raw,'sha256').hex()
    def publish(self,root,profiles,now):
        """Atomic bounded latest file; no replacement on stale/changed same tick."""
        import os,stat,tempfile,json
        from pathlib import Path
        need(type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'exact private ordinary frame root')
        st=root.stat();need(stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private ordinary frame directory')
        raw,tag=self.frame(profiles,now);wire=canonical(dict(raw=raw.hex(),tag=tag));dst=root/'current.ordinary'
        if dst.exists():
            old=dst.lstat();need(stat.S_ISREG(old.st_mode) and stat.S_IMODE(old.st_mode)==0o600 and old.st_uid==st.st_uid and old.st_nlink==1 and old.st_size<=524288,'unsafe ordinary frame file')
            with os.fdopen(os.open(dst,os.O_RDONLY|os.O_NOFOLLOW),'rb') as f:
                before=os.fstat(f.fileno());prior=f.read(524289);after=os.fstat(f.fileno())
            need((before.st_ino,before.st_size,before.st_mtime_ns)==(old.st_ino,old.st_size,old.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns) and len(prior)==old.st_size,'changed ordinary frame file')
            q=json.loads(prior);need(canonical(q)==prior and set(q)=={'raw','tag'},'malformed prior ordinary frame')
            prior_raw=bytes.fromhex(q['raw']);need(0<len(prior_raw)<=262144 and hmac.compare_digest(hmac.digest(self.key,prior_raw,'sha256').hex(),q['tag']),'invalid prior frame MAC');d,v=json.loads(prior_raw);need(d==FRAME and canonical([d,v])==prior_raw,'noncanonical prior frame')
            need(v['scope']==self.j.scope and v['boot']==self.a['boot'] and (v['observed']<now or v['observed']==now and prior==wire),'stale or changed same-tick ordinary frame')
            if prior==wire:return dst
        fd,temp=tempfile.mkstemp(prefix='.ordinary-',dir=root)
        try:
            with os.fdopen(fd,'wb') as f:f.write(wire);f.flush();os.fsync(f.fileno())
            need((root.stat().st_dev,root.stat().st_ino)==(st.st_dev,st.st_ino),'ordinary frame directory replaced')
            os.replace(temp,dst);d=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:os.fsync(d)
            finally:os.close(d)
            return dst
        finally:
            if os.path.exists(temp):os.unlink(temp)
