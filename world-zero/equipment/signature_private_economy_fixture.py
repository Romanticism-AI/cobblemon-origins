"""Test-only callback using actual starter/commercial/Workshop SQLite source.
No real native actor; ephemeral signed observation fixture. Refuses unfunded
signature despite existing Q3 timber, paid Brace and real commercial history."""
from pathlib import Path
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
def exercise(test,tmp,c,workshop,budget,commercial,owner,session,catalog,now):
 root=Path(tmp);source=Path(__file__).parent;runtime='a'*64;scope=dict(world=c.world,deployment=c.deployment,stage=c.stage,geometry=c.geometry,packset=c.packset,runtime=runtime)
 ss=dict(world=c.world.replace('-',''),deployment=c.deployment.replace('-',''),archive=c.geometry,stage=c.stage,packset=c.packset,policy=GP,geometryBasis=GB,pairSelection=PAIR,soloSelection=SOLO)
 keys={k:key(i+130) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
 approval,seal=sign(DEPLOYMENT,dict(scope=ss,keys={k:digest(v)for k,v in keys.items()},issued=now-10,expires=now+10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha='1'*64,rawWitnessRetentionSha='2'*64,puzzleInstallationSha='3'*64,nativeHostProofSha='4'*64),key(139))
 selected=SelectedJournal(root/'signature-selected.sqlite',approval,seal,key(139),keys,now,explicit=True)
 drop=None;gear=None
 try:
  xk={k:key(i+140)for i,k in enumerate(('generation','engagement','terminal','profile','receipt'))};pk=dict(prepared=key(145),generation=xk['generation'],reservation=key(146),engagement=xk['engagement'],absence=key(147));policy=POLICY_PATH.read_bytes();import json
  guard=json.loads(policy)['nativeGuardProof'];a,t=sign(POP,dict(scope=ss,review='explicit-corrected-static-ordinary-candidate-no-auto-spawn',keys={k:digest(v)for k,v in pk.items()},policySha=POLICY_PIN,geometryRetentionSha=guard,nativeHostSha='c'*64,issued=now-10,expires=now+10000),key(148));pop=SelectedOrdinaryPopulation(selected,policy,a,t,key(148),pk,now,explicit=True)
  a,t=sign(XP,dict(scope=ss,review='explicit-corrected-ordinary-native-hunt-xp-no-spawn',keys={k:digest(v)for k,v in xk.items()},lane=digest(c.keys['XP']),sitePolicy=SITES_PIN,retentionSha=guard,nativeHostSha='b'*64,issued=now-10,expires=now+10000),key(149));xp=SelectedHuntXP(selected,c,a,t,key(149),xk,now,population=pop,explicit=True)
  a,t=sign(INGRESS,dict(scope=ss,runtimeSha=runtime,xpPolicySha=digest(xp.approval[0]),terminalKeySha=digest(xk['terminal']),issued=now-10,expires=now+10000,review='explicit-corrected-ordinary-terminal-shared-xp-drop'),key(150));ing=SelectedOrdinaryTerminalIngress(xp,runtime,a,t,key(150),now,explicit=True)
  drop=CorrectedDropJournal(root/'signature-drop.sqlite',c,ing,DropBook(catalog),key(151),key(152),runtime,object());gear=CorrectedGearJournal(root/'signature-gear.sqlite',c,runtime,(source/'stage33_basic_native_index.json').read_bytes(),key(153),object(),(source/'stage33_basic_craft_native_index.json').read_bytes())
  workshop.basic_bridge=CorrectedBasicGearContribution(gear,(source/'stage33_basic_craft_native_index.json').read_bytes());playerdata=root/'playerdata';playerdata.mkdir()
  ordinary=CorrectedOrdinaryGearWorker(gear,key(154),key(155),key(156),workshop,explicit=True,budget=budget,playerdata=playerdata)
  book=CorrectedDropCreditBudget(drop,gear);request,payment,material,drop_key,receipt,review_key,offer=(key(i)for i in range(157,164));review=dict(scope=scope,resourceSha=RESOURCE,resourceSha1=RESOURCE_SHA1,dataSha=DATA,pilotSha=PILOT,basicVisualIndex=VISUAL,signatureIndex=INDEX,recipes=sorted(RULES),requestKeySha=h(request),paymentKeySha=h(payment),materialKeySha=h(material),dropKeySha=h(drop_key),receiptKeySha=h(receipt),offerKeySha=h(offer),review='explicit-historical-visual-paid-pilot-only',issued=now-10,expires=now+10000,packUuid='00000000-0000-0000-0000-00000000abcd',resourceUri='https://example.invalid/exact.zip',registryRevision=1,visualKeys={'resource':'e'*64,'registry':'f'*64,'title':'b'*64})
  review_raw=canonical(review);tag=mac(review_key,REVIEW+review_raw,'sha256')
  worker=CorrectedSignaturePrivateWorker(ordinary,(source/'stage33_signature_native_carriers.json').read_bytes(),receipt,workshop,budget,commercial,book,request,payment,material,drop_key,review_raw,tag,review_key,now,explicit=True,offer_key=offer)
  test.assertEqual(book.ledger(owner)[0],{});test.assertEqual(budget.available(owner,'frostpine_timber',1),0);test.assertEqual(budget.available(owner,'frostiron_brace',1),1)
  observed=canonical(dict(scope=scope,owner=owner,session=session,observed=now,profileSha='d'*64,profileRevision=1,specimen='00000000-0000-0000-0000-00000000abc1',family='F028',species='cobblemon:swinub',role='HUNTER',level=3,realm='Articuno',visualProfile=worker.visual_profile));seal=mac(request,OBS+observed,'sha256')
  with test.assertRaises(Refused):worker.preview(observed,b'x'*32,now)
  got=worker.preview(observed,seal,now);test.assertEqual(json.loads(got.raw)['offers'],[]);test.assertEqual(c.outstanding(owner),None)
  req=root/'signature-in';res=root/'signature-out';req.mkdir(mode=0o700);res.mkdir(mode=0o700);tk=key(164);transport=CorrectedSignaturePrivateTransport(worker,req,res,tk,explicit=True);name='00000000-0000-0000-0000-00000000abc2.SIG_OFFER.wire';nonce=name.split('.')[0];packet=enc(tk,dict(nonce=nonce,phase='SIG_OFFER',wire=wire(observed,seal)));publish(req,name,packet);test.assertEqual(transport.poll(now),[name]);reply=dec(tk,read(res,name));test.assertEqual(bytes.fromhex(reply['permit']['raw']),got.raw);test.assertEqual(transport.poll(now),[]);test.assertEqual(c.outstanding(owner),None)
  print('PASS actual paid starter/commercial/Workshop/MATERIAL + empty real selected DROP ledger -> separately signed native fixture observation, exact immutable signature mailbox, NO unfunded pilot issuance (detached)')
 finally:
  if gear:gear.close()
  if drop:drop.close()
  selected.close()
