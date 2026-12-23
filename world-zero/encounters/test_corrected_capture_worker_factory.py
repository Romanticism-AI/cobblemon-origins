"""Actual selected source archives and SQLite; independently test-signed
native bootstrap envelopes, not authenticated player or deployed native writer."""
import json,os,tempfile,unittest,sqlite3
from pathlib import Path
from dataclasses import fields,replace
from uuid import UUID
import hmac
import corrected_capture_stock as stock
from corrected_capture_worker_factory import assemble,Paths,Keys,Signed,Approvals,DOMAIN,NATIVE,ECON_JOIN,ECON,PROC,WORKER
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,WOODLAND,GEOMETRY,PACKSET
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,POLICY as BASE_POLICY,GEOMETRY as BASIS,PAIR,SOLO
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PHYSICAL,MODES
from selected_ordinary_population import POLICY_PATH,POLICY_PIN
from corrected_capture_population import APPROVAL,CAPTURE,wrap,digest,canonical
from corrected_capture_nursery_authority import POLICY as NPOL,LAYOUT
from corrected_capture_procurement import APPROVAL as PAPP
from corrected_capture_saved_artifact import STAGE
from corrected_capture_runtime_worker_host import STAGE_FILE
from corrected_capture_runtime_loop import BOOTSTRAP,FILE as CLOCK_FILE
from corrected_capture_registry_bootstrap import FILE as REGFILE
from corrected_profession_aggregation import CommercialRanks,Starter,Lockbank,Workshop
from test_corrected_capture_population import U,X,H,K

