"""Independent settled signature slot/selected root read, never a gameplay write.
Requires actual native signed affinity plus released exact title genesis and move.
Caller must use independently provisioned signature binding HMAC key."""
from hmac import digest
from corrected_owner_fence import canonical,need,tick,sh
from corrected_signature_journal import APPEARANCE,RULES
from corrected_signature_private_worker import CorrectedSignaturePrivateWorker,auth,OBS
from corrected_gear_admission import Signed
DOMAIN=b'origins/corrected-woodland-equipped-signature/1\0'
def sign_binding(worker,raw,tag,key,slot,serial,now):
 need(type(worker)is CorrectedSignaturePrivateWorker and type(key)is bytes and len(key)==32 and any(key)and key not in {worker.request,worker.payment,worker.offer_key,worker.material,worker.drop_key,worker.signature.key,worker.ordinary.j.key,worker.c._coordinator,*worker.c.keys.values()},'independent exact signature binding key')
 o=auth(worker.request,OBS,raw,tag);need(set(o)=={'scope','owner','session','observed','profileSha','profileRevision','specimen','family','species','role','level','realm','visualProfile'} and o['scope']==worker.review['scope']and o['visualProfile']==worker.visual_profile and tick(now)and tick(o['observed'])and o['observed']<=now<=o['observed']+8 and worker.review['issued']<=o['observed']<=now<=worker.review['expires'],'actual bounded signature affinity observation')
 owner=o['owner'];journal=worker.ordinary.j;common=worker.c
 with journal.txn():
  need(common.outstanding(owner)is None and not common.death_held(owner),'no equipped signature proof while unresolved')
  title=journal.settled_title(serial);bind=journal.settled_binding(owner,slot);need(title is not None and bind is not None and title[0]==owner and bind[:3]==(serial,title[2],title[3]) and title[4]==APPEARANCE and title[7]==4,'actual complete settled signature slot custody')
  genesis=journal.settled_receipt(title[-1]);move=journal.settled_receipt(bind[3]);need(genesis is not None and move is not None and genesis.plan.body['loadedVisualProfile']==worker.visual_profile==move.plan.body['loadedVisualProfile'] and move.plan.owner_plan.lane=='GEAR' and move.plan.body['move']['equip'] is True and move.plan.body['move']['slot']==slot and move.plan.serial==serial and move.plan.title_fingerprint==title[3],'exact settled signature title/move')
  r=RULES.get(genesis.plan.body['craft']['recipe']);need(r is not None and (r.item,r.grade,r.slot)==(title[1],title[5],title[6])and (r.family,r.species,r.realm)==(o['family'],o['species'],o['realm'])and o['role']=='HUNTER'and type(o['level'])is int and r.level<=o['level']<=10 and ((slot=='FEET'and r.family=='F028')or(slot=='RELIC'and r.family=='F075')),'actual selected matching signature affinity')
  need(sh(o['profileSha']) and type(o['profileRevision'])is int and o['profileRevision']>=1 and common.outstanding(owner)is None and journal.settled_title(serial)==title and journal.settled_binding(owner,slot)==bind,'same paid signature source')
  body=dict(owner=owner,session=o['session'],serial=serial,specimen=o['specimen'],item=r.item,family=r.family,species=r.species,slot=slot,grade=r.grade,epoch=title[2],profileSha=o['profileSha'],profileRevision=o['profileRevision'],observed=now,fingerprint=title[3],titleReceipt=genesis.receipt_sha,equipReceipt=move.receipt_sha,**o['scope'])
  out=canonical(body);return Signed(out,digest(key,DOMAIN+out,'sha256'))
