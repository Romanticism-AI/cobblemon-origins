"""Independent corrected Frostiron Brace craft. No historical commercial credit alias.
Uses exact canonical grade-matched Timber and genuinely smelted paid Frostiron Ingot;
separate shared FROSTIRON_BRACE lane and native same-file receipt.
"""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json
import workshop_native_cas as native
from corrected_starter_harvest import Cell,inventory_digest,commodity,canonical,h,need,sh,uid,stable,Plan,Settlement,Wire,signed
from corrected_starter_parts import part_digest
from iceglass_slot_plan import MATERIAL_DIGESTS
DOMAIN='origins/corrected-frostiron-brace/1/native'
@dataclass(frozen=True)
class Profile:
 practice:int=0;xp:int=0
@dataclass(frozen=True)
class Request:
 owner:str;world:str;deployment:str;session:str;nonce:str;tick:int;selected:int;grade:int
@dataclass(frozen=True)
class Order:
 request:Request;before:Profile;after:Profile;inventoryBefore:tuple;inventoryAfter:tuple;debits:tuple;slot:int;commercialProof:str;timberProof:str
def project(q,profile,cells,commercial_proof,timber_proof):
 need(type(q)is Request and all(uid(x) for x in (q.owner,q.world,q.deployment,q.session,q.nonce)) and len({q.owner,q.world,q.deployment,q.session,q.nonce})==5 and type(q.tick)is int and 0<=q.tick<2**63-80 and type(q.selected)is int and q.selected in range(9) and type(q.grade)is int and q.grade in (1,2,3) and type(profile)is Profile and type(profile.practice)is int and 0<=profile.practice<2**31-1 and type(profile.xp)is int and 0<=profile.xp<=576 and profile.practice>=(0,1,3)[q.grade-1] and sh(commercial_proof) and sh(timber_proof),'exact paid grade Brace practice and credit sources')
 inventory_digest(cells);free=[i for i,c in enumerate(cells[:36]) if c is None];need(free,'preexisting Brace output capacity')
 grade=q.grade;a=list(cells);debits=[]
 for key,unit in [('frostpine_timber',commodity('frostpine_timber',grade)),('frostiron_ingot',MATERIAL_DIGESTS[grade+2])]:
  matches=[i for i,c in enumerate(a[:36]) if c is not None and (c.digest,c.key,c.grade)==(unit,key,grade)]
  need(matches,'two actual grade-matched materials');i=matches[0];c=a[i];a[i]=None if c.count==1 else replace(c,count=c.count-1);debits.append((i,key,grade,1))
 slot=free[0];a[slot]=Cell(part_digest('frostiron_brace',grade),1,'frostiron_brace',grade)
 after=Profile(profile.practice+1,min(576,profile.xp+8+2*grade+(10 if profile.practice==0 else 0)))
 return Order(q,profile,after,cells,tuple(a),tuple(debits),slot,commercial_proof,timber_proof)
def intent(source,t):return h(canonical(dict(source=source,order=asdict(t))))
def fields(source,t,p,tick):
 q=t.request;need(p.valid() and (p.owner,p.world,p.deployment,p.session,p.nonce,p.observed,p.lane,p.intent)==(q.owner,q.world,q.deployment,q.session,q.nonce,q.tick,'FROSTIRON_BRACE',intent(source,t)) and type(tick)is int and q.tick<=tick<=min(q.tick+40,p.expires),'exact native Brace owner scope')
 return dict(schema=DOMAIN,source=source,plan=p.body(),grade=q.grade,selected=q.selected,slot=t.slot,debits=t.debits,commercialProof=t.commercialProof,timberProof=t.timberProof,practiceBefore=t.before.practice,practiceAfter=t.after.practice,xpBefore=t.before.xp,xpAfter=t.after.xp,inventoryBefore=inventory_digest(t.inventoryBefore),inventoryAfter=inventory_digest(t.inventoryAfter),tick=tick)
def decode(raw):
 d=json.loads(raw);t=project(Request(**d['request']),Profile(**d['before']),tuple(None if c is None else Cell(**c) for c in d['inventoryBefore']),d['commercialProof'],d['timberProof']);need(canonical(asdict(t))==raw,'changed exact Brace source projection');return t
