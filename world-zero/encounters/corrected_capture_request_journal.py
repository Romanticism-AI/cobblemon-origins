"""Actual authenticated native capture request to independent paid stock
RESERVED intent. No native insertion, debit, catch or automatic credit."""
from dataclasses import asdict
from uuid import UUID
import json,hmac
from corrected_capture_population import *
import corrected_capture_stock as stock
from corrected_owner_fence import Plan
REQUEST='ORIGINS-STAGE33-CORRECTED-CAPTURE-PLAYER-REQUEST-V1'
ACK='ORIGINS-STAGE33-CORRECTED-CAPTURE-PLAYER-REQUEST-ACK-V1'
class Journal:
 def __init__(self,pop,request_key,*,explicit=False):
  need(explicit is True and type(pop)is CorrectedCapturePopulation and getattr(pop,'requests',None) is None,'explicit corrected actual capture request authority')
  independent=[request_key,*pop.keys.values(),*pop.j.keys.values(),pop.j.deploy_key,pop.physical._key,*pop.stock.shared.keys.values(),pop.stock.shared._coordinator,*(v for k,v in pop.stock.keys.items() if k!='debit')]
  need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'distinct native capture request signer')
  self.pop,self.key=pop,request_key;pop.requests=self
  pop.j.db.execute("CREATE TABLE IF NOT EXISTS corrected_capture_request(request TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,plan BLOB NOT NULL,lane_tag BLOB NOT NULL,phase TEXT NOT NULL CHECK(phase IN ('prepared','reserved')),ack BLOB,ack_mac TEXT,expires INTEGER NOT NULL)")
  pop.j.db.execute("CREATE INDEX IF NOT EXISTS corrected_capture_request_pending ON corrected_capture_request(phase,expires)")
 def ingest(self,raw,tag,host,now):
  v=auth(raw,tag,self.key,REQUEST);need(set(v)=={'scope','slot','generation','actor','session','request','selected','ballCount','unitFingerprint','ballItem','observed','profileProofSha','authProofSha','regionalProofSha','characterLevel','regionalMilestoneLevel'} and v['scope']==self.pop.scope and v['slot'] in self.pop.sites and type(v['generation'])is int and v['generation']>0 and type(v['selected'])is int and 0<=v['selected']<=8 and type(v['ballCount'])is int and 1<=v['ballCount']<=64 and v['unitFingerprint']==stock.MODE_UNIT and v['ballItem']==stock.BALL and len({hexid(v[k]) for k in ('actor','session','request')})==3 and all(hashid(v[k]) for k in ('profileProofSha','authProofSha','regionalProofSha')) and ticks(v['observed'])<=now<=v['observed']+40,'actual exact native player capture request')
  site=self.pop.sites[v['slot']];need(site['level']<=v['characterLevel']<=10 and v['regionalMilestoneLevel'] in (0,3,6,10) and v['regionalMilestoneLevel']>=site['regionalMilestoneFloor'] and stable(host.current_capture_request,v,now) is True,'actual authenticated actor/observer stance and regional gate')
  actor=str(UUID(hex=v['actor']));session=str(UUID(hex=v['session']));nonce=str(UUID(hex=v['request']));s=self.pop.stock
  with self.pop.j.txn():
   self.pop._gate(now);old=self.pop.j.db.execute('SELECT raw,mac,plan,lane_tag,phase,ack,ack_mac FROM corrected_capture_request WHERE request=?',(v['request'],)).fetchone()
   if old is None:
    last=self.pop.physical.latest_locked(v['slot']);need((last is None and v['generation']==1)or(last is not None and last['state']=='retired' and last['readyAt']<=now and last['generation']+1==v['generation']),'physical slot no longer available')
    for pr,pt in self.pop.j.db.execute("SELECT prepared,prepared_mac FROM corrected_capture_generation WHERE state<>'retired'"):
     need(auth(pr,pt,self.pop.keys['prepared'],PREPARED)['actor']!=v['actor'],'another unresolved native capture')
    if self.pop.custody is not None:need(all(x['actor']!=v['actor'] for x in self.pop.custody.pending_locked(now)),'prior actual owned custody clear unresolved')
  if old is not None:
   need(old[:2]==(raw,macstr(tag)),'different actual repeated player request');q=json.loads(old[2]);q.pop('schema');plan=Plan(**q);lane_tag=old[3]
   if old[4]=='reserved':
    a=auth(old[5],old[6],self.pop.keys['witness'],ACK);need(a['requestSha']==digest(raw) and a['plan']==plan.body(),'changed actual request ACK');return old[5],old[6]
  else:
   need(s.shared.outstanding(actor) is None,'another paid native owner writer unresolved')
   snap=stable(host.snapshot,actor);need(type(snap)is stock.Snapshot and snap.owner==actor and snap.realm==site['realm'] and snap.level==v['characterLevel'] and snap.cells[v['selected']] is not None and snap.cells[v['selected']].count==v['ballCount'],'actual selected native stock inventory changed')
   o=stock.order(s.book,snap,nonce,'ball_throw',digest(raw),v['selected'],v['observed'],stock.Target(v['slot'],v['generation'],v['unitFingerprint']),s.units)
   head=s.shared.db.execute('SELECT revision,tick FROM owner_head WHERE owner=?',(actor,)).fetchone();rev=1 if head is None else head[0]+1
   plan=Plan(s.shared.stage,s.shared.geometry,s.shared.packset,s.shared.world,s.shared.deployment,actor,session,nonce,'CAPTURE_STOCK',rev,v['observed'],v['observed']+80,stock.intent(s.book,o))
   lane_tag=stable(host.authorize_capture_stock_plan,plan,o,raw);s.shared._auth(plan,lane_tag)
   with self.pop.j.txn():
    self.pop._gate(now);self.pop.j.db.execute("INSERT INTO corrected_capture_request VALUES(?,?,?, ?,?,'prepared',NULL,NULL,?)",(v['request'],raw,macstr(tag),canonical(plan.body()),lane_tag,plan.expires))
  s.shared._auth(plan,lane_tag)
  need(plan.owner==actor and plan.session==session and plan.nonce==nonce and now<=plan.expires,'wrong retained actual stock request')
  found=s.db.execute('SELECT 1 FROM orders WHERE nonce=?',(plan.nonce,)).fetchone()
  if found is None:
   snap=stable(host.snapshot,actor);o=stock.order(s.book,snap,nonce,'ball_throw',digest(raw),v['selected'],v['observed'],stock.Target(v['slot'],v['generation'],v['unitFingerprint']),s.units)
   need(stock.intent(s.book,o)==plan.intent,'actual stock preflight changed after request');s.prepare(host,plan,o)
  r,o=s._row(plan);need(r[0]=='PREPARED' and o.source==digest(raw) and o.target==stock.Target(v['slot'],v['generation'],v['unitFingerprint']) and o.selected==v['selected'],'wrong durable capture stock order')
  outstanding=s.shared.outstanding(actor)
  permit=s.shared.reserve(plan,lane_tag,now) if outstanding is None else s.shared.recovery_permit(plan)
  outstanding=s.shared.outstanding(actor);need(outstanding is not None and outstanding[0]==plan and outstanding[1]=='reserved' and permit is not None,'wrong actual common native RESERVED request')
  reserve,rt=s.reservation_wire(plan);a=dict(scope=self.pop.scope,requestSha=digest(raw),request=v['request'],actor=v['actor'],session=v['session'],slot=v['slot'],generation=v['generation'],plan=plan.body(),commonPermit=dict(raw=permit.payload.hex(),tag=permit.tag.hex()),ballReservation=dict(raw=reserve.hex(),tag=rt.hex()),observed=now,expires=plan.expires)
  ack,at=wrap(ACK,a,self.pop.keys['witness'])
  with self.pop.j.txn():
   self.pop._gate(now);self.pop.j.db.execute("UPDATE corrected_capture_request SET phase='reserved',ack=?,ack_mac=? WHERE request=?",(ack,at,v['request']))
  return ack,at
 def plan_tag(self,plan):
  row=self.pop.j.db.execute('SELECT plan,lane_tag FROM corrected_capture_request WHERE request=? AND phase=\'reserved\'',(UUID(plan.nonce).hex,)).fetchone()
  need(row is not None and row[0]==canonical(plan.body()),'no independently retained actual capture request plan');self.pop.stock.shared._auth(plan,row[1]);return row[1]

 def pending_acks(self,now):
  """Independent worker returns only exact currently RESERVED stock response.
  Native ACK consumption verifies original actual same-session request."""
  ticks(now);out=[]
  for raw,tag,praw,lane_tag,ack,at in self.pop.j.db.execute("SELECT raw,mac,plan,lane_tag,ack,ack_mac FROM corrected_capture_request WHERE phase='reserved' AND expires>=? ORDER BY request",(now,)):
   v=auth(raw,tag,self.key,REQUEST);a=auth(ack,at,self.pop.keys['witness'],ACK);p=json.loads(praw);p.pop('schema');plan=Plan(**p);self.pop.stock.shared._auth(plan,lane_tag)
   need(plan.body()==a['plan'] and a['requestSha']==digest(raw),'wrong retained actual request response')
   if now>a['expires']:continue
   held=self.pop.stock.shared.outstanding(plan.owner)
   if held is None or held[0]!=plan or held[1]!='reserved':continue
   row,o=self.pop.stock._row(plan)
   if row[0]!='PREPARED':continue
   br,bt=self.pop.stock.reservation_wire(plan);need(a['ballReservation']==dict(raw=br.hex(),tag=bt.hex()),'changed actual paid stock reservation')
   out.append((ack,at))
   need(len(out)<=100,'too many unresolved native capture requests')
  return tuple(out)
