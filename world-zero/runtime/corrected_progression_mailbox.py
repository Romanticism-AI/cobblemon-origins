"""Explicit private progression spool. Actual signed saved world clock (ordinary
worker clock source) and exact selected native frames; no caller-provided tick.
All file and SQLite work runs outside native Minecraft thread."""
from pathlib import Path
from uuid import UUID
import json,os,stat,tempfile
from hmac import digest as mac
from native_stage33_scheduler import signed,digest,canonical,need
from corrected_progression_worker import CorrectedProgressionWorker,FRAME,ACK,_wire
from corrected_ordinary_worker import Private,CLOCK,CLOCK_FILE
CONTROL='ORIGINS-CORRECTED-PROGRESSION-WORKER-CONTROL-V1'
class ProgressionMailbox:
    def __init__(self,worker,root,clock_root,clock_key,control_key,*,explicit=False):
        need(explicit is True and type(worker)is CorrectedProgressionWorker and root!=clock_root and root not in clock_root.parents and clock_root not in root.parents,'explicit separate native progression spool')
        keys={worker.key,*worker.rewards.keys.values(),*worker.xp.keys.values(),worker.rewards.fresh_origin_key,*worker.shared.keys.values(),worker.shared._coordinator}
        need(all(type(k)is bytes and len(k)==32 and any(k) and k not in keys for k in (clock_key,control_key)) and clock_key!=control_key,'distinct actual clock and progression frame key')
        self.worker=worker;self.root=Private(root);self.clock=Private(clock_root);self.clock_key=clock_key;self.key=control_key;self.last=-1
        self.rows={};self.processed=set();self.cursor=0
    def _clock(self):
        v=self.clock.wire(self.clock.root/'current.clock',CLOCK_FILE);p=signed(bytes.fromhex(v['raw']),v['tag'],self.clock_key,CLOCK)
        need(set(p)=={'scope','boot','tick','callbackTick'} and p['scope']==self.worker.scope and p['boot']==UUID(self.worker.boot).hex and type(p['tick'])is int and type(p['callbackTick'])is int and 0<=p['callbackTick'] and self.last<=p['tick'],'foreign actual saved clock')
        return p['tick']
    @staticmethod
    def _row(q,p):
        return dict(marker=q.marker.hex(),permit=dict(raw=p.payload.hex(),tag=p.tag.hex()))
    def _profile(self,path,now):
        raw,tag=_wire(self.root.read(path,65536));v=signed(raw,tag,self.worker.key,FRAME)
        need(path.name==v['owner']+'.progression-profile','foreign owner file')
        return self.worker.ingest_frame(raw,tag,now)
    def _event(self,path,now):
        raw,tag=_wire(self.root.read(path,65536));v=json.loads(raw);kind=v[0]
        if kind==ACK:
            need(path.name in (v[1]['plan']['nonce']+'.progression-ack',digest(raw)+'.progression-in'),'foreign native ACK event path')
            p=self.worker.ingest_ack(raw,tag,now);q=self.worker.proposals[v[1]['plan']['nonce']]
        else:
            need(path.name==digest(raw)+'.progression-in','foreign immutable receipt path')
            p=self.worker.accept(raw,tag,now);q=self.worker.proposals[v[1]['nonce']]
        need(p is not None,'missing durable worker permit');self.rows[q.plan.nonce]=self._row(q,p)
        if len(self.rows)>100:raise ValueError('bounded progression permit roster')
    def _publish(self,now):
        self.root.current();path=self.root.root/'current.progression-control';seq=1
        if path.exists():
            raw,tag=_wire(self.root.read(path,524288));v=signed(raw,tag,self.key,CONTROL)
            need(v['scope']==self.worker.scope and v['boot']==self.worker.boot and type(v['sequence'])is int and 0<v['sequence'] and v['issued']<=now,'foreign/regressed progression mailbox')
            seq=v['sequence']+1
        # Expired terminal control rows only leave after a sufficient recovery
        # interval; outstanding owner states remain fail-closed and visible.
        for nonce in tuple(self.rows):
            q=self.worker.proposals.get(nonce)
            if q is None or now>q.plan.expires+120 and self.worker.shared.outstanding(q.plan.owner) is None:self.rows.pop(nonce,None)
        # The native host only needs expensive independently saved profile
        # observations for real unpaid completion or recent ordinary terminal.
        # No authority comes from demand itself; the underlying quote still
        # verifies the actual terminal/completion lineage and current profile.
        j=self.worker.xp.j.db
        eligible={x[0] for x in j.execute("SELECT DISTINCT m.actor FROM selected_milestone m LEFT JOIN native33_reward_claim c ON c.actor=m.actor AND c.site=m.site LEFT JOIN native33_reward_operation o ON o.claim=c.id WHERE o.nonce IS NULL")}
        eligible.update(x[0] for x in j.execute("SELECT DISTINCT t.actor FROM corrected_hunt_terminal t LEFT JOIN corrected_hunt_operation o ON o.terminal=t.terminal WHERE o.nonce IS NULL AND json_extract(t.raw,'$[1].observed')>=?",(max(0,now-1200),)))
        # A bounded deterministic fair page; an offline historic owner cannot
        # permanently starve a newly eligible online owner.
        demand=sorted(str(UUID(hex=x)) for x in eligible);start=(seq*50)%max(1,len(demand))
        demand=(demand[start:]+demand[:start])[:50]
        body=dict(scope=self.worker.scope,boot=self.worker.boot,sequence=seq,issued=now,expires=now+10,rows=[self.rows[x] for x in sorted(self.rows)],demand=demand)
        raw=canonical([CONTROL,body]);w=canonical(dict(raw=raw.hex(),tag=mac(self.key,raw,'sha256').hex()))
        fd,tmp=tempfile.mkstemp(prefix='.progression-',dir=self.root.root)
        try:
            os.fchmod(fd,0o600)
            with os.fdopen(fd,'wb') as f:f.write(w);f.flush();os.fsync(f.fileno())
            self.root.current();os.replace(tmp,path);d=os.open(self.root.root,os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(d)
            finally:os.close(d)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        return seq
    def step(self):
        now=self._clock()
        if now==self.last:return None
        self.root.current();p=sorted(self.root.root.glob('*.progression-profile'));need(len(p)<=256,'bounded actual profile roster')
        owners=[]
        for path in p:
            try:owners.append(self._profile(path,now))
            except (ValueError,OSError,TypeError,KeyError):continue
        need(len(set(owners))==len(owners) and len(owners)<=50,'overfull native progression source')
        ev=sorted(self.root.root.glob('*.progression-in'));ack=sorted(self.root.root.glob('*.progression-ack'));need(len(ev)<=4096 and len(ack)<=512,'bounded native progression events')
        for path in ack:
            try:self._event(path,now)
            except (ValueError,OSError,TypeError,KeyError):continue
        if ev:
            start=self.cursor%len(ev);self.cursor=start+min(128,len(ev))
            for path in (ev[start:]+ev[:start])[:128]:
                if path.name in self.processed:continue
                try:self._event(path,now);self.processed.add(path.name)
                except (ValueError,OSError,TypeError,KeyError):continue
        for owner in sorted(owners):
            if len(self.rows)>=100:break
            try:
                v=self.worker.propose(owner,now)
                if v is not None:q,p=v;self.rows[q.plan.nonce]=self._row(q,p)
            except (ValueError,OSError,TypeError,KeyError):continue
        self.last=now;return self._publish(now)
