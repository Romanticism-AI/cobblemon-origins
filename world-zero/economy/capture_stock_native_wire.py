"""Bounded proof-wire validation for the common native capture stock marker.
The caller must supply the independent HMAC key, exact durable order bytes,
actual session/tick/selected slot, and exclusive frozen host custody. No host is mounted.
"""
from dataclasses import asdict
from hashlib import sha256
from hmac import digest,compare_digest
import json,re
from capture_ball_economy_review import Snapshot,StockRegistry,ITEMS,GEOMETRY,COBBLEMON,SURVEY_SHA,RECIPE,canon,need,u,hv,h
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
DOMAIN=b'origins/final-native-capture-stock/1\0'
ACTIONS={'harvest_apricorn':(1,0,0,0),'harvest_raw_copper':(0,1,0,0),'blacksmith_refine':(0,-1,1,0),'artisan_assemble':(-4,0,-1,4),'ball_throw':(0,0,0,-1)}
def inventory_digest(snapshot):
 need(type(snapshot) is Snapshot and snapshot.valid(),'exact native capture inventory snapshot required')
 lines=['origins/capture-stock-native-inventory/1\n']
 for i,c in enumerate(snapshot.cells):
  if c is None:lines.append(f'{i}=-\n')
  else:
   need(re.fullmatch('[a-z0-9_.-]+:[a-z0-9_./-]+',c.item) is not None,'invalid native item identifier')
   lines.append(f'{i}={c.item},{c.digest},{c.count},{1 if c.plain_stock else 0}\n')
 return h(''.join(lines).encode('ascii'))
def expected_fields(registry,action,order,before,after,*,session,tick,selected):
 need(type(registry) is StockRegistry and registry.valid() and action in ACTIONS and type(order) is bytes and 1<=len(order)<=65536 and type(before) is Snapshot and before.valid() and type(after) is Snapshot and after.valid(),'exact native stock order and snapshots required')
 need((before.owner,before.world,before.realm)==(after.owner,after.world,after.realm) and before.world==registry.world and after.revision==before.revision+1 and after.last_nonce!=before.last_nonce and u(after.last_nonce) and u(session) and len({before.owner,before.world,session,after.last_nonce})==4 and type(tick) is int and 0<=tick<=2**63-1202 and type(selected) is int and 0<=selected<=8,'foreign native stock identity')
 need(tuple(a+d for a,d in zip(before.credits,ACTIONS[action]))==after.credits,'stock credit conservation')
 return dict(schema='origins/final-native-capture-stock/1',owner=before.owner,world=before.world,session=session,nonce=after.last_nonce,realm=before.realm,geometry=GEOMETRY,stage=STAGE,survey=SURVEY_SHA,recipe=RECIPE,releasedJar=COBBLEMON,revision=after.revision,tick=tick,selected=selected,action=action,planSha=h(order),beforeInventory=inventory_digest(before),afterInventory=inventory_digest(after),creditsBefore=list(before.credits),creditsAfter=list(after.credits),stockDigests=[registry.get(item) for item in ITEMS])
def verify(raw,tag,key,registry,action,order,before,after,*,session,tick,selected):
 need(type(raw) is bytes and 1<=len(raw)<=8192 and type(tag) is bytes and len(tag)==32 and type(key) is bytes and len(key)>=32 and compare_digest(digest(key,DOMAIN+raw,'sha256'),tag),'authenticated exact native receipt required')
 try:m=json.loads(raw)
 except (ValueError,UnicodeError) as e:raise ValueError('invalid native receipt JSON') from e
 need(type(m) is dict and raw==canon(m),'noncanonical native stock receipt')
 f=m.pop('nativeFileSha',None)
 need(hv(f) and f!='0'*64 and canon(m)==canon(expected_fields(registry,action,order,before,after,session=session,tick=tick,selected=selected)),'native stock receipt scope/plan/inventory differs')
 return f
