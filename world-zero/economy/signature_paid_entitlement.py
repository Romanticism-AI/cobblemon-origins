"""Closed signature-workshop escrow: verified debit only, no native mutation or grant."""
from collections import Counter
from dataclasses import dataclass
from uuid import UUID

from native_gear_genesis_journal import IssuanceSlots, PaidIntent, validate_intent
from native_title_handover import agree, canonical, need, sane
from private_slots import PIN, _text, _uuid
from signature_recipes import Context, compile_recipes, quote
from signature_pilot_debit_wire import parse as parse_pilot_debit

SOURCE='origins:signature_workshop/v1'


@dataclass(frozen=True)
class SlotDebit:
    slot: int
    key: str
    grade: int
    before: int
    after: int


@dataclass(frozen=True)
class Escrow:
    intent: PaidIntent
    order: UUID
    source: str
    path: str
    output: str
    pre_payment_generation: int
    pre_payment_digest: str
    debit_slots: tuple


@dataclass(frozen=True)
class OrderEvidence:
    # Host verifies the native primary debit-only saved record independently.
    # This payload has no caller-supplied authorized boolean.
    receipt: Escrow
    context: Context
    materials: tuple
    drop_stacks: tuple
    native_wire: bytes


class WorkshopEntitlementSlots(IssuanceSlots):
    """Same-DB replay barrier used only with this separately enabled authority."""
    def __init__(self,path,authority,host,world,*,catalog,workshop,runtime,signature_pilot=None):
        self._book=compile_recipes(catalog,workshop,runtime)
        super().__init__(path,authority,host,world,signature_pilot=signature_pilot)
        try:
            with self._txn():
                self._db.execute("""CREATE TABLE IF NOT EXISTS signature_entitlement_v1(
                    serial TEXT PRIMARY KEY,payment TEXT NOT NULL UNIQUE,order_id TEXT NOT NULL UNIQUE,
                    older_save TEXT NOT NULL UNIQUE,paid_save TEXT NOT NULL UNIQUE,
                    receipt TEXT NOT NULL UNIQUE,intent TEXT NOT NULL)""")
                need(self._db.execute('''SELECT 1 FROM gear_genesis_issuance_v1 g
                    WHERE NOT EXISTS(SELECT 1 FROM signature_entitlement_v1 e
                      WHERE e.serial=g.serial AND e.payment=g.payment AND e.intent=g.plan) LIMIT 1''').fetchone() is None,
                     'existing genesis journal is not eligible for workshop escrow adoption')
                need(self._db.execute("""SELECT 1 FROM signature_entitlement_v1
                    WHERE receipt NOT GLOB 'native-wire/v1:*' OR length(receipt)<>79 LIMIT 1""").fetchone() is None,
                     'existing workshop receipts lack sealed native wire; no implicit migration')
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS signature_escrow_genesis_wire_v1
                    BEFORE INSERT ON gear_genesis_issuance_v1
                    WHEN NOT EXISTS(SELECT 1 FROM signature_entitlement_v1
                        WHERE serial=NEW.serial AND payment=NEW.payment AND intent=NEW.plan
                          AND receipt GLOB 'native-wire/v1:*' AND length(receipt)=79)
                    BEGIN SELECT RAISE(ABORT,'verified sealed signature workshop entitlement required');END""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS signature_escrow_genesis_v1
                    BEFORE INSERT ON gear_genesis_issuance_v1
                    WHEN NOT EXISTS(SELECT 1 FROM signature_entitlement_v1
                        WHERE serial=NEW.serial AND payment=NEW.payment AND intent=NEW.plan)
                    BEGIN SELECT RAISE(ABORT,'verified signature workshop entitlement required');END""")
                for trigger,table,key in (
                    ('signature_escrow_title_v1','gear_title','serial'),
                    ('signature_escrow_equip_v1','equipment_slots_v1','instance'),
                ):
                    self._db.execute(f"""CREATE TRIGGER IF NOT EXISTS {trigger}
                        BEFORE INSERT ON {table}
                        WHEN EXISTS(SELECT 1 FROM signature_entitlement_v1 WHERE serial=NEW.{key})
                        AND NOT EXISTS(SELECT 1 FROM gear_genesis_issuance_v1
                            WHERE serial=NEW.{key} AND phase='adopted')
                        BEGIN SELECT RAISE(ABORT,'signature escrow is not adopted custody');END""")
        except BaseException:
            self.close()
            raise

    def _verified(self,serial):
        evidence=agree(self.host.signature_workshop_primary_debit,self.world,serial)
        need(type(evidence) is OrderEvidence and type(evidence.receipt) is Escrow
             and type(evidence.context) is Context,'not accepted primary workshop debit evidence')
        r=evidence.receipt;i=r.intent
        validate_intent(i,self.world)
        _uuid(r.order)
        need(i.item.instance==serial and r.source==SOURCE and r.output==i.item.item_key
             and sane(r.pre_payment_generation,0,2**63-2) and i.pre_record_generation==r.pre_payment_generation+1
             and _text(r.pre_payment_digest,PIN) and r.pre_payment_digest!=i.pre_record_digest,
             'not exact serial-bearing workshop payment')
        need(type(evidence.materials) is tuple and len(evidence.materials)<=36
             and all(type(x) is tuple and len(x)==2 for x in evidence.materials), 'not exact material snapshot')
        mats=dict(evidence.materials)
        need(len(mats)==len(evidence.materials),'duplicate material snapshot row')
        wire=parse_pilot_debit(evidence.native_wire)
        need((wire.output,wire.path,wire.grade,wire.world,wire.owner,wire.session,wire.serial,wire.order,wire.payment,
              wire.slot,wire.before,wire.before_sha,wire.next,wire.next_sha)==
             (r.output,r.path,i.item.grade,i.world,i.item.owner,i.session,i.item.instance,r.order,i.payment,
              i.slot,r.pre_payment_generation,r.pre_payment_digest,i.pre_record_generation,i.pre_record_digest),
             'native sealed receipt scope differs from paid entitlement')
        planned=quote(self._book,r.output,r.path,evidence.context,mats,evidence.drop_stacks)
        need((planned.output,planned.family,planned.species,planned.slot,planned.grade,planned.gold)==
             (i.item.item_key,i.item.family,i.item.species,i.item.slot_kind,i.item.grade,0),
             'wrong exact paid recipe identity')
        need(type(r.debit_slots) is tuple and 1<=len(r.debit_slots)<=36,'not exact native debit record')
        used=set(); actual=Counter(); material_before=Counter()
        # A drop debit must refer to a specific canonical slot from the same before image.
        drops={slot:(self._book.registry.match_descriptor(stack).identity,stack['count'])
               for slot,stack in evidence.drop_stacks}
        for d in r.debit_slots:
            need(type(d) is SlotDebit and sane(d.slot,0,35) and d.slot not in used
                 and d.slot!=i.slot and sane(d.grade,0,3)
                 and sane(d.before,1,64) and sane(d.after,0,d.before-1),
                 'unexpected, repeated or misplaced native debit slot')
            used.add(d.slot)
            if d.grade==0:
                need(drops.get(d.slot)==(d.key,d.before),'exact canonical drop slot required')
            else:
                need(d.slot not in drops and d.key.startswith('material/'),'exact material slot required')
                material_before[d.key,d.grade]+=d.before
            actual[d.key,d.grade]+=d.before-d.after
        need(all(material_before[k]<=mats.get(k,0) for k in material_before)
             and actual==Counter({(key,grade):n for key,grade,n in planned.debits}),
             'not the exact charged recipe and repair reserve')
        need(tuple((d.slot,d.key,d.grade,d.before,d.after) for d in r.debit_slots)==wire.lines,
             'native debit lines differ from entitlement')
        return r,wire.digest

    @staticmethod
    def _sealed(r, wire_digest):
        return (_uuid(r.intent.item.instance),_uuid(r.intent.payment),_uuid(r.order),
                r.pre_payment_digest,r.intent.pre_record_digest,'native-wire/v1:'+wire_digest,canonical(r.intent).decode())

    def seal_paid(self,serial):
        with self._txn():
            r,wire_digest=self._verified(serial)
            v=self._sealed(r,wire_digest)
            need(self._db.execute('''SELECT 1 FROM signature_entitlement_v1 WHERE
              serial=? OR payment=? OR order_id=? OR older_save IN (?,?) OR paid_save IN (?,?)''',
              (*v[:3],v[3],v[4],v[3],v[4])).fetchone() is None,'paid order or save already consumed')
            need(self._db.execute('SELECT 1 FROM gear_title WHERE serial=?',(v[0],)).fetchone() is None
                 and self._db.execute('SELECT 1 FROM equipment_slots_v1 WHERE instance=?',(v[0],)).fetchone() is None
                 and self._db.execute('SELECT 1 FROM gear_genesis_issuance_v1 WHERE serial=?',(v[0],)).fetchone() is None,
                 'serial already active before escrow')
            self._db.execute('INSERT INTO signature_entitlement_v1 VALUES(?,?,?,?,?,?,?)',v)
        return r.intent

    def _current(self,serial):
        r,wire_digest=self._verified(serial)
        row=self._db.execute('SELECT * FROM signature_entitlement_v1 WHERE serial=?',(_uuid(serial),)).fetchone()
        need(row==self._sealed(r,wire_digest),'verified signature workshop entitlement missing or changed')
        return r.intent
