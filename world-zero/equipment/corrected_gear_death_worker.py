"""Actual offthread native death prior/hold/replacement join. Same common
SQLite death barrier and title ledger. No generic death recovery or mint.
"""
from dataclasses import dataclass
from hmac import digest,compare_digest
from hashlib import sha256
import json
from corrected_owner_fence import canonical,need,uid,sh,tick
from corrected_gear_reconnect import sign_reconnect
from corrected_gear_death_journal import CorrectedGearDeathJournal
from corrected_ordinary_gear_worker import CorrectedOrdinaryGearWorker
PRIOR=b'origins/corrected-gear-death-prior-worker/1\0'

class CorrectedGearDeathWorker:
 def __init__(self,ordinary,reconnect_key,death_key,prior_key,*,explicit=False):
  need(explicit is True and type(ordinary)is CorrectedOrdinaryGearWorker and ordinary.playerdata is not None,'exact actual ordinary primary authority')
  keys=(reconnect_key,death_key,prior_key);need(all(type(k)is bytes and len(k)==32 and any(k)for k in keys)and len(set(keys))==3 and not set(keys)&{ordinary.request,ordinary.title,ordinary.rank,ordinary.j.key,ordinary.c._coordinator,*ordinary.c.keys.values()},'independent death/reconnect/prior custody')
  self.ordinary=ordinary;self.common=ordinary.c;self.gear=ordinary.j;self.reconnect=reconnect_key;self.death_key=death_key;self.prior_key=prior_key;self.j=CorrectedGearDeathJournal(self.common,self.gear,reconnect_key,death_key,self)
  with self.common.txn():
   self.common.db.execute('CREATE TABLE IF NOT EXISTS ordinary_gear_death_prior_v1(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,observation BLOB NOT NULL,tag BLOB NOT NULL,proof BLOB NOT NULL,proof_tag BLOB NOT NULL)')
 def observe_prior(self,nonce,o,now):
  need(uid(nonce) and type(o)is dict and set(o)=={'owner','session','observed','revision','file','inventory','lastPlan','titles','nativeDead'} and o['nativeDead'] is True and tick(o['observed'])and tick(now)and o['observed']<=now<=o['observed']+120,'actual detached native death observation and saved clock')
  need(self.ordinary.independently_observed_primary(o['owner'],o['file']) and self.common.outstanding(o['owner']) is None and not self.common.death_held(o['owner']),'actual dead pre-drop primary or owner barrier unavailable')
  proof=sign_reconnect(self.gear,o['owner'],o['session'],o['observed'],o['revision'],o['file'],o['inventory'],o['lastPlan'],o['titles'],self.reconnect)
  raw=canonical(dict(nonce=nonce,observation=o));seal=digest(self.prior_key,PRIOR+raw,'sha256')
  with self.common.txn():
   old=self.common.db.execute('SELECT owner,observation,tag,proof,proof_tag FROM ordinary_gear_death_prior_v1 WHERE nonce=?',(nonce,)).fetchone();row=(o['owner'],raw,seal,proof.raw,proof.tag);need(old is None or old==row,'changed actual death prior')
   if old is None:self.common.db.execute('INSERT INTO ordinary_gear_death_prior_v1 VALUES(?,?,?,?,?,?)',(nonce,*row))
  return proof
 def _prior(self,nonce):
  row=self.common.db.execute('SELECT owner,observation,tag,proof,proof_tag FROM ordinary_gear_death_prior_v1 WHERE nonce=?',(nonce,)).fetchone();need(row is not None and compare_digest(row[2],digest(self.prior_key,PRIOR+row[1],'sha256')),'missing exact signed prior record');v=json.loads(row[1]);need(canonical(v)==row[1] and v['nonce']==nonce and v['observation']['owner']==row[0] and compare_digest(row[4],digest(self.reconnect,b'origins/corrected-woodland-gear-reconnect/1\0'+row[3],'sha256')),'changed exact death prior proof');return v['observation'],row[3]
 def independently_authenticated_death_start(self,hold):
  try:
   o,proof=self._prior(hold.nonce);p=hold.body;return o['nativeDead'] is True and (o['owner'],o['session'],o['revision'],o['observed'],o['file'],o['inventory'])==(p['owner'],p['session'],p['revision'],p['observed'],p['priorFileSha'],p['beforeInventorySha']) and proof==canonical(p['scope']) and self.ordinary.independently_observed_primary(p['owner'],p['priorFileSha'])
  except (ValueError,TypeError,KeyError):return False
 def independently_durable_death_replacement(self,hold,receipt):
  try:
   p=hold.body;r=receipt.body;return self.j.durable(hold.nonce,hold.owner,p['session'],p['revision']) and self.ordinary.independently_observed_primary(hold.owner,r['replacementFileSha'])
  except (ValueError,TypeError,KeyError):return False
 def begin(self,raw,tag):
  hold=self.j.parse_hold(raw,tag);old=self.j.checked_row(hold.nonce)
  if old is not None:
   need(old[0]==hold and old[1][4]=='held' and self.j.durable(hold.nonce,hold.owner,hold.body['session'],hold.body['revision']),'exact still-held death ACK only');return hold
  return self.j.begin(raw,tag)
 def commit(self,raw,tag):return self.j.commit(raw,tag)
 def quarantine(self,owner,nonce):
  need(uid(owner) and uid(nonce),'exact death quarantine')
  old=self.j.checked_row(nonce)
  if old is None:return False
  return self.j.quarantine(nonce,owner)
