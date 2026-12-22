"""Separate same-DB visual signature escrow + title adoption gate. OFF.
Existing legacy workshop/debit wire and title journal are not changed. The trusted host
must attest the plan and committed native primary wire through independent authenticated transport.
"""
from native_title_handover import agree,canonical,digest,need
from private_slots import _uuid
from signature_paid_entitlement import WorkshopEntitlementSlots,OrderEvidence
from signature_pilot_debit_wire import parse as legacy_parse
from signature_complete_visual_wire import parse_plan,parse_genesis

class CompleteVisualWorkshopEntitlementSlots(WorkshopEntitlementSlots):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        try:
            with self._txn():
                self._db.execute('''CREATE TABLE IF NOT EXISTS complete_visual_signature_plan_v1(
                    serial TEXT PRIMARY KEY,payment TEXT UNIQUE NOT NULL,intent_scope TEXT UNIQUE NOT NULL,
                    plan_sha TEXT UNIQUE NOT NULL,plan_raw BLOB NOT NULL)''')
                self._db.execute('''CREATE TABLE IF NOT EXISTS complete_visual_signature_receipt_v1(
                    serial TEXT PRIMARY KEY,receipt_sha TEXT UNIQUE NOT NULL,primary_digest TEXT UNIQUE NOT NULL,
                    fingerprint TEXT NOT NULL,receipt_raw BLOB NOT NULL)''')
                self._db.execute('''CREATE TRIGGER IF NOT EXISTS complete_visual_signature_scope_v1
                    BEFORE INSERT ON gear_genesis_issuance_v1
                    WHEN EXISTS(SELECT 1 FROM complete_visual_signature_plan_v1 WHERE serial=NEW.serial)
                    AND NOT EXISTS(SELECT 1 FROM complete_visual_signature_plan_v1 WHERE serial=NEW.serial AND payment=NEW.payment AND intent_scope=NEW.scope)
                    BEGIN SELECT RAISE(ABORT,'complete visual matching genesis scope required');END''')
                self._db.execute('''CREATE TRIGGER IF NOT EXISTS complete_visual_signature_adopt_v1
                    BEFORE UPDATE OF phase ON gear_genesis_issuance_v1
                    WHEN NEW.phase='adopted' AND EXISTS(SELECT 1 FROM complete_visual_signature_plan_v1 WHERE serial=NEW.serial)
                    AND NOT EXISTS(SELECT 1 FROM complete_visual_signature_receipt_v1 WHERE serial=NEW.serial)
                    BEGIN SELECT RAISE(ABORT,'complete visual native genesis receipt required');END''')
                self._db.execute('''CREATE TRIGGER IF NOT EXISTS complete_visual_signature_title_v1
                    BEFORE INSERT ON gear_title WHEN EXISTS(SELECT 1 FROM complete_visual_signature_plan_v1 WHERE serial=NEW.serial)
                    AND NOT EXISTS(SELECT 1 FROM complete_visual_signature_receipt_v1 WHERE serial=NEW.serial AND fingerprint=NEW.proof)
                    BEGIN SELECT RAISE(ABORT,'complete visual matching receipt required');END''')
                need(self._db.execute('''SELECT 1 FROM complete_visual_signature_plan_v1 p JOIN gear_genesis_issuance_v1 g ON p.serial=g.serial
                    WHERE g.phase='adopted' AND NOT EXISTS(SELECT 1 FROM complete_visual_signature_receipt_v1 r WHERE r.serial=p.serial) LIMIT 1''').fetchone()is None,'existing combined visual title lacks committed receipt; no implicit migration')
        except BaseException:
            self.close();raise

    def _visual_plan(self,r,wire_digest):
        serial=r.intent.item.instance
        e=agree(self.host.signature_workshop_primary_debit,self.world,serial)
        need(type(e)is OrderEvidence and e.receipt==r and legacy_parse(e.native_wire).digest==wire_digest,'paid primary evidence changed before visual plan')
        # The host must return the native authenticated prepared plan, not bytes from an arbitrary caller.
        raw=agree(self.host.complete_signature_visual_plan,self.world,serial)
        return parse_plan(raw,r.intent,e.native_wire),e.native_wire

    def seal_paid(self,serial):
        """Atomically mark only a NEW escrow as combined visual; no upgrade of an old paid row."""
        with self._txn():
            r,wire_digest=self._verified(serial);v=self._sealed(r,wire_digest);plan,_=self._visual_plan(r,wire_digest)
            need(self._db.execute('''SELECT 1 FROM signature_entitlement_v1 WHERE
                serial=? OR payment=? OR order_id=? OR older_save IN (?,?) OR paid_save IN (?,?)''',(*v[:3],v[3],v[4],v[3],v[4])).fetchone()is None,'paid order or save already consumed; no visual migration')
            need(self._db.execute('SELECT 1 FROM gear_title WHERE serial=?',(v[0],)).fetchone()is None and self._db.execute('SELECT 1 FROM equipment_slots_v1 WHERE instance=?',(v[0],)).fetchone()is None and self._db.execute('SELECT 1 FROM gear_genesis_issuance_v1 WHERE serial=?',(v[0],)).fetchone()is None,'serial already active before visual escrow')
            self._db.execute('INSERT INTO signature_entitlement_v1 VALUES(?,?,?,?,?,?,?)',v)
            self._db.execute('INSERT INTO complete_visual_signature_plan_v1 VALUES(?,?,?,?,?)',(v[0],v[1],digest(r.intent),plan.digest,plan.raw))
        return r.intent

    def _current(self,serial):
        i=super()._current(serial);r,w=self._verified(serial);plan,_=self._visual_plan(r,w);row=self._db.execute('SELECT * FROM complete_visual_signature_plan_v1 WHERE serial=?',(_uuid(serial),)).fetchone()
        need(row==(_uuid(serial),_uuid(i.payment),digest(i),plan.digest,plan.raw),'exact sealed complete visual plan missing or changed; no legacy adoption')
        return i

    def adopt(self,i):
        """Existing journal transition plus exact new visual receipt; atomic title/receipt/history commit."""
        with self._txn():
            self._exact(i,'dispatched');need(self._current(i.item.instance)==i,'paid visual genesis changed after dispatch')
            r,w=self._verified(i.item.instance);plan,legacy=self._visual_plan(r,w)
            primary=agree(self.host.durable_primary_genesis,self.world,i.item.instance)
            # Native observer independently verified the primary forced record and full 41-slot projection.
            raw=agree(self.host.durable_complete_signature_visual_genesis,self.world,i.item.instance)
            receipt=parse_genesis(raw,plan,legacy,primary);key,owner=_uuid(i.item.instance),_uuid(i.item.owner)
            need(self._db.execute('SELECT 1 FROM gear_title_history WHERE native_save=?',(primary.primary_digest,)).fetchone()is None,'durable primary proof already consumed')
            need(self._db.execute('SELECT 1 FROM complete_visual_signature_receipt_v1 WHERE serial=? OR receipt_sha=? OR primary_digest=?',(key,receipt.digest,primary.primary_digest)).fetchone()is None,'visual receipt already consumed')
            self._db.execute('INSERT INTO complete_visual_signature_receipt_v1 VALUES(?,?,?,?,?)',(key,receipt.digest,primary.primary_digest,i.item.identity_evidence,receipt.raw))
            self._db.execute("UPDATE gear_genesis_issuance_v1 SET phase='adopted',proof_digest=? WHERE serial=?",(digest(primary),key))
            self._db.execute('INSERT INTO gear_title VALUES(?,?,?,?,?,NULL)',(key,owner,1,i.item.identity_evidence,canonical(i.item).decode()))
            self._db.execute('INSERT INTO gear_title_history VALUES(?,?,?,?,?)',(key,1,owner,i.item.identity_evidence,primary.primary_digest))
        return self.title(i.item.instance)
