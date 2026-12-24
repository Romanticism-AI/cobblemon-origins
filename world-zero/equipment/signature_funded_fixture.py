"""Detached state custody test only. Earn actual independent SQLite DROP
credits from five F028 or four F075 verified selected ordinary ingress/receipt
fixtures, then an actual separately funded native signature receipt. No native authenticated
gameplay, approved random key, actual active title issuance or visual approval."""
from pathlib import Path
from uuid import UUID
from hmac import digest as mac
from hashlib import sha256
import json,os,subprocess
from corrected_owner_fence import canonical,Refused,DOMAIN as FENCE
from selected_hunt_xp import GEN,ENG,TERM
from selected_ordinary_population import PREPARED,RESERVE,ABSENCE
from test_selected_guardian_journal import sign
from native_stage33_scheduler import canonical as native_canonical,digest
from corrected_drop_journal import SCHEMA as DROP_SCHEMA,parse_receipt as drop_receipt
from corrected_drop_transport import CorrectedDropTransport
from corrected_signature_private_worker import OBS,ACK,REQUEST
from corrected_signature_journal import parse_plan,parse_receipt,RULES
from corrected_ordinary_gear_transport import enc,dec,wire,publish,read
U=lambda n:str(UUID(int=n));N=lambda n:UUID(int=n).hex
def policy(family,variant="rare"):
 if variant not in ("rare","common"):raise AssertionError("exact detached variant")
 if family=='F028':return dict(family=family,species='cobblemon:swinub',realm='Articuno',level=3,milestone=0,count=5 if variant=='rare' else 12,common='origins:drop_shared_glacial_shard',rare='origins:drop_f028_scentstone_nodule',slots=['frostpine-hollow/bed-01','moraine-snowmelt-fan-swinub/bed-01'],reserve=4)
 if family=='F075':return dict(family=family,species='cobblemon:houndour',realm='Moltres',level=7,milestone=6,count=4 if variant=='rare' else 11,common='origins:drop_f075_dusk_soot',rare='origins:drop_f075_hollow_hornstone',slots=['embercrust-ravines-houndour/bed-01'],reserve=10)
 raise AssertionError('exact funded pilot only')
def choose_ephemeral_roll(book,scope,owner,family='F028',variant='rare'):
 r=policy(family,variant);samples=[dict(reason='NATIVE_PVW_DEFEAT',faced=True,sourceRawSha='a'*64,terminalSha='a'*64,family=family,species=r['species'],realm=r['realm'].lower(),battle=N(9000+i),pokemon=N(9100+i),actor=UUID(owner).hex)for i in range(r['count'])]
 for i in range(256,20000):
  k=i.to_bytes(32,'big');items=[book.roll(s,k,scope)for s in samples]
  if variant=='rare' and len(items[0])==2 and all(x==(r['common'],)for x in items[1:]):return k
  if variant=='common' and all(x==(r['common'],)for x in items):return k
 raise AssertionError('fixture deterministic rare/common key absent')
