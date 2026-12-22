"""GEAR_CRAFT shared-owner bridge. Native paid craft/title/held XP commit must precede owner release."""
from pathlib import Path
import sys
from hashlib import sha256
from hmac import digest,compare_digest
from uuid import UUID
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"equipment"))
from stage33_basic_craft_journal import BasicCraftJournal,DOMAIN as CRAFT_DOMAIN
from stage33_gear_operation_journal import canonical as native_canonical,strict
from private_slots import Refused as CraftRefused
from stage33_owner_fence import OwnerFenceJournal,Plan,Settlement,DOMAIN,canonical,need,Refused

class BasicCraftBridge:
    def __init__(self,shared,journal,key):
        need(type(shared) is OwnerFenceJournal and type(journal) is BasicCraftJournal and
             (shared.world,shared.deployment)==(str(journal.world),str(journal.deployment)) and type(key) is bytes and len(key)==32 and
             key==shared.keys['GEAR_CRAFT'] and key!=journal._key,"independent common/native craft keys and scope required")
        self.shared,self.journal,self.key=shared,journal,key
    @staticmethod
    def intent(m):return sha256(native_canonical(m)).hexdigest()
    def _plan(self,p,m):
        need(type(p) is Plan and p.valid() and p.lane=='GEAR_CRAFT' and p.intent==self.intent(m),"wrong common craft intent")
        self.journal.book.check(m,self.journal.world,self.journal.deployment)
        need((p.world,p.deployment,p.owner,p.session,p.nonce)==tuple(m[k] for k in ('world','deployment','owner','session','nonce')) and
             p.observed<=m['tick']<=p.expires,"native craft/common owner scope mismatch")
    def _tag(self,p):return digest(self.key,DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
    def prepare(self,p,m,now):
        self._plan(p,m)
        permit=self.shared.reserve(p,self._tag(p),now)
        self.journal.reserve_basic(m) # failure leaves unstarted common lease frozen until independent expiry
        return permit
    def dispatch(self,p,m,now):
        self._plan(p,m);need(self.journal.recover_basic(UUID(p.nonce))==(m,'reserved'),"basic craft local reservation missing")
        permit=self.shared.start(p,self._tag(p),now)
        try:self.journal.dispatch_basic(m)
        except BaseException:self.shared.quarantine(p);raise
        return permit
    @staticmethod
    def _settlement(p,body,raw,tag):
        return Settlement(p,sha256(b'origins/stage33-common-basic-craft/1\0'+raw+tag).hexdigest(),body['nativeFileSha'],body['committedTick'])
    def _raw(self,p,raw,tag):
        need(type(tag) is bytes and len(tag)==32 and type(raw) is bytes and 0<len(raw)<=4096 and compare_digest(tag,digest(self.journal._key,CRAFT_DOMAIN+raw,'sha256')),"unverified exact native basic craft proof")
        body=strict(raw);need('nativeFileSha' in body,"missing native save")
        m=dict(body);m.pop('nativeFileSha');committed=m.pop('committedTick',None);self._plan(p,m)
        need(type(committed) is int and m['tick']<=committed<=min(m['tick']+40,p.expires),'invalid actual native craft commit tick');return m,body,self._settlement(p,body,raw,tag)
    def durable_matches(self,s):
        try:
            if type(s) is not Settlement or not s.valid() or s.plan.lane!='GEAR_CRAFT':return False
            m,phase=self.journal.recover_basic(UUID(s.plan.nonce));self._plan(s.plan,m)
            if phase!='settled':return False
            row=self.journal._row(m)
            if row[1]!='settled' or row[3] is None or row[4] is None:return False
            _,_,expected=self._raw(s.plan,row[3],row[4])
            item=self.journal.book.check(m,self.journal.world,self.journal.deployment)
            return expected==s and self.journal.title(item.instance)==(item,1,None) and any(x[0]==UUID(m['nonce']).hex for x in self.journal.held_xp(item.owner))
        except (Refused,CraftRefused,KeyError,TypeError,ValueError):return False
    def accept(self,p,raw,tag):
        m,_,s=self._raw(p,raw,tag)
        state=self.shared.outstanding(p.owner)
        if state is not None:need(state[0]==p and state[1] in ('started','quarantined') and state[2]<=s.settled_tick,"no common native craft STARTED")
        else:need(self.durable_matches(s),"no exact settled craft for replay")
        local=self.journal.settle_basic(raw,tag)
        need(self.durable_matches(s),"native title and paid XP intent not durably retained")
        seal=digest(self.key,DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256')
        outer=self.shared.settle(s,seal);permit=self.shared.release_permit(p)
        need(permit is not None,"common craft release not signed")
        return local,outer,permit

def open_basic_craft_bridge():raise PermissionError("no reviewed native basic craft host")
