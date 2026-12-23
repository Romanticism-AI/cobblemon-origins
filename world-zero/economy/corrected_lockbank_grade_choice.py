"""Separate OFF Lockbank paid issuer grade-choice review.
No silent Q1 policy replacement. A higher-grade quote requires explicit
player confirmation of exact immutable quote before any payment draft.
Actual earned material budget AND exact native stacks cap every grade.
"""
from dataclasses import dataclass,asdict,replace
from corrected_owner_fence import canonical,need,uid,sh
from corrected_lockbank_issuer import material_unit,KEYS,Request
from corrected_lockbank_paid import tool_text
from corrected_starter_harvest import Cell,inventory_digest
from stage33_cook_paid import fingerprint,h
from collections import Counter
DOMAIN='origins/corrected-lockbank-paid-pick-grade-choice/2'
@dataclass(frozen=True)
class Quote:
 request:Request;source:str;materialEvidence:str;inventorySha:str;issued:int;expires:int;debits:tuple;reserve:tuple;slot:int;higher:bool
 def fields(self):return dict(schema=DOMAIN,**asdict(self))
 def sha(self):return h(canonical(self.fields()))
def quote(source,q,cells,stock,evidence,expires):
 need(sh(source) and type(q)is Request and all(uid(x) for x in (q.owner,q.world,q.deployment,q.session,q.nonce,q.serial)) and len({q.owner,q.world,q.deployment,q.session,q.nonce,q.serial})==6 and all(map(sh,(q.profileSha,q.originPaidSha,q.discovery,q.stationSha,evidence))) and type(q.level)is int and 3<=q.level<=10 and type(q.tick)is int and 0<=q.tick<2**63-80 and type(expires)is int and q.tick<expires<=q.tick+80 and type(q.selected)is int and 0<=q.selected<=8,'exact separate grade-choice request')
 inv=inventory_digest(cells);free=[i for i,c in enumerate(cells[:36]) if c is None];need(free,'actual preexisting main output slot')
 physical=Counter();available={}
 for c in cells[:36]:
  if c is not None and c.key in KEYS and c.grade in (1,2,3) and c.digest==material_unit(c.key,c.grade):physical[c.key,c.grade]+=c.count
 for key in KEYS:
  for g in (1,2,3):
   earned=stock.get((key,g),0);need(type(earned)is int and earned>=0,'actual nonnegative per-grade earned custody')
   available[key,g]=min(earned,physical[key,g])
 need(sum(available[KEYS[0],g] for g in (1,2,3))>=2 and sum(available[KEYS[1],g] for g in (1,2,3))>=2,'exact two eligible fibers and two wraps, one wrap remains reserved')
 before=tuple(cells);remaining=list(cells);debits=[];totals=Counter()
 for key,cost in ((KEYS[0],2),(KEYS[1],1)):
  for g in (1,2,3):
   take=min(cost,available[key,g]);need(take>=0,'exact eligible grade')
   cost-=take;available[key,g]-=take
   for i,c in enumerate(remaining[:36]):
    if take and c is not None and (c.key,c.grade,c.digest)==(key,g,material_unit(key,g)):
     n=min(take,c.count);take-=n;totals[key,g]+=n;debits.append((i,key,g,n));remaining[i]=None if n==c.count else replace(c,count=c.count-n)
   need(take==0,'exact native stack selection')
   if cost==0:break
  need(cost==0,'independent earned grade payment unavailable')
 # Explicitly retain one actual eligible Wrap, prioritizing strongest
 # remaining repair part; this is a reserve check, not a debit.
 reserve_grade=next(g for g in (3,2,1) if available[KEYS[1],g]>0)
 return Quote(q,source,evidence,inv,q.tick,expires,tuple(debits),((KEYS[1],reserve_grade,1),),free[0],any(g>1 for _,_,g,_ in debits))
@dataclass(frozen=True)
class Confirm:
 owner:str;session:str;quoteSha:str;tick:int;explicitHigher:bool;grades:tuple
 def fields(self):return dict(schema=DOMAIN+'/confirm',**asdict(self))
def grades(q):
 c=Counter()
 for _,k,g,n in q.debits:c[k,g]+=n
 return tuple((k,g,n) for (k,g),n in sorted(c.items()))