class Test(unittest.TestCase):
 def test_exact_independent_boot_and_factory_roster(self):
  env=('ORIGINS_CORRECTED_WOODLAND','ORIGINS_CORRECTED_PROVIDER_CONTAINER','ORIGINS_CORRECTED_COBBLEMON')
  if not all(os.getenv(k) for k in env):self.skipTest('exact selected geometry/providers/released Cobblemon required')
  terrain,providers,cobblemon=(Path(os.environ[k]).read_bytes() for k in env);book=stock.Book(terrain,providers,cobblemon)
  policy=POLICY_PATH.read_bytes();boot=U(999);runtime=H(9100);now=100
  lane={k:K(i+1) for i,k in enumerate(sorted(LANES))};jk={k:K(i+100) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
  native={k:K(i+110) for i,k in enumerate(sorted(NATIVE))};economy={e:native[n] for e,n in ECON_JOIN.items()};economy.update({k:K(i+140) for i,k in enumerate(sorted(ECON-set(ECON_JOIN)))})
  proc={k:K(i+150) for i,k in enumerate(sorted(PROC))};worker={k:K(i+160) for i,k in enumerate(sorted(WORKER))}
  pins={name+'/'+k:digest(v) for name,group in (('native',native),('economy',economy),('procurement',proc),('worker',worker)) for k,v in group.items()};keys=Keys(native,economy,proc,worker,pins)
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);paths=Paths(*(root/f.name for f in fields(Paths)))
   for f in fields(Paths):
    if f.name!='stock_db':getattr(paths,f.name).mkdir(mode=0o700)
   scope=dict(deployment=X(4),world=X(2),archive=GEOMETRY[WOODLAND],stage=WOODLAND,packset=PACKSET,policy=BASE_POLICY,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
   def put(path,domain,value):path.write_bytes(canonical([domain,value]));path.chmod(0o600)
   dep,dt=wrap(DEPLOYMENT,dict(scope=scope,keys={k:digest(v) for k,v in jk.items()},issued=100,expires=10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=H(1),rawWitnessRetentionSha=H(2),puzzleInstallationSha=H(3),nativeHostProofSha=H(4)),K(105))
   pa,pt=wrap(PHYSICAL,dict(scope=scope,policySha=POLICY_PIN,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(K(106)),modes=sorted(MODES),issued=100,expires=9999),K(107))
   def dependencies():
    for f in (root/"owner",root/"selected"):
     if not f.exists():f.touch(mode=0o600)
    mux=CorrectedOwnerRuntimeMux(boot,explicit=True);common=CorrectedOwnerFenceJournal(root/'owner',U(2),U(4),WOODLAND,GEOMETRY[WOODLAND],PACKSET,lane,K(90),mux);mux.attach(common)
    selected=SelectedJournal(root/'selected',dep,dt,K(105),jk,now,explicit=True);physical=CorrectedPhysicalModeFence(selected,pa,pt,K(107),K(106),now,explicit=True)
    # Detached empty typed read-only profession sources; no native profile
    # or actor is minted, no gameplay lane is executed by this fixture.
    empty=[]
    for typ,sql in ((Starter,'CREATE TABLE heads(owner,head); CREATE TABLE orders(owner,phase,scope);'),(Lockbank,'CREATE TABLE owners(owner,head); CREATE TABLE orders(owner,phase,scope);'),(Workshop,'CREATE TABLE owners(owner,revision,last_nonce,progress);')):
     x=object.__new__(typ);x.shared=common;file=root/('fixture-'+typ.__module__+'.sqlite');fresh=not file.exists()
     if fresh:file.touch(mode=0o600)
     x.db=sqlite3.connect(file)
     if fresh:x.db.executescript(sql)
     empty.append(x)
    return common,mux,selected,physical,CommercialRanks(common,*empty)
   shared,mux,selected,physical,ranks=dependencies();mode=stock.mode_scope(shared)
   reg=stock.sign(stock.REGISTRY,dict(scope=mode,source=book.identity,units={x:H(i+1) for i,x in enumerate(stock.ITEMS)},modeUnit=stock.MODE_UNIT),economy['stock-registry'])
   def write_registry(epoch):
    raw=canonical([REGFILE,dict(boot=UUID(epoch).hex,runtime=runtime,raw=reg[0].hex(),tag=reg[1].hex())]);p=paths.registry/'registry.receipt';p.write_bytes(canonical(dict(body=raw.hex(),seal=hmac.digest(economy['stock-registry'],raw,'sha256').hex())));p.chmod(0o600)
   write_registry(boot)
   st=paths.live.stat();s,t=wrap(STAGE,dict(scope=mode,boot=UUID(boot).hex,policySha=POLICY_PIN,rootPathSha=digest(str(paths.live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=now,expiresTick=now+1200,nativeInstallationProofSha=H(9000)),native['stage']);put(paths.stage/'current.stage',STAGE_FILE,dict(raw=s.hex(),tag=t))
   c,t=wrap(BOOTSTRAP,dict(scope=mode,boot=UUID(boot).hex,tick=now,callbackTick=1),native['clock']);put(paths.clock/'current.clock',CLOCK_FILE,dict(raw=c.hex(),tag=t))
   popkeys={k:native[k] for k in ('prepared','generation','witness','debit','outcome','miss','removal','flush','store')};popkeys.update(saved=worker['capture-saved'],permit=native['removal-permit'])
   cap=Signed(*wrap(APPROVAL,dict(scope=mode,policySha=POLICY_PIN,physicalApproval=physical.approvalPin,stockSource=book.identity,review='explicit-corrected-native-capture-only-no-activation',keys={k:digest(v) for k,v in popkeys.items()},nativeHostSha=H(9000),issued=100,expires=9999),worker['capture-approval']))
   roster={site:dict(marker=X(300+i),intent=H(500+i)) for i,site in enumerate(sorted(book.nodes))}
   nursery=Signed(*wrap(NPOL,dict(scope=mode,boot=UUID(boot).hex,runtime=runtime,source=book.identity,layout=LAYOUT,frameKey=digest(proc['nursery-frame']),nativeKey=digest(proc['nursery-native']),sites=roster,issued=100,expires=9999,review='explicit-corrected-nursery-install-marker-no-reward'),worker['nursery-approval']))
   procurement=Signed(*wrap(PAPP,dict(scope=mode,boot=UUID(boot).hex,source=book.identity,nurseryApproval=digest(nursery.raw),benchKey=digest(proc['procurement-bench']),frameKey=digest(proc['procurement-frame']),issued=100,expires=9999,review='explicit-corrected-stock-procurement-no-native-dispatch'),worker['procurement-approval']))
   def approval(create,artifact=False):
    raw,tag=wrap(DOMAIN,dict(scope=mode,boot=UUID(boot).hex,runtime=runtime,source=book.identity,geometry=digest(terrain),providers=digest(providers),cobblemon=digest(cobblemon),policy=POLICY_PIN,paths=paths.exact(create),pins=pins,captureApproval=cap.proof(),nurseryApproval=nursery.proof(),procurementApproval=procurement.proof(),mode='artifact' if artifact else 'control',create=create,issued=now,expires=now+200,review='explicit-native-capture-worker-assembly-no-native-activation'),worker['factory-approval'])
    return Approvals(cap,nursery,procurement,Signed(raw,tag))
   ap=approval(True)
   def build(*,p=paths,k=keys,a=ap,create=True,artifact=False):
    return assemble(shared,mux,selected,physical,ranks,p,k,a,boot,runtime,terrain,providers,cobblemon,policy,create=create,artifact_only=artifact,explicit=True)
   wrong=dict(pins);wrong['native/stock']=H(1234)
   with self.assertRaises(ValueError):build(k=replace(keys,pins=wrong))
   self.assertFalse(paths.stock_db.exists());self.assertIsNone(ranks.capture)
   write_registry(U(998))
   with self.assertRaises(ValueError):build()
   self.assertFalse(paths.stock_db.exists());self.assertNotIn('CAPTURE_STOCK',mux.sources)
   write_registry(boot)
   assembly=build();self.assertIs(mux.sources['CAPTURE_STOCK'],assembly.host);self.assertIs(ranks.capture,assembly.ranks.capture);self.assertIsNotNone(assembly.population.custody);self.assertIsNotNone(assembly.population.return_offers);self.assertIsNotNone(assembly.population.requests)
   mux.seal({'CAPTURE_STOCK'});self.assertEqual(assembly.loop.control_step(),1)
   self.assertTrue((paths.control/'current.bundle').is_file());self.assertTrue((paths.nursery_control/'current.nursery').is_file());self.assertTrue((paths.procurement_control/'current.procurement').is_file())
   self.assertEqual(assembly.ledger.db.execute('SELECT count(*) FROM owners').fetchone()[0],0);self.assertEqual(shared.db.execute('SELECT count(*) FROM owner_operation').fetchone()[0],0)
   assembly.close();selected.close();shared.close()
   # Separate actual process-local artifact connection: same journals, no
   # CAPTURE_STOCK mutation authority or control pump in artifact supervisor.
   shared,mux,selected,physical,ranks=dependencies()
   # Simulate the independent native heartbeat fresh at second process start.
   s,t=wrap(STAGE,dict(scope=mode,boot=UUID(boot).hex,policySha=POLICY_PIN,rootPathSha=digest(str(paths.live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=now,expiresTick=now+1200,nativeInstallationProofSha=H(9000)),native['stage']);put(paths.stage/'current.stage',STAGE_FILE,dict(raw=s.hex(),tag=t))
   c,t=wrap(BOOTSTRAP,dict(scope=mode,boot=UUID(boot).hex,tick=now,callbackTick=1),native['clock']);put(paths.clock/'current.clock',CLOCK_FILE,dict(raw=c.hex(),tag=t))
   art=build(a=approval(False,True),create=False,artifact=True)
   self.assertEqual(mux.sources,{});self.assertIsNone(ranks.capture);self.assertTrue(art.artifact_only);self.assertIsNotNone(art.loop.scheduler);self.assertIsNone(art.loop.artifact_step())
   art.close();selected.close();shared.close()
if __name__=='__main__':unittest.main()
