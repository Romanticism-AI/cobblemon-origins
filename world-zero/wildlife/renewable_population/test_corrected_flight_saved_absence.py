"""Native-format detached entity + Cobblemon storage scan to real SQLite retirement."""
import gzip
from pathlib import Path
from uuid import UUID
import test_corrected_flight_lifecycle_journal as fixture
from test_corrected_flight_lifecycle_journal import wire,key,uid,sha,FLUSH,POLICY
from saved_absence import Refused
from corrected_flight_saved_absence import FlightSavedAbsence,STAGE
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
from test_capture_save_artifact import party,pc,member,field as nfield
from native_stage33_scheduler import digest
class Saved(fixture.Test):
 # inherit fixture but only test actual scan separately from base methods
 def test_native_entity_and_storage_alias_refusal_then_exact_retire(self):
  n=self.now;self.f.reserve(*self.prepared(n+1),n+1);self.bind(n+2);self.f.schedule(n+3,n+5)
  self.f.removal(n+20,'HELD_OR_UNCERTAIN')
  r=self.f.inspect(n+20);doc=dict(**self.common(),boundSha=r['boundSha'],dueSha=r['dueSha'],armSha=r['armSha'],endSha=r['endSha'],removeSha=r['removeSha'],observed=n+21,flushTick=n+21,boot=uid(45),actualRemoval=True,explicitFlush=True,loadedAbsence=True)
  flush,ft=wire(FLUSH,doc,self.keys['flush']);live=Path(self.t.name)/'live';live.mkdir(mode=0o700);(live/'entities').mkdir()
  (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',n+21)))))
  actor=UUID(hex=uid(88));name=str(actor);pr=live/'pokemon/playerpartystore'/name[:2]/(name+'.dat');pcp=live/'pokemon/pcstore'/name[:2]/(name+'.dat')
  for q in (pr,pcp):q.parent.mkdir(parents=True)
  pr.write_bytes(party());pcp.write_bytes(pc());er=live/'entities/r.0.0.mca'
  st=live.stat();stage,stag=wire(STAGE,dict(scope=self.scope,boot=uid(45),flightPolicy=POLICY,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=n+20,expiresTick=n+100,nativeInstallationProofSha=sha(9)),key(60))
  scanner=FlightSavedAbsence(self.f,key(60),key(61),explicit=True)
  er.write_bytes(region([pokemon(UUID(hex=uid(1)),UUID(hex=uid(2)))]))
  x=scanner.export(live,Path(self.t.name)/'has-entity',flush,ft,stage,stag,n+22)
  with self.assertRaisesRegex((Refused,ValueError),"alias|remains"):scanner.issue(x,n+22)
  er.write_bytes(region([ordinary(UUID(hex=uid(77)))]))
  pr.write_bytes(party(nfield('Slot0',10,member(specimen=UUID(hex=uid(2)),trainer=actor))))
  x=scanner.export(live,Path(self.t.name)/'has-store',flush,ft,stage,stag,n+22)
  with self.assertRaisesRegex((Refused,ValueError),"alias|remains"):scanner.issue(x,n+22)
  pr.write_bytes(party())
  x=scanner.export(live,Path(self.t.name)/'absent',flush,ft,stage,stag,n+22)
  a,at=scanner.issue(x,n+23)
  self.assertEqual(self.f.retire(flush,ft,a,at,n+23)['phase'],'RETIRED')
if __name__=='__main__':__import__('unittest').main()
