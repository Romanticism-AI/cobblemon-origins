"""Canonical OFF Python/native final gathering XP receipt wire, no mounted transport."""
import json
from dataclasses import asdict
from final_gather_profession_progress import Mark,canon,need,hv
MAX=16384
def native_mark(m):
 need(type(m) is Mark,'exact XP mark required');p=m.paid;return dict(stage=p.stage,owner=p.owner,world=p.world,session=p.session,event=p.event,revision=m.after.revision,inventory_before=p.inventory_before,inventory_after=p.inventory_after,xp_before=list(m.before.xp),xp_after=list(m.after.xp),wear_before=[asdict(v) for v in p.wear_before_vector],wear_after=[asdict(v) for v in p.wear_after_vector],change=dict(material=p.material,grade=p.grade,tick=p.tick,before_due=p.before_due,after_due=p.after_due,selected=p.selected,output_slot=p.output_slot,tool_serial=p.tool_serial,tool_digest=p.tool_digest,wear_before=p.wear_before,wear_after=p.wear_after,source=p.source_sha))
def encode(m):
 raw=canon({'schema':'origins/final-native-gather-xp/2','mark':native_mark(m)});need(len(raw)<=MAX,'bounded wire');return raw
def decode_ack(raw,m):
 need(type(raw) is bytes and len(raw)<=MAX,'bounded receipt');d=json.loads(raw);need(canon(d)==raw and set(d)=={'schema','mark','nativeFileSha'} and d['schema']=='origins/final-native-gather-xp-receipt/2' and d['mark']==native_mark(m) and hv(d['nativeFileSha']),'exact canonical native same-file receipt changed');return d['nativeFileSha']
