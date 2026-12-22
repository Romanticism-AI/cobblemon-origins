"""Concrete durable equipment adapter for the common owner fence and existing title journal.
No server mount, external native signer or independently authenticated lane host provisioned."""
from hashlib import sha256
from hmac import digest as mac,compare_digest
from pathlib import Path
import sys
from uuid import UUID
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"equipment"))
from stage33_gear_operation_journal import Stage33GearOperationJournal,DOMAIN as GEAR_DOMAIN,canonical as gear_canonical,strict as gear_strict,mark as gear_mark
from private_slots import Refused as GearRefused
from stage33_owner_fence import OwnerFenceJournal,Plan,Settlement,DOMAIN,canonical,need,Refused

class GearBridge:
    def __init__(self,shared:OwnerFenceJournal,gear:Stage33GearOperationJournal,lane_key:bytes):
        need(type(shared) is OwnerFenceJournal and type(gear) is Stage33GearOperationJournal and
             (shared.world,shared.deployment)==(str(gear.world),str(gear.deployment)) and
             type(lane_key) is bytes and len(lane_key)==32 and lane_key==shared.keys["GEAR"] and lane_key!=gear._key,
             "independent exact gear/shared-owner scope and keys required")
        self.shared,self.gear,self._key=shared,gear,lane_key
    @staticmethod
    def intent(m):return sha256(gear_canonical(m)).hexdigest()
    def _bind(self,p,m):
        need(type(p) is Plan and p.valid() and p.lane=="GEAR" and p.intent==self.intent(m),"wrong shared gear intent")
        gear_mark(m,self.gear.world,self.gear.deployment)
        need((p.owner,p.session,p.world,p.deployment,p.nonce)==tuple(m[k] for k in ("owner","session","world","deployment","nonce")) and
             p.observed<=m["tick"]<=p.expires,"gear native mark and shared owner scope differ")
    def _plan_tag(self,p):return mac(self._key,DOMAIN+b"PLAN\0"+canonical(p.body()),"sha256")
    def prepare(self,p,m,now):
        self._bind(p,m);n=UUID(p.nonce)
        need(self.gear.host.stage33_gear_plan(n)==m and self.gear.host.stage33_gear_plan(n)==m,"native gear plan changed before common reserve")
        permit=self.shared.reserve(p,self._plan_tag(p),now)
        try:
            need(self.gear.reserve_move(n)==m,"native gear local reserve differs")
        except BaseException:
            # No STARTED permit was issued. Leave shared reservation held until independently
            # confirmed unstarted and its allowed lifetime expires; never open a second writer.
            raise
        return permit
    def dispatch(self,p,m,now):
        self._bind(p,m);need(self.gear.recover_move(UUID(p.nonce))==(m,"reserved"),"gear local reservation missing")
        permit=self.shared.start(p,self._plan_tag(p),now)
        try:
            need(self.gear.dispatch_move_once(m)==m,"gear dispatch changed")
        except BaseException:
            self.shared.quarantine(p);raise
        return permit
    @staticmethod
    def _settlement(p,raw,tag,body):
        proof=sha256(b"origins/stage33-shared-gear-receipt/1\0"+raw+tag).hexdigest()
        return Settlement(p,proof,body["nativeFileSha"],body["committedTick"])
    def _receipt_binding(self,p,raw,tag):
        body=gear_strict(raw)
        need("nativeFileSha" in body and type(tag) is bytes and len(tag)==32,"missing signed gear saved receipt")
        m=dict(body);m.pop("nativeFileSha");committed=m.pop("committedTick",None);self._bind(p,m)
        need(type(committed) is int and m["tick"]<=committed<=min(m["tick"]+40,p.expires),"invalid actual native gear commit tick")
        return m,body,self._settlement(p,raw,tag,body)
    def durable_matches(self,s):
        """Independent host can use already-settled exact gear row to authorize shared release."""
        try:
            if type(s) is not Settlement or not s.valid() or s.plan.lane!="GEAR":return False
            m,phase=self.gear.recover_move(UUID(s.plan.nonce));self._bind(s.plan,m)
            if phase!="settled":return False
            row=self.gear._state(m)
            if row[1]!="settled" or type(row[2]) is not bytes or type(row[3]) is not bytes or not compare_digest(row[3],mac(self.gear._key,GEAR_DOMAIN+row[2],"sha256")):return False
            _,_,expected=self._receipt_binding(s.plan,row[2],row[3])
            return expected==s
        except (Refused,GearRefused,KeyError,ValueError,TypeError):return False
    def accept(self,p,raw,tag):
        m,body,settlement=self._receipt_binding(p,raw,tag)
        # Verify and commit native equipment journal before asking the independent common fence to release.
        state=self.shared.outstanding(p.owner)
        if state is not None:need(state[0]==p and state[1] in ("started","quarantined") and state[2]<=settlement.settled_tick,"common owner write not started")
        else:
            # Lost acknowledgement can replay exactly after settlement, but not authorize a new move.
            need(self.durable_matches(settlement),"missing common started owner operation")
        a=self.gear.settle_move(raw,tag)
        need(self.durable_matches(settlement),"exact gear receipt was not retained")
        seal=mac(self._key,DOMAIN+b"SETTLE\0"+canonical(settlement.body()),"sha256")
        b=self.shared.settle(settlement,seal)
        permit=self.shared.release_permit(p)
        need(permit is not None,"shared durable release absent")
        return a,b,permit

def open_gear_lane_bridge():raise PermissionError("no reviewed runtime gear bridge or keys")