def moltres_milestones(j,actor,session,lead,now):
 from selected_guardian_journal import PERMIT,ADMISSION,PARTS,TERMINAL,RETURN,SOLO,GEOS,ROUTES,CATALOG_SHA,GEOMETRY_PROOF_SHA
 import math
 for i,site in enumerate(('cinderline','blackglass')):
  start=now+1;roster=[dict(actor=actor,session=session,lead=lead,realm='moltres',level=7,root='F075',species='cobblemon:houndour',className='Hunter',profileProofSha='5'*64)];seats=[[actor,session,lead]];p=dict(scope=j.scope,run=N(9700+i),site=site,mode='solo',nonce=N(9710+i),seats=seats,issued=start,expires=start+120);pr,pt=sign(PERMIT,p,j.keys['permit']);a=dict(scope=j.scope,run=p['run'],site=site,mode='solo',nonce=p['nonce'],roster=roster,observed=start,surveyProofSha='7'*64,nativeAuthProofSha='8'*64,currentPuzzleProofSha='9'*64);ar,at=sign(ADMISSION,a,j.keys['admission']);j.admit(pr,pt,ar,at,start);specimens=[[N(9720+i*2),N(9721+i*2)]]
  v=dict(scope=j.scope,run=p['run'],site=site,mode='solo',nonce=p['nonce'],permitSha=digest(pr),selection=SOLO,geometry=GEOS['solo'],specimens=specimens,prepared=start+1,observed=start+1);j.prepared(*sign(PARTS['prepared'],v,j.keys['spawn']),start+1);j.start_insertion(p['run'],start+2);b=dict(v,observed=start+2);j.bound(*sign(PARTS['bound'],b,j.keys['spawn']),start+2);j.start_battle(p['run'],start+3);t={k:b[k]for k in ('scope','run','site','mode','nonce','permitSha','selection','geometry','specimens')};t.update(battle=N(9740+i),seats=seats,spawned=start+2,started=start+3,ended=start+10,observed=start+10,faints=[1],modes=['attack'],changes=[['attack','first','guardian','tackle',1,20,0]]);raw,tag=sign(TERMINAL,t,j.keys['terminal']);j.terminal(raw,tag,start+10)
  common={k:t[k]for k in ('scope','run','site','seats')};common.update(terminalSha=digest(raw),terminalTick=t['observed']);marks=[t['observed']]
  for x,y in zip(ROUTES[site][1],ROUTES[site][1][1:]):marks.append(marks[-1]+max(1,math.ceil(max(math.hypot(x[0]-y[0],x[2]-y[2]),abs(x[1]-y[1]))/.8)))
  ret=dict(**common,role=1,qualificationSha=digest(raw),qualified=t['observed'],catalog=CATALOG_SHA,geometry=GEOMETRY_PROOF_SHA,marks=marks,samples=marks[-1]-marks[0]+1,traceSha=digest(f'fixture:{site}'.encode()),observed=marks[-1]);j.return_seat(*sign(RETURN,ret,j.keys['completion']),marks[-1]);now=marks[-1]+20
 return now
