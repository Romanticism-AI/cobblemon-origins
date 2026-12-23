"""Detached same-SQLite field vs ordinary/capture/Guardian/actor identity regression."""
import tempfile,unittest
from pathlib import Path
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,PACKSET,POLICY as BASE,GEOMETRY as BASIS,PAIR,SOLO
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PA,ORDINARY,CAPTURE,POLICY,MODES
from corrected_class_field_combat_journal import *
def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sha(i):return f'{i:064x}'
class Tests(unittest.TestCase):
 def test_cross_mode_generation_and_field_terminal(self):
  with tempfile.TemporaryDirectory() as directory:
   now=2**34;scope=dict(deployment=uid(9000),world=uid(9001),archive='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba',stage='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65',packset=PACKSET,policy=BASE,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
   keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))};auth,deploy_mac=wire(DEPLOYMENT,dict(scope=scope,keys={k:digest(v) for k,v in keys.items()},issued=now,expires=now+100000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=sha(1),rawWitnessRetentionSha=sha(2),puzzleInstallationSha=sha(3),nativeHostProofSha=sha(4)),key(99))
   appr,tag=wire(PA,dict(scope=scope,policySha=POLICY,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(71)),modes=sorted(MODES),issued=now,expires=now+99999),key(70))
   path=Path(directory)/'global.sqlite'
   def open_base(t):return SelectedJournal(path,auth,deploy_mac,key(99),keys,t,explicit=True)
   j=open_base(now);p=CorrectedPhysicalModeFence(j,appr,tag,key(70),key(71),now,explicit=True)
   native={k:key(i+100) for i,k in enumerate(KEYS)}
   aa,am=wire(APPROVAL,dict(scope=scope,mode=MODE,slot=SLOT,fieldPolicy=FIELD_POLICY,basePolicy=POLICY,baseApproval=p.approvalPin,review=REVIEW,baseCurve=BASE_CURVE,extensionKey=digest(key(81)),nativeKeys={k:digest(v) for k,v in native.items()},issued=now,expires=now+99998),key(80));f=Journal(p,aa,am,key(80),key(81),native,now,explicit=True)
   other=next(s for s in p.sites if s!=SLOT);delay=p.sites[SLOT]['cooldownMinTicks']
   with j.txn():p.reserve_locked(ORDINARY,SLOT,1,uid(1),uid(2),sha(11),now+1);p.activate_locked(ORDINARY,SLOT,1,uid(1),uid(2),sha(11),sha(12),now+2)
   def prepared(g,actor,session,lead,e,mon,t):
    return dict(scope=scope,mode=MODE,policy=FIELD_POLICY,slot=SLOT,generation=g,encounterBoot=uid(805),actor=uid(actor),session=uid(session),lead=uid(lead),entity=uid(e),pokemon=uid(mon),species='cobblemon:swinub',family='F028',level=3,geometryWitness=f.policy['site']['cellWitness'],characterLevel=3,classRole=2,regionalMilestoneLevel=0,profileSha=sha(41),authSha=sha(42),regionalSha=sha(43),observed=t,actualNativePrepared=True,inserted=False,uncatchable=True,stockBattleBlocked=True)
   def submit_prepare(a,t):raw,mac=wire(PREPARED,a,native['prepared']);return f.prepare(raw,mac,t)
   with self.assertRaises(ValueError):submit_prepare(prepared(2,20,21,22,10,11,now+3),now+3)
   with j.txn():p.retire_locked(ORDINARY,SLOT,1,uid(1),uid(2),sha(13),now+3+delay,now+3)
   t=now+3+delay
   with j.txn():p.reserve_locked(CAPTURE,other,1,uid(30),uid(31),sha(20),now+3);p.activate_locked(CAPTURE,other,1,uid(30),uid(31),sha(20),sha(21),now+4);p.claim_seat_locked(CAPTURE,other,1,uid(20),uid(40))
   with self.assertRaises(ValueError):submit_prepare(prepared(2,20,21,22,10,11,t),t)
   with j.txn():p.release_seat_locked(CAPTURE,other,1,uid(20),uid(40))
   with self.assertRaises(ValueError):submit_prepare(prepared(2,20,21,22,1,11,t),t) # previous ordinary specimen alias
   v=submit_prepare(prepared(2,20,21,22,10,11,t),t)
   # Legacy Gaze authority remains independent, cannot adopt the new class slot.
   import corrected_field_combat_journal as legacy
   old_native={k:key(i+150) for i,k in enumerate(KEYS)}
   ar,am0=legacy.wire(legacy.APPROVAL,dict(scope=scope,mode=legacy.MODE,slot=legacy.SLOT,fieldPolicy=legacy.FIELD_POLICY,basePolicy=POLICY,baseApproval=p.approvalPin,review=legacy.REVIEW,baseCurve=BASE_CURVE,extensionKey=digest(key(161)),nativeKeys={k:digest(v) for k,v in old_native.items()},issued=now,expires=now+99998),key(160))
   old=legacy.Journal(p,ar,am0,key(160),key(161),old_native,t,explicit=True)
   old_prepared=prepared(3,25,26,27,28,29,t+1)
   old_prepared.update(mode=legacy.MODE,policy=legacy.FIELD_POLICY)
   old_prepared.pop('classRole');old_prepared.pop('encounterBoot')
   raw,mac=legacy.wire(legacy.PREPARED,old_prepared,old_native['prepared'])
   with self.assertRaises(ValueError):old.prepare(raw,mac,t+1)
   # Exact admitted coefficient vectors with role mismatch, range and rounding refusal.
   for skill,role,pct,bonus in [('FRONT_GUARD',1,90,10),('INCISION',2,100,14),('AIM',3,110,12),('BURST',4,95,16)]:
    b=1750;gear=1200;amount=(b*(pct+bonus)//100)*(10000+gear)//10000
    signed_bits=dict(skill=skill,bonusPct=bonus,gearPowerBps=gear,baseMilliB=b,nominalMilliDamage=amount)
    self.assertTrue(f._operand(dict(classRole=role,characterLevel=10),signed_bits))
    self.assertFalse(f._operand(dict(classRole=role%4+1,characterLevel=10),signed_bits))
    self.assertFalse(f._operand(dict(classRole=role,characterLevel=1),signed_bits))
    self.assertFalse(f._operand(dict(classRole=role,characterLevel=10),dict(signed_bits,nominalMilliDamage=amount+1)))
   self.assertEqual(v['phase'],'PREPARED')
   with j.txn():
    self.assertEqual(p.active_refs_locked(),{uid(20),uid(21),uid(22)})
    self.assertEqual(p.latest_locked(SLOT)['mode'],MODE)
   with self.assertRaises(ValueError),j.txn():p.reserve_locked(CAPTURE,SLOT,3,uid(70),uid(71),sha(31),t+1)
   with self.assertRaises(ValueError),j.txn():p.claim_seat_locked(CAPTURE,other,1,uid(21),uid(40))
   with self.assertRaises(ValueError),j.txn():p.activate_locked(MODE,SLOT,2,uid(10),uid(11),v['preparedSha'],sha(55),t+1)
   due=t+3;f.schedule(2,t+1,due)
   doc=f._doc(v);bound=dict(**doc,preparedSha=v['preparedSha'],inserted=due,observed=due+1,fieldHpBits=bits(7),fieldMaxHpBits=bits(7),absorptionBits=bits(0),pokemonHp=16,pokemonMax=16,actualNativeBound=True,actualEntityAssociation=True,uncatchable=True,stockBattleBlocked=True)
   raw,mac=wire(BOUND,bound,native['bound']);v=f.bound(raw,mac,due+1);self.assertEqual(v['phase'],'ACTIVE')
   # One durable ticket at a time; exact field health progression, no PokeData change until lethal.
   damage_bits=bits(1250/1000);damage_bits-=int(fp(damage_bits)>1250/1000);damage=fp(damage_bits);hp=7.0
   for i in range(6):
    t=due+2+i*2;act=uid(100+i);ticket,tt=f.ticket(2,act,t,t+12)
    with self.assertRaises(ValueError):f.ticket(2,uid(200+i),t,t+12)
    hit=dict(**doc,action=act,ticketSha=digest(ticket),boundSha=v['boundSha'],fieldBeforeBits=bits(hp),fieldAfterBits=bits(max(0,hp-damage)),fieldMaxHpBits=bits(7),absBeforeBits=bits(0),absAfterBits=bits(0),operandBits=damage_bits,pokemonBefore=16,pokemonAfter=0 if i==5 else 16,pokemonMax=16,accepted=True,observed=t+1,skill='INCISION',bonusPct=0,gearPowerBps=0,baseCurve=BASE_CURVE,baseMilliB=1250,nominalMilliDamage=1250,source='player_attack',actualNativeReadback=True,fieldOnly=True,battleHpProven=False,captureWeakeningProven=False,persistentPokemonHpProven=False)
    if i==0:
     bad=dict(hit,battleHpProven=True);r,m=wire(HIT,bad,native['hit'])
     with self.assertRaises(ValueError):f.hit(r,m,t+1)
     for bad in (dict(hit,skill='AIM'),dict(hit,bonusPct=1),dict(hit,gearPowerBps=1201),dict(hit,nominalMilliDamage=1251)):
      r,m=wire(HIT,bad,native['hit'])
      with self.assertRaises(ValueError):f.hit(r,m,t+1)
    raw,mac=wire(HIT,hit,native['hit']);v=f.hit(raw,mac,t+1);hp=fp(hit['fieldAfterBits'])
    self.assertEqual(v['phase'],'TERMINAL_PENDING' if i==5 else 'ACTIVE')
    with self.assertRaises(ValueError):f.hit(raw,mac,t+1)
   self.assertEqual(v['terminal'],'FIELD_LETHAL_NO_REWARD')
   # Lease persists through reopen, no actor released before explicit saved native absence.
   j.close();j=open_base(t+3);p=CorrectedPhysicalModeFence(j,appr,tag,key(70),key(71),t+3,explicit=True);f=Journal(p,aa,am,key(80),key(81),native,t+3,explicit=True)
   with j.txn():self.assertEqual(p.active_refs_locked(),{uid(20),uid(21),uid(22)})
   fdoc=dict(**doc,boundSha=v['boundSha'],lastHitSha=v['lastHitSha'],reason='KILLED',observed=t+4,flushTick=t+5,boot=uid(805),actualRemoval=True,explicitFlush=True,loadedAbsence=True);fr,fm=wire(FLUSH,fdoc,native['flush'])
   a=dict(**doc,boundSha=v['boundSha'],lastHitSha=v['lastHitSha'],reason='KILLED',observed=t+4,flushTick=t+5,flushSha=digest(fr),entityFileSha=sha(77),actualRemoval=True,explicitFlush=True,durableNativeAbsence=True,fieldOnly=True,rewardDelivered=False)
   raw,mac=wire(ABSENCE,dict(a,rewardDelivered=True),native['absence'])
   with self.assertRaises(ValueError):f.retire(fr,fm,raw,mac,t+5)
   # Detached native-shaped actual file export: saved Pokémon identity alias refuses even with exact native flush.
   from corrected_class_field_saved_absence import FieldSavedAbsence,STAGE as FIELD_STAGE
   from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
   from uuid import UUID
   import gzip
   live=Path(directory)/'live';live.mkdir(mode=0o700);(live/'entities').mkdir()
   region_path=live/'entities/r.0.0.mca';(live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',t+5)))))
   sk,ek=key(131),key(132);st=live.stat();stage=dict(scope=scope,boot=fdoc['boot'],fieldPolicy=FIELD_POLICY,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=t+4,expiresTick=t+80,nativeInstallationProofSha=sha(91));sr,sm=wire(FIELD_STAGE,stage,sk)
   scanner=FieldSavedAbsence(f,sk,ek,explicit=True)
   region_path.write_bytes(region([pokemon(UUID(hex=uid(81)),UUID(hex=uid(11)))]))
   bad=scanner.export(live,Path(directory)/'alias-export',fr,fm,sr,sm,t+5)
   with self.assertRaises(ValueError):scanner.issue(bad,t+5)
   region_path.write_bytes(region([ordinary(UUID(hex=uid(81)))]))
   good=scanner.export(live,Path(directory)/'good-export',fr,fm,sr,sm,t+5);raw,mac=scanner.issue(good,t+5)
   v=f.retire(fr,fm,raw,mac,t+5);self.assertEqual(v['phase'],'RETIRED')
   with j.txn():self.assertEqual(p.active_refs_locked(),set());self.assertEqual(p.latest_locked(SLOT)['generation'],2)
   with self.assertRaises(ValueError),j.txn():p.reserve_locked(CAPTURE,SLOT,3,uid(80),uid(81),sha(78),t+5+delay-1)
   with j.txn():p.reserve_locked(CAPTURE,SLOT,3,uid(80),uid(81),sha(78),t+5+delay)
   # Off-thread immutable files across a new generation: status refresh,
   # exact duplicate native prepare/bound/HIT replay, and bad-file fairness.
   from corrected_class_field_file_worker import FileWorker,APPROVAL as WORKER_APPROVAL,FILE,OUT,STATUS,name
   from native_stage33_scheduler import signed,canonical
   import json,os
   t+=6+delay
   with j.txn():p.retire_locked(CAPTURE,SLOT,3,uid(80),uid(81),sha(79),t+delay,t,expected='held')
   t+=delay
   box=Path(directory)/'mailbox';box.mkdir(mode=0o700);runtime=sha(92);statuskey=key(133);wk=key(134)
   wa,wm=wire(WORKER_APPROVAL,dict(scope=scope,fieldPolicy=FIELD_POLICY,approvalSha=digest(f.approval[0]),runtimeSha=runtime,boot=uid(805),statusKey=digest(statuskey),issued=t,expires=t+5000,review='explicit-class-field-native-file-worker-no-reward'),wk)
   worker=FileWorker(f,box,runtime,wa,wm,wk,statuskey,t,boot=uid(805),explicit=True)
   with self.assertRaises(ValueError):FileWorker(f,box,runtime,wa,wm,wk,statuskey,t,boot=uid(806),explicit=True)
   def inbound(domain,doc,k):
    r,m=wire(domain,doc,native[k]);fn=box/(name('field-in/'+domain+'/',digest(r))+'.receipt')
    fn.write_bytes(canonical([FILE,dict(domain=domain,raw=r.hex(),tag=m,runtimeSha=runtime)]));os.chmod(fn,0o600);return fn
   def outbound(domain,serial,k):
    v=json.loads((box/(serial+'.permit')).read_bytes());self.assertEqual(v[0],OUT);self.assertEqual(v[1]['runtimeSha'],runtime);r=bytes.fromhex(v[1]['raw']);return r,signed(r,v[1]['tag'],k,domain)
   worker.pump(t);_,st=outbound(STATUS,name('field-status/','latest'),statuskey);self.assertEqual(st['nextGeneration'],4)
   prep=prepared(4,20,23,24,90,91,t)
   self.assertEqual(st['boot'],uid(805))
   foreign=inbound(PREPARED,dict(prep,encounterBoot=uid(806)),'prepared');worker.pump(t);self.assertTrue(foreign.exists());foreign.unlink();worker=FileWorker(f,box,runtime,wa,wm,wk,statuskey,t,boot=uid(805),explicit=True)
   bad=box/'000-invalid.receipt';bad.write_bytes(b'bad');os.chmod(bad,0o600)
   fn=inbound(PREPARED,prep,'prepared');worker.pump(t,limit=1);self.assertTrue(fn.exists());worker.pump(t,limit=1);self.assertFalse(fn.exists())
   ir,ins=outbound(INSERT,name('field-insert/','4'),f.key);due=ins['due'];self.assertEqual(due,t+8)
   fn=inbound(PREPARED,prep,'prepared');worker.pump(t+1);self.assertFalse(fn.exists());self.assertEqual(outbound(INSERT,name('field-insert/','4'),f.key)[0],ir)
   with j.txn():v=f._row(4)
   doc=f._doc(v);bound=dict(**doc,preparedSha=v['preparedSha'],inserted=due,observed=due+1,fieldHpBits=bits(7),fieldMaxHpBits=bits(7),absorptionBits=bits(0),pokemonHp=16,pokemonMax=16,actualNativeBound=True,actualEntityAssociation=True,uncatchable=True,stockBattleBlocked=True)
   fn=inbound(BOUND,bound,'bound');worker.pump(due+1);self.assertFalse(fn.exists());tk,a=outbound(TICKET,name('field-ticket/','4/1'),native['ticket'])
   fn=inbound(BOUND,bound,'bound');worker.pump(due+2);self.assertFalse(fn.exists());self.assertEqual(outbound(TICKET,name('field-ticket/','4/1'),native['ticket'])[0],tk)
   with j.txn():v=f._row(4)
   hit=dict(**doc,action=a['action'],ticketSha=digest(tk),boundSha=v['boundSha'],fieldBeforeBits=bits(7),fieldAfterBits=bits(7-damage),fieldMaxHpBits=bits(7),absBeforeBits=bits(0),absAfterBits=bits(0),operandBits=damage_bits,pokemonBefore=16,pokemonAfter=16,pokemonMax=16,accepted=True,observed=due+3,skill='INCISION',bonusPct=0,gearPowerBps=0,baseCurve=BASE_CURVE,baseMilliB=1250,nominalMilliDamage=1250,source='player_attack',actualNativeReadback=True,fieldOnly=True,battleHpProven=False,captureWeakeningProven=False,persistentPokemonHpProven=False)
   fn=inbound(HIT,hit,'hit');worker.pump(due+3);self.assertFalse(fn.exists());tk2,a2=outbound(TICKET,name('field-ticket/','4/2'),native['ticket']);self.assertNotEqual(tk,tk2)
   fn=inbound(HIT,hit,'hit');worker.pump(due+4);self.assertFalse(fn.exists());self.assertEqual(outbound(TICKET,name('field-ticket/','4/2'),native['ticket'])[0],tk2)
   # An idle ticket must not destroy the field specimen while Gaze cools down:
   # before expiry and forged health reject; exact signed native no-write advances.
   expire=dict(**doc,action=a2['action'],ticketSha=digest(tk2),boundSha=v['boundSha'],observed=a2['expires']+1,fieldHpBits=hit['fieldAfterBits'],fieldMaxHpBits=bits(7),absorptionBits=bits(0),pokemonHp=16,pokemonMax=16,actualNativeReadback=True,noWriteFrame=True,noDamageEntered=True,fieldOnly=True)
   r,m=wire(EXPIRED,dict(expire,observed=a2['expires']),native['hit'])
   with self.assertRaises(ValueError):f.expire_unused(r,m,a2['expires'])
   r,m=wire(EXPIRED,dict(expire,fieldHpBits=bits(7)),native['hit'])
   with self.assertRaises(ValueError):f.expire_unused(r,m,a2['expires']+1)
   fn=inbound(EXPIRED,expire,'hit');worker.pump(a2['expires']+1);self.assertFalse(fn.exists());tk3,a3=outbound(TICKET,name('field-ticket/','4/3'),native['ticket']);self.assertNotEqual(tk2,tk3)
   fn=inbound(EXPIRED,expire,'hit');worker.pump(a2['expires']+2);self.assertFalse(fn.exists());self.assertEqual(outbound(TICKET,name('field-ticket/','4/3'),native['ticket'])[0],tk3)
   # Exact bounded ticket exhaustion is a normal terminal-control condition,
   # never repeated failed processing or a 65th permit.
   current_ticket,current_action=tk3,a3
   for ordinal in range(3,65):
    expired=dict(expire,action=current_action['action'],ticketSha=digest(current_ticket),observed=current_action['expires']+1)
    fn=inbound(EXPIRED,expired,'hit');worker.pump(expired['observed']);self.assertFalse(fn.exists())
    if ordinal<64:current_ticket,current_action=outbound(TICKET,name('field-ticket/',f'4/{ordinal+1}'),native['ticket'])
   with j.txn():v=f._row(4);self.assertEqual((v['phase'],v['ticketCount']),('ACTIVE',64));self.assertIsNone(v['activeAction'])
   self.assertFalse((box/(name('field-ticket/','4/65')+'.permit')).exists())
   _,proof=outbound(STATUS,name('field-status/','latest'),statuskey);self.assertEqual(proof['phase'],'ACTIVE')
   # Distinct native unstarted path cannot claim an already active specimen.
   active_t=expired['observed']+2
   bad_unstarted=dict(**f._doc(v),preparedSha=v['preparedSha'],reason='UNSTARTED',observed=active_t,flushTick=active_t,boot=uid(805),actualRemoval=False,nativeInsertionNeverAttempted=True,explicitFlush=True,loadedAbsence=True)
   ur,um=wire(UNSTARTED_FLUSH,bad_unstarted,native['flush'])
   with self.assertRaises(ValueError):scanner._flush(ur,um,active_t)
   discard=dict(**f._doc(v),boundSha=v['boundSha'],lastHitSha=v['lastHitSha'],reason='DISCARDED',observed=active_t,flushTick=active_t,boot=uid(805),actualRemoval=True,explicitFlush=True,loadedAbsence=True)
   fr,fm=wire(FLUSH,discard,native['flush']);st=live.stat();stage=dict(scope=scope,boot=discard['boot'],fieldPolicy=FIELD_POLICY,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=active_t,expiresTick=active_t+80,nativeInstallationProofSha=sha(91));sr,sm=wire(FIELD_STAGE,stage,sk)
   (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',active_t)))))
   cert=scanner.export(live,Path(directory)/'discard-g4-export',fr,fm,sr,sm,active_t);ar,am0=scanner.issue(cert,active_t);self.assertEqual(f.retire(fr,fm,ar,am0,active_t)['phase'],'RETIRED')
   # g5 prepared only, no future insert and no actual native removal claimed.
   t5=active_t+delay;v5=submit_prepare(prepared(5,20,23,24,160,161,t5),t5);self.assertEqual(v5['phase'],'PREPARED')
   u=dict(**f._doc(v5),preparedSha=v5['preparedSha'],reason='UNSTARTED',observed=t5+1,flushTick=t5+1,boot=uid(805),actualRemoval=False,nativeInsertionNeverAttempted=True,explicitFlush=True,loadedAbsence=True)
   ur,um=wire(UNSTARTED_FLUSH,u,native['flush']);stage.update(boot=u['boot'],issuedTick=t5+1,expiresTick=t5+81);sr,sm=wire(FIELD_STAGE,stage,sk)
   (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',t5+1)))))
   # Even true no-attempt flag cannot hide a retained saved Pokémon alias.
   region_path.write_bytes(region([pokemon(UUID(hex=uid(170)),UUID(hex=uid(161)))]));bad5=scanner.export(live,Path(directory)/'unstarted-g5-alias',ur,um,sr,sm,t5+1)
   with self.assertRaises(ValueError):scanner.issue(bad5,t5+1)
   region_path.write_bytes(region([ordinary(UUID(hex=uid(170)))]));good5=scanner.export(live,Path(directory)/'unstarted-g5-good',ur,um,sr,sm,t5+1);ar,am0=scanner.issue(good5,t5+1)
   with self.assertRaises(ValueError):f.retire(ur,um,ar,am0,t5+1) # never convert no-attempt to removal.
   exports=Path(directory)/'worker-exports';exports.mkdir(mode=0o700)
   worker=FileWorker(f,box,runtime,wa,wm,wk,statuskey,t5+1,boot=uid(805),absence=scanner,stage_provider=lambda event,now:(sr,sm),live_root=live,export_root=exports,explicit=True)
   fn=inbound(UNSTARTED_FLUSH,u,'flush');worker.pump(t5+1);self.assertFalse(fn.exists())
   with j.txn():self.assertEqual(f._row(5)['terminal'],'FIELD_UNSTARTED_NO_REWARD')
   with j.txn():self.assertEqual(p.latest_locked(SLOT)['generation'],5);self.assertEqual(p.active_refs_locked(),set())
   with self.assertRaises(ValueError),j.txn():p.reserve_locked(ORDINARY,SLOT,6,uid(180),uid(181),sha(180),t5+delay)
   with j.txn():p.reserve_locked(ORDINARY,SLOT,6,uid(180),uid(181),sha(180),t5+1+delay)
   self.assertTrue(bad.exists())
   j.close()
if __name__=='__main__':unittest.main()
