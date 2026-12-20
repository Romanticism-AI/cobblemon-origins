"""OFF: read-only joined durable equipment/title head, not native inventory or auth proof."""
from dataclasses import dataclass
import json
import sqlite3
from uuid import UUID

from native_title_handover import HandoverSlots, SCHEMA, sane, valid_item, wire_item
from private_slots import PIN, _text, _uuid

@dataclass(frozen=True)
class EquippedTitleHead:
    world: UUID
    owner: UUID
    slot: str
    instance: UUID
    generation: UUID
    epoch: int
    issued_fingerprint: str
    item: str
    family: str | None
    species: str | None
    grade: int | None

def equipped_title_head(ledger: HandoverSlots, owner: UUID, slot: str) -> EquippedTitleHead | None:
    """Read one SQLite MVCC statement off-thread. A later Java runtime still needs
    externally authentic login, the same loaded save/skill ledger, same independent
    issuance stack, and exact worn inventory slot. No queued effect from this read.
    """
    if type(ledger) is not HandoverSlots or slot not in ('feet','chest'):
        return None
    try:
        who=_uuid(owner)
        _uuid(ledger.world)
        row=ledger._db.execute("""
            SELECT e.instance,e.item_key,e.family,e.species,e.identity_evidence,
                   r.id,r.action,r.instance,t.owner,t.epoch,t.proof,t.item_json,t.pending,
                   h.owner,h.epoch,h.proof,h.native_save
            FROM equipment_slots_v1 e
            JOIN equipment_requests_v1 r ON r.rowid=(
                SELECT p.rowid FROM equipment_requests_v1 p
                WHERE p.owner=e.owner AND p.slot=e.slot ORDER BY p.rowid DESC LIMIT 1)
            JOIN gear_title t ON t.serial=e.instance
            JOIN gear_title_history h ON h.serial=t.serial AND h.epoch=(
                SELECT MAX(v.epoch) FROM gear_title_history v WHERE v.serial=t.serial)
            JOIN gear_title_metadata m ON m.world=:world AND m.schema=:schema
            WHERE e.owner=:owner AND e.slot=:slot
        """,{'world':ledger.world.hex,'schema':SCHEMA,'owner':who,'slot':slot}).fetchall()
        if len(row)!=1:
            return None
        iid,key,family,species,issued,rid,action,accepted_iid,title_owner,epoch,title_proof,raw,pending,history_owner,history_epoch,history_proof,native_save=row[0]
        if not (action=='equip' and iid==accepted_iid and pending is None and _text(issued,PIN)
                and sane(epoch,1) and _text(native_save,PIN)
                and (title_owner,epoch,title_proof)==(history_owner,history_epoch,history_proof)==(who,epoch,issued)):
            return None
        serial=UUID(hex=iid)
        generation=UUID(hex=rid)
        if _uuid(serial)!=iid or _uuid(generation)!=rid:
            return None
        owned=wire_item(json.loads(raw))
        if not valid_item(owned) or (owned.owner,owned.instance,owned.slot_kind,owned.item_key,owned.family,owned.species,owned.identity_evidence)!=(
                owner,serial,slot,key,family,species,issued):
            return None
        return EquippedTitleHead(ledger.world,owner,slot,serial,generation,epoch,issued,key,family,species,owned.grade)
    except (TypeError,ValueError,AttributeError,KeyError,OverflowError,sqlite3.Error):
        return None
