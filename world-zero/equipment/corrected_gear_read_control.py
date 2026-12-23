"""Independent settled ordinary gear custody frame from a signed actual native
UnifiedProfileSource observation. No caller-chosen titles, role stats or mutation.
A short future tick proof is conditional on the actual native profile remaining
identical; native verifies exact tick/session/profile and current inventory.
"""
from dataclasses import dataclass
from hashlib import sha256
from hmac import digest,compare_digest
import json
from corrected_owner_fence import canonical,uid,sh,tick,need
from corrected_gear_journal import CorrectedGearJournal,SLOTS,PHYSICAL
from corrected_gear_admission import PHYSICAL_DOMAIN,Signed
PROFILE='origins/corrected-equipment-actual-profile/1'
FRAME='origins/corrected-equipment-read-control/1'
ROLE='origins/corrected-woodland-equipped-role-proof/1'
POLICY='f55548b3494cac9aad87260cc36ed043546627facc92d316156c8ecc047f5941'
def h(x):return sha256(x).hexdigest()
def tag(key,domain,raw):return digest(key,(domain+'\0').encode('ascii')+raw,'sha256')
def wire(key,domain,obj):
 raw=canonical(obj);return dict(raw=raw.hex(),tag=tag(key,domain,raw).hex())
def key(v):return type(v)is bytes and len(v)==32 and any(v)
class CorrectedGearReadControl:
 def __init__(self,journal,boot,profile_key,frame_key,physical_key,role_key,policy_raw,*,explicit=False):
  need(explicit is True and type(journal)is CorrectedGearJournal and uid(boot)and boot not in (journal.common.world,journal.common.deployment),'explicit exact independent gear control epoch')
  keys=(profile_key,frame_key,physical_key,role_key);need(all(key(k)for k in keys)and len(set(keys))==4 and not set(keys)&{journal.key,journal.common._coordinator,*journal.common.keys.values()},'distinct profile/frame/custody/role keys');need(type(policy_raw)is bytes and h(policy_raw)==POLICY,'exact corrected gear role policy');policy=json.loads(policy_raw);self.roles={r['identity']:r for r in policy['rows']};need(len(self.roles)==126,'exact ordinary role policy');self.j=journal;self.boot=boot;self.pk,self.fk,self.phk,self.rk=keys;self.scope=dict(world=journal.common.world,deployment=journal.common.deployment,stage=journal.common.stage,geometry=journal.common.geometry,packset=journal.common.packset,runtime=journal.runtime)
  with journal.txn():
   journal.db.execute('CREATE TABLE IF NOT EXISTS corrected_gear_read_control_meta_v1(boot TEXT PRIMARY KEY,pins BLOB NOT NULL)');pins=canonical([h(k)for k in keys]);prior=journal.db.execute('SELECT pins FROM corrected_gear_read_control_meta_v1 WHERE boot=?',(boot,)).fetchone();need(prior is None or prior==(pins,),'changed gear control key custody')
   if prior is None:journal.db.execute('INSERT INTO corrected_gear_read_control_meta_v1 VALUES(?,?)',(boot,pins))
   journal.db.execute('CREATE TABLE IF NOT EXISTS corrected_gear_read_control_head_v1(boot TEXT NOT NULL,owner TEXT NOT NULL,sequence INTEGER NOT NULL,observed INTEGER NOT NULL,PRIMARY KEY(boot,owner))')
 def _profile(self,raw,seal):
  need(type(raw)is bytes and 1<=len(raw)<=4096 and type(seal)is bytes and len(seal)==32 and compare_digest(seal,tag(self.pk,PROFILE,raw)),'exact actual native gear profile signature')
  p=json.loads(raw);need(type(p)is dict and canonical(p)==raw and set(p)=={'schema','scope','boot','owner','session','observed','profileRevision','nativeProfileSha','scopeSha','role','level','xp','originOnly','phase'} and p['schema']==PROFILE and p['scope']==self.scope and p['boot']==self.boot and uid(p['owner']) and uid(p['session'])and len({p['owner'],p['session'],self.boot,self.j.common.world,self.j.common.deployment})==5,'exact gear native profile identity/scope')
  need(tick(p['observed'])and type(p['profileRevision'])is int and 1<=p['profileRevision']<=2**63-1 and sh(p['nativeProfileSha'])and sh(p['scopeSha'])and type(p['role'])is int and 1<=p['role']<=6 and type(p['level'])is int and 1<=p['level']<=10 and type(p['xp'])is int and p['xp']>=0 and type(p['originOnly'])is bool and p['phase']in ({'CLASS','MOUTH','FIELD','PAID'}if p['originOnly']else{'HUNT_XP','DUNGEON_REWARD','SCOPE_MIGRATION'}),'invalid actual native profile fields')
  return p
 def issue(self,profile_raw,profile_tag,now):
  p=self._profile(profile_raw,profile_tag);need(tick(now)and p['observed']<=now<=p['observed']+2 and now<=2**63-6,'short gear native profile window');j=self.j;c=j.common;owner=p['owner'];session=p['session'];end=now+5
  with j.txn():
   head=c.db.execute('SELECT revision,tick FROM owner_head WHERE owner=?',(owner,)).fetchone()or(0,0);need(head[1]<=now and c.outstanding(owner)is None and not c.death_held(owner),'no settled owner gear read while an operation is unresolved')
   # Complete receipt chain: local gear roster exactly equals common settled
   # owner operations. Unsupported visual or signature custody fails closed.
   local=j.db.execute("SELECT nonce,revision,serial,lane FROM corrected_gear_operation_v1 WHERE owner=? AND phase='committed' ORDER BY revision",(owner,)).fetchall();common=c.db.execute("SELECT nonce,revision,lane FROM owner_operation WHERE owner=? AND lane IN ('GEAR','GEAR_CRAFT','SIGNATURE_CRAFT') AND state='settled' ORDER BY revision",(owner,)).fetchall();need([(n,r,l)for n,r,_,l in local]==common,'missing or unsupported settled title source')
   latest={};issued={};receipts={}
   for nonce,revision,serial,lane in local:
    receipt=j.settled_receipt(nonce);need(receipt is not None and receipt.plan.owner_plan.revision==revision and receipt.plan.serial==serial and receipt.plan.owner_plan.lane==lane,'changed gear receipt chain');receipts[nonce]=receipt
    if lane=='GEAR_CRAFT':need(serial not in issued,'duplicate issued serial');issued[serial]=receipt
    else:need(serial in issued,'move has no title genesis');latest[serial]=receipt
   roster=j.db.execute('SELECT serial FROM corrected_gear_title_v1 WHERE owner=? ORDER BY serial',(owner,)).fetchall();need(roster==[(k,)for k in sorted(issued)]and len(roster)<=45,'complete settled ordinary title roster')
   actual_bind=j.db.execute('SELECT slot,serial FROM corrected_gear_binding_v1 WHERE owner=? ORDER BY slot',(owner,)).fetchall();expected_bind=sorted((r.plan.body['move']['slot'],s)for s,r in latest.items()if r.plan.body['move']['equip']);need(actual_bind==expected_bind and len(actual_bind)<=10,'complete settled equip binding roster')
   titles=[]
   for (serial,) in roster:
    row=j.settled_title(serial);need(row is not None and row[0]==owner and row[4]=='plain' and row[-1]==issued[serial].plan.owner_plan.nonce,'ordinary plain title exact genesis');_,item,epoch,fp,appearance,grade,kind,mask,tier,_=row;genesis=issued[serial];last=latest.get(serial);binding='NONE';equip='none';physical=-1
    if last is not None and last.plan.body['move']['equip']:
     m=last.plan.body['move'];binding=m['slot'];equip=last.receipt_sha;physical=m['selected']if binding=='WEAPON'else PHYSICAL.get(binding,-1);need(j.settled_binding(owner,binding)==(serial,epoch,fp,last.plan.owner_plan.nonce,last.plan.owner_plan.revision)and SLOTS[binding]==kind,'exact current native binding')
    policy=self.roles.get(item);need(policy is not None and policy['historicalMask']==mask and policy['slot']==kind,'exact role definition')
    physical_proofs=[];role_proofs=[]
    for t in range(now,end+1):
     physical_proofs.append(wire(self.phk,PHYSICAL_DOMAIN,dict(owner=owner,session=session,serial=serial,epoch=epoch,fingerprint=fp,stage=self.scope['stage'],geometry=self.scope['geometry'],packset=self.scope['packset'],world=self.scope['world'],deployment=self.scope['deployment'],tick=t,binding=binding,titleReceipt=genesis.receipt_sha,equipReceipt=equip)))
     if binding!='NONE' and p['level']>=policy['requiredLevel'] and policy['correctedEligibilityMask']&(1<<(p['role']-1)):
      role_proofs.append(wire(self.rk,ROLE,dict(owner=owner,session=session,instance=serial,item=item,slot=binding,epoch=epoch,grade=grade,role=p['role'],level=p['level'],profileRevision=p['profileRevision'],nativeProfileSha=p['nativeProfileSha'],observed=t,scopeSha=p['scopeSha'],fingerprint=fp,durableTitleReceipt=genesis.receipt_sha,durableEquipReceipt=equip,policySha=POLICY)))
    titles.append(dict(serial=serial,item=item,epoch=epoch,fingerprint=fp,appearance=appearance,grade=grade,kind=kind,binding=binding,physical=physical,titleReceipt=genesis.receipt_sha,equipReceipt=equip,physicalProofs=physical_proofs,roleProofs=role_proofs))
   old=j.db.execute('SELECT sequence,observed FROM corrected_gear_read_control_head_v1 WHERE boot=? AND owner=?',(self.boot,owner)).fetchone();sequence=1 if old is None else old[0]+1;need(old is None or old[1]<=p['observed'] and sequence<=2**63-1,'old native profile clock')
   need((c.db.execute('SELECT revision,tick FROM owner_head WHERE owner=?',(owner,)).fetchone()or(0,0))==head and c.outstanding(owner)is None,'owner head changed while signing gear frame')
   j.db.execute('INSERT INTO corrected_gear_read_control_head_v1 VALUES(?,?,?,?) ON CONFLICT(boot,owner) DO UPDATE SET sequence=excluded.sequence,observed=excluded.observed',(self.boot,owner,sequence,p['observed']))
   obj=dict(schema=FRAME,scope=self.scope,boot=self.boot,owner=owner,session=session,sequence=sequence,issued=now,expires=end,ownerRevision=head[0],profileObserved=p['observed'],nativeProfileSha=p['nativeProfileSha'],profileRevision=p['profileRevision'],scopeSha=p['scopeSha'],role=p['role'],level=p['level'],phase=p['phase'],originOnly=p['originOnly'],lastGearPlan=receipts[local[-1][0]].plan.owner_plan.intent if local else 'none',titles=titles)
   raw=canonical(obj);need(len(raw)<=512000,'bounded complete gear frame');return Signed(raw,tag(self.fk,FRAME,raw))