def confirm(q,c,cells,stock,evidence,now):
 need(type(q)is Quote and type(c)is Confirm and (c.owner,c.session,c.quoteSha)==(q.request.owner,q.request.session,q.sha()) and type(now)is int and c.tick==now and q.issued<=now<=q.expires and type(c.explicitHigher)is bool and c.explicitHigher==q.higher and c.grades==grades(q),'explicit player accepted exact grade-cost quote, no higher auto-spend')
 need(quote(q.source,q.request,cells,stock,evidence,q.expires)==q,'unchanged native inventory, earned grade evidence and reserve required')
 next=list(cells)
 for i,k,g,n in q.debits:
  x=next[i];need(x is not None and (x.key,x.grade,x.digest)==(k,g,material_unit(k,g)) and x.count>=n,'exact native grade payment');next[i]=None if x.count==n else replace(x,count=x.count-n)
 next[q.slot]=Cell(fingerprint(tool_text(q.request.owner,q.request.serial,12)),1,None,None)
 return tuple(next)
def source_identity(legacy,discovery,lockbank):
 need(all(map(sh,(legacy,discovery,lockbank))),'explicit distinct old issuer, discovery and marker source pins')
 return h(canonical(dict(schema=DOMAIN,priorIssuer=legacy,discovery=discovery,lockbank=lockbank,inputs=((KEYS[0],2),(KEYS[1],1)),reserve=((KEYS[1],1),),gradeOrder=(1,2,3),higherGrade='explicit-exact-quote-confirmation',inventory='main-36',stock='minimum-native-and-earned-per-grade',uses=12)))