def verify_moltres_workshop_chain(test,root,workshop,owner,tool_serial):
 """Recreate the full actual paid Moltres Workshop history in the released
 native codec. The independent fixture primary SHA differs, every other
 canonical receipt field must equal the actual paid local row."""
 directory=Path(root)/'mol-native-workshop-chain';directory.mkdir()
 rows=workshop.db.execute("SELECT payload,raw FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)).fetchall();paths=[]
 for i,(payload,raw) in enumerate(rows):
  a=json.loads(payload);m=json.loads(raw);m.pop('nativeFileSha');doc=dict(marker=m,toolSerial=tool_serial,order=dict(projection=a['plan'],eligibility=a['eligibility'],gate=a['gate']));p=directory/f'{i:03}.json';p.write_bytes(canonical(doc));paths.append(str(p))
 result=subprocess.run(['java','-Xmx650m','-cp',os.environ['ORIGINS_SIGNATURE_MOVE_NATIVE_CP'],'origins.workshop.CorrectedMoltresWorkshopChainFixture',*paths],check=True,capture_output=True,text=True)
 actual=[json.loads(x.split('CORRECTED_MOLTRES_WORKSHOP_CHAIN_GOLDEN ',1)[1])for x in result.stdout.splitlines()if 'CORRECTED_MOLTRES_WORKSHOP_CHAIN_GOLDEN 'in x];test.assertEqual(len(actual),len(rows))
 for p,row in zip(paths,actual):
  m=json.loads(row['raw']);native=m.pop('nativeFileSha');test.assertEqual(len(native),64);test.assertEqual(m,json.loads(Path(p).read_bytes())['marker'])
 print(f'PASS {len(actual)} actual released native Moltres compressed Workshop progression + exact grade/input/output and all paid marker fields; final native XP {json.loads(actual[-1]["raw"])["nativeXpAfter"]} (detached)')
def run(test,root,c,worker,pop,ing,owner,session,scope,requests,responses,mailbox,now,*,family="F028",variant="rare"):
 rp=policy(family,variant);drop=worker.drop_credit.drop;ordinary=worker.ordinary;book=drop.book;source=Path(__file__).parent;args=json.loads(os.environ['ORIGINS_SIGNATURE_MOVE_NATIVE_ARGS']);cp=os.environ['ORIGINS_SIGNATURE_MOVE_NATIVE_CP']
 playerdata=ordinary.playerdata;file=playerdata/(owner+'.dat');actor=UUID(owner).hex;ses=UUID(session).hex;lead=N(999999);key192=bytes([192])*32;key193=bytes([193])*32
 bookpath=root/'funded-drop-book.json';bookpath.write_bytes(book.raw)
 class Host:
  plan=None
  def independently_reviewed_drop_book(self,s,p,b):return (s,p,b)==(scope,book.policy,book.sha)
  def independently_current_drop_quote(self,*a):return True
  def independently_native_drop_projection(self,g,q):return self.plan==g.raw
  def independently_authorized_drop_plan(self,g,claim):return self.plan==g.raw
  def independently_durable_drop_receipt(self,r,tag):return ordinary.independently_observed_primary(owner,r.native_file)
  def current_authenticated(self,p,t):return worker.current_authenticated(p,t) if p.lane=='SIGNATURE_CRAFT' else p.lane=='DROP'
  def exclusive_native_freeze(self,p,t):return worker.exclusive_native_freeze(p,t) if p.lane=='SIGNATURE_CRAFT' else p.lane=='DROP'
  def no_native_dispatch(self,p):return worker.no_native_dispatch(p) if p.lane=='SIGNATURE_CRAFT' else p.lane=='DROP'
  def independently_durable_lane_commit(self,s):
   if s.plan.lane=='SIGNATURE_CRAFT':return worker.independently_durable_lane_commit(s)
   r=drop.local_receipt(s.plan.nonce);return r is not None and (r.plan.owner_plan,r.receipt_sha,r.native_file,r.committed_tick)==(s.plan,s.receipt,s.native_file,s.settled_tick)
 host=Host();drop.host=host;old=c.host;c.host=host;transport=CorrectedDropTransport(drop,key192,key193,host,explicit=True)
 try:
  if family=='F075':now=moltres_milestones(pop.j,actor,ses,lead,now)
  slots=rp['slots'];gens={k:0 for k in slots};guard=pop.a['geometryRetentionSha'];ss=pop.j.scope
  for i in range(rp['count']):
   start=now+2000*i;slot=slots[i%len(slots)];gens[slot]+=1;generation=gens[slot];site=pop.sites[slot];ident=dict(scope=ss,slot=slot,generation=generation,entity=N(9200+i),pokemon=N(9100+i));regional=pop.j.milestone(actor,rp['realm'].lower(),start)['proofSha'];gate=dict(actor=actor,session=ses,characterLevel=rp['level'],regionalMilestoneLevel=rp['milestone'],profileProofSha='a'*64,authProofSha='b'*64,regionalProofSha=regional)
   prepared=dict(**ident,**{k:site[k]for k in ('species','family','realm','level','region','witness')},mode='ordinary-battle-v2',observed=start,dayTime=1000,retentionProofSha=guard,**gate);pr,pt=sign(PREPARED,prepared,pop.keys['prepared']);prepared_sha=pop.prepare(pr,pt,start);pop.start_insertion(slot,generation,prepared_sha,start+1)
   gen={k:prepared[k]for k in ('scope','slot','generation','entity','pokemon','species','family','realm','level','region','witness','mode','retentionProofSha')};gen.update(observed=start+2,insertionProofSha='c'*64);g,gt=sign(GEN,gen,pop.keys['generation']);pop.bound(g,gt,start+2)
   res=dict(**ident,**gate,lead=lead,observed=start+3,expires=start+40,generationSha=digest(g));r,rt=sign(RESERVE,res,pop.keys['reservation']);proof=pop.reserve(r,rt,start+3)
   seat=dict(**ident,actor=actor,session=ses,lead=lead,battle=N(9000+i));eng=dict(**seat,generationSha=digest(g),observed=start+4,authProofSha=gate['authProofSha'],regionalProofSha=regional,reservationProofSha=proof);e,et=sign(ENG,eng,pop.keys['engagement']);pop.engage(e,et,start+4)
   term=dict(**seat,generationSha=digest(g),engagementSha=digest(e),started=start+4,ended=start+6,observed=start+7,reason='NATIVE_PVW_DEFEAT',faintedAt=1,faced=True);t,tt=sign(TERM,term,ing.xp.keys['terminal']);terminal=ing.accept_retained(t,tt,start+7)
   claim=drop.stage(terminal,start+7);test.assertEqual(len(claim.items),2 if i==0 and variant=="rare" else 1);out=root/f'drop-funded-{i}';out.mkdir();head=c.db.execute('SELECT revision FROM owner_head WHERE owner=?',(owner,)).fetchone()[0];nonce=U(9300+i);observed=start+8;ds=dict(scope,owner=owner,session=session,nonce=nonce,revision=head+1,observed=observed,expires=observed+40);quote=transport.quote(terminal,session,nonce,observed,observed+40);request=out/'request.json';request.write_bytes(canonical(dict(scope=ds,claim=claim.body,quoteRaw=quote.raw.hex(),quoteTag=quote.tag.hex())));subprocess.run(['java','-Xmx550m','-cp',cp,'origins.wilddrops.CorrectedDropJournalWireFixture',str(bookpath),str(request),str(out)],check=True);host.plan=(out/'plan.json').read_bytes();p=transport.project(host.plan,(out/'projection-tag.bin').read_bytes(),observed);transport.reserve(nonce,observed);transport.start(nonce,observed+1);value=(out/'receipt.json').read_bytes();tag=mac(drop.key,(DROP_SCHEMA+'\0').encode()+value,'sha256');file.write_bytes((out/'player.dat').read_bytes());receipt=drop_receipt(value,tag,drop.key);transport.commit(value,tag);test.assertEqual(drop.settled_receipt(nonce),receipt)
   absence=dict(**ident,terminalSha=terminal,flushTick=start+15,observed=start+16,worldSnapshotSha='d'*64,entityScanSha='e'*64,nativeFlushSha='f'*64);pop.retire(*sign(ABSENCE,absence,pop.keys['absence']),start+16)
  credits,_=worker.drop_credit.ledger(owner);test.assertEqual(credits.get(rp['common']),rp['count']);test.assertEqual(credits.get(rp['rare'],0),1 if variant=='rare' else 0)
  if family=='F028':test.assertGreaterEqual(worker.budget.available(owner,'frostpine_timber',1),2);test.assertEqual(len(worker.commercial.paid_ingot(owner,1)),64)
  else:test.assertGreaterEqual(worker.budget.available(owner,'cistern_fitting',3),1);test.assertGreaterEqual(worker.budget.available(owner,'blackglass_rivet',3),1);test.assertGreaterEqual(worker.budget.available(owner,'cistern_fitting',1),1);test.assertGreaterEqual(worker.workshop.levels(owner)[1][0],7)
  at=now+2000*rp['count']-1000;profile=dict(scope=scope,owner=owner,session=session,observed=at,profileSha='a'*64,profileRevision=1,specimen=U(999999),family=family,species=rp['species'],role='HUNTER',level=rp['level'],realm=rp['realm'],visualProfile=worker.visual_profile);raw=canonical(profile);tag=mac(worker.request,OBS+raw,'sha256');frame=json.loads(worker.preview(raw,tag,at).raw);test.assertEqual(len(frame['offers']),1);offer=frame['offers'][0];test.assertIn('rare_substitution' if variant=='rare' else 'common_only',offer['recipe']);sc=dict(scope,owner=owner,session=session,nonce=offer['nonce'],revision=frame['ownerRevision']+1,observed=at,expires=at+40);native=root/'signature-funded-native';native.mkdir()
  request=native/'funded.json';request.write_bytes(canonical(dict(scope=sc,recipe=offer['recipe'],serial=offer['serial'],specimen=profile['specimen'],profileSha=profile['profileSha'],profileRevision=profile['profileRevision'],level=profile['level'],rank=offer['rank'],paidPractice=offer['paidPractice'],visualProfile=worker.visual_profile,requestKey=worker.request.hex(),receiptKey=worker.signature.key.hex(),paymentKey=worker.payment.hex(),reserveDefinition=rp['reserve'])))
  native_args=['java','-Xmx650m','-cp',cp,'origins.equipment.CorrectedSignatureFundedWireFixture',*args,str(request),str(native)];subprocess.run([*native_args,'project'],check=True)
  p_raw=(native/'request.raw').read_bytes();p_tag=(native/'request.tag').read_bytes();g=parse_plan(p_raw);p=g.owner_plan;reqname=p.nonce+'.SIG_REQUEST.wire';publish(requests,reqname,enc(mailbox.key,dict(nonce=p.nonce,phase='SIG_REQUEST',wire=wire(p_raw,p_tag))));test.assertEqual(mailbox.poll(at),[reqname]);initial=dec(mailbox.key,read(responses,reqname));permit=initial['permit'];ack=canonical(dict(nonce=p.nonce,observed=at+1,phase='FROZEN',permit=permit['raw'],permitTag=permit['tag']));akname=p.nonce+'.SIG_FROZEN.wire';publish(requests,akname,enc(mailbox.key,dict(nonce=p.nonce,phase='SIG_FROZEN',wire=wire(ack,mac(worker.request,ACK+ack,'sha256')))));test.assertEqual(mailbox.poll(at+1),[akname]);started=dec(mailbox.key,read(responses,akname));test.assertEqual(started['admission'],initial['admission']);(native/'payment.raw').write_bytes(bytes.fromhex(started['admission']['raw']));(native/'payment.tag').write_bytes(bytes.fromhex(started['admission']['tag']));subprocess.run([*native_args,'payment'],check=True)
  value=(native/'receipt.raw').read_bytes();vtag=(native/'receipt.tag').read_bytes();r=parse_receipt(value,vtag,worker.signature.key);receiptname=p.nonce+'.SIG_RECEIPT.wire';publish(requests,receiptname,enc(mailbox.key,dict(nonce=p.nonce,phase='SIG_RECEIPT',wire=wire(value,vtag))));file.write_bytes((native/'player.dat').read_bytes()+b'x');test.assertEqual(mailbox.poll(at+4),[]);test.assertIsNone(ordinary.j.settled_title(g.serial));file.write_bytes((native/'player.dat').read_bytes());test.assertEqual(mailbox.poll(at+4),[receiptname]);test.assertIsNotNone(ordinary.j.settled_title(g.serial));test.assertEqual(worker.signature.local_receipt(p.nonce),r)
  from corrected_gear_reconnect import sign_reconnect
  reconnect_key=bytes([174])*32;proof=sign_reconnect(ordinary.j,owner,session,r.committed_tick,p.revision,r.native_file,g.body['craft']['after'],p.intent,[dict(serial=g.serial,epoch=1,fingerprint=g.body['titleFingerprint'])],reconnect_key);(native/'reconnect.raw').write_bytes(proof.raw);(native/'reconnect.tag').write_bytes(proof.tag);(native/'reconnect-key.hex').write_text(reconnect_key.hex());subprocess.run([*native_args,'reconnect'],check=True)
  credits,_=worker.drop_credit.ledger(owner);test.assertEqual(credits.get(rp['common']),0);test.assertEqual(credits.get(rp['rare'],0),0)
  if family=='F028':
   test.assertEqual(worker.budget.available(owner,'frostpine_timber',1),0)
   with test.assertRaises(ValueError):worker.commercial.paid_ingot(owner,1)
  else:
   test.assertEqual(worker.budget.available(owner,'cistern_fitting',3),0);test.assertEqual(worker.budget.available(owner,'blackglass_rivet',3),0);test.assertGreaterEqual(worker.budget.available(owner,'cistern_fitting',1),1)
  print(f'PASS {family} {variant} independently earned actual material/commercial/Workshop plus {rp["count"]} exact selected ordinary native DROP receipts, actual signed native signature payment and primary receipt, conserved debit and no duplicate; detached actors/visual keys only')
 finally:c.host=old
