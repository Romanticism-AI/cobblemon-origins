"""OFF v2 exact grade-confirmed paid issuer. Separate old Q1 source preserved."""
from corrected_lockbank_grade_choice import *
from corrected_owner_fence import Plan,Settlement
from final_gather_xp_journal import stable
WIRE=DOMAIN+'/native-paid'
@dataclass(frozen=True)
class Order:
 quote:Quote;confirm:Confirm;consentSha:str;before:tuple;after:tuple
def intent(source,t):return h(canonical(dict(schema=WIRE,source=source,order=asdict(t))))
def projection(q,c,before):
 need(type(q)is Quote and type(c)is Confirm and c.quoteSha==q.sha() and c.grades==grades(q) and c.explicitHigher==q.higher and inventory_digest(before)==q.inventorySha and before[q.slot] is None and 0<=q.slot<36,'exact independently accepted grade quote')
 after=list(before)
 for i,k,g,n in q.debits:
  v=after[i];need(v is not None and (v.key,v.grade,v.digest)==(k,g,material_unit(k,g)) and 1<=n<=v.count,'exact native debit slots');after[i]=None if n==v.count else replace(v,count=v.count-n)
 after[q.slot]=Cell(fingerprint(tool_text(q.request.owner,q.request.serial,12)),1,None,None);return tuple(after)
def fields(source,t,p,tick):
 q=t.quote.request;c=t.confirm
 need(type(t)is Order and type(p)is Plan and p.valid() and p.lane=='TOOL_ISSUE' and (p.owner,p.world,p.deployment,p.session,p.nonce,p.observed,p.intent)==(q.owner,q.world,q.deployment,q.session,q.nonce,c.tick,intent(source,t)) and sh(t.consentSha) and type(tick)is int and c.tick<=tick<=min(c.tick+40,t.quote.expires) and t.after==projection(t.quote,c,t.before),'exact separate v2 paid issuer order, confirmed quote and actual common freeze')
 return dict(schema=WIRE,source=source,plan=p.body(),quoteSha=t.quote.sha(),consentSha=t.consentSha,serial=q.serial,selected=q.selected,slot=t.quote.slot,level=q.level,discovery=q.discovery,profileSha=q.profileSha,originPaidSha=q.originPaidSha,stationSha=q.stationSha,materialEvidence=t.quote.materialEvidence,explicitHigher=c.explicitHigher,grades=c.grades,debits=t.quote.debits,reserve=t.quote.reserve,beforeSha=inventory_digest(t.before),afterSha=inventory_digest(t.after),uses=12,tick=tick,quoteExpires=t.quote.expires)
