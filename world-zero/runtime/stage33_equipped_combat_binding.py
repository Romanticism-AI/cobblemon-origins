"""Read-only exact current native equipment SLOT authority from both durable journals.
Item title alone cannot grant stats. No mutation or client claim."""
from hashlib import sha256
from hmac import compare_digest,digest
from uuid import UUID
from stage33_owner_fence import Plan,DOMAIN,canonical,need,uid,sh,Refused
from stage33_gear_lane_bridge import GearBridge,GEAR_DOMAIN,gear_strict

def exact_binding(bridge,owner,slot,serial,epoch):
    need(type(bridge) is GearBridge and uid(owner) and uid(serial) and owner!=serial and type(epoch) is int and epoch>0,'exact durable equipment binding identity')
    g,s=bridge.gear,bridge.shared;who=UUID(owner).hex;instance=UUID(serial).hex
    # Same lock order as shared release validators; read-only across ledgers.
    with s.txn():
      with g._txn():
        row=g._db.execute('SELECT serial,epoch,equipped_by FROM stage33_gear_bindings WHERE owner=? AND slot=?',(who,slot)).fetchone()
        need(row is not None and row[:2]==(instance,epoch),'ordinary item is not durably bound in this slot')
        n=row[2];op=g._db.execute('SELECT plan,phase,receipt,tag,file_sha FROM stage33_gear_ops WHERE nonce=?',(n,)).fetchone()
        need(op is not None and op[1]=='settled' and type(op[2]) is bytes and type(op[3]) is bytes and compare_digest(op[3],digest(g._key,GEAR_DOMAIN+op[2],'sha256')),'unverified native equipped receipt')
        m=gear_strict(op[0]);body=gear_strict(op[2]);need(m['owner']==owner and m['slot']==slot and m['instance']==serial and m['nonce']==str(UUID(hex=n)) and m['epoch']==epoch and m['equip'] is True,'changed equipped identity')
        current,actual_epoch,pending=g.title(UUID(serial));need(current.owner==UUID(owner) and actual_epoch==epoch and pending is None,'current durable title missing')
        outer=s.db.execute('SELECT plan,state,receipt,tag,receipt_sha FROM owner_operation WHERE nonce=?',(m['nonce'],)).fetchone()
        need(outer is not None and outer[1]=='settled','common equipment writer still open')
        pbody=gear_strict(outer[0]);p=Plan(**{k:pbody[k] for k in ('world','deployment','owner','session','nonce','lane','revision','observed','expires','intent')});need(canonical(p.body())==outer[0],'noncanonical shared plan')
        actual,_,expected=bridge._receipt_binding(p,op[2],op[3]);need(actual==m and expected.native_file==op[4] and outer[2]==canonical(expected.body()) and outer[4]==expected.receipt and compare_digest(outer[3],digest(bridge._key,DOMAIN+b'SETTLE\0'+outer[2],'sha256')),'changed shared native binding proof')
        # Current owner/title not merely original issue. Binding remains valid after an unrelated bag save.
        result={'schema':'origins/stage33-equipped-combat-binding/1','owner':owner,'slot':slot,'serial':serial,'epoch':epoch,'world':s.world,'deployment':s.deployment,'stage':m['stage'],'item':current.item_key,'itemFingerprint':current.identity_evidence,'nativeReceiptSha':sha256(op[2]).hexdigest(),'commonReceiptSha':expected.receipt,'equippedBy':m['nonce']}
        return result,sha256(b'origins/stage33-equipped-combat-binding/1\0'+canonical(result)).hexdigest()
