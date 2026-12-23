"""Explicit worker-side clock-driven capture orchestration (default OFF).
Caller starts the independent native stage, with its own signed real clock;
there is no fabricated time, automatic server boot or registration. Artifact
work is a separate entry point so control publication never waits on a world
copy; production runs the two entries using separate process-local SQLite
connections to the same exact journals.
"""
import os,time,json
from corrected_capture_population import auth,need,ticks,digest,wrap,macstr,canonical
from corrected_capture_runtime_worker_host import Host,PrivateRoot
from corrected_capture_worker_bundle import Bundle,BUNDLE,wire
from corrected_capture_artifact_scheduler import ArtifactScheduler
from corrected_capture_saved_artifact import STAGE
DOMAIN='ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-CLOCK-V1'
FILE='ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-CLOCK-FILE-V1'
BOOTSTRAP='ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-BOOTSTRAP-CLOCK-V1'
class ClockSource:
    def __init__(self,host,root,key,*,explicit=False):
        need(explicit is True and type(host)is Host and host.clock_key is None,'explicit actual corrected native clock source')
        a=host.snapshots.authority;p=host.pop
        keys=[a.key,a.actor.origin_key,a.actor.earned_key,a.actor.gate_key,*p.keys.values(),*p.j.keys.values(),p.j.deploy_key,p.physical._key,*p.stock.keys.values(),*p.stock.shared.keys.values(),p.stock.shared._coordinator,host.artifact.stage_key,host.artifact.export_key,host.expiry_key]
        need(type(key)is bytes and len(key)==32 and any(key) and key not in keys,'distinct actual native world clock key')
        self.host,self.root,self.key=host,PrivateRoot(root),key
        paths=(host.live,host.profiles.path,host.events.path,host.proofs.path,host.stage.path,host.snapshots.root)+(() if host.expiry is None else (host.expiry.path,))
        need(all(self.root.path!=x and self.root.path not in x.parents and x not in self.root.path.parents for x in paths),'separate actual native clock root');host.clock_key=key;host.clock_root=self.root.path
    def read(self):
        p=self.root.path/'current.clock';before=p.stat(follow_symlinks=False);_,raw,tag=self.root.wire(p.name,FILE,{'raw','tag'},8192);after=p.stat(follow_symlinks=False)
        need((before.st_dev,before.st_ino,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_mtime_ns) and 0<=time.time_ns()-after.st_mtime_ns<=5_000_000_000,'stale actual native clock source')
        domain=json.loads(raw)[0];need(domain in (DOMAIN,BOOTSTRAP),'wrong actual clock phase');v=auth(raw,tag,self.key,domain);need(set(v)=={'scope','boot','tick','callbackTick'} and v['scope']==self.host.pop.scope and v['boot']==self.host.boot and ticks(v['tick'])>=0 and type(v['callbackTick'])is int and 0<=v['callbackTick']<=2**31-1,'wrong actual native saved world/callback clock')
        return dict(v,bootstrap=domain==BOOTSTRAP)
