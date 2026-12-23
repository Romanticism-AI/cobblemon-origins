"""Bounded worker-only actual native capture persistence orchestration.
Retirement retains independently exported immutable bytes. Never scans world
on game thread, rewrites a save, settles source stock or changes entity state.
"""
from pathlib import Path
import os,stat
from corrected_capture_population import auth,need,digest,ticks,stable,FLUSH
from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact,Snapshot,STAGE

class ArtifactScheduler:
    def __init__(self,bundle,live,export_root,*,explicit=False):
        from corrected_capture_worker_bundle import Bundle
        need(explicit is True and type(bundle)is Bundle and type(bundle.artifact)is CorrectedCaptureSavedArtifact,'explicit actual corrected capture artifact scheduler')
        need(type(live)is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and type(export_root)is type(Path()) and export_root.is_absolute() and export_root.resolve(strict=True)==export_root and live!=export_root and live not in export_root.parents and export_root not in live.parents,'separate actual native and private export roots')
        self.bundle,self.artifact,self.pop=bundle,bundle.artifact,bundle.pop;self.live,self.root=live,export_root
        st=export_root.stat();need(st.st_uid==os.geteuid() and stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700,'private capture export directory')
        self.pin=(st.st_dev,st.st_ino);self.cursor=None;self.clear_cursor=None
        self.pop.j.db.execute("""CREATE TABLE IF NOT EXISTS corrected_capture_artifact_attempt(
          flush_sha TEXT PRIMARY KEY, slot TEXT NOT NULL,generation INTEGER NOT NULL,
          state TEXT NOT NULL, manifest BLOB, manifest_mac TEXT, stage BLOB,stage_mac TEXT,retirement TEXT)""")
        self.pop.j.db.execute("CREATE TABLE IF NOT EXISTS corrected_capture_clear_attempt(permit_sha TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,state TEXT NOT NULL,saved_sha TEXT)")
    def _root(self):
        st=self.root.stat();need(self.root.resolve(strict=True)==self.root and (st.st_dev,st.st_ino)==self.pin and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.geteuid(),'changed private capture export root')
    def step(self,stage_raw,stage_tag,now,*,limit=1):
        need(type(limit)is int and 1<=limit<=2,'bounded independent capture artifact scans')
        self._root();s=auth(stage_raw,stage_tag,self.artifact.stage_key,STAGE)
        need(s['scope']==self.pop.scope and ticks(s['issuedTick'])<=ticks(now)<=ticks(s['expiresTick']) and stable(self.bundle.worker.host.current_capture_worker_stage,s,now) is True,'actual independently current capture artifact stage')
        with self.pop.j.txn():
            self.pop._gate(now);pending=[]
            for slot,gen in self.pop.j.db.execute("SELECT slot,generation FROM corrected_capture_generation WHERE state IN ('terminal','removed') ORDER BY slot,generation"):
                r,p=self.pop._row(slot,gen)
                if r[20] is None or r[15]=='NATIVE_CAPTURE' and self.pop.j.db.execute("SELECT count(*) FROM corrected_capture_storage WHERE slot=? AND generation=?",(slot,gen)).fetchone()[0]!=2:continue
                f=auth(r[20],r[21],self.pop.keys['flush'],FLUSH)
                if f['boot']!=s['boot'] or f['flushTick']<s['issuedTick']:continue
                sha=digest(r[20]);prior=self.pop.j.db.execute("SELECT state,manifest,manifest_mac,stage,stage_mac FROM corrected_capture_artifact_attempt WHERE flush_sha=?",(sha,)).fetchone()
                if prior is None or prior[0]=='exported':pending.append((slot,gen,sha,r[20],r[21],prior))
        if self.cursor is not None:pending=[z for z in pending if z[:2]>self.cursor]+[z for z in pending if z[:2]<=self.cursor]
        retired=[]
        for slot,gen,sha,raw,tag,prior in pending[:limit]:
            self.cursor=(slot,gen);out=self.root/sha
            try:
                if prior is None:
                    with self.pop.j.txn():
                        self.pop._gate(now);r,p=self.pop._row(slot,gen);need(r[20]==raw and r[21]==tag and not out.exists(),'changing capture flush or existing private export')
                        self.pop.j.db.execute("INSERT INTO corrected_capture_artifact_attempt(flush_sha,slot,generation,state) VALUES(?,?,?,'exporting')",(sha,slot,gen))
                    x=self.artifact.export(self.live,out,raw,tag,stage_raw,stage_tag,now)
                    with self.pop.j.txn():
                        self.pop._gate(now);r,p=self.pop._row(slot,gen);need(r[20]==raw and r[21]==tag,'native flush superseded during artifact copy')
                        changed=self.pop.j.db.execute("UPDATE corrected_capture_artifact_attempt SET state='exported',manifest=?,manifest_mac=?,stage=?,stage_mac=? WHERE flush_sha=? AND state='exporting'",(x.manifest,x.manifest_tag,x.stage,x.stage_tag,sha)).rowcount;need(changed==1,'changed exact artifact export attempt')
                else:
                    x=Snapshot(out,raw,tag,prior[3],prior[4],prior[1],prior[2])
                need(stable(self.bundle.worker.host.current_capture_worker_stage,s,now) is True,'actual stage changed while scanning native save')
                self._root()
                v=self.artifact.retire(x,now)
                with self.pop.j.txn():
                    self.pop._gate(now);r,p=self.pop._row(slot,gen);need(r[0]=='retired' and digest(r[22])==v,'exact durable capture retirement absent')
                    changed=self.pop.j.db.execute("UPDATE corrected_capture_artifact_attempt SET state='retired',retirement=? WHERE flush_sha=? AND state='exported'",(v,sha)).rowcount;need(changed==1,'changed exact artifact retirement')
                retired.append((slot,gen,v))
            except (ValueError,TypeError,KeyError,OSError):
                # No destructive cleanup and no repeated scans against the same failed
                # actual flush. A later independently observed native flush is eligible.
                with self.pop.j.txn():
                    self.pop.j.db.execute("UPDATE corrected_capture_artifact_attempt SET state='held' WHERE flush_sha=? AND state IN ('exporting','exported')",(sha,))
        return tuple(retired)

    def clear_step(self,stage_raw,stage_tag,now,*,limit=1):
        """Bounded exact marker-free native storage export (separate from
        retirement). Never calls clear directly nor retries uncertain writes."""
        need(type(limit)is int and 1<=limit<=2,'bounded independent capture clear scans')
        if self.pop.custody is None:return ()
        from corrected_capture_custody_clear import CLEAR_PERMIT,CLEAR_SAVED
        self._root();s=auth(stage_raw,stage_tag,self.artifact.stage_key,STAGE)
        need(s['scope']==self.pop.scope and ticks(s['issuedTick'])<=ticks(now)<=ticks(s['expiresTick']) and stable(self.bundle.worker.host.current_capture_worker_stage,s,now) is True,'actual independently current clear stage')
        with self.pop.j.txn():
            self.pop._gate(now);pending=[]
            for slot,gen,raw,tag in self.pop.j.db.execute("SELECT slot,generation,permit,permit_mac FROM corrected_capture_custody_clear WHERE state='requested' ORDER BY slot,generation"):
                p=auth(raw,tag,self.pop.custody.permit_key,CLEAR_PERMIT);sha=digest(raw)
                if self.pop.j.db.execute("SELECT count(*) FROM corrected_capture_custody_clear_storage WHERE slot=? AND generation=? AND permit_sha=?",(slot,gen,sha)).fetchone()[0]!=2:continue
                if self.pop.j.db.execute("SELECT 1 FROM corrected_capture_clear_attempt WHERE permit_sha=?",(sha,)).fetchone() is None:pending.append((slot,gen,sha))
        if self.clear_cursor is not None:pending=[x for x in pending if x[:2]>self.clear_cursor]+[x for x in pending if x[:2]<=self.clear_cursor]
        done=[]
        for slot,gen,sha in pending[:limit]:
            self.clear_cursor=(slot,gen);out=self.root/('clear-'+sha)
            try:
                with self.pop.j.txn():
                    self.pop._gate(now);r=self.pop.j.db.execute("SELECT state,permit FROM corrected_capture_custody_clear WHERE slot=? AND generation=?",(slot,gen)).fetchone();need(r[0]=='requested' and digest(r[1])==sha and not out.exists(),'changed exact native custody clear permit')
                    self.pop.j.db.execute("INSERT INTO corrected_capture_clear_attempt VALUES(?,?,?,'exporting',NULL)",(sha,slot,gen))
                self._root();v=self.pop.custody.complete(slot,gen,self.live,out,stage_raw,stage_tag,now)
                with self.pop.j.txn():
                    self.pop._gate(now);row=self.pop.j.db.execute("SELECT state,saved,saved_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?",(slot,gen)).fetchone();need(row[0]=='cleared' and v==auth(row[1],row[2],self.pop.custody.saved_key,CLEAR_SAVED) and v['permitSha']==sha,'actual exact marker-free durable source absent')
                    saved=digest(row[1]);need(self.pop.j.db.execute("UPDATE corrected_capture_clear_attempt SET state='cleared',saved_sha=? WHERE permit_sha=? AND state='exporting'",(saved,sha)).rowcount==1,'changed exact native clear attempt')
                done.append((slot,gen,saved))
            except (ValueError,TypeError,KeyError,OSError):
                with self.pop.j.txn():self.pop.j.db.execute("UPDATE corrected_capture_clear_attempt SET state='held' WHERE permit_sha=? AND state='exporting'",(sha,))
        return tuple(done)
