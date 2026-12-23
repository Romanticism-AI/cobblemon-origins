"""Actual Java detached signed source/cache transport -> Python SQLite lifecycle."""
import gzip,json,os,subprocess,unittest
from pathlib import Path
from uuid import UUID
import test_corrected_flight_lifecycle_journal as fixture
from test_corrected_flight_lifecycle_journal import wire,key,uid,sha,PREPARED,BOUND,ARM,END,FLUSH,POLICY
from corrected_flight_lifecycle_worker import FlightFileWorker,FILE
from corrected_flight_saved_absence import FlightSavedAbsence,STAGE
from native_stage33_scheduler import digest
from test_saved_absence import root,compound,integer,long,region,ordinary
from test_capture_save_artifact import party,pc
class Worker(fixture.Test):
 def test_only_signed_expired_control_frames_pruned(self):
  n=self.now;spool=Path(self.t.name)/'prune';spool.mkdir(mode=0o700);w=FlightFileWorker(self.f,spool,sha(55),uid(45),key(62),explicit=True)
  for i in range(12):w.frame(n+i*10)
  keep=spool/'unrelated.receipt';keep.write_bytes(b'not a flight frame')
  self.assertEqual(w.prune_frames(n+120),4);self.assertTrue(keep.exists());self.assertEqual(len(list(spool.glob('flight-control-*.receipt'))),8)
 def test_actual_java_port_to_sqlite_and_saved_absence(self):
  cp=os.environ.get('ORIGINS_FLIGHT_PORT_CP')
  if not cp:self.skipTest('exact JDK21 native compiled Java port not available')
  n=self.now;spool=Path(self.t.name)/'spool';spool.mkdir(mode=0o700);runtime=sha(55)
  w=FlightFileWorker(self.f,spool,runtime,uid(45),key(62),explicit=True);config=Path(self.t.name)/'fixture.json'
  def call(phase,frame_time,native_time,process_time,extra=None):
   w.frame(frame_time);config.write_text(json.dumps(dict(scope=self.scope,runtime=runtime,now=native_time,**(extra or {}))))
   before={p.name for p in spool.glob('*.receipt')};r=subprocess.run(['java','-cp',cp,'origins.nativeproof.CorrectedFlightLifecyclePortTest',str(config),str(spool),phase],text=True,capture_output=True,timeout=20)
   self.assertEqual(r.returncode,0,r.stderr+r.stdout);self.assertIn('PASS native Java flight port',r.stdout)
   found=[p for p in spool.glob('*.receipt') if p.name not in before and not p.name.startswith('flight-control-')];self.assertEqual(len(found),1)
   w.process(found[0],process_time)
   body=found[0].read_bytes().split(b'\n',5);return body[5],body[3].decode()
  call('prepared',n+1,n+1,n+2);r=self.f.inspect(n+2)
  call('bound',n+2,n+2,n+3,dict(preparedSha=r['preparedSha']));r=self.f.inspect(n+3);self.assertEqual(r['phase'],'SCHEDULED');due=r['due']
  call('arm',due-1,due,due+1,dict(boundSha=r['boundSha']));self.assertEqual(self.f.inspect(due+1)['phase'],'MOVING')
  call('terminal',due+107,due+107,due+108);self.assertEqual(self.f.inspect(due+108)['phase'],'STOPPED')
  self.f.removal(due+109,'CIRCUIT_COMPLETED');f,ft=call('flush',due+109,due+109,due+110)
  live=Path(self.t.name)/'actual-native-format-fixture';live.mkdir(mode=0o700);(live/'entities').mkdir()
  (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',due+109)))))
  (live/'entities/r.0.0.mca').write_bytes(region([ordinary(UUID(hex=uid(77)))]))
  for typ,raw in [('playerpartystore',party()),('pcstore',pc())]:
   name=str(UUID(hex=uid(88)));p=live/'pokemon'/typ/name[:2]/(name+'.dat');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
  st=live.stat();stage,stag=wire(STAGE,dict(scope=self.scope,boot=uid(45),flightPolicy=POLICY,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=due+109,expiresTick=due+140,nativeInstallationProofSha=sha(9)),key(60))
  adjacent=FlightSavedAbsence(self.f,key(60),key(61),explicit=True);snap=adjacent.export(live,Path(self.t.name)/'save-export',f,ft,stage,stag,due+110)
  a,at=adjacent.issue(snap,due+111);self.assertEqual(self.f.retire(f,ft,a,at,due+111)['phase'],'RETIRED')
  self.assertEqual(self.f.inspect(due+111)['generation'],1)
if __name__=='__main__':unittest.main()