# Separate actual native worker quote authority. This is not a paid order;
# accepted quotes must later be revalidated inside the shared native writer.
from hmac import digest,compare_digest
from pathlib import Path
import sqlite3,os,json
NATIVE_QUOTE=DOMAIN+'/native-quote'
NATIVE_CONFIRM=DOMAIN+'/native-confirm'
ACK=DOMAIN+'/quote-ack'
class QuoteJournal:
 def __init__(self,path,issuer,key,reply_key,*,create=False):
  from corrected_lockbank_issuer import Journal
  need(type(issuer)is Journal and type(key)is bytes and len(key)==32 and any(key) and type(reply_key)is bytes and len(reply_key)==32 and any(reply_key) and key!=reply_key and key not in (issuer.key,issuer.discovery.key,*issuer.shared.keys.values(),issuer.shared._coordinator) and reply_key not in (issuer.key,issuer.discovery.key,*issuer.shared.keys.values(),issuer.shared._coordinator),'separate exact native quote and response keys')
  self.issuer=issuer;self.key=key;self.reply_key=reply_key;self.source=source_identity(issuer.source,issuer.discovery.book.identity,issuer.discovery.book.lockbank.identity);self.scope=dict(stage=issuer.shared.stage,geometry=issuer.shared.geometry,packset=issuer.shared.packset,world=issuer.shared.world,deployment=issuer.shared.deployment,runtime=issuer.discovery.scope[2])
  p=Path(path).absolute();need(not p.is_symlink(),'private quote journal')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private quote journal');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  identity=canonical(dict(source=self.source,scope=self.scope,key=h(key),reply=h(reply_key)))
  if create:self.db.execute('CREATE TABLE meta(identity BLOB)');self.db.execute('INSERT INTO meta VALUES(?)',(identity,));self.db.execute('CREATE TABLE quotes(nonce PRIMARY KEY,owner TEXT,boot TEXT,quoteSha TEXT UNIQUE,quote BLOB,phase TEXT,requestRaw BLOB,requestTag BLOB,confirmRaw BLOB,confirmTag BLOB)')
  need(self.db.execute('SELECT identity FROM meta').fetchall()==[(identity,)],'no automatic paid grade quote policy repin')
 def close(self):self.db.close()
 def _event(self,raw,tag,domain,boot,tick):
  need(type(raw)is bytes and 1<=len(raw)<=24000 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.key,(domain+'\0').encode()+raw,'sha256')),'independently signed exact native quote event')
  d=json.loads(raw);need(canonical(d)==raw and d.get('schema')==domain and d.get('scope')==self.scope and d.get('boot')==boot and uid(boot) and type(d.get('observed'))is int and d['observed']<=tick<=d['observed']+20,'exact current native quote source/clock')
  return d
 def _quote(self,raw):
  d=json.loads(raw);need(d.pop('schema')==DOMAIN,'exact quote domain');d['request']=Request(**d['request']);d['debits']=tuple(tuple(x) for x in d['debits']);d['reserve']=tuple(tuple(x) for x in d['reserve']);q=Quote(**d);need(q.source==self.source and canonical(q.fields())==raw,'exact retained immutable quote');return q
 def _cells(self,d):return tuple(None if x is None else Cell(**x) for x in d)
 def _reply(self,q,boot,phase,now):
  b=canonical(dict(schema=ACK,scope=self.scope,source=self.source,boot=boot,owner=q.request.owner,session=q.request.session,nonce=q.request.nonce,quote=q.fields(),quoteSha=q.sha(),grades=grades(q),phase=phase,observed=now));return b,digest(self.reply_key,(ACK+'\0').encode()+b,'sha256')
 def ingest_quote(self,raw,tag,boot,now):
  d=self._event(raw,tag,NATIVE_QUOTE,boot,now);need(set(d)=={'schema','scope','boot','observed','request','cells'} ,'exact native quote request fields')
  req=Request(**d['request']);need(req.tick==d['observed'] and (req.world,req.deployment)==(self.scope['world'],self.scope['deployment']) and self.issuer.discovery.receipt(req.owner)==req.discovery and self.issuer.material.lockbank_issuer is self.issuer and self.issuer.shared.outstanding(req.owner) is None and not self.issuer.released(req.owner),'actual paid-native court, earned survey and no previous issuer')
  cells=self._cells(d['cells']);stock,evidence=self.issuer.material.ledger(req.owner);q=quote(self.source,req,cells,stock,evidence,req.tick+60)
  self.db.execute('BEGIN IMMEDIATE')
  try:
   prior=self.db.execute('SELECT quote,phase,requestRaw,requestTag FROM quotes WHERE nonce=?',(req.nonce,)).fetchone()
   if prior is not None:need(prior[2:]==(raw,tag) and prior[0]==canonical(q.fields()) and prior[1]=='QUOTED','changed previous quote')
   else:
    active=self.db.execute("SELECT quote FROM quotes WHERE owner=? AND phase IN ('QUOTED','CONFIRMED')",(req.owner,)).fetchall()
    for current, in active:need(self._quote(current).expires<now,'one pending exact paid tool quote per owner')
    self.db.execute("UPDATE quotes SET phase='EXPIRED' WHERE owner=? AND phase IN ('QUOTED','CONFIRMED')",(req.owner,));self.db.execute("INSERT INTO quotes VALUES(?,?,?,?,?,'QUOTED',?,?,NULL,NULL)",(req.nonce,req.owner,boot,q.sha(),canonical(q.fields()),raw,tag))
   self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
  return self._reply(q,boot,'QUOTED',now)
 def ingest_confirm(self,raw,tag,boot,now):
  d=self._event(raw,tag,NATIVE_CONFIRM,boot,now);need(set(d)=={'schema','scope','boot','observed','confirm','cells'} ,'exact native consent event fields');v=dict(d['confirm']);v['grades']=tuple(tuple(x) for x in v['grades']);c=Confirm(**v)
  row=self.db.execute('SELECT quote,phase,boot,confirmRaw,confirmTag FROM quotes WHERE quoteSha=? AND owner=?',(c.quoteSha,c.owner)).fetchone();need(row is not None and row[2]==boot and row[1] in ('QUOTED','CONFIRMED'),'exact pending quote for this boot and native owner')
  q=self._quote(row[0]);need(c.tick==d['observed'] and self.issuer.discovery.receipt(c.owner)==q.request.discovery and self.issuer.shared.outstanding(c.owner) is None and not self.issuer.released(c.owner),'same actual issuer source still unspent')
  stock,evidence=self.issuer.material.ledger(c.owner);cells=self._cells(d['cells']);after=confirm(q,c,cells,stock,evidence,c.tick)
  self.db.execute('BEGIN IMMEDIATE')
  try:
   if row[1]=='QUOTED':self.db.execute("UPDATE quotes SET phase='CONFIRMED',confirmRaw=?,confirmTag=? WHERE quoteSha=? AND phase='QUOTED'",(raw,tag,c.quoteSha))
   else:need(row[3:]==(raw,tag),'no changed or duplicate native consent')
   self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
  return self._reply(q,boot,'CONFIRMED',now),after

 def retained_confirmed(self,owner,quote_sha,native_cells,now):
  need(uid(owner) and sh(quote_sha),'exact actual owner quote receipt')
  row=self.db.execute("SELECT quote,boot,requestRaw,requestTag,confirmRaw,confirmTag FROM quotes WHERE owner=? AND quoteSha=? AND phase='CONFIRMED'",(owner,quote_sha)).fetchone();need(row is not None,'independently confirmed original paid tool quote')
  q=self._quote(row[0]);original=self._event(row[2],row[3],NATIVE_QUOTE,row[1],q.issued);need(Request(**original['request'])==q.request and inventory_digest(self._cells(original['cells']))==q.inventorySha,'exact retained native quote origin')
  d=self._event(row[4],row[5],NATIVE_CONFIRM,row[1],now);v=dict(d['confirm']);v['grades']=tuple(tuple(x) for x in v['grades']);c=Confirm(**v);need(q.sha()==quote_sha and c.owner==owner and self._cells(d['cells'])==native_cells,'exact current inventory matching original player consent')
  stock,evidence=self.issuer.material.ledger(owner);after=confirm(q,c,native_cells,stock,evidence,c.tick)
  return q,c,after,h(row[4])
