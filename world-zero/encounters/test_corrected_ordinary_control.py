"""Real SQLite detached ordinary projection and cross-mode hold."""
import tempfile,unittest,json,os
from pathlib import Path
from test_corrected_physical_mode_fence import uid,key,sha,sign
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,PACKSET,POLICY as BASE,GEOMETRY as BASIS,PAIR,SOLO
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PHYSICAL,MODES,CAPTURE
from selected_ordinary_population import SelectedOrdinaryPopulation,POLICY_PATH,POLICY_PIN,APPROVAL as POP
from corrected_ordinary_control import *
class Test(unittest.TestCase):
 def test_real_shared_mode_control_and_native_profiles(self):
  with tempfile.TemporaryDirectory() as d:
   now=2**34;root=Path(d);scope=dict(deployment=uid(90),world=uid(91),archive='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba',stage='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65',packset=PACKSET,policy=BASE,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
   keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
   dep=sign(DEPLOYMENT,dict(scope=scope,keys={k:digest(v) for k,v in keys.items()},issued=now,expires=now+10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=sha(1),rawWitnessRetentionSha=sha(2),puzzleInstallationSha=sha(3),nativeHostProofSha=sha(4)),key(99))
   j=SelectedJournal(root/'selected.sqlite',*dep,key(99),keys,now,explicit=True)
   f=CorrectedPhysicalModeFence(j,*sign(PHYSICAL,dict(scope=scope,policySha=POLICY_PIN,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(71)),modes=sorted(MODES),issued=now,expires=now+9999),key(70)),key(70),key(71),now,explicit=True)
   pk={n:key(80+i) for i,n in enumerate(('prepared','generation','reservation','engagement','absence'))};raw=POLICY_PATH.read_bytes()
   p=SelectedOrdinaryPopulation(j,raw,*sign(POP,dict(scope=scope,review='explicit-corrected-static-ordinary-candidate-no-auto-spawn',keys={k:digest(v) for k,v in pk.items()},policySha=POLICY_PIN,geometryRetentionSha=json.loads(raw)['nativeGuardProof'],nativeHostSha=sha(5),issued=now,expires=now+9999),key(85)),key(85),pk,now,physical=f,explicit=True)
   slots=sorted(p.sites)[:2];boot=uid(92)
   a=sign(APPROVAL,dict(scope=scope,boot=boot,physicalApproval=f.approvalPin,populationApproval=digest(p.approval[0]),frameKey=digest(key(41)),originKey=digest(key(42)),earnedKey=digest(key(43)),terminalKey=digest(key(44)),slots=slots,issued=now,expires=now+100,review='explicit-ordinary-control-no-activation'),key(40))
   c=OrdinaryControl(p,*a,key(40),key(41),key(42),key(43),key(44),boot,now,explicit=True)
   profile=dict(scope=scope,realm='articuno',actor=uid(1),session=uid(2),role=1,characterLevel=2,profileRevision=2,nativeProfileSha=sha(501),playerFileSha=sha(502),observed=now,phase='PAID')
   native=(*sign(ORIGIN,profile,key(42)),'origin')
   with j.txn():f.reserve_locked(CAPTURE,slots[0],1,uid(3),uid(4),sha(12),now)
   w,tag=c.frame([native],now);v=signed(w,tag,key(41),FRAME)
   self.assertEqual(v['available'],[dict(slot=slots[1],generation=1)]);self.assertEqual(v['actors'][0]['realm'],'Articuno')
   with self.assertRaises(ValueError):c.frame([(*sign(ORIGIN,dict(profile,realm='Articuno'),key(42)),'origin')],now)
   with self.assertRaises(ValueError):c.frame([native,native],now)
   control=root/'control';control.mkdir(mode=0o700);dst=c.publish(control,[native],now);self.assertEqual(dst,c.publish(control,[native],now))
   with self.assertRaises(ValueError):c.publish(control,[],now)
   if os.environ.get('ORIGINS_ORDINARY_FRAME_FIXTURE'):Path(os.environ['ORIGINS_ORDINARY_FRAME_FIXTURE']).write_bytes(dst.read_bytes())
   j.close()
 def test_real_terminal_projection(self):
  # Existing full corrected ordinary lifecycle fixture reaches actual retained
  # SQLite terminal; no native battle or player auth is fabricated.
  from test_selected_hunt_xp import Test as HuntFixture
  fixture=HuntFixture();fixture.setUp()
  try:
   def terminal_hook(shared,ingress,host,terminal,runtime,now):
    p=ingress.xp.population;scope=p.j.scope;slot='reedlock-fen-floodgate/bed-01';boot=uid(92)
    a=sign(APPROVAL,dict(scope=scope,boot=boot,physicalApproval=p.physical.approvalPin,populationApproval=digest(p.approval[0]),frameKey=digest(key(41)),originKey=digest(key(42)),earnedKey=digest(key(43)),terminalKey=digest(ingress.xp.keys['terminal']),slots=[slot],issued=now,expires=now+100,review='explicit-ordinary-control-no-activation'),key(40))
    c=OrdinaryControl(p,*a,key(40),key(41),key(42),key(43),ingress.xp.keys['terminal'],boot,now,explicit=True)
    raw,tag=c.frame([],now);v=signed(raw,tag,key(41),FRAME);self.assertEqual(v['available'],[]);self.assertEqual(v['rows'][0]['state'],'terminal');self.assertEqual(v['rows'][0]['terminalSha'],terminal)
    from selected_ordinary_lifecycle_worker import SelectedOrdinaryLifecycleWorker,LifecycleFileWorker,APPROVAL as LAPP
    from selected_ordinary_terminal_ingress import TerminalFileWorker
    from selected_ordinary_saved_absence import CorrectedOrdinarySavedAbsence,STAGE
    from corrected_ordinary_worker import Worker,STAGE_FILE,CLOCK,CLOCK_FILE,PROFILE_FILE,BOOTSTRAP
    w,wt=sign(LAPP,dict(scope=scope,physicalApproval=p.physical.approvalPin,populationApproval=digest(p.approval[0]),workerKey=digest(key(193)),runtimeSha=runtime,issued=fixture.now,expires=fixture.now+9999,review='explicit-corrected-ordinary-lifecycle-worker-no-native-dispatch'),key(194))
    lifecycle=SelectedOrdinaryLifecycleWorker(p,w,wt,key(194),key(193),runtime,now,explicit=True)
    root=fixture.path.parent;life=LifecycleFileWorker(lifecycle,root/'lifecycle',explicit=True);term=TerminalFileWorker(ingress,root/'terminals',key(192),explicit=True);absence=CorrectedOrdinarySavedAbsence(p,key(45),key(46),key(47),p.keys['absence'],explicit=True)
    dirs={n:root/n for n in ('clock','profiles','stage','flush','frame','live','export')}
    for d in dirs.values():d.mkdir(mode=0o700)
    def write(path,obj):path.write_bytes(canonical(obj));path.chmod(0o600)
    st=dirs['live'].stat();stage=sign(STAGE,dict(scope=scope,boot=boot,policySha=p.a['policySha'],rootPathSha=digest(str(dirs['live']).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=now,expiresTick=now+1200,nativeInstallationProofSha=sha(900)),key(46));write(dirs['stage']/'current.stage',[STAGE_FILE,dict(raw=stage[0].hex(),tag=stage[1])])
    worker=Worker(c,life,term,absence,clock_key=key(48),explicit=True,**dirs);worker.bootstrap_read_only()
    bc=sign(BOOTSTRAP,dict(scope=scope,boot=boot,tick=now+1,callbackTick=11),key(48));write(dirs['clock']/'current.clock',[CLOCK_FILE,dict(raw=bc[0].hex(),tag=bc[1])])
    bootstrap=worker.step();bs=json.loads(bootstrap.read_bytes());self.assertEqual(signed(bytes.fromhex(bs['raw']),bs['tag'],key(41),FRAME)['actors'],[])

    profile=dict(scope=scope,realm='Zapdos',actor=uid(1),session=uid(2),role=2,characterLevel=3,profileRevision=3,nativeProfileSha=sha(501),playerFileSha=sha(502),observed=now+2,phase='DUNGEON_REWARD')
    r,m=sign(EARNED,profile,key(43));write(dirs['profiles']/(str(__import__('uuid').UUID(hex=uid(1)))+'.profile'),[PROFILE_FILE,dict(kind='earned',raw=r.hex(),tag=m)])
    clock=sign(CLOCK,dict(scope=scope,boot=boot,tick=now+2,callbackTick=12),key(48));write(dirs['clock']/'current.clock',[CLOCK_FILE,dict(raw=clock[0].hex(),tag=clock[1])])
    dst=worker.step();data=json.loads(dst.read_bytes());out=signed(bytes.fromhex(data['raw']),data['tag'],key(41),FRAME);self.assertEqual(out['actors'][0]['realm'],'Zapdos');self.assertEqual(out['rows'][0]['terminalSha'],terminal);self.assertIsNone(worker.step())
    foreign=sign(CLOCK,dict(scope=scope,boot=uid(93),tick=now+3,callbackTick=13),key(48));write(dirs['clock']/'current.clock',[CLOCK_FILE,dict(raw=foreign[0].hex(),tag=foreign[1])])
    with self.assertRaises(ValueError):worker.step()
    regression=sign(BOOTSTRAP,dict(scope=scope,boot=boot,tick=now+3,callbackTick=13),key(48));write(dirs['clock']/'current.clock',[CLOCK_FILE,dict(raw=regression[0].hex(),tag=regression[1])])
    with self.assertRaises(ValueError):worker.step()


   fixture._run_hunt(True,terminal_hook)
  finally:fixture.tearDown()
if __name__=='__main__':unittest.main()
