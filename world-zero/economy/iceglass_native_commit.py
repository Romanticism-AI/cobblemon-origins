"""Write-ahead one-attempt native transaction coordinator (host still OFF)."""
from dataclasses import asdict,dataclass
import json
from typing import Protocol

from iceglass_commercial_miner import Authority, Journal, Order, Receipt, Tool, need, stable, Refused
from iceglass_slot_plan import Cell, InventorySlots, Plan, build, verify_observed, hv

@dataclass(frozen=True)
class SavedCommit:
    order:Order
    before_sha256:str
    after_sha256:str
    after:InventorySlots
    player_save_sha256:str
    # Host has independently read back exact native same-file receipt + entire
    # inventory in the durable player save, not only memory or command result.
    native_same_file_receipt:bool
    durable_readback:bool
    geometry:str|None=None

class CommitHost(Authority,Protocol):
    def native_slots(self,owner:str)->InventorySlots|None: ...
    def native_commit_authorized(self,plan:Plan)->bool: ...
    def commit_once_on_server_thread(self,plan:Plan)->None: ...
    def saved_commit(self,order:Order)->SavedCommit|None: ...

def wire(plan):
    return json.dumps(asdict(plan),sort_keys=True,separators=(',',':'))

def decode(raw,order):
    try:
        p=json.loads(raw)
        s=p['before']
        cells=tuple(None if c is None else Cell(c['unit_digest'],c['count'],c['material'],
                      None if c['commercial_tool'] is None else Tool(**c['commercial_tool'])) for c in s['cells'])
        before=InventorySlots(s['owner'],s['session'],s['world'],s['revision'],s['selected'],cells)
        plan=build(order,before)
        need(wire(plan)==raw,'persisted native plan payload was altered')
        return plan
    except (KeyError,TypeError,ValueError,AttributeError) as e:
        raise Refused('unreadable persisted native plan') from e

def decode_saved(raw,order):
    try:
        d=json.loads(raw);o=d['order'];decoded=Order(**{**o,'before':tuple(o['before']),'after':tuple(o['after'])})
        s=d['after'];cells=tuple(None if c is None else Cell(c['unit_digest'],c['count'],c['material'],None if c['commercial_tool'] is None else Tool(**c['commercial_tool'])) for c in s['cells'])
        after=InventorySlots(s['owner'],s['session'],s['world'],s['revision'],s['selected'],cells)
        proof=SavedCommit(decoded,d['before_sha256'],d['after_sha256'],after,d['player_save_sha256'],d['native_same_file_receipt'],d['durable_readback'],d.get('geometry'))
        need(proof.order==order and json.dumps(asdict(proof),sort_keys=True,separators=(',',':'))==raw,'stored native proof payload altered')
        return proof
    except (KeyError,TypeError,ValueError,AttributeError) as exc:raise Refused('unreadable current native receipt') from exc

def prepare(journal:Journal,host:CommitHost,owner:str)->Plan:
    with journal.tx():
        order=journal.pending(owner)
        need(order is not None,'no pending commercial order')
        row=journal.db.execute('SELECT payload FROM native_plans WHERE nonce=?',(order.nonce,)).fetchone()
        if row:return decode(row[0],order)
        before=stable(host.native_slots,owner)
        plan=build(order,before)
        need(stable(host.native_commit_authorized,plan) is True,'native writer authority absent')
        journal.db.execute('INSERT INTO native_plans(nonce,payload) VALUES(?,?)',(order.nonce,wire(plan)))
        return plan

class ReceiptAdapter:
    def __init__(self,r):self.r=r
    def receipt(self,order):return self.r if self.r.order==order else None

def recover(journal:Journal,host:CommitHost,owner:str):
    """Settle only a native same-file durable receipt. Missing proof stays HOLD."""
    with journal.tx():
        order=journal.pending(owner)
        need(order is not None,'no pending commercial order')
        row=journal.db.execute('SELECT payload,started FROM native_plans WHERE nonce=?',(order.nonce,)).fetchone()
        need(row is not None and row[1]==1,'native transaction has no started intent')
        plan=decode(row[0],order)
        proof=stable(host.saved_commit,order)
        need(type(proof) is SavedCommit and proof.order==order and
             proof.before_sha256==plan.before_sha256 and proof.after_sha256==plan.after_sha256 and
             hv(proof.player_save_sha256) and proof.native_same_file_receipt is True and proof.durable_readback is True
             and proof.geometry==(journal.geometry if journal.schema!=__import__('iceglass_commercial_miner').SCHEMA else None)
             and verify_observed(plan,proof.after),'exact same-file native durable receipt and complete slot readback required')
        pick=next(c.commercial_tool for c in plan.after.cells if c is not None and c.commercial_tool is not None)
        receipt=Receipt(order,proof.after.revision,order.after,pick,order.slot,True)
    # This exact immutable proof can be retried if the ledger settlement crashes;
    # no native rewrite is ever performed. Existing ledger confirms pending head.
    return journal.settle(ReceiptAdapter(receipt),owner,native_proof=proof)

def invoke(journal:Journal,host:CommitHost,owner:str):
    """Persist STARTED before the one possible native invocation; never retry it.

    Host implementation must atomically apply native slots and same-file receipt,
    force durable player save, then read it back. This coordinator does not create
    or register the authenticated host, load/save a game file, or fake a proof.
    """
    plan=prepare(journal,host,owner)
    with journal.tx():
        order=journal.pending(owner)
        need(order==plan.order,'pending order changed')
        row=journal.db.execute('SELECT payload,started FROM native_plans WHERE nonce=?',(order.nonce,)).fetchone()
        need(row is not None and decode(row[0],order)==plan,'native plan head changed')
        started=row[1]==1
        if not started:
            need(stable(host.native_slots,owner)==plan.before and stable(host.native_commit_authorized,plan) is True,
                 'native slot head or commit authority changed')
            journal.db.execute('UPDATE native_plans SET started=1 WHERE nonce=? AND started=0',(order.nonce,))
    if not started:host.commit_once_on_server_thread(plan)
    # If the process dies before/during/after the host call or the host throws,
    # STARTED remains durable. Only a same-file proof may subsequently settle.
    return recover(journal,host,owner)
