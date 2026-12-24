"""Test-only callback using actual starter/commercial/Workshop SQLite source.
No real native actor; ephemeral signed observation fixture. Refuses unfunded
signature despite existing Q3 timber, paid Brace and real commercial history."""
from pathlib import Path
import os as env_os
from hashlib import sha256
from hmac import digest as mac
from corrected_owner_fence import canonical,Refused
from test_selected_guardian_journal import sign,key
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,POLICY as GP,GEOMETRY as GB,PAIR,SOLO
from selected_hunt_xp import SelectedHuntXP,POLICY as XP,digest,SITES_PIN
from selected_ordinary_population import SelectedOrdinaryPopulation,POLICY_PATH,POLICY_PIN,APPROVAL as POP
from selected_ordinary_terminal_ingress import SelectedOrdinaryTerminalIngress,APPROVAL as INGRESS
from corrected_drop_book import DropBook
from corrected_drop_journal import CorrectedDropJournal
from corrected_drop_credit import CorrectedDropCreditBudget
from corrected_gear_journal import CorrectedGearJournal
from corrected_gear_profession_progress import CorrectedBasicGearContribution
from corrected_ordinary_gear_worker import CorrectedOrdinaryGearWorker
from corrected_signature_private_worker import CorrectedSignaturePrivateWorker,REVIEW,OBS,RESOURCE,RESOURCE_SHA1,DATA,PILOT,VISUAL,INDEX,RULES,h
from corrected_signature_private_transport import CorrectedSignaturePrivateTransport
from corrected_ordinary_gear_transport import enc,dec,wire,publish,read
def exercise(test,tmp,c,workshop,budget,commercial,owner,session,catalog,now,*,funded=False,family="F028"):
 variant=env_os.getenv('ORIGINS_SIGNATURE_FUNDED_VARIANT','rare');assert variant in ('rare','common');ttl=30000 if funded and variant=='common' else 10000
 root=Path(tmp);source=Path(__file__).parent;runtime='a'*64;scope=dict(world=c.world,deployment=c.deployment,stage=c.stage,geometry=c.geometry,packset=c.packset,runtime=runtime)
 ss=dict(world=c.world.replace('-',''),deployment=c.deployment.replace('-',''),archive=c.geometry,stage=c.stage,packset=c.packset,policy=GP,geometryBasis=GB,pairSelection=PAIR,soloSelection=SOLO)
 keys={k:key(i+130) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
 approval,seal=sign(DEPLOYMENT,dict(scope=ss,keys={k:digest(v)for k,v in keys.items()},issued=now-10,expires=now+ttl,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha='1'*64,rawWitnessRetentionSha='2'*64,puzzleInstallationSha='3'*64,nativeHostProofSha='4'*64),key(139))
 selected=SelectedJournal(root/'signature-selected.sqlite',approval,seal,key(139),keys,now,explicit=True)
 drop=None;gear=None
 try:
  xk={k:key(i+140)for i,k in enumerate(('generation','engagement','terminal','profile','receipt'))};pk=dict(prepared=key(145),generation=xk['generation'],reservation=key(146),engagement=xk['engagement'],absence=key(147));policy=POLICY_PATH.read_bytes();import json
  guard=json.loads(policy)['nativeGuardProof'];a,t=sign(POP,dict(scope=ss,review='explicit-corrected-static-ordinary-candidate-no-auto-spawn',keys={k:digest(v)for k,v in pk.items()},policySha=POLICY_PIN,geometryRetentionSha=guard,nativeHostSha='c'*64,issued=now-10,expires=now+ttl),key(148));pop=SelectedOrdinaryPopulation(selected,policy,a,t,key(148),pk,now,explicit=True)
  a,t=sign(XP,dict(scope=ss,review='explicit-corrected-ordinary-native-hunt-xp-no-spawn',keys={k:digest(v)for k,v in xk.items()},lane=digest(c.keys['XP']),sitePolicy=SITES_PIN,retentionSha=guard,nativeHostSha='b'*64,issued=now-10,expires=now+ttl),key(149));xp=SelectedHuntXP(selected,c,a,t,key(149),xk,now,population=pop,explicit=True)
  a,t=sign(INGRESS,dict(scope=ss,runtimeSha=runtime,xpPolicySha=digest(xp.approval[0]),terminalKeySha=digest(xk['terminal']),issued=now-10,expires=now+ttl,review='explicit-corrected-ordinary-terminal-shared-xp-drop'),key(150));ing=SelectedOrdinaryTerminalIngress(xp,runtime,a,t,key(150),now,explicit=True)
  dropbook=DropBook(catalog)
  if funded:
   from signature_funded_fixture import choose_ephemeral_roll
   roll=choose_ephemeral_roll(dropbook,scope,owner,family,variant)
  else:roll=key(151)
  drop=CorrectedDropJournal(root/'signature-drop.sqlite',c,ing,dropbook,roll,key(152),runtime,object());gear=CorrectedGearJournal(root/'signature-gear.sqlite',c,runtime,(source/'stage33_basic_native_index.json').read_bytes(),key(153),object(),(source/'stage33_basic_craft_native_index.json').read_bytes())
  workshop.basic_bridge=CorrectedBasicGearContribution(gear,(source/'stage33_basic_craft_native_index.json').read_bytes());playerdata=root/'playerdata';playerdata.mkdir()
  ordinary=CorrectedOrdinaryGearWorker(gear,key(154),key(155),key(156),workshop,explicit=True,budget=budget,playerdata=playerdata)
  book=CorrectedDropCreditBudget(drop,gear);request,payment,material,drop_key,receipt,review_key,offer=(key(i)for i in range(157,164));review=dict(scope=scope,resourceSha=RESOURCE,resourceSha1=RESOURCE_SHA1,dataSha=DATA,pilotSha=PILOT,basicVisualIndex=VISUAL,signatureIndex=INDEX,recipes=sorted(RULES),requestKeySha=h(request),paymentKeySha=h(payment),materialKeySha=h(material),dropKeySha=h(drop_key),receiptKeySha=h(receipt),offerKeySha=h(offer),review='explicit-historical-visual-paid-pilot-only',issued=now-10,expires=now+ttl,packUuid='00000000-0000-0000-0000-00000000abcd',resourceUri='https://example.invalid/exact.zip',registryRevision=1,visualKeys={'resource':'e'*64,'registry':'f'*64,'title':'b'*64})
  review_raw=canonical(review);tag=mac(review_key,REVIEW+review_raw,'sha256')
  worker=CorrectedSignaturePrivateWorker(ordinary,(source/'stage33_signature_native_carriers.json').read_bytes(),receipt,workshop,budget,commercial,book,request,payment,material,drop_key,review_raw,tag,review_key,now,explicit=True,offer_key=offer)
  if funded:
   from signature_funded_fixture import run
   req=root/'signature-in';res=root/'signature-out';req.mkdir(mode=0o700);res.mkdir(mode=0o700);transport=CorrectedSignaturePrivateTransport(worker,req,res,key(164),explicit=True);return run(test,root,c,worker,pop,ing,owner,session,scope,req,res,transport,now,family=family,variant=variant)
  test.assertEqual(book.ledger(owner)[0],{});test.assertEqual(budget.available(owner,'frostpine_timber',1),0);test.assertEqual(budget.available(owner,'frostiron_brace',1),1)
  observed=canonical(dict(scope=scope,owner=owner,session=session,observed=now,profileSha='d'*64,profileRevision=1,specimen='00000000-0000-0000-0000-00000000abc1',family='F028',species='cobblemon:swinub',role='HUNTER',level=3,realm='Articuno',visualProfile=worker.visual_profile));seal=mac(request,OBS+observed,'sha256')
  with test.assertRaises(Refused):worker.preview(observed,b'x'*32,now)
  got=worker.preview(observed,seal,now);test.assertEqual(json.loads(got.raw)['offers'],[]);test.assertEqual(c.outstanding(owner),None)
  req=root/'signature-in';res=root/'signature-out';req.mkdir(mode=0o700);res.mkdir(mode=0o700);tk=key(164);transport=CorrectedSignaturePrivateTransport(worker,req,res,tk,explicit=True);name='00000000-0000-0000-0000-00000000abc2.SIG_OFFER.wire';nonce=name.split('.')[0];packet=enc(tk,dict(nonce=nonce,phase='SIG_OFFER',wire=wire(observed,seal)));publish(req,name,packet);test.assertEqual(transport.poll(now),[name]);reply=dec(tk,read(res,name));test.assertEqual(bytes.fromhex(reply['permit']['raw']),got.raw);test.assertEqual(transport.poll(now),[]);test.assertEqual(c.outstanding(owner),None)
  print('PASS actual paid starter/commercial/Workshop/MATERIAL + empty real selected DROP ledger -> separately signed native fixture observation, exact immutable signature mailbox, NO unfunded pilot issuance (detached)')
  import os,subprocess
  if os.getenv('ORIGINS_SIGNATURE_MOVE_NATIVE_CP'):
   from corrected_signature_move_worker import CorrectedSignatureMoveWorker,REVIEW as MOVE_REVIEW,OBS as MOVE_OBS
   from corrected_signature_journal import parse_plan as signature_plan,parse_receipt as signature_receipt
   from corrected_gear_journal import parse_plan as gear_plan,parse_receipt as gear_receipt
   from corrected_owner_fence import DOMAIN as FENCE
   from corrected_ordinary_gear_worker import REQUEST as ORD_REQUEST,ACK as ORD_ACK
   from corrected_gear_admission import TITLE,SCHEMA
   from corrected_signature_binding import DOMAIN as BIND
   mk,vk,bk=key(165),key(166),key(167);mr=canonical(dict(scope=scope,visualProfile=worker.visual_profile,visualKeySha=h(vk),bindingKeySha=h(bk),nativeRequestKeySha=h(request),issued=now-10,expires=now+ttl,review='explicit-exact-signature-move-only'));mt=mac(mk,MOVE_REVIEW+mr,'sha256')
   with test.assertRaises(Refused):CorrectedSignatureMoveWorker(worker,mr,b'x'*32,mk,vk,bk,now,explicit=True)
   mover=CorrectedSignatureMoveWorker(worker,mr,mt,mk,vk,bk,now,explicit=True)
   # Explicit detached previously-issued title fixture only: actual Minecraft
   # compressed native snapshots, never actual paid signature genesis.
   move_owner='00000000-0000-0000-0000-000000009001';move_session='00000000-0000-0000-0000-000000009002';native=root/'signature-native';native.mkdir()
   args=json.loads(os.environ['ORIGINS_SIGNATURE_MOVE_NATIVE_ARGS']);subprocess.run(['java','-Xmx650m','-cp',os.environ['ORIGINS_SIGNATURE_MOVE_NATIVE_CP'],'origins.equipment.CorrectedSignatureCraftReceiptTest',*args,str(native/'historical'),str(native),move_owner,move_session,c.world,c.deployment,worker.visual_profile,str(now+20),receipt.hex(),gear.key.hex()],check=True)
   plan=(native/'signature-0.plan').read_bytes();value=(native/'signature-0.receipt').read_bytes();vtag=(native/'signature-0.tag').read_bytes();g=signature_plan(plan);p=g.owner_plan;native_file=playerdata/(p.owner+'.dat');native_file.write_bytes((native/'signature-0.dat').read_bytes());r=signature_receipt(value,vtag,receipt)
   class TestOnlyGenesis:
    def independently_authorized_signature_plan(self,wanted):return wanted==g
    def independently_durable_signature_receipt(self,wanted,seal):return wanted==r and seal==vtag and ordinary.independently_observed_primary(p.owner,r.native_file)
   class FixtureMux:
    def current_authenticated(self,plan,clock):return plan==p if plan.lane=='SIGNATURE_CRAFT' else ordinary.current_authenticated(plan,clock)
    def exclusive_native_freeze(self,plan,clock):return plan==p if plan.lane=='SIGNATURE_CRAFT' else ordinary.exclusive_native_freeze(plan,clock)
    def no_native_dispatch(self,plan):return ordinary.no_native_dispatch(plan)
    def independently_durable_lane_commit(self,s):return worker.independently_durable_lane_commit(s) if s.plan.lane=='SIGNATURE_CRAFT' else ordinary.independently_durable_lane_commit(s)
   previous=c.host;c.host=FixtureMux();worker.signature.host=TestOnlyGenesis();gear.host=ordinary
   try:
    c.reserve(p,worker._tag(p),p.observed);worker.signature.reserve(plan);c.start(p,worker._tag(p),p.observed+1);worker.commit(value,vtag);worker.signature.host=worker
    for suffix,equip in (('-equip',True),('-unequip',False)):
     stem=native/('signature-0'+suffix);raw=stem.with_suffix('.plan').read_bytes();move=gear_plan(raw);mp=move.owner_plan;native_receipt=stem.with_suffix('.receipt').read_bytes();native_tag=stem.with_suffix('.tag').read_bytes();expected=gear_receipt(native_receipt,native_tag,gear.key);obs=dict(scope=scope,planSha=mp.intent,owner=mp.owner,session=mp.session,serial=move.serial,fingerprint=move.title_fingerprint,visualProfile=worker.visual_profile,observed=mp.observed,registrySnapshotSha='9'*64 if equip else 'none',titleReceipt=r.receipt_sha,affinity=dict(specimen=g.body['craft']['specimen'],family='F028',species='cobblemon:swinub',role='HUNTER',level=3,profileSha=g.body['craft']['profileSha'],profileRevision=g.body['craft']['profileRevision'])if equip else None)
     ob=canonical(obs);ot=mac(request,MOVE_OBS+ob,'sha256');pt=mac(ordinary.request,ORD_REQUEST+raw,'sha256')
     with test.assertRaises(Refused):mover.admit(raw,pt,ob,b'x'*32,mp.observed)
     if equip:
      wrong=canonical(dict(obs,affinity=dict(obs['affinity'],species='cobblemon:pidgey')))
      with test.assertRaises(Refused):mover.admit(raw,pt,wrong,mac(request,MOVE_OBS+wrong,'sha256'),mp.observed)
     initial=enc(tk,dict(nonce=mp.nonce,phase='SIG_MOVE_REQUEST',wire=wire(ob,ot),plan=wire(raw,pt)));name=mp.nonce+'.SIG_MOVE_REQUEST.wire';publish(req,name,initial);test.assertEqual(transport.poll(mp.observed),[name]);reply=dec(tk,read(res,name));test.assertEqual(reply['visual'] is not None,equip)
     permit=reply['permit'];ack=canonical(dict(nonce=mp.nonce,observed=mp.observed+1,phase='FROZEN',permit=permit['raw'],permitTag=permit['tag']));started=ordinary.ingest_ack(ack,mac(ordinary.request,ORD_ACK+ack,'sha256'),mp.observed+1);test.assertEqual(started.admission.raw,bytes.fromhex(reply['admission']['raw']))
     native_file.write_bytes(stem.with_suffix('.dat').read_bytes()+b'x')
     with test.assertRaises(Refused):ordinary.commit(native_receipt,native_tag)
     native_file.write_bytes(stem.with_suffix('.dat').read_bytes());ordinary.commit(native_receipt,native_tag);test.assertEqual(gear.settled_binding(mp.owner,move.body['move']['slot'])is not None,equip)
     if equip:
      current=canonical(dict(scope=scope,owner=mp.owner,session=mp.session,observed=expected.committed_tick,profileSha=obs['affinity']['profileSha'],profileRevision=obs['affinity']['profileRevision'],specimen=obs['affinity']['specimen'],family='F028',species='cobblemon:swinub',role='HUNTER',level=3,realm='Articuno',visualProfile=worker.visual_profile));ct=mac(request,OBS+current,'sha256');frame=mover.binding_frame(current,ct,move.serial,move.body['move']['slot'],expected.committed_tick);test.assertEqual(len(json.loads(frame.raw)['proofs']),9)
      native_evidence=os.getenv('ORIGINS_SIGNATURE_MOVE_EVIDENCE')
      if native_evidence:
       out=Path(native_evidence);out.mkdir(parents=True,exist_ok=True);(out/'equip.dat').write_bytes(stem.with_suffix('.dat').read_bytes());(out/'visual.raw').write_bytes(bytes.fromhex(reply['visual']['raw']));(out/'visual.tag').write_bytes(bytes.fromhex(reply['visual']['tag']));(out/'binding.raw').write_bytes(frame.raw);(out/'binding.tag').write_bytes(frame.tag);(out/'visual-key.hex').write_text(vk.hex());(out/'binding-key.hex').write_text(bk.hex());(out/'actual-review.raw').write_bytes(mr);(out/'actual-review.tag').write_bytes(mt);(out/'review-key.hex').write_text(mk.hex());(out/'request-key.hex').write_text(request.hex())
     else:
      with test.assertRaises(Refused):mover.binding_frame(current,ct,move.serial,move.body['move']['slot'],expected.committed_tick)
    from corrected_gear_death_worker import CorrectedGearDeathWorker
    from corrected_gear_death_transport import CorrectedGearDeathTransport
    reconnect_key,death_key,prior_key=key(168),key(169),key(170);death_worker=CorrectedGearDeathWorker(ordinary,reconnect_key,death_key,prior_key,explicit=True);death_transport=CorrectedGearDeathTransport(death_worker,req,res,tk,explicit=True)
    death_nonce='00000000-0000-0000-0000-000000009003';at=mp.observed+5;death_args=['java','-Xmx650m','-cp',os.environ['ORIGINS_SIGNATURE_MOVE_NATIVE_CP'],'origins.equipment.CorrectedSignatureDeathWireFixture',args[1],args[3],args[5],str(native),'signature-0-unequip.dat',death_nonce,str(at),reconnect_key.hex(),death_key.hex()]
    subprocess.run([*death_args,'prior'],check=True);native_file.write_bytes((native/'sig-dead.dat').read_bytes());o=json.loads((native/'sig-death-observation.json').read_bytes());name=death_nonce+'.DEATH_PRIOR.wire';publish(req,name,enc(tk,dict(nonce=death_nonce,phase='DEATH_PRIOR',observation=o)));test.assertEqual(death_transport.poll(at),[name]);reply=dec(tk,read(res,name))['permit'];(native/'sig-death-prior.raw').write_bytes(bytes.fromhex(reply['raw']));(native/'sig-death-prior.tag').write_bytes(bytes.fromhex(reply['tag']))
    subprocess.run([*death_args,'hold'],check=True);name=death_nonce+'.DEATH_HOLD.wire';publish(req,name,enc(tk,dict(nonce=death_nonce,phase='DEATH_HOLD',wire=wire((native/'sig-death-hold.raw').read_bytes(),(native/'sig-death-hold.tag').read_bytes()))));test.assertEqual(death_transport.poll(at+1),[name]);test.assertTrue(c.death_held(move_owner))
    subprocess.run([*death_args,'receipt'],check=True);name=death_nonce+'.DEATH_RECEIPT.wire';publish(req,name,enc(tk,dict(nonce=death_nonce,phase='DEATH_RECEIPT',wire=wire((native/'sig-death-receipt.raw').read_bytes(),(native/'sig-death-receipt.tag').read_bytes()))));replacement=(native/'sig-replacement.dat').read_bytes();native_file.write_bytes(replacement+b'x');test.assertEqual(death_transport.poll(at+4),[]);test.assertTrue(c.death_held(move_owner));native_file.write_bytes(replacement);test.assertEqual(death_transport.poll(at+4),[name]);test.assertFalse(c.death_held(move_owner));test.assertIsNotNone(gear.settled_title(g.serial));test.assertEqual(gear.settled_binding(move_owner,'FEET'),None)
    print('PASS exact actual native signature death prior and replacement, same retained signed owner death barrier, tampered primary stays held, released title remains one original serial (detached only)')
    print('PASS real native signature title equip/unequip, actual immutable GEAR mailbox + SQLite common custody, altered primary denied, exact signed binding; detached prior genesis fixture only, no actual paid signature or native authentication')
   finally:c.host=previous;worker.signature.host=worker

 finally:
  if gear:gear.close()
  if drop:drop.close()
  selected.close()
