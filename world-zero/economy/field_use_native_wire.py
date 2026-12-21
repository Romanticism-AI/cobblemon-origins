"""Bounded exact current field request/proof serialization, no mutation authority."""
from dataclasses import asdict
import json
import field_use_native_cas as x
import field_use_native_journal as j
from iceglass_commercial_miner import need,SHELF_GEOMETRY,Refused
from workshop_native_cas import hv
MAX=32768
def cannon(d):return json.dumps(d,sort_keys=True,separators=(',',':')).encode('ascii')
def encode(p):
    need(type(p) is x.Plan and p.before.stage==p.after.stage==SHELF_GEOMETRY and x.digest(p.before)==p.before_sha and x.digest(p.after)==p.after_sha,'exact field plan required')
    raw=cannon({'schema':'origins/field-native-plan/1','request':asdict(p.request),'before':asdict(p.before),'after':asdict(p.after),'before_sha':p.before_sha,'after_sha':p.after_sha})
    need(len(raw)<=MAX,'field wire bound');return raw
def decode(raw,p):
    need(type(raw) is bytes and 0<len(raw)<=MAX,'bounded field proof')
    try:d=json.loads(raw.decode('ascii'))
    except (UnicodeDecodeError,json.JSONDecodeError) as exc:raise Refused('invalid canonical field proof') from exc
    need(type(d) is dict and cannon(d)==raw and set(d)=={'schema','request','before_sha','after_sha','after','native_save_sha'} and d['schema']=='origins/field-native-proof/1' and d['request']==asdict(p.request) and d['before_sha']==p.before_sha and d['after_sha']==p.after_sha and d['after']==json.loads(cannon(asdict(p.after))) and hv(d['native_save_sha']),'field proof mismatch')
    after=j.snap(d['after']);receipt=j.Saved(p.request,p.before_sha,p.after_sha,after,d['native_save_sha'],True,True,True);j.validate(p,receipt);return receipt