class Journal:
 def __init__(self,path,quotes,key,*,create=False):
  need(type(quotes)is QuoteJournal and type(key)is bytes and len(key)==32 and any(key) and key not in (quotes.key,quotes.reply_key,quotes.issuer.key,quotes.issuer.discovery.key,*quotes.issuer.shared.keys.values(),quotes.issuer.shared._coordinator),'distinct v2 native paid receipt source')
  self.quotes=quotes;self.material=quotes.issuer.material;self.shared=quotes.issuer.shared;self.key=key;self.source=h(canonical(dict(schema=WIRE,quote=quotes.source,legacy=quotes.issuer.source,stage=quotes.scope["stage"],geometry=quotes.scope["geometry"],packset=quotes.scope["packset"])))
  p=Path(path).absolute();need(not p.is_symlink(),'private separate paid issuer source')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private v2 paid issuer');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  identity=canonical(dict(source=self.source,scope=quotes.scope,keyPin=h(key)))
  if create:self.db.execute('CREATE TABLE meta(identity BLOB)');self.db.execute('INSERT INTO meta VALUES(?)',(identity,));self.db.execute('CREATE TABLE orders(owner PRIMARY KEY,nonce UNIQUE,serial UNIQUE,quoteSha UNIQUE,plan BLOB,orderRaw BLOB,phase,started,saved,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)')
  need(self.db.execute('SELECT identity FROM meta').fetchall()==[(identity,)],'no source migration/repin')
 def close(self):self.db.close()
 def tx(self):return __import__('contextlib').contextmanager(self._tx)()
 def _tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def preview(self,host,owner,quote_sha,now):
  need(self.material.lockbank_grade_issuer is self and self.quotes.issuer.db.execute("SELECT 1 FROM orders WHERE owner=?",(owner,)).fetchone() is None,'sole distinct v2 issuer authority, no old paid pick alias')
  cells=stable(host.exact_grade_issuer_inventory,owner);q,c,after,consent=self.quotes.retained_confirmed(owner,quote_sha,cells,now)
  need(stable(host.exact_grade_issuer_gate,q,c,self.source) is True,'actual authenticated native Zapdos court and exact accepted grade quote')
  return Order(q,c,consent,cells,after)
 def prepare(self,host,owner,quote_sha,p):
  t=self.preview(host,owner,quote_sha,p.observed);fields(self.source,t,p,p.observed);need((p.stage,p.geometry,p.packset)==(self.shared.stage,self.shared.geometry,self.shared.packset) and self.shared.outstanding(owner) is None,'fresh exact owner fence')
  q=t.quote.request
  with self.tx():
   need(self.db.execute('SELECT 1 FROM orders WHERE owner=? OR nonce=? OR serial=? OR quoteSha=?',(owner,q.nonce,q.serial,quote_sha)).fetchone() is None,'single lifetime paid pick, no duplicate quote')
   self.db.execute("INSERT INTO orders VALUES(?,?,?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL,NULL,NULL)",(owner,q.nonce,q.serial,quote_sha,canonical(p.body()),canonical(asdict(t))))
  return t
 def row(self,p):
  r=self.db.execute('SELECT phase,plan,orderRaw,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(p.nonce,)).fetchone();need(r is not None and r[1]==canonical(p.body()),'exact immutable accepted paid quote')
  d=json.loads(r[2]);q=self.quotes._quote(canonical(dict(schema=DOMAIN,**d['quote'])));v=dict(d['confirm']);v['grades']=tuple(tuple(x) for x in v['grades']);c=Confirm(**v);before=tuple(None if x is None else Cell(**x) for x in d['before']);t=Order(q,c,d['consentSha'],before,projection(q,c,before));need(canonical(asdict(t))==r[2],'changed exact paid grade projection');fields(self.source,t,p,c.tick);return r,t
 def start(self,host,p):
  r,t=self.row(p);held=self.shared.outstanding(p.owner);need(r[0]=='PREPARED' and held is not None and held[:2]==(p,'started') and self.preview(host,p.owner,t.quote.sha(),held[2])==t and stable(host.exact_grade_issuer_frozen,t,p) is True,'exact native started accepted grade purchase')
  with self.tx():need(self.row(p)==(r,t),'changed paid grade order');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],p.nonce))
  return t
 def verify(self,p,t,tick,raw,tag):
  need(type(raw)is bytes and 1<=len(raw)<=8192 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.key,(WIRE+'\0').encode()+raw,'sha256')),'actual independent same-file graded paid issuer');d=json.loads(raw);file=d.pop('nativeFileSha');need(sh(file) and canonical(dict(d,nativeFileSha=file))==raw and canonical(d)==canonical(fields(self.source,t,p,tick)),'exact v2 paid native receipt');return Settlement(p,h(raw),file,tick)
 def recover(self,host,p):
  r,t=self.row(p);held=self.shared.outstanding(p.owner);need(r[0]=='STARTED' and held is not None and held[:2]==(p,'started') and held[2]==r[3],'exact native started graded paid writer')
  tick=stable(host.exact_grade_issuer_saved_tick,t);raw,tag=stable(host.exact_grade_issuer_saved_wire,t);v=self.verify(p,t,tick,raw,tag);need(r[3]<=tick<=r[3]+40 and stable(host.exact_grade_issuer_inventory,p.owner)==t.after and stable(host.exact_grade_issuer_same_file,t,p,v.native_file) is True,'one actual paid tier1 pick and exact grade debit same player file')
  with self.tx():need(self.row(p)==(r,t),'changed grade paid receipt');self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,raw,tag,v.native_file,v.receipt,p.nonce))
  return v
 def durable(self,p):
  r,t=self.row(p);need(r[0]=='COMMITTED','exact native committed grade issuer');v=self.verify(p,t,r[4],r[5],r[6]);need((v.native_file,v.receipt)==r[7:9] and r[3]<=r[4]<=r[3]+40,'retained actual grade paid native proof');return v
 def released(self,owner):
  out=[]
  for raw, in self.db.execute("SELECT plan FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);v=self.durable(p);release=self.shared.release_permit(p)
   if release is not None:need(release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact independently released graded issuer');out.append((p,self.row(p)[1],v))
  return tuple(out)
