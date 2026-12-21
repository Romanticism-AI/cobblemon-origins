"""Canonical detached native accepted-hit wire; source and provider pinned, no mounted IPC."""
from dataclasses import fields
import json
from final_gather_node_coordinator import Hit,Book,event_id,GEOMETRY,canon,need,uid
MAX=8192
def decode(raw,book):
 need(type(raw) is bytes and 0<len(raw)<=MAX and type(book) is Book,'bounded exact final hit wire');d=json.loads(raw);need(canon(d)==raw and set(d)=={'schema','provider','hit'} and d['schema']=='origins/final-native-gather-hit/1' and type(d['hit']) is dict and set(d['hit'])=={f.name for f in fields(Hit)},'canonical native hit envelope required');h=Hit(**d['hit']);site=book.sites.get(h.alias);need(site is not None and h.stage==GEOMETRY and (h.pool,h.origin,h.source,d['provider'])==(site.pool,site.origin,site.source,site.provider) and all(uid(v) for v in (h.event,h.owner,h.world,h.session,h.marker,h.serial)) and type(h.tick) is int and 0<=h.tick<=2**63-701 and type(h.leave_count) is int and 0<=h.leave_count<=2147483000 and (h.origin==2 or h.leave_count==0) and all(v is True for v in (h.direct,h.authenticated,h.loaded,h.grounded)) and h.event==event_id(h.owner,h.marker,h.pool,h.tick),'foreign native hit/source/provider scope');return h
