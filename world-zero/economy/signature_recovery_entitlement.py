"""Separate OFF signature paid escrow with exact post-debit multi-tool recovery."""
from dataclasses import dataclass
from hashlib import sha256
from uuid import UUID

from native_title_handover import agree,canonical,need
from private_slots import _uuid
from signature_paid_entitlement import WorkshopEntitlementSlots,OrderEvidence
from signature_recipes import quote
from multirealm_repair_guard import RecoverySnapshot,post_debit

@dataclass(frozen=True)
class RecoveryEvidence:
    world:UUID
    owner:UUID
    session:UUID
    serial:UUID
    order:UUID
    payment:UUID
    before_generation:int
    before_digest:str
    snapshot:RecoverySnapshot

class RecoveryCheckedWorkshopEntitlementSlots(WorkshopEntitlementSlots):
    """Distinct reviewed authority, not a migration of the historical v1 escrow.

    Host independently supplies the immutable exact pre-payment native inventory,
    tool custody/wear and accessible routes. No fixture or current-after-payment
    scan is accepted as proof of before state. No actual native registration.
    """
    def __init__(self,*args,**kwargs):
        self._sealing_recovery=False
        super().__init__(*args,**kwargs)
        try:
            with self._txn():
                self._db.execute('''CREATE TABLE IF NOT EXISTS signature_recovery_v2(
                    serial TEXT PRIMARY KEY, witness TEXT UNIQUE NOT NULL, combined TEXT UNIQUE NOT NULL)''')
                need(self._db.execute('''SELECT 1 FROM signature_entitlement_v1 e
                    WHERE NOT EXISTS(SELECT 1 FROM signature_recovery_v2 r WHERE r.serial=e.serial
                      AND e.receipt='native-wire/v1:'||r.combined) LIMIT 1''').fetchone() is None,
                     'legacy paid signature escrow lacks exact recovery witness; no migration')
                self._db.execute('''CREATE TRIGGER IF NOT EXISTS signature_recovery_required_v2
                    BEFORE INSERT ON signature_entitlement_v1
                    WHEN NOT EXISTS(SELECT 1 FROM signature_recovery_v2 r WHERE r.serial=NEW.serial
                      AND NEW.receipt='native-wire/v1:'||r.combined)
                    BEGIN SELECT RAISE(ABORT,'exact post-debit repair recovery required');END''')
        except BaseException:
            self.close();raise
    def _verified(self,serial):
        original=agree(self.host.signature_workshop_primary_debit,self.world,serial)
        r,native_wire=super()._verified(serial)
        read=getattr(self.host,'signature_workshop_recovery_before',None)
        need(callable(read),'independent exact repair snapshot host absent')
        w=agree(read,self.world,serial)
        old=agree(self.host.signature_workshop_primary_debit,self.world,serial)
        i=r.intent
        need(type(w) is RecoveryEvidence and type(w.snapshot) is RecoverySnapshot and type(old) is OrderEvidence and old==original and old.receipt==r
             and (w.world,w.owner,w.session,w.serial,w.order,w.payment,w.before_generation,w.before_digest)==
             (i.world,i.item.owner,i.session,i.item.instance,r.order,i.payment,r.pre_payment_generation,r.pre_payment_digest),
             'repair witness does not match exact pre-payment native scope')
        mats=dict(old.materials)
        planned=quote(self._book,r.output,r.path,old.context,mats,old.drop_stacks)
        need(w.snapshot.realm==old.context.realm,'repair witness realm mismatch')
        try:post_debit(w.snapshot,mats,planned,forge_qualified=self._book.recipes[r.output].forge_qualification)
        except ValueError as e:need(False,str(e))
        witness=sha256(canonical(w)).hexdigest()
        combined=sha256(('origins/signature-recovery-v2\n'+native_wire+'\n'+witness).encode()).hexdigest()
        row=self._db.execute('SELECT witness,combined FROM signature_recovery_v2 WHERE serial=?',(_uuid(serial),)).fetchone()
        if row is None:
            need(self._sealing_recovery,'exact sealed post-debit recovery witness missing')
            self._db.execute('INSERT INTO signature_recovery_v2 VALUES(?,?,?)',(_uuid(serial),witness,combined))
        else:need(row==(witness,combined),'exact sealed post-debit recovery witness changed')
        return r,combined
    def seal_paid(self,serial):
        need(not self._sealing_recovery,'reentrant recovery entitlement')
        self._sealing_recovery=True
        try:return super().seal_paid(serial)
        finally:self._sealing_recovery=False