class Loop:
    def __init__(self,host,bundle,clock,*,scheduler=None,explicit=False):
        need(explicit is True and type(host)is Host and type(bundle)is Bundle and bundle.worker.host is host and type(clock)is ClockSource and clock.host is host and (scheduler is None or type(scheduler)is ArtifactScheduler and scheduler.bundle is bundle),'explicit actual capture worker loop')
        need(bundle.worker.projection_key not in (clock.key,host.expiry_key,host.snapshots.authority.key),'separate actual capture projection/clock/snapshot keys')
        self.host,self.bundle,self.clock,self.scheduler=host,bundle,clock,scheduler
        self.control_frontier=None;self.artifact_frontier=None;self.nursery=None;self.nursery_roots=None;self.procurement=None
    def bind_procurement(self,nursery,control,events,procurement):
        from corrected_capture_nursery_authority import Authority
        from corrected_capture_procurement import Procurement
        need(self.nursery is None and type(nursery)is Authority and type(procurement)is Procurement and nursery.pop is self.host.pop and procurement.nursery is nursery and procurement.host is self.host,'exact independent nursery/paid stock procurement worker')
        self.nursery,self.nursery_roots,self.procurement=nursery,(control,events),procurement
    def _procurement(self,now,bootstrap):
        if self.nursery is None:return
        control,events=self.nursery_roots
        if not bootstrap:self.nursery.process(events,now)
        self.nursery.publish(control,now);self.procurement.step(now,bootstrap=bootstrap)
    def _stage(self,now):
        raw,tag=self.host.stage_wire();s=auth(raw,tag,self.host.artifact.stage_key,STAGE);need(self.host.current_capture_worker_stage(s,now) is True,'actual signed native stage unavailable');return raw,tag,s
    def bootstrap_read_only(self):
        """Initial exact read-only native frame; no receipts, stock writes or
        artifact dispatch. Actual bootstrap clock may already be published."""
        p=self.host.stage.path/'current.stage';need(0<=time.time_ns()-p.stat(follow_symlinks=False).st_mtime_ns<=5_000_000_000,'actual stage bootstrap proof stale')
        raw,tag=self.host.stage_wire();s=auth(raw,tag,self.host.artifact.stage_key,STAGE)
        if (self.clock.root.path/'current.clock').exists():
            v=self.clock.read();need(v['bootstrap'],'active native clock cannot re-enter bootstrap');now=v['tick']
        else:now=s['issuedTick']
        self._stage(now);return self._read_only(now,s)
    def _read_only(self,now,s):
        pop=self.host.pop
        with pop.j.txn():
            pop._gate(now);old=pop.j.db.execute('SELECT sequence,tick FROM corrected_capture_bundle_sequence WHERE boot=?',(s['boot'],)).fetchone();need(old is None or now>=old[1],'actual signed bootstrap tick regressed')
            seq=1 if old is None else old[0]+1;pop.j.db.execute('INSERT INTO corrected_capture_bundle_sequence VALUES(?,?,?) ON CONFLICT(boot) DO UPDATE SET sequence=excluded.sequence,tick=excluded.tick',(s['boot'],seq,now))
        body=dict(scope=pop.scope,boot=s['boot'],sequence=seq,observed=now,expires=min(now+20,s['expiresTick']),frame=wire(*self.bundle.worker.control(now)),roster=wire(*pop.pending_owned_roster(now)),actorGates=[],pending=list(pop.pending_native_terminals(now)),actions=[])
        raw,tag=wrap(BUNDLE,body,pop.keys['witness']);self.bundle.publish(raw,tag);return seq
    def _next(self,frontier):
        c=self.clock.read();value=(c['tick'],c['callbackTick'],c['bootstrap'])
        if frontier is not None:
            need(value[0]>=frontier[0] and value[1]>=frontier[1] and (frontier[2] or not value[2]),'regressed actual native world callback/boot phase')
            if value[0]==frontier[0]:return None
        return value
    def control_step(self,limit=8):
        current=self._next(self.control_frontier)
        if current is None:return None
        raw,tag,s=self._stage(current[0]);result=self._read_only(current[0],s) if current[2] else self.bundle.step(raw,tag,current[0],limit)
        self._procurement(current[0],current[2]);self.control_frontier=current;return result
    def artifact_step(self,limit=1):
        need(self.scheduler is not None,'dedicated capture artifact worker required')
        current=self._next(self.artifact_frontier)
        if current is None:return None
        if current[2]:self.artifact_frontier=current;return None
        raw,tag,_=self._stage(current[0]);retired=self.scheduler.step(raw,tag,current[0],limit=limit);cleared=self.scheduler.clear_step(raw,tag,current[0],limit=limit)
        self.artifact_frontier=current;return dict(retired=retired,cleared=cleared)
