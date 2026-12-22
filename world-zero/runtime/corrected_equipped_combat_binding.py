"""Read-only signed corrected equipped role/title authority.
Requires independently authenticated current profile and actual stack fingerprint,
local title/equip receipts AND common corrected settled receipts. Never widens
old title bits or accepts historical Stage33 ledger.
"""
from pathlib import Path
from hashlib import sha256
from hmac import digest
from uuid import UUID
import json
from corrected_owner_fence import CorrectedOwnerFenceJournal,WOODLAND,GEOMETRY,PACKSET,canonical,need,uid,sh,tick
DOMAIN=b'origins/corrected-woodland-equipped-role-proof/1\0'
POLICY='f55548b3494cac9aad87260cc36ed043546627facc92d316156c8ecc047f5941'
FIELDS={'deployment','world','archive','stage','packset','policy','geometryBasis','pairSelection','soloSelection'}
SLOTS={'HEAD':'head','CHEST':'chest','LEGS':'legs','FEET':'feet','NECKLACE':'necklace','RING_1':'ring','RING_2':'ring','RELIC':'relic','WEAPON':'weapon','SHIELD':'shield'}
def h(raw):return sha256(raw).hexdigest()
class CorrectedEquippedCombatAuthority:
 def __init__(self,journal,policy:Path,role_key:bytes,host):
  from corrected_gear_journal import CorrectedGearJournal
  need(type(journal) is CorrectedGearJournal and type(journal.common) is CorrectedOwnerFenceJournal and journal.common.stage==WOODLAND and journal.common.geometry==GEOMETRY[WOODLAND] and journal.common.packset==PACKSET,'exact corrected Woodland gear ledger')
  need(type(role_key) is bytes and len(role_key)==32 and any(role_key) and role_key!=journal.key and role_key!=journal.common._coordinator and role_key not in journal.common.keys.values() and host is not None,'independent corrected role binding key')
  raw=policy.read_bytes();need(h(raw)==POLICY,'exact corrected gear role index');p=json.loads(raw)
  need(p['stage']==WOODLAND and p['geometry']==GEOMETRY[WOODLAND] and p['packset']==PACKSET and p['oldTitleEligibleForGuardian'] is False,'wrong explicit corrected role policy')
  self.journal=journal;self.common=journal.common;self.policy={r['identity']:r for r in p['rows']};self.key=role_key;self.host=host
 def sign(self,profile,owner,session,slot,serial,fingerprint,now):
  need(uid(owner) and uid(session) and uid(serial) and len({owner,session,serial})==3 and slot in SLOTS and sh(fingerprint) and tick(now),'invalid corrected equipped role witness')
  need(type(profile) is dict and profile.get('actor')==UUID(owner).hex and profile.get('session')==UUID(session).hex and profile.get('observed')==now and sh(profile.get('nativeProfileSha')) and tick(profile.get('profileRevision')),'exact current profile witness')
  scope=profile.get('scope');need(type(scope) is dict and set(scope)==FIELDS and scope['stage']==WOODLAND and scope['archive']==GEOMETRY[WOODLAND] and scope['packset']==PACKSET and scope['world']==UUID(self.common.world).hex and scope['deployment']==UUID(self.common.deployment).hex and all(sh(scope[k]) for k in ('policy','geometryBasis','pairSelection','soloSelection')),'wrong corrected profile scope')
  need(profile.get('phase') in ('CLASS','MOUTH','FIELD','PAID','HUNT_XP','DUNGEON_REWARD','SCOPE_MIGRATION'),'wrong corrected profile phase')
  role,level=profile.get('role'),profile.get('characterLevel');need(type(role) is int and 1<=role<=6 and type(level) is int and 1<=level<=10,'wrong native class/level')
  need(self.host.independently_verified_current_corrected_profile(profile,now) is True,'no independent native account/profile proof')
  need(self.common.outstanding(owner) is None,'owner mutation unresolved')
  title=self.journal.settled_title(serial);binding=self.journal.settled_binding(owner,slot)
  need(title is not None and binding is not None,'missing independently settled corrected title/equip')
  who,item,epoch,fp,appearance,grade,kind,mask,tier,issued_nonce=title
  need(who==owner and fp==fingerprint and appearance in ('plain','complete_visual') and kind==SLOTS[slot] and binding[:3]==(serial,epoch,fingerprint),'exact current corrected title/equip changed')
  p=self.policy.get(item);need(p is not None and p['slot']==kind and p['historicalMask']==mask and p['requiredLevel']==1+(tier-1)*3 and p['requiredLevel']<=level and p['correctedEligibilityMask']&(1<<(role-1)),'corrected role not eligible')
  # Role six is explicit corrected-only eligibility; old title cannot reach these APIs.
  if role==6:need(p['guardianFreshOnly'] is True,'guardian corrected role held')
  craft=self.journal.settled_receipt(issued_nonce);equip=self.journal.settled_receipt(binding[3])
  need(craft is not None and equip is not None and sh(craft.receipt_sha) and sh(equip.receipt_sha),'missing exact common settled craft/equip receipt')
  need(self.host.independently_verified_current_corrected_equipment(owner,session,slot,serial,epoch,fingerprint,now) is True,'actual equipped native slot not independently observed')
  # Double read the actual native authority and durable journals. Any writer
  # entering the owner fence between reads invalidates this proof, not a retry.
  need(self.common.outstanding(owner) is None and self.journal.settled_title(serial)==title and self.journal.settled_binding(owner,slot)==binding and self.host.independently_verified_current_corrected_profile(profile,now) is True and self.host.independently_verified_current_corrected_equipment(owner,session,slot,serial,epoch,fingerprint,now) is True,'current corrected equip/profile changed')
  payload={'owner':owner,'session':session,'instance':serial,'item':item,'slot':slot,'epoch':epoch,'grade':grade,'role':role,'level':level,'profileRevision':profile['profileRevision'],'nativeProfileSha':profile['nativeProfileSha'],'observed':now,'scopeSha':h(canonical(scope)),'fingerprint':fingerprint,'durableTitleReceipt':craft.receipt_sha,'durableEquipReceipt':equip.receipt_sha,'policySha':POLICY}
  raw=canonical(payload);return payload,digest(self.key,DOMAIN+raw,'sha256')
