"""Independent current corrected reconnect custody statement. No restoration or mutation."""
from hmac import digest
from corrected_owner_fence import uid,sh,tick,need,canonical
from corrected_gear_admission import Signed
DOMAIN="origins/corrected-woodland-gear-reconnect/1"
PHYSICAL={"HEAD":39,"CHEST":38,"LEGS":37,"FEET":36,"SHIELD":40}
VIRTUAL={"NECKLACE","RING_1","RING_2","RELIC"}
def sign_reconnect(journal,owner,session,observed,revision,file_sha,inventory_digest,last_gear_plan,actual_titles,key):
    need(uid(owner) and uid(session) and owner!=session and tick(observed) and type(revision)is int and revision>=0 and sh(file_sha) and sh(inventory_digest) and sh(last_gear_plan),"exact native reconnect observation required")
    need(type(key)is bytes and len(key)==32 and any(key) and key not in journal.common.keys.values() and key not in (journal.key,journal.common._coordinator),"independent reconnect custody key")
    need(type(actual_titles)is list and len(actual_titles)<=45,"bounded native observed title list")
    needle=[]
    for t in actual_titles:
        need(type(t)is dict and set(t)=={"serial","epoch","fingerprint"} and uid(t["serial"]) and type(t["epoch"])is int and t["epoch"]>=1 and sh(t["fingerprint"]),"exact observed native title")
        needle.append(t["serial"])
    need(needle==sorted(set(needle)),"unique sorted native title observations")
    common=journal.common
    def head():return common.db.execute("SELECT revision,tick FROM owner_head WHERE owner=?",(owner,)).fetchone()
    with journal.txn():
        start=head();need((start is None and revision==0 or start is not None and start[0]==revision and start[1]<=observed) and common.outstanding(owner)is None,"current owner revision is unresolved or changed")
        all_gear=journal.db.execute("SELECT nonce,revision FROM corrected_gear_operation_v1 WHERE owner=? AND phase='committed' ORDER BY revision",(owner,)).fetchall()
        if journal.signature is not None:all_gear=sorted([*all_gear,*journal.signature.committed_operations(owner)],key=lambda x:x[1])
        common_gear=common.db.execute("SELECT nonce,revision FROM owner_operation WHERE owner=? AND lane IN ('GEAR','GEAR_CRAFT','SIGNATURE_CRAFT') AND state='settled' ORDER BY revision",(owner,)).fetchall()
        need(all_gear and all_gear==common_gear,"missing independent latest gear source")
        last=journal.settled_receipt(all_gear[-1][0]);need(last is not None and last.plan.owner_plan.intent==last_gear_plan,"native file latest gear marker differs from current settled chain")
        rows=journal.db.execute("SELECT nonce,revision,serial FROM corrected_gear_operation_v1 WHERE owner=? AND lane='GEAR' AND phase='committed' ORDER BY revision",(owner,)).fetchall()
        outer=common.db.execute("SELECT nonce,revision FROM owner_operation WHERE owner=? AND lane='GEAR' AND state='settled' ORDER BY revision",(owner,)).fetchall()
        need([(n,r)for n,r,_ in rows]==outer,"missing independent settled corrected move history")
        latest={}
        for nonce,rev,serial in rows:
            r=journal.settled_receipt(nonce);need(r is not None and r.plan.owner_plan.revision==rev and r.plan.serial==serial,"unverified settled move")
            latest[serial]=r
        local=journal.db.execute("SELECT slot,serial FROM corrected_gear_binding_v1 WHERE owner=? ORDER BY slot",(owner,)).fetchall()
        active=sorted((r.plan.body["move"]["slot"],serial)for serial,r in latest.items() if r.plan.body["move"]["equip"]is True)
        need(local==active,"missing or stale binding versus complete settled move history")
        # Corrected basic title transfer/storage is not yet supported; even unbound issued titles must remain in owner custody.
        complete=journal.db.execute("SELECT serial FROM corrected_gear_title_v1 WHERE owner=? ORDER BY serial",(owner,)).fetchall()
        need(complete==[(serial,) for serial in needle],"missing or extra unbound corrected title; no recovery mint")
        titles=[]
        for t in actual_titles:
            row=journal.settled_title(t["serial"]);need(row is not None and row[0]==owner and row[2]==t["epoch"] and row[3]==t["fingerprint"],"observed title lacks exact settled native genesis")
            genesis=journal.settled_receipt(row[-1]);need(genesis is not None,"missing title receipt")
            titles.append(dict(t,receipt=genesis.receipt_sha))
        by_serial={t["serial"]:t for t in titles};bindings=[]
        for slot,serial in local:
            t=by_serial.get(serial);r=latest[serial];move=r.plan.body["move"]
            need(t is not None and journal.settled_binding(owner,slot)==(serial,t["epoch"],t["fingerprint"],r.plan.owner_plan.nonce,r.plan.owner_plan.revision),"bound native title missing or changed; no recovery mint")
            physical=-1 if slot in VIRTUAL else move["selected"]if slot=="WEAPON"else PHYSICAL.get(slot)
            need(type(physical)is int,"invalid native physical slot")
            bindings.append(dict(slot=slot,physical=physical,serial=serial,epoch=t["epoch"],fingerprint=t["fingerprint"],titleReceipt=t["receipt"],equipReceipt=r.receipt_sha))
        need(head()==start and common.outstanding(owner)is None,"owner state changed during reconnect")
        payload=canonical(dict(schema=DOMAIN,owner=owner,session=session,world=common.world,deployment=common.deployment,stage=common.stage,geometry=common.geometry,packset=common.packset,runtime=journal.runtime,revision=revision,observed=observed,nativeFileSha=file_sha,inventoryDigest=inventory_digest,lastGearPlanSha=last_gear_plan,bindings=bindings,titles=titles))
        return Signed(payload,digest(key,(DOMAIN+"\0").encode("ascii")+payload,"sha256"))
