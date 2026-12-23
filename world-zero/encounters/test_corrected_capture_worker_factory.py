"""Actual selected source archives and SQLite; independently test-signed
native bootstrap envelopes, not authenticated player or deployed native writer."""
import json,os,tempfile,unittest,sqlite3,shutil
from pathlib import Path
from dataclasses import fields,replace
from uuid import UUID
import hmac
from zipfile import ZipFile
import re
import corrected_capture_stock as stock
from corrected_capture_worker_factory import assemble,Paths,Keys,Signed,Approvals,DOMAIN,NATIVE,ECON_JOIN,ECON,PROC,WORKER
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
from corrected_integrated_worker_bootstrap import CorrectedIntegratedWorkerBootstrap
from corrected_owner_fence import CorrectedOwnerFenceJournal,LANES,WOODLAND,GEOMETRY,PACKSET
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,POLICY as BASE_POLICY,GEOMETRY as BASIS,PAIR,SOLO
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PHYSICAL,MODES
from selected_ordinary_population import POLICY_PATH,POLICY_PIN
from corrected_capture_population import APPROVAL,CAPTURE,wrap,digest,canonical
from corrected_capture_nursery_authority import POLICY as NPOL,LAYOUT,OBSERVED,REBOUND,REBIND_REVIEW as N_REBIND
from corrected_capture_procurement import APPROVAL as PAPP,REBIND_REVIEW as P_REBIND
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
   cache_path=root/"owner.cache";coordinator=CorrectedIntegratedWorkerBootstrap(shared,mux,boot,runtime,cache_path,K(180),explicit=True)
   self.assertFalse((paths.registry/"registry.receipt").exists());self.assertFalse(paths.stock_db.exists());self.assertIsNotNone(coordinator.read_only_step());self.assertTrue(cache_path.is_file());self.assertEqual(coordinator.publisher.seq,1);self.assertEqual(mux.sources,{})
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
   assembly=coordinator.prepare_capture(selected,physical,ranks,paths,keys,ap,terrain,providers,cobblemon,policy,create=True);self.assertEqual(coordinator.publisher.seq,1);self.assertIs(mux.sources['CAPTURE_STOCK'],assembly.host);self.assertIs(ranks.capture,assembly.ranks.capture);self.assertIsNotNone(assembly.population.custody);self.assertIsNotNone(assembly.population.return_offers);self.assertIsNotNone(assembly.population.requests)
   mux.seal({'CAPTURE_STOCK'});self.assertEqual(assembly.loop.control_step(),1)
   self.assertTrue((paths.control/'current.bundle').is_file());self.assertTrue((paths.nursery_control/'current.nursery').is_file());self.assertTrue((paths.procurement_control/'current.procurement').is_file())
   self.assertEqual(assembly.ledger.db.execute('SELECT count(*) FROM owners').fetchone()[0],0);self.assertEqual(shared.db.execute('SELECT count(*) FROM owner_operation').fetchone()[0],0)
   saved_fixture=os.getenv('ORIGINS_NURSERY_SAVED_FIXTURE')
   if not saved_fixture:
    packed=Path(__file__).resolve().parents[1]/'qa/evidence/Dec23-Nursery-Saved-Marker-Actual-Fixture.zip'
    if packed.is_file():
     self.assertEqual(digest(packed.read_bytes()),'1140762e08e0ddf2bfd1d0a27eb4cdf12acfefd358df9f62226284a7204738a5')
     unpack=root/'actual-stock-saved-fixture';unpack.mkdir(mode=0o700)
     with ZipFile(packed) as z:
      self.assertEqual(len(z.namelist()),11)
      for name in z.namelist():
       self.assertTrue(name=='entities/' or re.fullmatch(r'entities/r\.-?[0-9]+\.-?[0-9]+\.mca',name))
       if name.endswith('/'): (unpack/name).mkdir(mode=0o700)
       else:(unpack/name).write_bytes(z.read(name))
     saved_fixture=str(unpack)
   if saved_fixture:
    from selected_ordinary_saved_absence import entity_roster
    actual_world=Path(saved_fixture).resolve(strict=True);files,dirs=entity_roster(actual_world)
    for d in dirs:(paths.live/d).mkdir(parents=True,exist_ok=True)
    for n in files:shutil.copyfile(actual_world/n,paths.live/n)
    # Exact actual selected raw FULL terrain chunks (not generated or
    # substituted) independently bound optional temporary ticket rings.
    (paths.live/'region').mkdir(mode=0o700)
    from io import BytesIO
    with ZipFile(BytesIO(terrain)) as z:
     for n in z.namelist():
      if re.fullmatch(r'region/r\.-?[0-9]+\.-?[0-9]+\.mca',n):(paths.live/n).write_bytes(z.read(n))

    # The actual previous native marker result is separately test-signed;
    # all fifteen expected InteractionEntity saved bytes originate in the
    # real stock native GameTest, not a synthetic NBT writer.
    for site,node in book.nodes.items():
     body=dict(scope=mode,boot=UUID(boot).hex,runtime=runtime,source=book.identity,layout=LAYOUT,site=site,**roster[site],observed=now,target=list(node['target']),stance=assembly.loop.nursery.survey[site]['stance'],realm=node['realm'],resource=node['resource'])
     assembly.loop.nursery.accept(*wrap(OBSERVED,body,proc['nursery-native']),now)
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
   if saved_fixture:
    old_boot=boot;old_nursery=nursery;old_procurement=procurement
    boot=U(1000);runtime=H(9200);now=200
    nursery=Signed(*wrap(NPOL,dict(scope=mode,boot=UUID(boot).hex,runtime=runtime,source=book.identity,layout=LAYOUT,frameKey=digest(proc['nursery-frame']),nativeKey=digest(proc['nursery-native']),sites=roster,issued=now,expires=9999,review=N_REBIND,priorApproval=digest(old_nursery.raw),priorBoot=UUID(old_boot).hex),worker['nursery-approval']))
    procurement=Signed(*wrap(PAPP,dict(scope=mode,boot=UUID(boot).hex,source=book.identity,nurseryApproval=digest(nursery.raw),benchKey=digest(proc['procurement-bench']),frameKey=digest(proc['procurement-frame']),issued=now,expires=9999,review=P_REBIND,priorApproval=digest(old_procurement.raw),priorBoot=UUID(old_boot).hex),worker['procurement-approval']))
    shared,mux,selected,physical,ranks=dependencies();new_ap=approval(False)
    # New independent native boot and owner cache precede new registry.
    cp=root/'owner-rebind.cache';coordinator=CorrectedIntegratedWorkerBootstrap(shared,mux,boot,runtime,cp,K(180),explicit=True);coordinator.read_only_step();write_registry(boot)
    s,t=wrap(STAGE,dict(scope=mode,boot=UUID(boot).hex,policySha=POLICY_PIN,rootPathSha=digest(str(paths.live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=now,expiresTick=now+1200,nativeInstallationProofSha=H(9001)),native['stage']);put(paths.stage/'current.stage',STAGE_FILE,dict(raw=s.hex(),tag=t))
    c,t=wrap(BOOTSTRAP,dict(scope=mode,boot=UUID(boot).hex,tick=now,callbackTick=2),native['clock']);put(paths.clock/'current.clock',CLOCK_FILE,dict(raw=c.hex(),tag=t))
    # An unresolved durable native order is fail-closed before any policy
    # rollover. This malformed pending row is only a detached negative test.
    db=sqlite3.connect(paths.stock_db);db.execute("INSERT INTO orders(nonce,owner,phase) VALUES(?,?,'PREPARED')",(U(5000),U(6000)));db.commit();db.close()
    try:
     with self.assertRaises(ValueError):coordinator.prepare_capture(selected,physical,ranks,paths,keys,new_ap,terrain,providers,cobblemon,policy,create=False)
     self.assertEqual(selected.db.execute('SELECT raw FROM corrected_nursery_policy').fetchone()[0],old_nursery.raw);self.assertNotIn('CAPTURE_STOCK',mux.sources)
    finally:
     db=sqlite3.connect(paths.stock_db);db.execute('DELETE FROM orders WHERE nonce=?',(U(5000),));db.commit();db.close()
    # Preflight missing actual save region denies without changing previous policy.
    # Select a real marker-bearing region via independently verified scan.
    from corrected_capture_nursery_saved import scan
    saved=scan(paths.live,book,assembly.loop.nursery.survey,roster,{k:'INSTALLED' for k in roster})
    safe={k for k,v in saved.items() if 'ticket' in json.loads(v)}
    self.assertEqual(safe,{k for k in roster if k.startswith(('articuno_','moltres_'))})
    # Missing actual FULL terrain region denies temporary ticket but never
    # changes the independent marker roster or installs anything.
    from corrected_capture_nursery_saved import ticket_rings
    check_site=next(iter(sorted(safe)));cx,cz=json.loads(saved[check_site])['ticket']['chunk'];block_region=paths.live/f'region/r.{cx//32}.{cz//32}.mca';moved=root/'fixture-missing-block-ring.mca';block_region.rename(moved)
    try:self.assertNotIn(check_site,ticket_rings(paths.live,book,assembly.loop.nursery.survey,{check_site}))
    finally:moved.rename(block_region)

    marker_region=paths.live/json.loads(next(iter(saved.values())))['region'];missing=root/'fixture-removed-region.mca';marker_region.rename(missing)
    try:
     with self.assertRaises(ValueError):coordinator.prepare_capture(selected,physical,ranks,paths,keys,new_ap,terrain,providers,cobblemon,policy,create=False)
     self.assertEqual(selected.db.execute('SELECT raw FROM corrected_nursery_policy').fetchone()[0],old_nursery.raw);self.assertNotIn('CAPTURE_STOCK',mux.sources)
    finally:missing.rename(marker_region)
    # The same exact actual saved roster now authorizes read-only REBIND,
    # not installed/credit until the fresh native loaded palette readback.
    s,t=wrap(STAGE,dict(scope=mode,boot=UUID(boot).hex,policySha=POLICY_PIN,rootPathSha=digest(str(paths.live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=now,expiresTick=now+1200,nativeInstallationProofSha=H(9001)),native['stage']);put(paths.stage/'current.stage',STAGE_FILE,dict(raw=s.hex(),tag=t))
    c,t=wrap(BOOTSTRAP,dict(scope=mode,boot=UUID(boot).hex,tick=now,callbackTick=2),native['clock']);put(paths.clock/'current.clock',CLOCK_FILE,dict(raw=c.hex(),tag=t))
    rebound=coordinator.prepare_capture(selected,physical,ranks,paths,keys,new_ap,terrain,providers,cobblemon,policy,create=False);mux.seal({'CAPTURE_STOCK'});self.assertEqual(rebound.loop.control_step(),1)
    self.assertEqual(selected.db.execute("SELECT count(*) FROM corrected_nursery_install WHERE state='REBIND'").fetchone()[0],15);self.assertEqual(selected.db.execute('SELECT count(*) FROM corrected_nursery_install_history').fetchone()[0],15);self.assertEqual(rebound.ledger.db.execute('SELECT count(*) FROM corrected_procurement_policy_history').fetchone()[0],1)
    f=os.environ.get('ORIGINS_NURSERY_REBIND_CONTROL_FIXTURE')
    if f:Path(f).write_bytes((paths.nursery_control/'current.nursery').read_bytes())
    site=next(iter(roster));node=book.nodes[site];proof=selected.db.execute('SELECT saved_sha FROM corrected_nursery_rebind WHERE site=?',(site,)).fetchone()[0]
    body=dict(scope=mode,boot=UUID(boot).hex,runtime=runtime,source=book.identity,layout=LAYOUT,site=site,**roster[site],observed=now,target=list(node['target']),stance=rebound.loop.nursery.survey[site]['stance'],realm=node['realm'],resource=node['resource'])
    with self.assertRaises(ValueError):rebound.loop.nursery.accept(*wrap(OBSERVED,body,proc['nursery-native']),now)
    with self.assertRaises(ValueError):rebound.loop.nursery.accept(*wrap(REBOUND,dict(body,savedProofSha=H(9999)),proc['nursery-native']),now)
    rebound.loop.nursery.accept(*wrap(REBOUND,dict(body,savedProofSha=proof),proc['nursery-native']),now)
    self.assertEqual(selected.db.execute("SELECT count(*) FROM corrected_nursery_install WHERE state='INSTALLED'").fetchone()[0],1);self.assertEqual(rebound.ledger.db.execute('SELECT count(*) FROM owners').fetchone()[0],0);rebound.close();selected.close();shared.close()

if __name__=='__main__':unittest.main()