class Journal:
 def __init__(self,commercial,material,key):
  from corrected_frostiron_paid import Journal as Commercial
  from corrected_starter_material_budget import MaterialBudget
  need(type(commercial)is Commercial and type(material)is MaterialBudget and material.shared is commercial.shared and type(key)is bytes and len(key)==32 and any(key) and key not in (*commercial.shared.keys.values(),commercial.shared._coordinator,commercial.obs_key,commercial.native_key,material.h.native_key,material.p.key,material.r.craft_key,material.r.repair_key,material.w._key),'exact distinct corrected Brace key and custody')
  self.commercial=commercial;self.material=material;self.shared=commercial.shared;self.db=commercial.db;self.key=key
  # exact canonical Workshop graph confirmed independently when material.w.Book parsed.
  self.source=source_identity(material.w.book,commercial.book)
  with commercial.tx():
   self.db.execute('CREATE TABLE IF NOT EXISTS brace_meta(scope PRIMARY KEY,world,deployment)')
   rows=self.db.execute('SELECT * FROM brace_meta').fetchall()
   if not rows:self.db.execute('INSERT INTO brace_meta VALUES(?,?,?)',(self.source,self.shared.world,self.shared.deployment))
   else:need(rows==[(self.source,self.shared.world,self.shared.deployment)],'foreign Brace scope')
   self.db.execute('CREATE TABLE IF NOT EXISTS brace_orders(nonce PRIMARY KEY,owner,plan,orderRaw,phase,started,saved,native,tag,file UNIQUE,receipt UNIQUE)')
   self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS brace_pending ON brace_orders(owner) WHERE phase!='COMMITTED'")
  commercial.attach_brace(self);material.attach_brace(self);material.w.attach_brace(self)
 def prior(self,owner):
  profile=Profile()
  for p,t,v in self.released(owner):
   need(t.before==profile,'exact Brace profession practice chain');profile=t.after
  return profile
 def preview(self,host,q):
  need(stable(host.exact_corrected_brace_gate,q,self.source) is True,'actual independently qualified Articuno commercial craft station')
  commercial=self.commercial.paid_ingot(q.owner,q.grade);timber=self.material.exact_frame(q.owner,'frostpine_timber',int(q.grade==1),int(q.grade==2),int(q.grade==3))
  return project(q,self.prior(q.owner),stable(host.exact_corrected_brace_inventory,q),commercial,timber)
 def prepare(self,host,q,p):
  t=self.preview(host,q);fields(self.source,t,p,q.tick);need(self.shared.outstanding(q.owner) is None and (p.stage,p.geometry,p.packset)==(self.shared.stage,self.shared.geometry,self.shared.packset),'exact fresh Brace lane')
  with self.commercial.tx():self.db.execute("INSERT INTO brace_orders VALUES(?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL,NULL,NULL)",(q.nonce,q.owner,canonical(p.body()),canonical(asdict(t))))
  return t
 def row(self,p):
  self.shared._scope(p);r=self.db.execute('SELECT phase,plan,orderRaw,started,saved,native,tag,file,receipt FROM brace_orders WHERE nonce=?',(p.nonce,)).fetchone();need(r is not None and r[1]==canonical(p.body()),'exact immutable Brace order');t=decode(r[2]);fields(self.source,t,p,t.request.tick);return r,t
 def start(self,host,p):
  r,t=self.row(p);held=self.shared.outstanding(p.owner);need(r[0]=='PREPARED' and held is not None and held[:2]==(p,'started') and self.preview(host,t.request)==t and stable(host.exact_corrected_brace_frozen,t,p) is True,'exact actual shared Brace STARTED')
  with self.commercial.tx():need(self.row(p)==(r,t),'changed Brace order');self.db.execute("UPDATE brace_orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],p.nonce))
  return t
 def verify(self,p,t,tick,w):
  d=json.loads(w.raw);file=d.get('nativeFileSha');need(sh(file),'native actual Brace file');m=fields(self.source,t,p,tick);m['nativeFileSha']=file;signed(DOMAIN,m,w,self.key);return Settlement(p,h(w.raw),file,tick)
 def durable(self,p):
  r,t=self.row(p);need(r[0]=='COMMITTED' and r[3]<=r[4]<=r[3]+40,'exact native Brace receipt');v=self.verify(p,t,r[4],Wire(r[5],r[6]));need((v.native_file,v.receipt)==r[7:9],'changed exact Brace proof');return v
 def recover(self,host,p):
  r,t=self.row(p)
  if r[0]=='COMMITTED':return self.durable(p)
  held=self.shared.outstanding(p.owner);need(r[0]=='STARTED' and held is not None and held[0]==p and held[1] in ('started','quarantined') and held[2]==r[3],'actual native dispatch')
  tick=stable(host.exact_corrected_brace_saved_tick,t);need(type(tick)is int and r[3]<=tick<=r[3]+40,'actual native saved clock');w=stable(host.exact_corrected_brace_native_wire,t);v=self.verify(p,t,tick,w);need(stable(host.exact_corrected_brace_inventory,t.request)==t.inventoryAfter and stable(host.exact_corrected_brace_same_file,t,p,v.native_file) is True,'actual exact paid Brace native same-file')
  with self.commercial.tx():need(self.row(p)==(r,t) and self.shared.outstanding(p.owner)==held,'changed native owner scope');self.db.execute("UPDATE brace_orders SET phase='COMMITTED',saved=?,native=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,w.raw,w.tag,v.native_file,v.receipt,p.nonce))
  return v
 def released(self,owner):
  output=[]
  for raw, in self.db.execute("SELECT plan FROM brace_orders WHERE owner=? AND phase='COMMITTED' ORDER BY saved",(owner,)):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);r,t=self.row(p);v=self.durable(p);release=self.shared.release_permit(p)
   if release is not None:
    need(release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact native Brace shared release');output.append((p,t,v))
  outer=self.shared.db.execute("SELECT nonce,revision FROM owner_operation WHERE owner=? AND lane='FROSTIRON_BRACE' AND state='settled' ORDER BY revision",(owner,)).fetchall();need([(p.nonce,p.revision) for p,_,_ in output]==outer,'missing exact settled Brace source');return tuple(output)
def source_identity(book,commercial):
 return h(canonical(dict(schema=DOMAIN,workshop=book.workshop,graph=book.graph,geometry=book.geometry,commercial=commercial.identity,grades=[1,2,3],inputs=['frostpine_timber','frostiron_ingot'],cost=[1,1],xp=[10,12,14],first=10,practice=[0,1,3])))
